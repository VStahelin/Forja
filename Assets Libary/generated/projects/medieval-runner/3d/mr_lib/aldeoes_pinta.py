"""Pintura dos aldeões: mesma regra do herói (char_warrior_square), cor do material e manchas
agrupadas de 2 a 4 tons por bloco de meio texel do modelo, sem ruído solto de um pixel."""
import numpy as np

from mr_lib.aldeoes import PALETA


def tinta(rows, name):
    mat = name.split('_')[0]
    base = np.array(list(bytes.fromhex(PALETA[mat])), dtype=float)
    x, y, z = np.asarray(rows.model_position).T
    a, b, c = np.floor(np.asarray(rows.model_position).T)
    noise = np.mod(np.sin(a * 37.9 + b * 19.4 + c * 83.1) * 45726, 1)
    tone = (np.floor(noise * 4) - 1.5) * 0.07
    if mat in ('steel', 'iron'):
        tone += 0.08 * np.cos(a) + 0.09 * (b % 6 == 1)
    if mat in ('green', 'blue', 'red', 'purple', 'wool', 'linen', 'dark', 'ochre', 'apron'):
        tone += 0.06 * np.sin(a * 0.9 + c * 0.7) - 0.12 * (y < 4)
    if mat in ('skin',):
        tone *= 0.5
    if mat in ('eye', 'glow', 'gem', 'olho', 'magia'):
        tone *= 0
    return np.column_stack([np.clip((1 + tone[:, None]) * base, 0, 255), np.full(len(x), 255)])


def paint(model_path, texture_path):
    from Tools.TexturePainter import TexturePainter
    p = TexturePainter.from_bbmodel(model_path)
    for e in p.all_elements():
        e.paint_surface_arrays(lambda rows, name=e.name: tinta(rows, name))
    p.save(texture_path, edge_dilation=1)
