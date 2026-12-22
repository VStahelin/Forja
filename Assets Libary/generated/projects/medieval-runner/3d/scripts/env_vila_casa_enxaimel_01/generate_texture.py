"""Pintura da casa enxaimel: 16 texels por metro, nearest, albedo fosco (direção v3).

Cada texel é calculado nos eixos próprios da peça (lidos da malha), então os quadradinhos
seguem a superfície também nas escoras inclinadas e nas fiadas do telhado. O tom vem de
ruído de valor suave quantizado em rampas curtas: o resultado são manchas conectadas de
dois ou três tons, sem pontilhado solto, sem contorno preto e sem luz gravada.
"""
from __future__ import annotations

import json
import zlib
from pathlib import Path
import sys

for _root in Path(__file__).resolve().parents:
    if (_root / "Tools" / "__init__.py").is_file():
        sys.path.insert(0, str(_root))
        break

import numpy as np

from Tools.TexturePainter import TexturePainter
from Tools.recipe_context import recipe_paths

U = 16.0        # unidades da Forja por metro
TEXELS = 16.0   # texels por metro (muros e paredes)


def _rgb(*hexes):
    return np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in hexes], float)


RAMP = {
    # Reboco ocre claro, sujo perto do chão.
    'plaster': _rgb('#7a6448', '#97805c', '#b29a70', '#c6ad80', '#d3bd92'),
    # Carvalho escuro (família "madeira" do perfil, um passo mais escura no fundo).
    'oak': _rgb('#22170f', '#2a1c12', '#3f2a1a', '#4d3522', '#59402a'),
    'plank': _rgb('#2a1c12', '#3f2a1a', '#4d3522', '#59402a', '#6a4b30'),
    # Pedra fria do embasamento, com fiadas quentes sorteadas por bloco.
    'stone': _rgb('#2e302e', '#3e403c', '#4f514c', '#62625b', '#76746a'),
    # Ardósia fosca azulada.
    'slate': _rgb('#1d2128', '#262b33', '#30363f', '#3b424c', '#48505a'),
    'iron': _rgb('#191b1a', '#2c2f2f', '#3a3d3c', '#474b4b'),
    'rust': _rgb('#2a140c', '#4a2412', '#73391b'),
    'glass': _rgb('#0d181e', '#12232c', '#1b3340', '#24404e'),
    'moss': _rgb('#2a361f', '#3d4c2b'),
}
BASE = {'plaster': 2.4, 'oak': 2.0, 'plank': 2.0, 'stone': 2.0, 'slate': 1.9, 'iron': 1.5, 'glass': 1.2}


def hash01(*parts, seed=0):
    h = np.full(np.broadcast(*parts).shape, (seed * 2654435761 + 97) & 0xFFFFFFFF, dtype=np.uint64)
    for i, p in enumerate(parts):
        p = np.asarray(p).astype(np.int64).astype(np.uint64)
        h = (h ^ (p * np.uint64(0x9E3779B1 + i * 7919))) * np.uint64(0x85EBCA77)
        h = h & np.uint64(0xFFFFFFFF)
        h ^= h >> np.uint64(13)
    return (h % np.uint64(65536)).astype(float) / 65535.0


def vnoise(x, y, seed):
    """Ruído de valor suave em -0,5..0,5 (manchas grandes e conectadas)."""
    xi, yi = np.floor(x), np.floor(y)
    fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = hash01(xi, yi, seed=seed)
    b = hash01(xi + 1, yi, seed=seed)
    c = hash01(xi, yi + 1, seed=seed)
    d = hash01(xi + 1, yi + 1, seed=seed)
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy - 0.5


def pick(ramp, tone):
    return ramp[np.clip(np.floor(tone).astype(int), 0, len(ramp) - 1)]


def element_frames(model_path):
    """Nome -> (centro, eixos ordenados do maior para o menor, meias medidas), em metros."""
    data = json.loads(Path(model_path).read_text(encoding='utf-8'))
    frames = {}
    for el in data['elements']:
        verts = np.array(list(el['vertices'].values()), float) / U
        origin = np.array(el.get('origin', [0, 0, 0]), float) / U
        verts = verts + origin
        centre = verts.mean(0)
        _, _, vt = np.linalg.svd(verts - centre, full_matrices=False)
        ext = np.abs((verts - centre) @ vt.T).max(0)
        order = np.argsort(-ext)
        frames[el['name']] = (centre, vt[order], ext[order])
    return frames


def paint():
    paths = recipe_paths(__file__)
    frames = element_frames(paths.model)

    def shade(rows):
        name = rows.element_name
        mat = name.split('_')[0]
        mat = {'beam': 'oak', 'deck': 'oak'}.get(mat, mat)
        seed = zlib.crc32(name.encode()) & 0xFFFF
        centre, axes, ext = frames[name]
        p = np.asarray(rows.model_position, float).reshape(-1, 3) / U
        nrm = np.asarray(rows.model_normal, float).reshape(-1, 3)
        n = len(p)
        local = (p - centre) @ axes.T
        # Eixos da face: os dois menos alinhados com a normal; `a` é o mais comprido.
        align = np.abs(nrm[:1] @ axes.T)[0]
        ia, ib = sorted(np.argsort(align)[:2])
        a = np.floor(local[:, ia] * TEXELS) + 0.5
        b = np.floor(local[:, ib] * TEXELS) + 0.5
        end_grain = ia != 0  # face sem o eixo longo da peça
        world_y = p[:, 1]
        tone = np.full(n, BASE[mat]) + (hash01(seed, seed=3) - 0.5) * 0.6
        ramp = RAMP[mat]
        alpha = np.full(n, 255.0)

        if mat == 'plaster':
            tone += 1.3 * vnoise(a / 5.0, b / 4.0, seed) + 0.8 * vnoise(a / 11.0, b / 9.0, seed + 1)
            # Sujeira subindo do chão e pó sob o balanço.
            grime = np.clip(1.6 - world_y, 0, 1.6) * (0.9 + vnoise(a / 3.0, b / 2.0, seed + 2))
            tone -= grime
            # Remendos de reboco mais novo, raros e grandes.
            tone += np.where(vnoise(a / 7.0, b / 6.0, seed + 5) > 0.33, 0.9, 0.0)
        elif mat in ('oak', 'plank'):
            if end_grain:
                tone -= 0.6
                tone += 0.9 * vnoise(a / 2.0, b / 2.0, seed)
            else:
                # Veio: manchas esticadas ao longo da peça.
                tone += 1.5 * vnoise(a / 9.0, b / 1.4, seed) + 0.6 * vnoise(a / 23.0, b / 3.0, seed + 1)
            # Base das peças baixas mais escura (umidade).
            tone -= np.clip(1.2 - world_y, 0, 1.2) * 0.6
        elif mat == 'stone':
            warm = hash01(seed, seed=11) > 0.6
            tone += 1.4 * vnoise(a / 3.5, b / 3.0, seed) + 0.5 * vnoise(a / 1.6, b / 1.6, seed + 4) * 0.6
            col = pick(ramp, tone)
            if warm:
                col = col * np.array([1.08, 1.0, 0.9])
            moss = (world_y < 0.12 + 0.08 * hash01(a, seed=seed)) | (nrm[:, 1] > 0.5)
            moss &= vnoise(a / 2.5, b / 2.0, seed + 9) > 0.12
            col = np.where(moss[:, None], pick(RAMP['moss'], 0.5 + 1.5 * (vnoise(a / 2, b / 2, seed + 10) + 0.5)), col)
            return np.column_stack([np.clip(col, 0, 255), alpha])
        elif mat == 'slate':
            top = nrm[:, 1] > 0.3
            if top.any() and not end_grain:
                # Placas ao longo da fiada (eixo Z), desencontradas por fiada.
                along = p[:, 2] * TEXELS
                course = int(hash01(seed, seed=21) * 6)
                width = 6
                tile = np.floor((along + course) / width)
                joint = ((along + course) % width) < 1
                tone += (hash01(tile, seed=seed) - 0.5) * 1.6
                tone += 0.9 * vnoise(a / 3.0, b / 2.5, seed)
                tone = np.where(joint & top, tone - 1.1, tone)
            else:
                tone -= 0.9  # beiradas e faces de baixo
                tone += 0.6 * vnoise(a / 3.0, b / 2.0, seed)
        elif mat == 'iron':
            tone += 0.8 * vnoise(a / 3.0, b / 2.0, seed)
            rust = vnoise(a / 2.5, b / 2.5, seed + 7) > 0.22
            col = np.where(rust[:, None], pick(RAMP['rust'], 1.0 + 1.5 * (vnoise(a, b, seed + 8) + 0.5)), pick(ramp, tone))
            return np.column_stack([col, alpha])
        elif mat == 'glass':
            tone += 1.6 * vnoise(a / 4.0, b / 4.0, seed) + 0.4 * (local[:, ib] > 0)

        return np.column_stack([pick(ramp, tone), alpha])

    painter = TexturePainter.from_bbmodel(paths.model)
    for element in painter.all_elements():
        element.paint_surface_arrays(shade)
    painter.save(paths.texture, edge_dilation=1)
    print(f"[texture] Saved to {paths.texture}")


if __name__ == "__main__":
    paint()
