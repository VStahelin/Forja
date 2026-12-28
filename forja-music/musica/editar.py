"""Muda um áudio pronto sem tocar no original: corte, tom, velocidade, equalização, espaço e variações."""
from __future__ import annotations

import os
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import map_coordinates
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

from .instrumentos import TAXA
from .render import SALAS, TETO, curva_limite, db, lufs, pico_real, reverbero
from .limites import permitido


def ler(caminho: Path) -> np.ndarray:
    x, taxa = sf.read(permitido(caminho), dtype="float64", always_2d=True)
    if taxa != TAXA:
        from math import gcd
        g = gcd(taxa, TAXA)
        x = resample_poly(x, TAXA // g, taxa // g, axis=0)
    return x[:, :2]


def _reamostra(x: np.ndarray, passo: float) -> np.ndarray:
    pos = np.arange(max(1, int(len(x) / passo))) * passo
    if passo > 1:  # subir o tom joga agudo para fora do limite: corta antes
        x = sosfilt(butter(8, min(.98, .95 / passo), "low", output="sos"), x, axis=0)
    return np.stack([map_coordinates(c, [pos], order=3, mode="nearest") for c in x.T], axis=1)


def esticar(x: np.ndarray, fator: float) -> np.ndarray:
    """Muda a duração sem mudar o tom (WSOLA). fator 2 dobra a duração."""
    if abs(fator - 1) < 1e-3:
        return x
    j, busca = int(.046 * TAXA) // 2 * 2, int(.012 * TAXA)
    h, n = j // 2, int(len(x) * fator)
    jan = np.hanning(j + 1)[:-1][:, None]
    y, peso = np.zeros((n + 2 * j, x.shape[1])), np.zeros((n + 2 * j, 1))
    p = np.vstack([x, np.zeros((2 * j + 2 * busca, x.shape[1]))])
    mono, antes = p.mean(axis=1), 0
    for k in range(int(np.ceil(n / h)) + 1):
        alvo = min(int(k * h / fator), len(x))
        if k:
            # Procura perto do alvo o trecho que melhor continua a onda anterior.
            ref = mono[antes + h:antes + h + j]
            a = max(0, alvo - busca)
            zona = mono[a:a + 2 * busca + j]
            if len(ref) == j and len(zona) > j:
                cc = fftconvolve(zona, ref[::-1], mode="valid")
                soma = np.concatenate([[0], np.cumsum(zona ** 2)])
                alvo = a + int(np.argmax(cc / np.sqrt(soma[j:] - soma[:-j] + 1e-9)))
        q = p[alvo:alvo + j]
        if len(q) < j or k * h + j > len(y):
            break
        y[k * h:k * h + j] += q * jan
        peso[k * h:k * h + j] += jan
        antes = alvo
    return (y / np.maximum(peso, .05))[:n]


def aplicar(x: np.ndarray, r: dict) -> np.ndarray:
    """Aplica na ordem abaixo as mudanças que estiverem na receita."""
    desconhecidas = set(r) - set(OPCOES)
    if desconhecidas:
        raise ValueError(f"mudança desconhecida: {', '.join(sorted(desconhecidas))}. Use {', '.join(OPCOES)}")
    if "cortar" in r:
        a, b = r["cortar"]
        if not 0 <= a < b:
            raise ValueError("cortar pede início e fim em segundos, como 0.2 1.5")
        x = x[int(a * TAXA):int(b * TAXA)]
        if not len(x):
            raise ValueError("o corte ficou depois do fim do áudio")
    if r.get("aparar"):
        env = np.abs(x).max(axis=1)
        vivo = np.flatnonzero(env > env.max() * 10 ** (-50 / 20))
        x = x[max(0, vivo[0] - int(.003 * TAXA)):vivo[-1] + int(.02 * TAXA)]
    if r.get("inverter"):
        x = x[::-1]
    if "tom" in r:  # semitons; muda o tom e o tamanho aparente, como um bicho maior ou menor
        x = _reamostra(x, 2 ** (r["tom"] / 12))
    if "tom_fixo" in r:  # semitons, com a mesma duração
        f = 2 ** (r["tom_fixo"] / 12)
        x = _reamostra(esticar(x, f), f)
    if "velocidade" in r:  # 2 toca no dobro da velocidade, no mesmo tom
        if not .25 <= r["velocidade"] <= 4:
            raise ValueError("velocidade vai de 0.25 a 4")
        x = esticar(x, 1 / r["velocidade"])
    if "graves" in r or "agudos" in r:  # dB acima ou abaixo, em volta de 250 Hz e 3500 Hz
        g = sosfilt(butter(1, 250, "low", fs=TAXA, output="sos"), x, axis=0)
        a = sosfilt(butter(1, 3500, "high", fs=TAXA, output="sos"), x, axis=0)
        x = x + g * (db(r.get("graves", 0)) - 1) + a * (db(r.get("agudos", 0)) - 1)
    if "corta_graves" in r:
        x = sosfilt(butter(4, r["corta_graves"], "high", fs=TAXA, output="sos"), x, axis=0)
    if "corta_agudos" in r:
        x = sosfilt(butter(4, r["corta_agudos"], "low", fs=TAXA, output="sos"), x, axis=0)
    if "sujeira" in r:  # 0 a 1, satura como fita velha
        g = 1 + 9 * r["sujeira"]
        x = np.tanh(x * g) / np.tanh(g)
    if "distancia" in r:  # 0 perto, 1 longe: menos agudo, menos corpo e mais ambiente
        d = float(np.clip(r["distancia"], 0, 1))
        x = sosfilt(butter(2, 16000 * (1 - d) ** 2 + 900, "low", fs=TAXA, output="sos"), x, axis=0)
        x = sosfilt(butter(1, 20 + 250 * d, "high", fs=TAXA, output="sos"), x, axis=0) * db(-14 * d)
        x = _sala(x, "aberto", .7 * d)
    if "sala" in r:
        nome, quanto = r["sala"] if isinstance(r["sala"], (list, tuple)) else (r["sala"], .35)
        x = _sala(x, nome, float(quanto))
    for fonte in ("misturar", "earshot"):
        for arq, vol, atraso in r.get(fonte, []):
            if float(atraso) < 0:
                raise ValueError("o atraso não pode ser negativo")
            if fonte == "earshot":
                from .sonoplastia import camada
                o = camada(arq)
            else:
                o = ler(Path(arq))
            o = o * db(float(vol))
            i = int(float(atraso) * TAXA)
            if x.shape[1] != o.shape[1]:
                x, o = (np.repeat(v, 2, axis=1) if v.shape[1] == 1 else v for v in (x, o))
            y = np.zeros((max(len(x), i + len(o)), x.shape[1]))
            y[:len(x)] += x
            y[i:i + len(o)] += o
            x = y
    if r.get("mono"):
        x = x.mean(axis=1, keepdims=True)
    if "loop" in r:  # segundos de emenda: o fim se dissolve no começo
        n = int(r["loop"] * TAXA)
        if not 0 < n < len(x) // 2:
            raise ValueError("a emenda do loop precisa ser menor que metade do áudio")
        w = np.linspace(0, np.pi / 2, n)[:, None]
        x = np.vstack([x[-n:] * np.cos(w) + x[:n] * np.sin(w), x[n:-n]])
    else:
        ini, fim = r.get("entrada", .002), r.get("saida", .01)
        for s, corte in ((ini, slice(None, None)), (fim, slice(None, None, -1))):
            n = min(int(s * TAXA), len(x))
            if n:
                x = x.copy()
                x[corte][:n] *= np.linspace(0, 1, n)[:, None]
    if "volume" in r:
        x = x * db(r["volume"])
    if "lufs" in r:
        e = np.repeat(x, 2, axis=1) if x.shape[1] == 1 else x
        if len(e) < .4 * TAXA:
            raise ValueError("lufs precisa de pelo menos 0,4 s: para som curto, use pico")
        x = x * db(r["lufs"] - lufs(e))
    if "pico" in r:
        x = x * db(r["pico"]) / max(pico_real(x), 1e-9)
    p = pico_real(x)
    if p > TETO:
        x = x * curva_limite(x, TETO)[:, None]
        x = x * min(1, TETO / pico_real(x))
    return x


def _sala(x: np.ndarray, nome: str, quanto: float) -> np.ndarray:
    if nome not in SALAS:
        raise ValueError(f"sala desconhecida: {nome}. Use {', '.join(SALAS)}")
    x = np.repeat(x, 2, axis=1) if x.shape[1] == 1 else x
    ir = reverbero(nome, 1)
    molhado = fftconvolve(x, ir, axes=0)
    seco = np.vstack([x, np.zeros((len(molhado) - len(x), 2))])
    return seco * (1 - .5 * quanto) + molhado * quanto


OPCOES = ["cortar", "aparar", "inverter", "tom", "tom_fixo", "velocidade", "graves", "agudos", "corta_graves",
          "corta_agudos", "sujeira", "distancia", "sala", "misturar", "earshot", "mono", "loop", "entrada", "saida", "volume", "lufs", "pico"]


def gravar(caminho: Path, x: np.ndarray) -> None:
    permitido(caminho)
    ext = Path(caminho).suffix.lower()
    if ext not in (".ogg", ".wav", ".flac"):
        raise ValueError("a saída precisa ser .ogg, .wav ou .flac")
    formato = {".ogg": dict(format="OGG", subtype="VORBIS", compression_level=.35),
               ".wav": dict(format="WAV", subtype="PCM_16"), ".flac": dict(format="FLAC", subtype="PCM_16")}[ext]
    # Em blocos: gravar minutos de Vorbis de uma vez derruba a libsndfile.
    # Ao lado e depois troca: uma queda no meio não deixa arquivo pela metade.
    provisorio = Path(caminho).with_name(f".{Path(caminho).name}.{os.getpid()}.tmp")
    try:
        with sf.SoundFile(provisorio, "w", TAXA, x.shape[1], **formato) as f:
            for i in range(0, len(x), 65536):
                f.write(x[i:i + 65536])
        os.replace(provisorio, caminho)
    finally:
        provisorio.unlink(missing_ok=True)


def editar(entrada: Path, saida: Path, receita: dict, variacoes: int = 0, forcar: bool = False) -> list[Path]:
    entrada, saida = Path(entrada), Path(saida)
    if entrada.resolve() == saida.resolve():
        raise ValueError("a saída precisa ser outro arquivo. O original fica como está")
    if not entrada.exists():
        raise ValueError(f"não achei {entrada}")
    x, feitos = ler(entrada), []
    trabalhos = [(saida, dict(receita))]
    if variacoes:
        # Diferenças pequenas e fixas por número: o mesmo comando repete as mesmas variações.
        rng = np.random.default_rng(variacoes)
        trabalhos = []
        for i in range(variacoes):
            r = dict(receita)
            r["tom"] = round(r.get("tom", 0) + float(np.linspace(-1.2, 1.2, variacoes)[i] if variacoes > 1 else .8), 2)
            r["agudos"] = round(r.get("agudos", 0) + float(rng.uniform(-2.5, 2.5)), 1)
            r["graves"] = round(r.get("graves", 0) + float(rng.uniform(-1.5, 1.5)), 1)
            trabalhos.append((saida.with_name(f"{saida.stem}_{i + 1}{saida.suffix}"), r))
    if any(s.resolve() == entrada.resolve() for s, _ in trabalhos):
        raise ValueError("uma variação substituiria o original")
    ocupados = [str(p) for s, _ in trabalhos for p in (s, s.with_suffix(".edicao.json")) if p.exists()]
    if ocupados and not forcar:
        raise ValueError(f"já existe {', '.join(ocupados)}. Use --forcar para gravar por cima")
    permitido(saida).parent.mkdir(parents=True, exist_ok=True)
    for destino, r in trabalhos:
        y = aplicar(x, r)
        gravar(destino, y)
        ficha = {"origem": entrada.name, "mudancas": r}
        if r.get("earshot"):
            from .criar import COMMIT
            ficha.update(earshot=COMMIT, semente=0, licenca="Mantém a licença da entrada. Fontes earshot CC0 segundo o autor.")
        destino.with_suffix(".edicao.json").write_text(
            json.dumps(ficha, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"{destino.name} · {len(y) / TAXA:.2f} s · pico {20 * np.log10(pico_real(y) + 1e-9):.1f} dB · {r}")
        feitos.append(destino)
    return feitos
