"""Bench da Forja de Áudio: músicas medievais fixas, medidas a cada mudança no motor."""
from __future__ import annotations

import json
import runpy
import sys
import time
from pathlib import Path

import numpy as np

PASTA = Path(__file__).resolve().parents[1] / "bench"
FAIXAS = {"grave": (20, 250), "medio": (250, 2000), "agudo": (2000, 8000), "ar": (8000, 20000)}
FOLGA = {"lufs": .3, "pico_db": 1.0, "grave": 1.5, "medio": 1.5, "agudo": 1.5, "ar": 3, "afinacao": 8, "dinamica": .8}


def medir(m, banco) -> dict:
    from .instrumentos import TAXA
    from .render import renderizar, toca_trilha
    r = renderizar(m, banco)
    n = 1 << 14
    mono = r.mix.mean(axis=1)
    quadros = mono[:len(mono) // n * n].reshape(-1, n) * np.hanning(n)
    esp, f = (np.abs(np.fft.rfft(quadros)) ** 2).mean(axis=0), np.fft.rfftfreq(n, 1 / TAXA)
    total = esp.sum()
    d = {"lufs": round(r.lufs, 2), "pico_db": round(float(r.pico_db), 2), "segundos": round(len(r.mix) / TAXA, 4)}
    d |= {k: round(float(10 * np.log10(esp[(f >= a) & (f < b)].sum() / total + 1e-9)), 1) for k, (a, b) in FAIXAS.items()}
    b = int(.4 * TAXA)
    rms = 20 * np.log10(np.sqrt((mono[:len(mono) // b * b].reshape(-1, b) ** 2).mean(axis=1)) + 1e-6)
    d["dinamica"] = round(float(np.percentile(rms, 95) - np.percentile(rms, 10)), 1)
    # Afinação: compara cada nota solta da melodia com a nota escrita.
    pior, onde = 0.0, None
    for t in m.trilhas:
        if banco[t.instrumento].percussao or t.instrumento == "sinos":  # sino não tem período fixo
            continue
        x, desvios = toca_trilha(m, t, banco, int((m.segundos + 3) * TAXA), []).mean(axis=1), []
        ev = sorted(t.eventos, key=lambda e: e.inicio)
        for i, e in enumerate(ev):
            dur = e.duracao * 60 / m.bpm
            viz = ev[max(0, i - 6):i] + ev[i + 1:i + 7]
            if dur < .2 or len(desvios) >= 8 or any(o.inicio < e.inicio + e.duracao - 1e-6 and e.inicio < o.inicio + o.duracao - 1e-6 for o in viz):
                continue
            a = int(e.inicio * 60 / m.bpm * TAXA)
            s = x[a + int(.05 * TAXA):a + int(min(dur, .6) * TAXA)]
            s, f0 = s * np.hanning(len(s)), 440 * 2 ** ((e.midi - 69) / 12)
            c, tt = np.arange(-100, 101, 5), np.arange(len(s)) / TAXA
            v = [sum(abs(np.dot(s, np.exp(-2j * np.pi * f0 * h * 2 ** (k / 1200) * tt))) for h in (1, 2, 3)) for k in c]
            desvios.append(c[int(np.argmax(v))])
        if desvios:
            fora = abs(float(np.median(desvios)))
            pior, onde = (fora, t.nome) if fora > pior else (pior, onde)
    d["afinacao"], d["trilha_menos_afinada"] = pior, onde
    return d


def bench(aceitar: bool = False) -> int:
    from .cli import CRIADOS, INSTRUMENTOS
    from .instrumentos import Banco
    arquivo, falhou = PASTA / "referencia.json", False
    ref = json.loads(arquivo.read_text(encoding="utf-8")) if arquivo.exists() else {}
    sys.path.insert(0, str(PASTA.parent))
    novo = {}
    for f in sorted(PASTA.glob("*.py")):
        t0, m = time.time(), runpy.run_path(str(f))["m"]
        novo[f.stem] = d = medir(m, Banco(INSTRUMENTOS, CRIADOS))
        velho, difs = ref.get(f.stem), []
        if d["afinacao"] > 20:
            difs.append(f"afinação {d['afinacao']:.0f} cents fora")
        if abs(d["segundos"] - m.segundos) > .001:
            difs.append("duração não bate com a partitura")
        for k, folga in FOLGA.items():
            if velho and abs(d[k] - velho[k]) > folga:
                difs.append(f"{k} {velho[k]} → {d[k]}")
        falhou |= bool(difs)
        print(f"{'MUDOU ' if difs else 'IGUAL ' if velho else 'NOVA  '} {f.stem} ({time.time() - t0:.0f} s) {'; '.join(difs) or d}")
    if aceitar or not ref:
        arquivo.write_text(json.dumps(novo, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Referência gravada em {arquivo}")
        return 0
    if falhou:
        print("Ouça as músicas que mudaram. Se a mudança for boa, rode de novo com --aceitar.")
    return 1 if falhou else 0
