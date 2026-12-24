"""Confere os arquivos prontos pelo que dá para medir. Se a música é boa, só ouvindo."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import soundfile as sf

from .instrumentos import TAXA
from .render import lufs, pico_real


def conferir(arquivo: Path, segundos: float | None = None, alvo: float | None = None, loop: bool = True,
             camada: bool = False) -> dict:
    x, taxa = sf.read(arquivo, dtype="float64", always_2d=True)
    if taxa != TAXA:
        return {"arquivo": arquivo.name, "falhas": [f"{taxa} Hz, esperado {TAXA}"], "medidas": {}}
    x = x if x.shape[1] == 2 else np.repeat(x, 2, axis=1)
    falhas, vol, pico = [], lufs(x), 20 * np.log10(pico_real(x) + 1e-9)
    if segundos and abs(len(x) / TAXA - segundos) > .001:
        falhas.append(f"dura {len(x) / TAXA:.3f} s, a partitura dá {segundos:.3f} s: o loop sai do ritmo")
    if pico > -.3:
        falhas.append(f"pico de {pico:.1f} dB, pode estourar")
    if alvo is not None and abs(vol - alvo) > 1:
        falhas.append(f"volume {vol:.1f} LUFS, alvo {alvo:g}")
    j = int(.05 * TAXA)
    rms = np.sqrt(np.mean(x[:len(x) // j * j].reshape(-1, j * 2) ** 2, axis=1)) + 1e-9
    mudo = maior = 0
    for v in rms:
        mudo = mudo + 1 if v < 10 ** (-60 / 20) else 0
        maior = max(maior, mudo)
    if maior * .05 > 1.5 and not camada:  # uma camada sozinha pode descansar
        falhas.append(f"silêncio de {maior * .05:.1f} s")
    emenda = 0.0
    if loop:
        passos = np.abs(np.diff(x, axis=0)).max(axis=1)
        salto = float(np.abs(x[0] - x[-1]).max())
        perto = np.concatenate([passos[:TAXA // 4], passos[-TAXA // 4:]])
        emenda = salto / (np.percentile(perto, 99.9) + 1e-6)
        if emenda > 2:
            falhas.append(f"estalo na emenda do loop ({emenda:.1f}x o passo normal)")
    esq, dir_ = x.T
    mono = float((esq * dir_).mean() / (np.sqrt((esq ** 2).mean() * (dir_ ** 2).mean()) + 1e-12))
    if mono < 0:
        falhas.append(f"os lados se cancelam em mono ({mono:.2f})")
    return {"arquivo": arquivo.name, "falhas": falhas,
            "medidas": {"segundos": round(len(x) / TAXA, 3), "lufs": round(vol, 1), "pico_db": round(pico, 1),
                        "emenda": round(emenda, 2), "mono": round(mono, 2)}}
