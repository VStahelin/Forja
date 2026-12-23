"""Cargas da carroça de guerra (22/12/2026): caldeirão de piche e altar do culto.

Metros, nas coordenadas da prop_carroca_guerra_01 (traseira em -Z). No Godot entram como filhas de
Caixa_content com escala 16. A parte principal fica pendurada para fora da tampa traseira, porque o herói
persegue a carroça por trás e os dois passageiros ocupam a largura da caixa.
"""
from __future__ import annotations

import math

from mr_lib.muralha import Kit
from mr_lib.run_elites import cravo
from mr_lib.run_props import gira, X, Y, Z

E = (X, Y, Z)


def tronco(k, mat, c, y0, y1, r0, r1, n=8, giro=22.5):
    """Tronco de cone de n lados, de y0 a y1."""
    v = []
    for y, r in ((y0, r0), (y1, r1)):
        v += [(c[0] + r * math.cos(math.radians(giro + 360 * i / n)), y, c[1] + r * math.sin(math.radians(giro + 360 * i / n))) for i in range(n)]
    tampa = [(0, i, i + 1, i + 2) for i in range(1, n - 2, 2)]
    k.solid(mat, v, tampa + [tuple(n + i for i in f) for f in tampa] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])


def corrente(k, a, b, elos):
    """Elos alternados entre dois pontos."""
    for i in range(elos):
        p, q = (tuple(a[j] + (b[j] - a[j]) * t for j in range(3)) for t in ((i + 0.04) / elos, (i + 0.96) / elos))
        k.beam3('steel' if i % 2 else 'iron', p, q, Z if i % 2 else X, 0.040, 0.018)


def suporte(k, x, z):
    """Dois braços presos na tampa, com mão-francesa, e a travessa onde a peça pendura."""
    for s in (-1, 1):
        k.beam3('oak', (s * x, 1.475, -1.42), (s * x, 1.545, z - 0.10), X, 0.085, 0.075)
        k.aabb('iron', s * x - 0.055, s * x + 0.055, 1.415, 1.545, -1.70, -1.56)
        k.beam3('iron', (s * x, 1.22, -1.70), (s * x, 1.49, z + 0.12), X, 0.040, 0.034)


def piche(k):
    k.part = 'Caldeirao'
    z = -2.16
    suporte(k, 0.44, z)
    k.aabb('iron', -0.50, 0.50, 1.575, 1.630, z - 0.030, z + 0.030)
    for s in (-1, 1):
        corrente(k, (s * 0.38, 1.585, z), (s * 0.335, 1.27, z), 4)
        k.aabb('brass', s * 0.300, s * 0.372, 1.17, 1.275, z - 0.036, z + 0.036)
    # Panela: fundo, bojo, gola e boca, com o piche fervendo.
    c = (0.0, z)
    tronco(k, 'iron', c, 0.70, 0.82, 0.17, 0.275)
    tronco(k, 'iron', c, 0.815, 1.06, 0.285, 0.315)
    tronco(k, 'iron', c, 1.055, 1.20, 0.305, 0.265)
    tronco(k, 'steel', c, 1.195, 1.255, 0.315, 0.325)
    tronco(k, 'coal', c, 1.23, 1.272, 0.262, 0.262)
    for x, dz, r in ((-0.10, 0.06, 0.055), (0.09, -0.07, 0.070), (0.05, 0.12, 0.040), (-0.13, -0.10, 0.038)):
        k.obox('fire', (x, 1.272, z + dz), gira('y', 45), (r * 0.7, 0.012, r * 0.7))
        k.obox('coal', (x, 1.285, z + dz), E, (r * 0.45, 0.020, r * 0.45))
    # Piche escorrido por cima da borda, do lado que o herói vê.
    for x, y, w in ((-0.19, 0.90, 0.034), (0.02, 1.10, 0.030), (0.18, 0.98, 0.030)):
        k.aabb('coal', x - w, x + w, y, 1.262, z - 0.326, z - 0.284)
    # Cara recortada na chapa, com o fogo por dentro: é o que se lê de longe, por trás da carroça.
    for s in (-1, 1):
        k.prism('fire', [(s * 0.035, 0.965, z - 0.330), (s * 0.125, 1.000, z - 0.330), (s * 0.115, 1.070, z - 0.330), (s * 0.045, 1.020, z - 0.330)], (0, 0, 0.055))
    for i, h in enumerate((0.050, 0.028, 0.044, 0.028, 0.050)):
        x = -0.108 + 0.054 * i
        k.aabb('fire', x - 0.022, x + 0.022, 0.880 - h * 0.6, 0.880 + h * 0.6, z - 0.318, z - 0.255)
    # Rebites do lado da carroça.
    for i in (0, 1, 2, 3, 4):
        a = math.radians(45 * i)
        k.obox('brass', (0.292 * math.cos(a), 0.905, z + 0.292 * math.sin(a)), gira('y', -45 * i), (0.020, 0.022, 0.022))
    # Cesto de brasas embaixo, preso por três hastes.
    k.aabb('iron', -0.19, 0.19, 0.475, 0.505, z - 0.17, z + 0.17)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.beam3('iron', (sx * 0.175, 0.49, z + sz * 0.155), (sx * 0.200, 0.80, z + sz * 0.180), X, 0.024, 0.024)
    for x, dz, h, g in ((-0.09, -0.06, 0.075, 12), (0.07, -0.08, 0.095, 40), (0.0, 0.05, 0.070, 70), (0.11, 0.07, 0.060, 20), (-0.11, 0.08, 0.055, 50)):
        k.obox('coal', (x, 0.525, z + dz), gira('y', g), (0.050, 0.024, 0.045))
        cravo(k, 'fire', (x, 0.545, z + dz), (x * 1.1, 0.545 + h * 2.6, z + dz), 0.045)
    # Dois barris de piche no vão da caixa, com tampa aberta e concha.
    k.part = 'Barris'
    for s in (-1, 1):
        b = (s * 0.60, -0.45)
        tronco(k, 'plank', b, 0.99, 1.28, 0.165, 0.195)
        tronco(k, 'plank', b, 1.275, 1.55, 0.195, 0.165)
        for y in (1.09, 1.45):
            tronco(k, 'iron', b, y - 0.024, y + 0.024, 0.194, 0.194)
        tronco(k, 'coal', b, 1.53, 1.562, 0.140, 0.140)
        k.aabb('coal', b[0] - 0.03, b[0] + 0.03, 1.32, 1.556, b[1] - 0.200, b[1] - 0.150)


def vela(k, x, y, z, h):
    k.obox('gut', (x, y + h / 2, z), gira('y', 20), (0.028, h / 2, 0.028))
    k.aabb('gut', x - 0.040, x + 0.040, y - 0.006, y + 0.014, z - 0.040, z + 0.040)
    cravo(k, 'fire', (x, y + h + 0.004, z), (x, y + h + 0.085, z), 0.017)


def culto(k):
    k.part = 'Altar'
    z = -2.04
    suporte(k, 0.50, z)
    # Mesa de pedra apoiada nos braços, com toalha caindo do lado do herói.
    k.aabb('trim', -0.64, 0.64, 1.590, 1.680, z - 0.25, z + 0.25)
    k.aabb('iron', -0.66, 0.66, 1.612, 1.650, z - 0.262, z + 0.262)
    for i, fim in enumerate((1.18, 1.02, 0.86, 1.02, 1.18)):
        x = -0.36 + 0.18 * i
        dz = 0.010 * (i % 2)
        k.aabb('navy', x - 0.088, x + 0.088, fim + 0.055, 1.700, z - 0.292 - dz, z - 0.268 - dz)
        k.aabb('ouro', x - 0.088, x + 0.088, fim, fim + 0.055, z - 0.296 - dz, z - 0.264 - dz)
    k.aabb('navy', -0.446, 0.446, 1.684, 1.702, z - 0.285, z + 0.20)
    # Símbolo do culto na toalha: olho em losango.
    w = z - 0.306
    for a, b in (((-0.17, 1.36), (0, 1.47)), ((0, 1.47), (0.17, 1.36)), ((-0.17, 1.36), (0, 1.25)), ((0, 1.25), (0.17, 1.36))):
        k.beam3('ouro', (a[0], a[1], w), (b[0], b[1], w), Z, 0.028, 0.014)
    k.obox('magia', (0, 1.36, w - 0.002), gira('z', 45), (0.040, 0.040, 0.012))
    # Caveira de carneiro com cristal, velas e taça.
    k.aabb('gut', -0.105, 0.105, 1.745, 1.900, z - 0.10, z + 0.08)
    k.aabb('gut', -0.062, 0.062, 1.700, 1.800, z - 0.185, z - 0.06)
    for s in (-1, 1):
        k.aabb('magia', s * 0.040, s * 0.085, 1.815, 1.858, z - 0.113, z - 0.095)
        k.beam3('gut', (s * 0.090, 1.870, z), (s * 0.215, 1.905, z), Z, 0.070, 0.070)
        k.beam3('gut', (s * 0.205, 1.920, z), (s * 0.275, 1.810, z - 0.03), Z, 0.056, 0.056)
        cravo(k, 'gut', (s * 0.272, 1.825, z - 0.03), (s * 0.225, 1.715, z - 0.10), 0.022)
        vela(k, s * 0.41, 1.702, z - 0.11, 0.15)
        vela(k, s * 0.52, 1.684, z + 0.03, 0.10)
        vela(k, s * 0.36, 1.702, z + 0.09, 0.21)
    tronco(k, 'brass', (0, z + 0.01), 1.895, 1.935, 0.075, 0.060, 6, 0)
    v = [(0, 2.205, z + 0.01), (0, 1.90, z + 0.01)] + [(0.066 * math.cos(math.radians(90 * i)), 2.02, z + 0.01 + 0.066 * math.sin(math.radians(90 * i))) for i in range(4)]
    k.solid('magia', v, [f for i in range(4) for f in ((0, 2 + i, 2 + (i + 1) % 4), (1, 2 + (i + 1) % 4, 2 + i))])
    # Arco de presas atrás do xamã: emoldura quem está no alto da carga.
    k.part = 'Arco'
    za = 0.60
    for s in (-1, 1):
        k.aabb('oak', s * 0.700, s * 0.775, 0.99, 2.05, za - 0.038, za + 0.038)
        for y in (1.30, 1.72, 2.02):
            k.aabb('leather', s * 0.688, s * 0.787, y - 0.026, y + 0.026, za - 0.050, za + 0.050)
        pts = [(0.737, 2.02), (0.775, 2.42), (0.690, 2.80), (0.480, 3.08)]
        for i, r in enumerate((0.105, 0.090, 0.070)):
            a, b = pts[i], pts[i + 1]
            k.beam3('gut', (s * a[0], a[1], za), (s * b[0], b[1] + 0.02, za), Z, r, r)
        cravo(k, 'gut', (s * 0.500, 3.065, za), (s * 0.235, 3.190, za), 0.032)
        corrente(k, (s * 0.640, 2.86, za - 0.045), (s * 0.640, 2.62, za - 0.045), 3)
        cravo(k, 'magia', (s * 0.640, 2.60, za - 0.045), (s * 0.640, 2.44, za - 0.045), 0.038)
        cravo(k, 'magia', (s * 0.640, 2.60, za - 0.045), (s * 0.640, 2.665, za - 0.045), 0.038)


PECAS = dict(carga_piche=piche, carga_culto=culto)


def build(asset: str):
    k = Kit(asset, 9970)
    PECAS[asset.replace('prop_run_', '')[:-3]](k)
    return k.b
