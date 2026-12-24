"""Vozes sem gravação: fala inventada, bichos e coro feitos por código, e fala de verdade pelo Kokoro (IA local)."""
from __future__ import annotations

import hashlib
import json
import os
import re
import unicodedata
import urllib.request
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

from .instrumentos import TAXA

# Formantes (Hz) das vogais do português: F1, F2, F3.
VOGAIS = {"a": (760, 1350, 2550), "E": (560, 1850, 2600), "e": (400, 2050, 2650), "i": (280, 2300, 3000),
          "O": (560, 950, 2500), "o": (410, 820, 2450), "u": (310, 730, 2350), "@": (480, 1400, 2450)}
# Consoantes: formantes-guia, voz (0 a 1), ruído (0 a 1), faixa do ruído, segundos, silêncio antes do estouro
CONS = {"m": ((260, 1000, 2200), .45, 0, None, .07, 0), "n": ((260, 1500, 2500), .45, 0, None, .06, 0),
        "l": ((340, 1200, 2600), .6, 0, None, .055, 0), "r": ((420, 1400, 1900), .35, .05, (900, 3000), .03, 0),
        "R": ((500, 1200, 2300), .1, .35, (700, 3500), .08, 0), "s": ((320, 1700, 2600), 0, .5, (4500, 9000), .1, 0),
        "z": ((300, 1700, 2600), .35, .3, (4500, 9000), .075, 0), "x": ((320, 1700, 2500), 0, .5, (2200, 6000), .1, 0),
        "j": ((300, 1700, 2500), .35, .3, (2200, 6000), .08, 0), "f": ((320, 1100, 2300), 0, .28, (1500, 9000), .09, 0),
        "v": ((300, 1100, 2300), .4, .15, (1500, 8000), .06, 0), "p": ((350, 800, 2200), 0, .5, (300, 1800), .02, .06),
        "t": ((350, 1700, 2600), 0, .55, (2500, 7000), .022, .055), "k": ((350, 1800, 2300), 0, .5, (1200, 3500), .03, .055),
        "b": ((280, 800, 2200), .3, .25, (300, 1500), .02, .04), "d": ((280, 1700, 2600), .3, .3, (2000, 6000), .02, .035),
        "g": ((280, 1800, 2300), .3, .3, (1000, 3000), .025, .035)}

# altura em Hz, tamanho do corpo (menor que 1 = maior e mais grave), rouquidão 0 a 1, ritmo, variação da altura
BICHOS = {"aldeao": dict(altura=125, corpo=1.0, rouco=.12, ritmo=1.0, canto=.16),
          "aldea": dict(altura=205, corpo=1.16, rouco=.08, ritmo=1.05, canto=.2),
          "crianca": dict(altura=290, corpo=1.32, rouco=.05, ritmo=1.15, canto=.25),
          "goblin": dict(altura=240, corpo=1.25, rouco=.65, ritmo=1.35, canto=.4),
          "ogro": dict(altura=62, corpo=.74, rouco=.8, ritmo=.7, canto=.12),
          "espirito": dict(altura=165, corpo=1.05, rouco=.35, ritmo=.6, canto=.08)}


def _fonemas(texto: str) -> list[str]:
    """Português para sons, de forma aproximada. Pausa vira '_'."""
    t = texto.lower()
    t = re.sub(r"[.!?…]+", " __ ", t)
    t = re.sub(r"[,;:\-]+", " _ ", t)
    for a, b in (("ch", "x"), ("lh", "li"), ("nh", "ni"), ("rr", "R"), ("ss", "s"), ("ç", "s"), ("qu", "k"), ("gue", "ge"), ("gui", "gi"),
                 ("ão", "@um"), ("ã", "@"), ("õ", "o"), ("á", "a"), ("à", "a"), ("â", "@"), ("é", "E"), ("ê", "e"), ("í", "i"),
                 ("ó", "O"), ("ô", "o"), ("ú", "u")):
        t = t.replace(a, b)
    t = re.sub(r"\br", "R", t)
    t = re.sub(r"c(?=[eiEê])", "s", t).replace("c", "k").replace("h", "").replace("w", "u").replace("y", "i").replace("q", "k")
    t = re.sub(r"g(?=[ei])", "j", t)
    t = re.sub(r"(?<=[aeiouEO])s(?=[aeiouEO])", "z", t)
    t = re.sub(r"o\b", "u", t)
    saida = []
    for c in t:
        if c in VOGAIS or c in CONS or c == "_":
            saida.append(c)
        elif c.isalpha():
            c = unicodedata.normalize("NFD", c)[0]
            if c in VOGAIS or c in CONS:
                saida.append(c)
    return saida


def inventar(silabas: int, semente: int = 1) -> str:
    """Texto sem sentido, para NPC resmungar sem dizer nada em língua nenhuma."""
    rng = np.random.default_rng(semente)
    s = "".join(rng.choice(["ba", "do", "gru", "me", "ra", "lo", "vi", "ne", "ko", "za", "tu", "fe", "mo", "ri"]) + (" " if rng.random() < .35 else "")
                for _ in range(silabas))
    return s.strip() + "."


def sintetizar(quadros: np.ndarray, corpo: float, rouco: float, semente: int) -> np.ndarray:
    """quadros a cada 5 ms: altura, voz, ruído, ruído de, ruído até, F1, F2, F3. Soma harmônicos com o desenho das formantes."""
    salto = int(.005 * TAXA)
    n = len(quadros) * salto
    t, rng = np.arange(n) / salto, np.random.default_rng(semente)
    q = np.stack([np.interp(t, np.arange(len(quadros)), c) for c in quadros.T], axis=1)
    marcos = np.arange(0, n + 400, 400)
    treme = np.interp(np.arange(n), marcos, rng.standard_normal(len(marcos)))
    f0 = q[:, 0] * (1 + (.006 + .035 * rouco) * treme)
    fase = 2 * np.pi * np.cumsum(f0) / TAXA
    F = [(q[:, 5 + i] * corpo, b) for i, b in enumerate((80, 110, 160))] + [(np.full(n, 3500 * corpo), 260), (np.full(n, 4500 * corpo), 350)]
    voz = np.zeros(n)
    for k in range(1, int(7000 / max(50, f0.min())) + 1):
        f = k * f0
        if f.min() > 7500:
            break
        ganho = np.zeros(n)
        for i, (fc, bw) in enumerate(F):
            ganho += (.5 ** i) / np.sqrt(((f - fc) / (bw * (1 + .5 * rouco))) ** 2 + 1)
        voz += np.sin(k * fase + .3 * k * k % 6.28) * ganho * k ** -(.75 - .25 * rouco) * (f < 7500)
    if rouco > .3:  # sub-harmônico: o rosnado
        voz *= 1 - .75 * (rouco - .3) * (1 + np.sin(fase / 2)) / 2 * 1.4
    sopro = rng.standard_normal(n)
    sopro = sosfilt(butter(2, [500, 4500], "band", fs=TAXA, output="sos"), sopro)
    y = voz * q[:, 1] * .5 + sopro * q[:, 1] * (.02 + .16 * rouco)
    ruido = rng.standard_normal(n)
    faixas = {(int(a), int(b)) for a, b in quadros[:, 3:5][quadros[:, 2] > 0]}
    marca = np.repeat(quadros[:, 3:5], salto, axis=0)
    for a, b in faixas:
        filtrado = sosfilt(butter(2, [a, min(b, 15000)], "band", fs=TAXA, output="sos"), ruido)
        y += filtrado * q[:, 2] * ((marca[:, 0] == a) & (marca[:, 1] == b)) * .6
    return y


def falar_codigo(texto: str, tipo: str = "aldeao", semente: int = 1, **ajustes) -> np.ndarray:
    """Fala robótica ou de bicho, inteira por código. Serve para resmungo e criatura, não para diálogo."""
    if tipo not in BICHOS:
        raise ValueError(f"tipo desconhecido: {tipo}. Use {', '.join(BICHOS)}")
    v = BICHOS[tipo] | ajustes
    rng, quadros = np.random.default_rng(semente), []
    alvo, fs = VOGAIS["@"], _fonemas(texto)
    if not any(f != "_" for f in fs):
        raise ValueError("o texto não tem nenhuma letra para falar")
    def poe(seg, voz, ruido, faixa, forma):
        nonlocal alvo
        k = max(1, int(seg / v["ritmo"] / .005))
        a, b = faixa or (500, 4000)
        for i in range(k):
            m = min(1, (i + 1) / max(1, min(k, 9)))
            f = [x + (y - x) * m for x, y in zip(alvo, forma)]
            quadros.append([0, voz, ruido, a, b, *f])
        alvo = forma
    for i, f in enumerate(fs):
        if f == "_":
            poe(.11, 0, 0, None, alvo)
        elif f in VOGAIS:
            fim = i + 1 >= len(fs) or fs[i + 1] == "_"
            poe(rng.uniform(.085, .12) * (1.6 if fim else 1), 1, 0, None, VOGAIS[f])
        else:
            forma, voz, ruido, faixa, seg, calado = CONS[f]
            if calado:
                poe(calado, voz * .4, 0, None, forma)
            poe(seg, voz, ruido, faixa, forma)
    poe(.05, 0, 0, None, alvo)
    q = np.array(quadros)
    n = len(q)
    passos = np.arange(0, n + 40, 40)
    melodia = np.interp(np.arange(n), passos, rng.normal(0, v["canto"], len(passos)))
    q[:, 0] = v["altura"] * 2 ** (melodia + np.linspace(.12, -.18, n))
    jan = np.hanning(7) / np.hanning(7).sum()
    q[:, 1] = np.convolve(q[:, 1], jan, mode="same")
    y = sintetizar(q, v["corpo"], v["rouco"], semente)
    return y / np.abs(y).max() * .8


def gerar_coro(pasta: Path, vogal: str = "a", notas=range(38, 80, 3), segundos: float = 5) -> Path:
    """Cria o instrumento coro: oito vozes sintéticas levemente desencontradas."""
    import soundfile as sf
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    amostras, k = [], int(segundos / .005)
    for nota in notas:
        rng, mix = np.random.default_rng(nota), np.zeros((k * int(.005 * TAXA), 2))
        for v in range(8):
            t = np.arange(k) * .005
            f = 440 * 2 ** ((nota - 69 + rng.normal(0, .06)) / 12)
            vib = 1 + .006 * np.clip(t - .5, 0, 1) * np.sin(2 * np.pi * rng.uniform(4.6, 5.6) * t + rng.uniform(0, 6.28))
            forma = np.array(VOGAIS[vogal]) * rng.uniform(.95, 1.05)
            env = np.minimum(1, t / rng.uniform(.12, .22))
            q = np.column_stack([f * vib, env, 0 * t, 0 * t + 500, 0 * t + 4000, *(0 * t + x for x in forma)])
            # Voz grave tem corpo maior; aguda, menor.
            y = sintetizar(q, .9 + .22 * (nota - 38) / 42, .06, nota * 10 + v)
            ang = (rng.uniform(-.8, .8) + 1) * np.pi / 4
            mix += y[:, None] * [np.cos(ang), np.sin(ang)]
        mix = sosfilt(butter(1, 3200, "low", fs=TAXA, output="sos"), mix, axis=0)
        mix *= min(.1 / np.sqrt((mix[TAXA:] ** 2).mean()), .9 / np.abs(mix).max())
        mix[-2000:] *= np.linspace(1, 0, 2000)[:, None]
        arq = f"sustenta_{nota}.flac"
        sf.write(pasta / arq, mix, TAXA, subtype="PCM_16")
        amostras.append({"arq": arq, "forca": 1.0, "midi": float(nota)})
    (pasta / "instrumento.json").write_text(json.dumps(
        {"tipo": "sustentado", "soltura": .45, "origem": [f"musica/voz.py gerar_coro vogal {vogal}"], "licenca": "Criado por código na Forja",
         "articulacoes": {"sustenta": amostras}}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return pasta


# ---------- Kokoro: fala de verdade, sem placa de vídeo ----------
BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
ARQUIVOS = {"kokoro-v1.0.onnx": "7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5", "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d"}
VOZES = {"pt-br": ["pm_alex", "pm_santa", "pf_dora"], "en-us": ["am_michael", "am_fenrir", "af_heart", "bm_george"],
         "es": ["em_alex", "em_santa", "ef_dora"], "ja": ["jm_kumo", "jf_alpha"]}
# Personagem = voz + velocidade + tratamento (as mudanças são as mesmas do comando editar).
PERSONAGENS = {
    "grandalhao": dict(voz="pm_santa", velocidade=1.0, tratamento={"tom": -2.5, "velocidade": 1.12, "graves": 3, "sujeira": .12, "sala": ["taverna", .12]}),
    "aldeao": dict(voz="pm_alex", velocidade=1.0, tratamento={"sala": ["aberto", .1]}),
    "aldea": dict(voz="pf_dora", velocidade=1.0, tratamento={"sala": ["aberto", .1]}),
    "goblin": dict(voz="pm_alex", velocidade=1.15, tratamento={"tom": 5, "velocidade": .85, "sujeira": .35, "corta_graves": 220}),
    "ogro": dict(voz="pm_santa", velocidade=.9, tratamento={"tom": -6, "velocidade": 1.25, "graves": 5, "sujeira": .3, "sala": ["salao", .12]}),
    "rei": dict(voz="pm_santa", velocidade=.88, tratamento={"tom": -1, "sala": ["salao", .25]}),
}


def pasta_modelo() -> Path:
    raiz = Path(__file__).resolve().parents[2]
    return Path(os.environ.get("FORGE_VOZ") or raiz / ".runtime" / "voz-kokoro")


def instalar() -> Path:
    destino = pasta_modelo()
    destino.mkdir(parents=True, exist_ok=True)
    for nome, certo in ARQUIVOS.items():
        f = destino / nome
        if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != certo:
            print(f"Baixando {nome}…")
            parte = f.with_suffix(".parte")
            urllib.request.urlretrieve(BASE + nome, parte)
            if hashlib.sha256(parte.read_bytes()).hexdigest() != certo:
                parte.unlink()
                raise ValueError(f"{nome} chegou diferente do esperado. Nada foi instalado")
            parte.replace(f)
    return destino


def falar_ia(texto: str, personagem: str | None = None, voz: str = "pm_alex", idioma: str = "pt-br", velocidade: float = 1.0) -> tuple[np.ndarray, dict]:
    """Fala com o Kokoro e aplica o tratamento do personagem. Devolve o som e a receita para repetir."""
    from scipy.signal import resample_poly

    from .editar import aplicar
    try:
        from kokoro_onnx import Kokoro
    except ImportError:
        raise ValueError("falta o Kokoro. Rode: pip install -r noct-music-forge/requirements-voz.txt") from None
    pasta = pasta_modelo()
    if not all((pasta / a).exists() for a in ARQUIVOS):
        raise ValueError("falta o modelo de voz. Rode: npm run forge -- audio instalar-voz")
    trat = {}
    if personagem:
        if personagem not in PERSONAGENS:
            raise ValueError(f"personagem desconhecido: {personagem}. Use {', '.join(PERSONAGENS)}")
        p = PERSONAGENS[personagem]
        voz, velocidade, trat = p["voz"], p["velocidade"], p["tratamento"]
    x, taxa = Kokoro(str(pasta / "kokoro-v1.0.onnx"), str(pasta / "voices-v1.0.bin")).create(texto, voice=voz, speed=velocidade, lang=idioma)
    y = aplicar(resample_poly(np.asarray(x, dtype=float), 147, 80)[:, None], {"aparar": True, **trat, "lufs": -18} if len(x) > taxa * .5 else {"aparar": True, **trat, "pico": -3})
    receita = {"origem": "voz-local", "tipo": "voz", "modelo": "Kokoro-82M v1.0 (kokoro-onnx)", "voz": voz, "idioma": idioma, "velocidade": velocidade,
               "pedido": texto, "personagem": personagem, "tratamento": trat, "plano": "local", "pode_vender": True, "licenca_modelo": "Apache-2.0"}
    return y, receita
