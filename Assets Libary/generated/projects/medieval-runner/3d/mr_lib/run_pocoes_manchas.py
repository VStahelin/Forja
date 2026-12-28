"""Manchas de tom nas cores fixas da pintura da muralha, para o vidro e o metal das poções não ficarem lisos."""
import json
from pathlib import Path

import numpy as np
from PIL import Image


def manchar(modelo, semente=7):
    m = json.loads(Path(modelo).read_text(encoding='utf-8'))
    for t in m['textures']:
        p = Path(modelo).parent / t['name']
        a = np.array(Image.open(p).convert('RGBA')).astype(float)
        h, w = a.shape[:2]
        r = np.random.default_rng(semente)
        grosso = np.kron(r.random((h // 3 + 1, w // 3 + 1)), np.ones((3, 3)))[:h, :w]
        fino = r.random((h, w))
        v = grosso * 0.65 + fino * 0.35
        tom = np.select([v < 0.30, v > 0.70], [0.84, 1.13], 1.0)
        a[..., :3] = np.clip(a[..., :3] * tom[..., None], 0, 255)
        Image.fromarray(a.astype('uint8')).save(p)
