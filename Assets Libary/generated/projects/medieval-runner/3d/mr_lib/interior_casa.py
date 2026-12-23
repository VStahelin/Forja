"""Interior da Casa (22/12/2026): quarto do herói em enxaimel, como a fachada, com o vão de pedra da escada.

Metros, chão em Y = 0, câmera em +Z olhando para -Z, sem parede da frente. Móveis são peças soltas.
"""
from __future__ import annotations

import math

from mr_lib.interiores import X, Z, gira
from mr_lib.interior_salao import octo
from mr_lib.interior_taverna import enxaimel, tabuas
from mr_lib.muralha import Face, Kit

L, FUNDO, FRENTE, TOPO = 4.6, -3.2, 3.6, 3.5


def chao(k):
    k.part = 'Piso'
    k.aabb('core', -L, L, -0.16, -0.08, FUNDO, FRENTE)
    tabuas(k, -L, L, FUNDO, FRENTE, 0.0)


def paredes(k):
    k.part = 'Fundo'
    enxaimel(k, Face(k, (0, 0, FUNDO), X, Z), -L, L, 0.3, TOPO, 6, (4,))
    k.part = 'Oeste'
    enxaimel(k, Face(k, (-L, 0, 0), Z, (1, 0, 0)), FUNDO + 0.18, FRENTE, 0.3, TOPO, 4, ())
    k.part = 'Leste'
    enxaimel(k, Face(k, (L, 0, 0), Z, (-1, 0, 0)), FUNDO + 0.18, FRENTE, 0.3, TOPO, 4, (1,))
    k.part = 'Rodape'
    for i in range(10):
        a = -L + 2 * L * i / 10
        k.aabb('base' if i % 3 else 'block', a + 0.006, a + 2 * L / 10 - 0.006, 0.0, 0.31, FUNDO - 0.15, FUNDO + 0.1)
    for s in (-1, 1):
        for i in range(7):
            a = FUNDO + 0.12 + (FRENTE - FUNDO - 0.12) * i / 7
            k.aabb('base' if i % 3 else 'block', s * (L + 0.15), s * (L - 0.1), 0.0, 0.31, a + 0.006, a + (FRENTE - FUNDO - 0.12) / 7 - 0.006)


def teto(k):
    k.part = 'Teto'
    for z in (-2.95, -1.2, 0.6, 2.4):
        k.aabb('oak', -L, L, TOPO - 0.32, TOPO - 0.04, z - 0.13, z + 0.13)
        for s in (-1, 1):
            k.beam3('oak', (s * (L - 0.12), TOPO - 1.05, z), (s * (L - 0.85), TOPO - 0.3, z), Z, 0.14, 0.14)
    tabuas(k, -L, L, FUNDO, FRENTE, TOPO + 0.04, 0.07, 0.36)


def escada(k):
    """Vão de pedra com degraus que sobem para o fundo. Costas em z = 0, 1,7 m de largura."""
    k.part = 'Vao'
    k.aabb('fuligem', -0.66, 0.66, 0.0, 2.3, 0.02, 0.06)
    k.aabb('noite', -0.2, 0.3, 1.45, 2.05, 0.06, 0.08)
    k.aabb('iron', 0.03, 0.07, 1.45, 2.05, 0.08, 0.1)
    k.aabb('iron', -0.2, 0.3, 1.73, 1.77, 0.08, 0.1)
    for i in range(5):
        for s in (-1, 1):
            w = 0.3 if i % 2 else 0.22
            k.aabb('trim' if i % 2 else 'block', s * 0.62, s * (0.62 + w), 0.3 * i + 0.006, 0.3 * i + 0.294, 0.0, 0.3 + 0.02 * (i % 2))
    n = 9
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        k.beam3('block' if i % 2 else 'trim', (0.76 * math.cos(a0), 1.5 + 0.8 * math.sin(a0), 0.155), (0.76 * math.cos(a1), 1.5 + 0.8 * math.sin(a1), 0.155), Z, 0.28, 0.32 + 0.03 * (i % 2))
    k.part = 'Degraus'
    for i in range(4):
        k.aabb('trim' if i % 2 else 'block', -0.6 - 0.05 * (3 - i), 0.6 + 0.05 * (3 - i), 0.2 * i + 0.002, 0.2 * (i + 1), 0.06, 1.15 - 0.27 * i)


def cama(k):
    """Cabeceira em -Z. 1,2 x 2,1 m."""
    k.part = 'Cama'
    for sx in (-1, 1):
        for z, h in ((-1.0, 1.15), (1.0, 0.68)):
            k.aabb('oak', sx * 0.6 - 0.06, sx * 0.6 + 0.06, 0.0, h, z - 0.06, z + 0.06)
        k.aabb('oak', sx * 0.6 - 0.035, sx * 0.6 + 0.035, 0.22, 0.42, -0.94, 0.94)
    k.aabb('plank', -0.54, 0.54, 0.4, 1.05, -1.03, -0.97)
    k.aabb('plank', -0.54, 0.54, 0.24, 0.58, 0.97, 1.03)
    k.aabb('paper', -0.55, 0.55, 0.3, 0.52, -0.93, 0.93)
    k.aabb('pena', -0.4, 0.4, 0.52, 0.65, -0.88, -0.5)
    k.aabb('red', -0.59, 0.59, 0.36, 0.565, -0.36, 0.955)
    k.aabb('mustard', -0.6, 0.6, 0.35, 0.575, -0.36, -0.24)


def bau(k):
    k.part = 'Bau'
    for i in range(4):
        k.aabb('plank' if i % 2 else 'oak', -0.46, 0.46, 0.05 + 0.1 * i + 0.003, 0.147 + 0.1 * i, -0.28, 0.28)
    k.aabb('oak', -0.48, 0.48, 0.0, 0.06, -0.3, 0.3)
    k.aabb('plank', -0.47, 0.47, 0.455, 0.56, -0.29, 0.29)
    k.aabb('oak', -0.465, 0.465, 0.56, 0.63, -0.2, 0.2)
    for x in (-0.34, 0.34):
        k.aabb('iron', x - 0.04, x + 0.04, 0.02, 0.575, -0.3, 0.3)
        k.aabb('iron', x - 0.04, x + 0.04, 0.56, 0.645, -0.21, 0.21)
    k.aabb('brass', -0.07, 0.07, 0.36, 0.52, 0.28, 0.32)
    k.aabb('void', -0.015, 0.015, 0.4, 0.45, 0.32, 0.325)


def couro(k):
    """Armação de curtir couro, como na imagem antiga da Casa."""
    k.part = 'Couro'
    for s in (-1, 1):
        k.aabb('oak', s * 0.62 - 0.05, s * 0.62 + 0.05, 0.0, 1.75, -0.05, 0.05)
        k.aabb('oak', s * 0.62 - 0.06, s * 0.62 + 0.06, 0.0, 0.1, -0.36, 0.36)
        k.beam3('oak', (s * 0.62, 0.1, 0.3), (s * 0.62, 0.55, 0.02), X, 0.08, 0.07)
    k.aabb('oak', -0.75, 0.75, 1.6, 1.69, -0.045, 0.045)
    k.aabb('oak', -0.7, 0.7, 0.32, 0.4, -0.045, 0.045)
    for y0, y1, w in ((0.52, 0.66, 0.34), (0.66, 0.84, 0.42), (0.84, 1.14, 0.36), (1.14, 1.34, 0.43), (1.34, 1.48, 0.33)):
        k.aabb('leather', -w, w, y0, y1 + 0.004, -0.014, 0.014)
    for x, y, X2, Y2 in ((-0.3, 1.46, -0.36, 1.62), (0.3, 1.46, 0.36, 1.62), (0, 1.47, 0, 1.62), (-0.4, 1.25, -0.6, 1.3), (0.4, 1.25, 0.6, 1.3), (-0.4, 0.74, -0.6, 0.7), (0.4, 0.74, 0.6, 0.7), (-0.24, 0.54, -0.3, 0.38), (0.24, 0.54, 0.3, 0.38)):
        k.beam3('gut', (x, y, 0.02), (X2, Y2, 0.02), Z, 0.02, 0.02)


def pele(k):
    """Tapete de pele, 1,5 x 1,1 m."""
    k.part = 'Pele'
    for i, (x0, x1, z) in enumerate(((-0.52, 0.5, 0.36), (-0.6, 0.62, 0.22), (-0.5, 0.52, 0.42))):
        k.aabb('ochre' if i % 2 else 'leather', x0, x1, 0.002, 0.024 + 0.003 * i, -z, z)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.obox('leather', (sx * 0.6, 0.012, sz * 0.4), gira('y', -sx * sz * 35), (0.19, 0.009, 0.075))
    k.obox('ochre', (0.74, 0.016, 0.0), gira('y', 0), (0.13, 0.012, 0.13))


PECAS = {f'env_vila_int_casa_{f.__name__}_01': f for f in (chao, paredes, teto)}
PECAS.update({f'prop_int_{f.__name__}_01': f for f in (escada, cama, bau, couro, pele)})


def build(asset):
    k = Kit(asset, 7300 + len(asset))
    PECAS[asset](k)
    return k.b
