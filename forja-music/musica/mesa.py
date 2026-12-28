"""Mesa de som: monta uma cena em linha do tempo, com vozes, efeitos, ambiente e música, e mistura tudo por código."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

from .editar import aplicar, gravar, ler
from .instrumentos import TAXA
from .render import TETO, curva_limite, db, lufs, pico_real
from .limites import permitido

BLOCO = 64
CAMPOS_CENA = {"titulo", "segundos", "lufs", "barramentos", "faixas"}
CAMPOS_BARRAMENTO = {"volume", "comprimir", "chiado", "abaixa_com", "abaixa_db"}
CAMPOS_FAIXA = {"nome", "arquivo", "em", "barramento", "edicao", "volume", "pan", "curva", "ate"}


def _so_conhecidos(d: dict, campos: set[str], onde: str) -> None:
    if sobra := set(d) - campos:
        raise ValueError(f"{onde}: campo desconhecido {', '.join(sorted(sobra))}. Use {', '.join(sorted(campos))}")


def _linha(pontos, n: int, inicio: float = 0) -> np.ndarray:
    """Valor fixo ou lista [[segundo da cena, valor], ...] ligada por retas."""
    if isinstance(pontos, (int, float)):
        return np.full(n, float(pontos))
    t, v = zip(*sorted(pontos))
    return np.interp(inicio + np.arange(n) / TAXA, t, v)


def _nivel(x: np.ndarray) -> np.ndarray:
    """Volume RMS em dB, um valor por bloco."""
    m = -(-len(x) // BLOCO)
    e = np.zeros(m * BLOCO)
    e[:len(x)] = (x ** 2).mean(axis=1)
    return 10 * np.log10(e.reshape(m, BLOCO).mean(axis=1) + 1e-12)


def _suavizar(alvo: np.ndarray, desce: float, sobe: float) -> np.ndarray:
    """Segue o ganho pedido, em dB: tempo para abaixar e tempo para voltar, em segundos."""
    a, b = (np.exp(-BLOCO / TAXA / max(s, 1e-4)) for s in (desce, sobe))
    y, g = np.empty_like(alvo), 0.0
    for i, v in enumerate(alvo):
        k = a if v < g else b
        g = k * g + (1 - k) * v
        y[i] = g
    return y


def _ganho(blocos: np.ndarray, n: int) -> np.ndarray:
    return db(np.interp(np.arange(n), np.arange(len(blocos)) * BLOCO + BLOCO / 2, blocos))[:, None]


def comprimir(x: np.ndarray, limiar: float, razao: float, ataque: float = .008, volta: float = .14) -> np.ndarray:
    """Segura o que passa do limiar (dB). Razão 3 deixa passar um terço do excesso."""
    excesso = np.maximum(0, _nivel(x) - limiar)
    return x * _ganho(_suavizar(-excesso * (1 - 1 / razao), ataque, volta), len(x))


def tirar_chiado(x: np.ndarray, maximo: float) -> np.ndarray:
    """Abaixa até `maximo` dB os agudos de 5,5 kHz para cima só quando o S e o X se destacam da voz."""
    agudo = sosfilt(butter(2, 5500, "high", fs=TAXA, output="sos"), x, axis=0)
    alvo = -np.clip(_nivel(agudo) - _nivel(x) + 12, 0, maximo)
    return x + agudo * (_ganho(_suavizar(alvo, .002, .05), len(x)) - 1)


def abaixar_com(x: np.ndarray, guia: np.ndarray, quanto: float) -> np.ndarray:
    """Abaixa x enquanto a guia soa. Começa 0,15 s antes e segura entre as palavras."""
    fala = _nivel(guia) > -45
    adianta, segura = int(.15 * TAXA / BLOCO), int(.45 * TAXA / BLOCO)
    soma = np.concatenate([[0], np.cumsum(fala)])
    i = np.arange(len(fala))
    ativo = soma[np.minimum(i + adianta, len(fala))] - soma[np.maximum(i - segura, 0)] > 0
    return x * _ganho(_suavizar(np.where(ativo, -abs(quanto), 0.0), .12, .5), len(x))


def montar(cena: dict, base: Path) -> tuple[dict[str, np.ndarray], list[dict]]:
    """Devolve um áudio por barramento, já tratado, e o relatório de cada faixa."""
    _so_conhecidos(cena, CAMPOS_CENA, "cena")
    if not cena.get("faixas"):
        raise ValueError("a cena não tem faixas")
    n = int(float(cena.get("segundos", 0)) * TAXA)
    if n <= 0:
        raise ValueError("informe uma duração positiva em segundos")
    regras = cena.get("barramentos", {})
    pistas, relatorio = {}, []
    for f in cena["faixas"]:
        nome = f.get("nome") or Path(f.get("arquivo", "?")).stem
        _so_conhecidos(f, CAMPOS_FAIXA, nome)
        arquivo = permitido(base / f["arquivo"])
        if not arquivo.exists():
            raise ValueError(f"{nome}: não achei {arquivo}")
        edicao = dict(f.get("edicao", {}))
        if "misturar" in edicao:
            edicao["misturar"] = [[permitido(base / a), v, t] for a, v, t in edicao["misturar"]]
        x = aplicar(ler(arquivo), edicao)
        x = np.repeat(x, 2, axis=1) if x.shape[1] == 1 else x
        em = float(f.get("em", 0))
        i = int(em * TAXA)
        if not 0 <= i < n:
            raise ValueError(f"{nome}: começa em {em} s, fora da cena")
        if "ate" in f:  # repete ou corta para acabar neste segundo da cena
            m = int(float(f["ate"]) * TAXA) - i
            if m <= 0:
                raise ValueError(f"{nome}: 'ate' precisa vir depois de 'em'")
            m = min(m, n - i + 1)
            x = np.tile(x, (-(-m // len(x)), 1))[:m]
        cortada = len(x) > n - i
        x = x[:n - i]
        x = x * db(_linha(f.get("curva", 0), len(x), em) + float(f.get("volume", 0)))[:, None]
        ang = (np.clip(_linha(f.get("pan", 0), len(x), em), -1, 1) + 1) * np.pi / 4
        x = x * np.stack([np.cos(ang), np.sin(ang)], axis=1) * np.sqrt(2)
        bus = f.get("barramento", "efeitos")
        if not bus or bus.casefold() == "cama" or any(c in bus for c in '/\\:*?"<>|'):
            raise ValueError(f"nome de barramento inválido ou reservado: {bus}")
        if bus not in pistas:
            pistas[bus] = np.zeros((n, 2))
        pistas[bus][i:i + len(x)] += x
        relatorio.append({"faixa": nome, "barramento": bus, "em": round(em, 2), "fim": round(em + len(x) / TAXA, 2),
                          "pico_db": round(20 * np.log10(np.abs(x).max() + 1e-9), 1), "cortada_no_fim": cortada})
    for bus, r in regras.items():
        _so_conhecidos(r, CAMPOS_BARRAMENTO, f"barramento {bus}")
        if bus not in pistas:
            raise ValueError(f"barramento {bus} não tem nenhuma faixa")
        if "chiado" in r:
            pistas[bus] = tirar_chiado(pistas[bus], float(r["chiado"]))
        if "comprimir" in r:
            if len(r["comprimir"]) != 2 or float(r["comprimir"][1]) < 1:
                raise ValueError("comprimir pede [limiar, razão] com razão de pelo menos 1")
            pistas[bus] = comprimir(pistas[bus], *map(float, r["comprimir"]))
        pistas[bus] = pistas[bus] * db(float(r.get("volume", 0)))
    return pistas, relatorio


def misturar(receita: Path, saida: Path, forcar: bool = False) -> list[Path]:
    """Grava a mistura, a cama sem voz e um arquivo por barramento, com a ficha ao lado."""
    receita, saida = Path(receita), Path(saida)
    permitido(saida)
    cena = json.loads(permitido(receita).read_text(encoding="utf-8"))
    secas, relatorio = montar(cena, receita.parent)
    regras, pistas = cena.get("barramentos", {}), dict(secas)
    for bus, r in regras.items():
        if guia := r.get("abaixa_com"):
            if guia not in secas:
                raise ValueError(f"barramento {bus}: não existe {guia} para acompanhar")
            pistas[bus] = abaixar_com(secas[bus], secas[guia], float(r.get("abaixa_db", 8)))
    mix = sum(pistas.values())
    ganho = db(float(cena["lufs"]) - lufs(mix)) if "lufs" in cena else 1
    mix = mix * ganho
    limite = curva_limite(mix, TETO)[:, None]
    mix = mix * limite
    if (pico := pico_real(mix)) > TETO:
        mix *= TETO / pico
    ext = saida.suffix
    prontos = {saida: mix}
    for bus, x in secas.items():
        prontos[saida.with_name(f"{saida.stem}__{bus}{ext}")] = x * ganho
    if "voz" in secas and len(secas) > 1:  # no jogo a voz muda de idioma: a cama vai sem ela e sem o abaixamento
        prontos[saida.with_name(f"{saida.stem}__cama{ext}")] = sum(x for b, x in secas.items() if b != "voz") * ganho
    destino_ficha = saida.with_suffix(".mesa.json")
    if destino_ficha.resolve() == receita.resolve():
        raise ValueError("a ficha sobrescreveria a receita. Mude o nome da saída")
    ocupados = [p.name for p in [*prontos, destino_ficha] if p.exists()]
    if ocupados and not forcar:
        raise ValueError(f"já existe {', '.join(ocupados)}. Use --forcar para gravar por cima")
    saida.parent.mkdir(parents=True, exist_ok=True)
    for p, x in prontos.items():
        pico = pico_real(x)
        if pico > TETO:
            x = x * curva_limite(x, TETO)[:, None]
            x *= min(1, TETO / pico_real(x))
        gravar(p, x)
    ficha = {"receita": receita.name, "segundos": round(len(mix) / TAXA, 3), "lufs": round(lufs(mix), 1),
             "pico_db": round(20 * np.log10(pico_real(mix) + 1e-9), 1),
             "limitador_db": round(20 * np.log10(float(limite.min())), 1), "faixas": relatorio}
    destino_ficha.write_text(json.dumps(ficha, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for r in relatorio:
        print(f"{r['em']:6.2f} a {r['fim']:6.2f} s · {r['barramento']:<9} {r['faixa']} · pico {r['pico_db']} dB" + (" · cortada no fim" if r["cortada_no_fim"] else ""))
    print(f"{saida.name} · {ficha['segundos']} s · {ficha['lufs']} LUFS · pico {ficha['pico_db']} dB · limitador {ficha['limitador_db']} dB")
    return list(prontos)
