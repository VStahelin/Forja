"""Roda da fogueira na praça (22/12/2026): fogueira de chão, toco de sentar e poste baixo com lanterna.

Kit de sólidos da muralha, medidas em metros, 32 px/m, base em Y = 0. A chama, as fagulhas e a luz
são nós do Godot (scenes/fogueira.tscn e scenes/poste_baixo.tscn). Material `fire` é emissivo.
"""
from __future__ import annotations

import math

from mr_lib.muralha import Kit
from mr_lib.run_cargas import tronco
from mr_lib.run_props import X, Y, Z, gira


def lenha(k, mat, a, b, r):
    """Tora de seis lados entre dois pontos."""
    L = math.dist(a, b)
    ax = tuple((b[i] - a[i]) / L for i in range(3))
    ref = X if abs(ax[1]) > 0.7 else Y
    u = (ax[1] * ref[2] - ax[2] * ref[1], ax[2] * ref[0] - ax[0] * ref[2], ax[0] * ref[1] - ax[1] * ref[0])
    m = math.sqrt(sum(c * c for c in u))
    u = tuple(c / m for c in u)
    w = (ax[1] * u[2] - ax[2] * u[1], ax[2] * u[0] - ax[0] * u[2], ax[0] * u[1] - ax[1] * u[0])
    base = [tuple(a[j] + r * (math.cos(t) * u[j] + math.sin(t) * w[j]) for j in range(3))
            for t in (math.radians(60 * i + 15) for i in range(6))]
    k.prism(mat, base, tuple(c * L for c in ax))


def fogueira(k):
    k.part = 'Pedras'
    rng = k.rng
    n = 11
    for i in range(n):
        a = 360 / n * i + rng.uniform(-5, 5)
        r = 0.60 + rng.uniform(-0.025, 0.03)
        h = rng.uniform(0.085, 0.125)
        c = (r * math.cos(math.radians(a)), h - 0.012, r * math.sin(math.radians(a)))
        k.obox(('block', 'trim', 'base')[i % 3], c, gira('y', -a + rng.uniform(-12, 12)), (rng.uniform(0.095, 0.125), h, rng.uniform(0.125, 0.155)))
    k.part = 'Cinza'
    tronco(k, 'coal', (0, 0), 0.0, 0.045, 0.52, 0.44, 10, 0)
    for i in range(9):
        a, r = math.radians(41 * i + 8), 0.12 + 0.032 * i
        k.obox('fire' if i % 3 else 'coal', (r * math.cos(a), 0.055, r * math.sin(a)), gira('y', 33 * i), (0.055, 0.028, 0.045))
    k.part = 'Lenha'
    # Duas toras deitadas em cruz e seis em pé, encostadas no alto. A ponta de cima já é carvão.
    lenha(k, 'oak', (-0.42, 0.10, 0.13), (0.40, 0.12, -0.10), 0.066)
    lenha(k, 'oak', (0.13, 0.17, 0.40), (-0.12, 0.19, -0.41), 0.060)
    for i in range(6):
        a = math.radians(60 * i + 22)
        ca, sa = math.cos(a), math.sin(a)
        pe, topo = (0.40 * ca, 0.05, 0.40 * sa), (-0.055 * ca, 0.60 + 0.03 * (i % 3), -0.055 * sa)
        meio = tuple(p + (q - p) * 0.55 for p, q in zip(pe, topo))
        lenha(k, 'plank' if i % 2 else 'oak', pe, meio, 0.050)
        lenha(k, 'coal', meio, topo, 0.043)


def toco(k):
    k.part = 'Toco'
    tronco(k, 'oak', (0, 0), 0.0, 0.10, 0.285, 0.250, 8, 10)
    tronco(k, 'oak', (0, 0), 0.10, 0.425, 0.250, 0.240, 8, 10)
    tronco(k, 'plank', (0, 0), 0.425, 0.455, 0.222, 0.218, 8, 10)
    tronco(k, 'gut', (0, 0), 0.455, 0.459, 0.135, 0.130, 8, 10)
    tronco(k, 'plank', (0, 0), 0.459, 0.463, 0.095, 0.090, 8, 10)
    for i, a in enumerate((25, 145, 260)):
        r = math.radians(a)
        k.obox('oak', (0.275 * math.cos(r), 0.06, 0.275 * math.sin(r)), gira('y', -a), (0.085, 0.06, 0.055))
    k.obox('folha', (0.13, 0.035, 0.245), gira('y', 20), (0.075, 0.035, 0.035))


def poste_baixo(k):
    k.part = 'Estaca'
    k.aabb('oak', -0.055, 0.055, 0.0, 1.22, -0.055, 0.055)
    k.aabb('oak', -0.075, 0.075, 0.0, 0.10, -0.075, 0.075)
    k.aabb('plank', -0.068, 0.068, 1.22, 1.27, -0.068, 0.068)
    k.aabb('leather', -0.062, 0.062, 1.00, 1.07, -0.062, 0.062)
    k.beam3('oak', (-0.10, 1.13, 0), (0.36, 1.13, 0), Z, 0.065, 0.060)
    k.beam3('oak', (0.03, 0.90, 0), (0.24, 1.11, 0), Z, 0.045, 0.045)
    for x, z in ((0.10, 0.04), (-0.09, 0.05), (0.01, -0.11)):
        k.obox('block', (x, 0.035, z), gira('y', 40 + 300 * x), (0.06, 0.04, 0.05))
    k.part = 'Lanterna'
    x = 0.29
    k.aabb('iron', x - 0.010, x + 0.010, 1.00, 1.10, -0.010, 0.010)
    k.aabb('iron', x - 0.055, x + 0.055, 0.97, 1.00, -0.055, 0.055)
    k.aabb('iron', x - 0.085, x + 0.085, 0.935, 0.97, -0.085, 0.085)
    k.aabb('iron', x - 0.085, x + 0.085, 0.705, 0.735, -0.085, 0.085)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.aabb('iron', x + sx * 0.060, x + sx * 0.080, 0.735, 0.935, sz * 0.060, sz * 0.080)
    k.aabb('fire', x - 0.045, x + 0.045, 0.737, 0.87, -0.045, 0.045)


PECAS = dict(fogueira=fogueira, toco=toco, poste_baixo=poste_baixo)


def build(asset: str):
    k = Kit(asset, 2212)
    PECAS[asset.replace('prop_praca_', '')[:-3]](k)
    return k.b
