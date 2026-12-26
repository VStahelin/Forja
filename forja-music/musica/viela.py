"""Viela de roda (hurdy-gurdy) feita por código, porque não há gravação livre à mão.

Uma roda com breu esfrega as cordas sem parar. Daí o som contínuo, sem arcada, que respira com a volta da manivela.
São três instrumentos: a melodia (duas cordas quase iguais), o bordão, e o `cachorro`, a ponte solta que zumbe
quando a manivela dá um tranco. Recriar: python -m musica.viela <pasta de Sounds>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

TAXA = 44100
GIRO = 1.9  # voltas da manivela por segundo
# (Hz, largura, ganho em dB): caixa pequena de madeira, com o nariz em volta de 1 a 3 kHz
CAIXA = [(240, 60, 7), (430, 90, 8), (780, 160, 5), (1250, 260, 8), (2100, 500, 11), (3100, 800, 9)]
LICENCA = "CC0-1.0"


def corpo(f: np.ndarray) -> np.ndarray:
    """Quanto a caixa deixa passar de cada frequência."""
    g = np.full_like(f, .35)
    for centro, largura, db in CAIXA:
        g += (10 ** (db / 20) - .8) / (1 + ((f - centro) / largura) ** 2)
    return g / (1 + (f / 8500) ** 4) * (f / (f + 90))


def deriva(n: int, hz: float, rng) -> np.ndarray:
    """Curva que passeia devagar em torno de zero, com desvio perto de 1."""
    pontos = rng.standard_normal(int(n / TAXA * hz) + 4)
    return np.interp(np.arange(n) / TAXA * hz, np.arange(len(pontos)), pontos)


def corda(f0: float, seg: float, rng, brilho: float = 1) -> np.ndarray:
    """Corda esfregada: dente de serra com a altura e a força levemente vivas."""
    n = int(seg * TAXA)
    t = np.arange(n) / TAXA
    fase = 2 * np.pi * np.cumsum(f0 * 2 ** ((2.2 * deriva(n, 5, rng) + 1.5 * np.sin(2 * np.pi * GIRO * t)) / 1200)) / TAXA
    giro = np.sin(2 * np.pi * GIRO * t + rng.uniform(0, 6.28))
    k = np.arange(1, int(min(11000, TAXA * .45) / f0) + 1)
    amp = corpo(k * f0) / k ** (.72 / brilho) * (1 - .55 * np.cos(2 * np.pi * k * .11))
    y = np.zeros(n)
    for h, a in zip(k, amp):
        vivo = 1 + (.05 + .012 * min(h, 12)) * giro + .05 * deriva(n, 7, rng)
        y += a * vivo * np.sin(h * fase + .25 * np.sin(h))
    # O breu raspa uma vez por ciclo da corda.
    raspa = sosfilt(butter(2, [1800, 7500], "band", fs=TAXA, output="sos"), rng.standard_normal(n))
    y += .35 * np.abs(y).mean() * raspa * (.5 + .5 * np.sin(fase)) ** 3 * (1 + .3 * giro)
    return y


def caixa_curta(x: np.ndarray, rng) -> np.ndarray:
    """Um pouco da madeira em volta, em estéreo."""
    n = int(.045 * TAXA)
    lados = []
    for _ in range(2):
        eco = rng.standard_normal(n) * np.exp(-np.arange(n) / (.009 * TAXA))
        lados.append(x + .16 * fftconvolve(x, eco / np.sqrt((eco ** 2).sum()))[: len(x)])
    return np.stack(lados, axis=1)


def melodia(midi: int, rng) -> np.ndarray:
    f = 440 * 2 ** ((midi - 69) / 12)
    y = corda(f, 4.2, rng) + .8 * corda(f * 2 ** (4 / 1200), 4.2, rng)
    n = int(.03 * TAXA)
    tecla = sosfilt(butter(2, [500, 2600], "band", fs=TAXA, output="sos"), rng.standard_normal(n)) * np.exp(-np.arange(n) / (.005 * TAXA))
    y /= np.abs(y).max()
    y[: int(.012 * TAXA)] *= np.linspace(.2, 1, int(.012 * TAXA))
    y[:n] += .3 * tecla
    return caixa_curta(y, rng)


def bordao(midi: int, rng) -> np.ndarray:
    f = 440 * 2 ** ((midi - 69) / 12)
    y = corda(f, 5, rng, .92) + .5 * corda(f * 2 ** (3 / 1200), 5, rng, .92)
    y[: int(.05 * TAXA)] *= np.linspace(0, 1, int(.05 * TAXA))
    return caixa_curta(y, rng)


def cachorro(midi: int, rng) -> np.ndarray:
    """Tranco da manivela: a ponte solta bate no tampo a cada ciclo da corda."""
    f, seg = 440 * 2 ** ((midi - 69) / 12), .34
    y = corda(f, seg, rng, 1.25)
    y /= np.abs(y).max()
    t = np.arange(len(y)) / TAXA
    tranco = np.minimum(t / .012, 1) * np.exp(-np.maximum(t - .05, 0) / .055)
    bate = np.maximum(y * (1 + 2.5 * tranco) - .45, 0) ** .6
    bate = sosfilt(butter(2, [900, 6000], "band", fs=TAXA, output="sos"), bate)
    return caixa_curta((bate / np.abs(bate).max() + .25 * y) * tranco, rng)


def criar(sounds: Path) -> None:
    raiz = sounds / "forja_viela_de_roda"
    receitas = {
        "viela_de_roda": ("sustentado", .09, melodia, "sustenta", range(49, 89, 2)),
        "viela_bordao": ("sustentado", .35, bordao, "sustenta", range(36, 64, 3)),
        "viela_cachorro": ("pincado", .08, cachorro, "tranco", range(43, 68, 3)),
    }
    for nome, (tipo, soltura, faz, art, notas) in receitas.items():
        pasta, lista = raiz / nome, []
        pasta.mkdir(parents=True, exist_ok=True)
        for midi in notas:
            for volta in range(2 if art == "tranco" else 1):
                x = faz(midi, np.random.default_rng([midi, volta, len(nome)]))
                x *= .1 / np.sqrt((x ** 2).mean()) if tipo == "sustentado" else 1
                x *= min(1, .9 / np.abs(x).max())
                arq = f"{art}_{midi}_{volta + 1}.flac"
                sf.write(pasta / arq, x, TAXA, subtype="PCM_16")
                lista.append({"arq": arq, "forca": 1.0, "midi": midi})
        info = {"tipo": tipo, "soltura": soltura, "origem": ["forja-music/musica/viela.py"], "licenca": LICENCA, "articulacoes": {art: lista}}
        (pasta / "instrumento.json").write_text(json.dumps(info, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"{nome}: {len(lista)} notas")
    (raiz / "License.txt").write_text(
        "Viela de roda (hurdy-gurdy) da Forja Music\nFeita por código em forja-music/musica/viela.py, sem gravação de terceiros.\n"
        "Pode ser usada em jogo comercial.\n", encoding="utf-8")


if __name__ == "__main__":
    criar(Path(sys.argv[1]))
