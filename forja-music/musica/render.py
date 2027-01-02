"""Toca a partitura com as gravações, monta a sala, a mixagem e as camadas."""
from __future__ import annotations

import zlib
from dataclasses import dataclass

import numpy as np
from scipy.ndimage import map_coordinates, minimum_filter1d
from scipy.signal import butter, fftconvolve, lfilter, resample_poly, sosfilt

from .instrumentos import TAXA, Banco
from .partitura import Musica

# nome: (segundos de cauda, brilho em Hz, pré-atraso em s)
SALAS = {"seco": (.25, 5000, .002), "taverna": (.8, 4200, .008), "aberto": (1.1, 5500, .03),
         "salao": (1.9, 4800, .018), "catedral": (3.6, 3800, .035)}
TETO = 10 ** (-1.2 / 20)  # folga para o OGG não passar de -1 dB


@dataclass
class Resultado:
    mix: np.ndarray
    camadas: dict[str, np.ndarray]
    lufs: float
    pico_db: float
    avisos: list[str]


def db(v: float) -> float:
    return 10 ** (v / 20)


def reverbero(sala: str, semente: int) -> np.ndarray:
    dur, brilho, atraso = SALAS[sala]
    rng, n = np.random.default_rng(semente), int(dur * 1.15 * TAXA)
    t = np.arange(n) / TAXA
    ruido = rng.standard_normal((n, 2))
    grave = sosfilt(butter(2, [160, brilho], "band", fs=TAXA, output="sos"), ruido, axis=0)
    ir = grave * np.exp(-6.9 * t / dur)[:, None] * np.minimum(1, t / .006)[:, None]
    ir /= np.sqrt((ir ** 2).sum(axis=0))
    return np.vstack([np.zeros((int(atraso * TAXA), 2)), ir]) * .8


def nota_tocada(som: np.ndarray, passo: float, duracao: float, soltura: float, sustentado: bool,
                ataque: float = 0) -> np.ndarray:
    """Muda a altura por reamostragem, estica o que sustenta e solta a nota no fim."""
    total = int((duracao + soltura) * TAXA)
    alcance = int((len(som) - 4) / passo)
    if sustentado and total > alcance:
        # Repete o meio da gravação com emenda cruzada, até a nota caber.
        a, b, x = int(len(som) * .35), int(len(som) * .8), int(.12 * TAXA)
        x = min(x, (b - a) // 3)
        rampa = np.linspace(0, np.pi / 2, x)[:, None]
        partes, tam = [som[:b - x]], b - x
        while tam / passo < total + 8:
            emenda = som[b - x:b] * np.cos(rampa) + som[a:a + x] * np.sin(rampa)
            partes += [emenda, som[a + x:b - x]]
            tam += b - a - x
        som = np.vstack(partes)
        alcance = int((len(som) - 4) / passo)
    n = min(total, alcance)
    pos = np.arange(n) * passo
    y = np.stack([map_coordinates(som[:, c], [pos], order=3, mode="nearest") for c in (0, 1)], axis=1) if passo != 1 else som[:n].copy()
    ini = min(int(duracao * TAXA), n)
    if ini < n:
        y[ini:] *= np.exp(-5.5 * np.arange(n - ini) / (soltura * TAXA))[:, None]
    f = min(n, int(.008 * TAXA))
    y[n - f:] *= np.linspace(1, 0, f)[:, None]
    if ataque:
        k = min(n, int(ataque * TAXA))
        y[:k] *= np.sin(np.linspace(0, np.pi / 2, k))[:, None]
    return y


def toca_trilha(m: Musica, t, banco: Banco, n: int, avisos: list[str]) -> np.ndarray:
    inst, saida = banco[t.instrumento], np.zeros((n, 2))
    # crc32 em vez de hash(): o sorteio da pessoa tocando precisa sair igual em qualquer PC.
    rng = np.random.default_rng([m.semente, zlib.crc32(t.nome.encode())])
    seg, longe = 60 / m.bpm, set()
    ligada_antes = False
    for e in sorted(t.eventos, key=lambda e: (e.inicio, e.midi or 0)):
        dur = e.duracao * seg
        forca = float(np.clip(e.forca * (1 + .06 * t.humano * rng.standard_normal()), .05, 1))
        if inst.percussao:
            a, _ = inst.escolhe(e.golpe, None, forca, dur)
            passo = 2 ** (.12 * t.humano * rng.uniform(-1, 1) / 12)
            y = nota_tocada(inst.som(a["arq"]), passo, 9, .1, False)
        else:
            a, _ = inst.escolhe(t.articulacao, e.midi, forca, dur)
            salto = e.midi - a["midi"]
            if abs(salto) > 4.5:
                longe.add(e.midi)
            sust = inst.info["tipo"] == "sustentado" and not a["arq"].startswith("curta")
            # Instrumento de sopro e arco respira um pouco antes da próxima nota, a não ser que ela seja ligada.
            toca = dur if not sust else dur + .05 if e.ligada else max(dur * .94, dur - .06)
            y = nota_tocada(inst.som(a["arq"]), 2 ** (salto / 12), toca, inst.info["soltura"], sust,
                            ataque=.045 if sust and ligada_antes else 0)
        ligada_antes = e.ligada
        ini = int(round((e.inicio * seg + float(np.clip(rng.normal(0, .005 * t.humano), -.012, .012))) * TAXA))
        ini = max(0, ini)
        y = y[:max(0, n - ini)]
        # Força 1 é o nível cheio, 0,5 fica 9 dB abaixo.
        saida[ini:ini + len(y)] += y * forca ** 1.5
    if longe:
        lo, hi = inst.extensao(t.articulacao)
        avisos.append(f"{t.nome}: notas MIDI {sorted(longe)} longe da extensão de {t.instrumento} ({lo:.0f} a {hi:.0f}), vão soar falsas")
    if t.graves:
        saida = sosfilt(butter(2, t.graves, "high", fs=TAXA, output="sos"), saida, axis=0)
    if t.agudos:
        saida = sosfilt(butter(2, t.agudos, "low", fs=TAXA, output="sos"), saida, axis=0)
    if t.curva:
        quando, quanto = zip(*t.curva)
        saida = saida * db(np.interp(np.arange(n) / TAXA, quando, quanto))[:, None]
    ang = (np.clip(t.pan, -1, 1) + 1) * np.pi / 4
    return saida * np.array([np.cos(ang), np.sin(ang)]) * np.sqrt(2) * db(t.volume)


def _k(x: np.ndarray) -> np.ndarray:
    """Curva K da BS.1770 para 44,1 kHz."""
    x = lfilter([1.5308412300503478, -2.6509799951547297, 1.169079079921587], [1, -1.6636551132560204, .7125954280732254], x, axis=0)
    return lfilter([1, -2, 1], [1, -1.9891696736297957, .9891990357870394], x, axis=0)


def lufs(x: np.ndarray) -> float:
    e, b, h = _k(x) ** 2, int(.4 * TAXA), int(.1 * TAXA)
    ac = np.vstack([np.zeros((1, 2)), np.cumsum(e, axis=0)])
    ini = np.arange(0, max(1, len(x) - b), h)
    z = ((ac[np.minimum(ini + b, len(x))] - ac[ini]) / b).sum(axis=1)
    l = -.691 + 10 * np.log10(z + 1e-12)
    z1 = z[l > -70]
    if not len(z1):
        return -120.0
    corte = -.691 + 10 * np.log10(z1.mean()) - 10
    return float(-.691 + 10 * np.log10(z[(l > -70) & (l > corte)].mean()))


def pico_real(x: np.ndarray) -> float:
    return float(np.abs(resample_poly(x, 4, 1, axis=0)).max())


def curva_limite(x: np.ndarray, teto: float) -> np.ndarray:
    """Ganho que segura os picos. É uma curva só, para valer igual em todas as camadas."""
    pico = np.abs(x).max(axis=1)
    g = np.minimum(1, teto / np.maximum(pico, 1e-9))
    j = int(.006 * TAXA) | 1
    g = minimum_filter1d(g, j, mode="wrap")
    jan = np.hanning(j + 2)[1:-1]
    ext = np.concatenate([g[-j:], g, g[:j]])
    return fftconvolve(ext, jan / jan.sum(), mode="same")[j:-j]


def renderizar(m: Musica, banco: Banco) -> Resultado:
    avisos = m.avisos()
    n = int(round(m.segundos * TAXA))
    cauda = int((SALAS[m.sala][0] * 1.2 + 2.5) * TAXA)
    ir = reverbero(m.sala, m.semente)
    camadas = {c: np.zeros((n + cauda, 2)) for c in m.camadas}
    for c in m.camadas:
        envio = np.zeros((n + cauda, 2))
        for t in m.trilhas:
            if t.camada == c:
                y = toca_trilha(m, t, banco, n + cauda, avisos)
                camadas[c] += y * (1 - .35 * t.sala)
                envio += y * t.sala
        camadas[c] += fftconvolve(envio, ir, axes=0)[:n + cauda]
        if m.curva:
            quando, quanto = zip(*m.curva)
            camadas[c] *= db(np.interp(np.arange(n + cauda) / TAXA, quando, quanto))[:, None]
    if m.loop:
        # A cauda do fim volta para o começo: na repetição, o eco continua sem buraco.
        for c, x in camadas.items():
            y = x[:n].copy()
            for i in range(n, len(x), n):
                y[:len(x[i:i + n])] += x[i:i + n]
            camadas[c] = y
    else:
        # Som de uma vez só: termina quando o eco some, sem segundos de silêncio no arquivo.
        soma = np.abs(sum(camadas.values())).max(axis=1)
        fim = int(np.flatnonzero(soma > soma.max() * db(-55))[-1]) + 1
        solta = np.linspace(1, 0, min(fim, int(.05 * TAXA)))[:, None]
        for c, x in camadas.items():
            camadas[c] = x[:fim].copy()
            camadas[c][-len(solta):] *= solta
    mix = sum(camadas.values())
    ganho = db(m.volume_lufs - lufs(mix))
    for _ in range(3):  # o limite tira um pouco de volume, então corrige e repete
        curva = curva_limite(mix * ganho, TETO)
        atual = lufs(mix * ganho * curva[:, None])
        if abs(atual - m.volume_lufs) < .1:
            break
        ganho *= db(m.volume_lufs - atual)
    curva = curva_limite(mix * ganho, TETO)
    real = pico_real(mix * ganho * curva[:, None])
    fator = (curva * ganho * min(1, TETO / real))[:, None]
    if curva.min() < db(-6):
        avisos.append(f"o limitador segurou {-20 * np.log10(curva.min()):.1f} dB no pior pico: abaixe a percussão")
    camadas = {c: x * fator for c, x in camadas.items()}
    mix = mix * fator
    return Resultado(mix, camadas, lufs(mix), 20 * np.log10(pico_real(mix)), avisos)
