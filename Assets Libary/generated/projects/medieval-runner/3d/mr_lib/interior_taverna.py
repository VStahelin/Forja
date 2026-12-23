"""Interior da Taverna (22/12/2026): térreo de pedra e andar de cima em enxaimel, como a fachada da praça.

Metros, chão em Y = 0, câmera sentada em +Z olhando para -Z, sem parede da frente. A galeria fica no fundo.
Os móveis e os cinco pratos são peças soltas, com a origem no centro da base.
"""
from __future__ import annotations

import math

from mr_lib.interiores import X, Z, alvenaria, gira
from mr_lib.interior_salao import octo
from mr_lib.muralha import Face, Kit

L, FUNDO, FRENTE, PISO2, TOPO = 5.8, -6.0, 3.0, 2.75, 5.3


def tabuas(k, x0, x1, z0, z1, y, esp=0.06, larg=0.27):
    """Tábuas ao longo de X, com emendas desencontradas."""
    z, i = z0, 0
    while z < z1 - 0.04:
        dz = min(larg, z1 - z)
        x = x0 - k.rng.uniform(0, 1.6)
        while x < x1:
            dx = k.rng.uniform(1.6, 2.8)
            a, b = max(x, x0), min(x + dx, x1)
            if b - a > 0.1:
                k.aabb('plank' if k.rng.random() < 0.72 else 'oak', a + 0.004, b - 0.004, y - esp, y + k.rng.uniform(-0.006, 0.004), z + 0.005, z + dz - 0.005)
            x += dx
        z, i = z + dz, i + 1


def enxaimel(k, f, a0, a1, y0, y1, vaos, janelas):
    """Reboco com esteios, travessas e escoras. `janelas`: índices de vão com janela."""
    f.block('paper', a0, a1, y0, y1, -0.16, -0.03)
    f.block('oak', a0, a1, y0, y0 + 0.2, -0.1, 0.07)
    f.block('oak', a0, a1, y1 - 0.2, y1, -0.1, 0.07)
    n = vaos
    for i in range(n + 1):
        u = a0 + (a1 - a0) * i / n
        f.block('oak', u - 0.1, u + 0.1, y0 + 0.2, y1 - 0.2, -0.1, 0.055)
    meio = y0 + (y1 - y0) * 0.42
    for i in range(n):
        u0, u1 = a0 + (a1 - a0) * i / n + 0.1, a0 + (a1 - a0) * (i + 1) / n - 0.1
        c = (u0 + u1) / 2
        if i in janelas:
            f.block('noite', c - 0.42, c + 0.42, meio - 0.1, meio + 0.95, -0.02, 0.0)
            for v in (-0.42, 0.0, 0.42):
                f.block('oak', c + v - 0.04, c + v + 0.04, meio - 0.1, meio + 0.95, -0.02, 0.05)
            for y in (meio - 0.1, meio + 0.43, meio + 0.95):
                f.block('oak', c - 0.48, c + 0.48, y - 0.04, y + 0.04, -0.02, 0.06)
            f.block('oak', c - 0.6, c + 0.6, meio - 0.22, meio - 0.13, -0.02, 0.14)
        else:
            s = 1 if i % 2 else -1
            k.beam3('oak', f.P(c - s * (u1 - u0) * 0.42, y0 + 0.22, 0.0), f.P(c + s * (u1 - u0) * 0.42, y1 - 0.22, 0.0), f.n, 0.15, 0.09)


def chao(k):
    k.part = 'Piso'
    k.aabb('core', -L, L, -0.16, -0.08, FUNDO, FRENTE)
    tabuas(k, -L, L, FUNDO, FRENTE, 0.0)


def fundo(k):
    k.part = 'Pedra'
    alvenaria(k, 'x', FUNDO, 1, -L, L, PISO2, [(0.55, 1.65, 1.0, 2.05)])
    k.part = 'Enxaimel'
    enxaimel(k, Face(k, (0, 0, FUNDO), X, Z), -L, L, PISO2, TOPO, 7, (1, 3, 5))


def lateral(k):
    """Parede oeste; a leste é a mesma peça espelhada no Godot."""
    k.part = 'Pedra'
    alvenaria(k, 'z', -L, 1, FUNDO + 0.16, FRENTE, PISO2, [(-1.7, -0.6, 1.0, 2.05)])
    k.part = 'Enxaimel'
    enxaimel(k, Face(k, (-L, 0, 0), Z, (1, 0, 0)), FUNDO + 0.16, FRENTE, PISO2, TOPO, 5, (2,))


def galeria(k):
    k.part = 'Galeria'
    zf = -3.7
    tabuas(k, -L, L, FUNDO, zf, PISO2 + 0.12, 0.08)
    for i in range(9):
        x = -L + 0.3 + (2 * L - 0.6) * i / 8
        k.aabb('oak', x - 0.09, x + 0.09, PISO2 - 0.14, PISO2 + 0.04, FUNDO, zf + 0.1)
    k.aabb('oak', -L, L, PISO2 - 0.32, PISO2 - 0.02, zf - 0.13, zf + 0.13)
    k.aabb('oak', -L, L, PISO2 + 0.12, PISO2 + 0.2, zf - 0.09, zf + 0.09)
    k.aabb('oak', -L, L, PISO2 + 0.98, PISO2 + 1.08, zf - 0.08, zf + 0.08)
    for i in range(33):
        x = -L + 0.2 + (2 * L - 0.4) * i / 32
        if i % 8:
            k.aabb('plank', x - 0.032, x + 0.032, PISO2 + 0.2, PISO2 + 0.98, zf - 0.032, zf + 0.032)
        else:
            k.aabb('oak', x - 0.08, x + 0.08, PISO2 + 0.12, PISO2 + 1.16, zf - 0.08, zf + 0.08)
    k.part = 'Vigas'
    for x in (-2.9, 2.9):
        k.aabb('base', x - 0.24, x + 0.24, 0.0, 0.5, zf - 0.24, zf + 0.24)
        k.aabb('trim', x - 0.2, x + 0.2, 0.5, 0.6, zf - 0.2, zf + 0.2)
        k.aabb('oak', x - 0.13, x + 0.13, 0.6, TOPO, zf - 0.13, zf + 0.13)
        for s in (-1, 1):
            k.beam3('oak', (x + s * 0.1, PISO2 - 0.95, zf), (x + s * 0.72, PISO2 - 0.28, zf), Z, 0.13, 0.13)
            k.beam3('oak', (x + s * 0.1, TOPO - 0.95, zf), (x + s * 0.72, TOPO - 0.28, zf), Z, 0.13, 0.13)
    for z in (-5.7, zf, -1.6, 0.5, 2.6):
        k.aabb('oak', -L, L, TOPO - 0.3, TOPO - 0.04, z - 0.13, z + 0.13)
    for i in range(7):
        x = -L + 0.4 + (2 * L - 0.8) * i / 6
        k.aabb('oak', x - 0.08, x + 0.08, TOPO - 0.06, TOPO + 0.1, FUNDO, FRENTE)
    for i in range(6):
        a = -L + 2 * L * i / 6
        k.aabb('fuligem', a, a + 2 * L / 6, TOPO + 0.1, TOPO + 0.16, FUNDO, FRENTE)


def lareira(k):
    """Costas em z = 0, boca de 1,1 m."""
    k.part = 'Lareira'
    k.aabb('base', -1.15, 1.15, 0.0, 0.14, 0.0, 1.05)
    y, i = 0.14, 0
    while y < 1.42:
        h = 0.32
        for s in (-1, 1):
            a = 0.55
            for w in ((0.22, 0.23) if i % 2 else (0.45,)):
                k.aabb('block' if (i + (a > 0.6)) % 3 else 'trim', s * (a + 0.006), s * (a + w - 0.006), y + 0.006, y + h - 0.006, 0.0, 0.78 + 0.02 * (i % 2))
                a += w
        y, i = y + h, i + 1
    for j in range(5):
        x = -0.55 + 0.22 * j
        k.aabb('trim' if j == 2 else 'block', x + 0.005, x + 0.215, 1.12 - 0.05 * abs(j - 2) + (0.1 if j == 2 else 0.05), 1.42, 0.02, 0.8 + (0.05 if j == 2 else 0))
    k.aabb('fuligem', -0.56, 0.56, 0.14, 1.4, 0.0, 0.1)
    k.aabb('oak', -1.2, 1.2, 1.42, 1.58, 0.0, 0.92)
    for j in range(4):
        w, d, y0 = 0.92 - 0.13 * j, 0.68 - 0.08 * j, 1.58 + 0.38 * j
        for s in (-1, 1):
            k.aabb('block' if (j + (s > 0)) % 2 else 'base', 0.006 * s, s * w, y0 + 0.006, y0 + 0.374, 0.0, d)
    for a, (x, z, y) in zip((20, -25, 5), ((-0.1, 0.42, 0.24), (0.12, 0.44, 0.25), (0.0, 0.4, 0.37))):
        k.obox('oak', (x, y, z), gira('y', a), (0.36, 0.06, 0.06))
    k.aabb('coal', -0.42, 0.42, 0.14, 0.19, 0.2, 0.66)
    for x in (-0.3, -0.05, 0.22):
        k.aabb('fire', x, x + 0.11, 0.185, 0.215, 0.36, 0.5)
    for x, m in ((-0.85, 'barro'), (0.8, 'brass')):
        octo(k, m, x, 0.6, 0.09, 1.585, 1.74)
        octo(k, m, x, 0.6, 0.06, 1.74, 1.8)


def balcao(k):
    k.part = 'Balcao'
    k.aabb('oak', -1.5, 1.5, 0.98, 1.08, -0.38, 0.4)
    k.aabb('oak', -1.42, 1.42, 0.0, 0.12, -0.3, 0.3)
    for i in range(9):
        x = -1.4 + 2.8 * i / 9
        k.aabb('plank' if i % 3 else 'oak', x + 0.004, x + 2.8 / 9 - 0.004, 0.12, 0.98, 0.2, 0.27)
    for s in (-1, 1):
        k.aabb('oak', s * 1.44 - 0.07, s * 1.44 + 0.07, 0.0, 0.98, -0.3, 0.31)
    k.aabb('plank', -1.4, 1.4, 0.12, 0.98, -0.28, -0.23)
    for x in (-1.0, -0.72, 1.05):
        caneca(k, x, 0.05, 1.08, 0.075, 0.17)


def caneca(k, x, z, y, r, h, cheia=False):
    octo(k, 'plank', x, z, r, y, y + h)
    for t in (0.12, 0.72):
        octo(k, 'iron', x, z, r * 1.07, y + h * t, y + h * (t + 0.12))
    k.aabb('oak', x + r * 0.9, x + r * 1.55, y + h * 0.7, y + h * 0.84, z - r * 0.2, z + r * 0.2)
    k.aabb('oak', x + r * 0.9, x + r * 1.55, y + h * 0.18, y + h * 0.32, z - r * 0.2, z + r * 0.2)
    k.aabb('oak', x + r * 1.3, x + r * 1.6, y + h * 0.2, y + h * 0.82, z - r * 0.2, z + r * 0.2)
    if cheia:
        for dx, dz, rr, dy in ((0, 0, 0.98, 0.1), (-0.3, 0.2, 0.6, 0.2), (0.35, -0.25, 0.5, 0.17), (0.1, 0.45, 0.42, 0.14)):
            octo(k, 'pena', x + dx * r, z + dz * r, r * rr, y + h * (0.97 - dy * 0.06), y + h * (1 + dy))
        k.aabb('pena', x - r * 0.9, x - r * 0.4, y + h * 0.62, y + h, z + r * 0.72, z + r * 1.0)


def mesa(k):
    k.part = 'Mesa'
    for i in range(4):
        z = -0.44 + 0.22 * i
        k.aabb('plank' if i % 2 else 'oak', -1.0, 1.0, 0.70 + 0.003 * i, 0.78, z + 0.004, z + 0.216)
    for s in (-1, 1):
        k.aabb('oak', s * 0.72 - 0.06, s * 0.72 + 0.06, 0.62, 0.7, -0.4, 0.4)
        k.beam3('oak', (s * 0.72, 0.64, -0.3), (s * 0.72, 0.0, 0.34), X, 0.1, 0.09)
        k.beam3('oak', (s * 0.735, 0.64, 0.3), (s * 0.735, 0.0, -0.34), X, 0.1, 0.09)
    k.aabb('oak', -0.7, 0.7, 0.28, 0.36, -0.045, 0.045)


def mesa_longa(k):
    """Mesa da frente, onde ficam os cinco pratos. Tampo a 0,80 m."""
    k.part = 'Mesa'
    for i in range(4):
        z = -0.52 + 0.26 * i
        k.aabb('plank' if i % 2 else 'oak', -2.35 - 0.02 * (i % 2), 2.35 + 0.015 * i, 0.70, 0.80 + 0.002 * i, z + 0.004, z + 0.256)
    for s in (-1, 0, 1):
        k.aabb('oak', s * 1.9 - 0.07, s * 1.9 + 0.07, 0.0, 0.7, -0.4, 0.4)
        k.aabb('oak', s * 1.9 - 0.12, s * 1.9 + 0.12, 0.0, 0.08, -0.46, 0.46)
    k.aabb('oak', -1.9, 1.9, 0.26, 0.36, -0.05, 0.05)


def banco(k):
    k.part = 'Banco'
    k.aabb('plank', -0.95, 0.95, 0.37, 0.44, -0.17, 0.17)
    for s in (-1, 1):
        k.aabb('oak', s * 0.7 - 0.05, s * 0.7 + 0.05, 0.0, 0.37, -0.15, 0.15)
    k.aabb('oak', -0.7, 0.7, 0.18, 0.24, -0.03, 0.03)


def prateleira(k):
    """Costas em z = 0, base em y = 0."""
    k.part = 'Prateleira'
    for y in (0.0, 0.46, 0.92):
        k.aabb('oak', -1.1, 1.1, y, y + 0.05, 0.0, 0.3)
    for s in (-1, 1):
        k.aabb('oak', s * 1.1 - 0.04, s * 1.1 + 0.04, -0.08, 1.2, 0.0, 0.31)
    i = 0
    for y in (0.05, 0.51):
        x = -0.92
        while x < 0.95:
            m = ('barro', 'navy', 'veneno', 'barro', 'red', 'brass')[i % 6]
            if i % 4 == 3:
                caneca(k, x, 0.16, y, 0.065, 0.15)
            else:
                h = 0.2 + 0.04 * (i % 3)
                octo(k, m if m != 'veneno' else 'folha', x, 0.16, 0.06, y, y + h)
                octo(k, m if m != 'veneno' else 'folha', x, 0.16, 0.026, y + h, y + h + 0.08)
            x += 0.2 + 0.03 * (i % 3)
            i += 1


def cortina(k):
    """Topo da vara em y = 0, 0,7 m de largura."""
    k.part = 'Cortina'
    k.aabb('oak', -0.5, 0.5, -0.05, 0.0, -0.025, 0.025)
    for i in range(6):
        x = -0.36 + 0.145 * i
        k.aabb('red', x - 0.075, x + 0.075, -0.95, -0.03, -0.03 - 0.03 * (i % 2), 0.02 - 0.03 * (i % 2))
        k.aabb('red', x * 0.62 - 0.06, x * 0.62 + 0.06, -1.6, -1.02, -0.03 - 0.025 * (i % 2), 0.02 - 0.025 * (i % 2))
    k.aabb('mustard', -0.3, 0.3, -1.04, -0.94, -0.07, 0.035)


def prato(k, mat, r, y=0.0, alt=0.028):
    octo(k, mat, 0, 0, r * 0.72, y, y + alt * 0.5)
    octo(k, mat, 0, 0, r, y + alt * 0.5, y + alt)


def sopa(k):
    k.part = 'Sopa'
    prato(k, 'plank', 0.2)
    octo(k, 'barro', 0, 0, 0.1, 0.028, 0.05)
    octo(k, 'barro', 0, 0, 0.14, 0.05, 0.09)
    octo(k, 'barro', 0, 0, 0.165, 0.09, 0.135)
    octo(k, 'caldo', 0, 0, 0.145, 0.125, 0.142)
    for x, z, a in ((-0.04, 0.03, 30), (0.05, -0.03, -40)):
        k.obox('gut', (x, 0.155, z), gira('y', a), (0.065, 0.014, 0.014))
        for s in (-1, 1):
            c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
            k.obox('gut', (x + s * 0.065 * c, 0.157, z - s * 0.065 * n), gira('y', a), (0.016, 0.02, 0.026))
    for x, z in ((0.07, 0.06), (-0.08, -0.05), (0.0, 0.09)):
        k.aabb('folha', x - 0.014, x + 0.014, 0.14, 0.15, z - 0.014, z + 0.014)
    k.beam3('oak', (0.1, 0.13, 0.0), (0.25, 0.27, 0.03), Z, 0.026, 0.02)


def pao(k):
    k.part = 'Pao'
    k.aabb('plank', -0.24, 0.24, 0.0, 0.03, -0.15, 0.15)
    k.aabb('oak', 0.24, 0.34, 0.004, 0.026, -0.03, 0.03)
    for i in range(5):
        x = -0.19 + 0.066 * i
        w = 0.075 - 0.007 * abs(i - 2)
        k.obox('pao', (x, 0.03 + w * 0.62, -0.03), gira('y', 12), (0.036, w * 0.62, w))
        k.obox('gut', (x, 0.032 + w * 1.26, -0.03), gira('y', 40), (0.009, 0.0045, w * 0.6))
    k.prism('mustard', [(0.13, 0.03, -0.02), (0.22, 0.03, 0.05), (0.12, 0.03, 0.12)], (0, 0.07, 0))
    k.aabb('ochre', -0.1, -0.03, 0.03, 0.075, 0.06, 0.12)
    k.aabb('folha', -0.17, -0.12, 0.03, 0.045, 0.07, 0.11)


def carne(k, x, y, z, e=1.0):
    for dx, w, h in ((-0.12, 0.05, 0.05), (-0.06, 0.075, 0.075), (0.01, 0.085, 0.085), (0.08, 0.07, 0.07)):
        k.obox('carne', (x + dx * e, y + h * e * 0.8, z), gira('x', 0 if dx < 0 else 8), (0.037 * e, h * e * 0.8, w * e))
        k.obox('leather', (x + dx * e, y + h * e * 1.6, z), gira('y', 25), (0.012 * e, 0.006, w * e * 0.7))
    k.aabb('gut', x + 0.11 * e, x + 0.2 * e, y + 0.045 * e, y + 0.075 * e, z - 0.015, z + 0.015)
    k.aabb('gut', x + 0.19 * e, x + 0.225 * e, y + 0.03 * e, y + 0.09 * e, z - 0.026, z + 0.026)


def assado(k):
    k.part = 'Assado'
    prato(k, 'steel', 0.23)
    carne(k, 0.0, 0.028, 0.0, 1.05)
    for i in range(7):
        a = math.tau * i / 7
        k.obox('folha', (0.16 * math.cos(a), 0.036, 0.16 * math.sin(a)), gira('y', 50 * i), (0.034, 0.009, 0.02))
    for x, z in ((-0.12, 0.12), (0.05, 0.15), (-0.06, -0.14)):
        octo(k, 'red', x, z, 0.03, 0.03, 0.08)


def hidromel(k):
    k.part = 'Hidromel'
    prato(k, 'plank', 0.17)
    caneca(k, -0.02, 0, 0.028, 0.105, 0.25, True)
    for x, z in ((0.13, 0.09), (-0.13, 0.1)):
        k.aabb('ouro', x - 0.016, x + 0.016, 0.028, 0.045, z - 0.016, z + 0.016)


def banquete(k):
    k.part = 'Banquete'
    prato(k, 'brass', 0.3, 0, 0.034)
    carne(k, -0.03, 0.034, -0.05, 1.3)
    for i in range(3):
        k.obox('pao', (-0.17 + 0.05 * i, 0.075, 0.14), gira('y', 10), (0.024, 0.042, 0.05))
    k.prism('mustard', [(0.02, 0.034, 0.1), (0.12, 0.034, 0.12), (0.05, 0.034, 0.21)], (0, 0.07, 0))
    for i, (x, y, z) in enumerate(((0.17, 0.05, 0.1), (0.21, 0.05, 0.06), (0.18, 0.05, 0.04), (0.19, 0.085, 0.07), (0.225, 0.05, 0.11), (0.17, 0.085, 0.085))):
        k.obox('navy', (x, y + 0.0013 * i, z), gira('y', 17 * i), (0.021, 0.021, 0.021))
    for i in range(9):
        a = math.tau * i / 9
        k.obox('folha', (0.24 * math.cos(a), 0.042, 0.24 * math.sin(a)), gira('y', 45 * i), (0.036, 0.009, 0.022))
    octo(k, 'red', -0.2, 0.05, 0.036, 0.034, 0.1)


def mural(k):
    """Mural de notícias, de parede. Centro na origem, costas em z = 0, 1,2 x 0,84 m."""
    k.part = 'Mural'
    for i in range(4):
        k.aabb('plank' if i % 2 else 'oak', -0.55, 0.55, -0.36 + 0.18 * i + 0.003, -0.186 + 0.18 * i, 0.0, 0.035)
    for s in (-1, 1):
        k.aabb('oak', s * 0.6 - 0.045, s * 0.6 + 0.045, -0.44, 0.44, 0.0, 0.07)
        k.aabb('oak', -0.552, 0.552, s * 0.4 - 0.038, s * 0.4 + 0.038, 0.0, 0.06)
    for x, y, w, h, g in ((-0.34, 0.12, 0.13, 0.17, 5), (0.02, 0.06, 0.15, 0.2, -3), (0.36, 0.14, 0.12, 0.14, -7), (-0.3, -0.2, 0.15, 0.1, -4), (0.34, -0.19, 0.12, 0.12, 6)):
        k.obox('paper', (x, y, 0.042), gira('z', g), (w, h, 0.004))
        k.obox('red' if w > 0.14 else 'brass', (x, y + h - 0.03, 0.052), gira('z', g), (0.013, 0.013, 0.006))
        for j in range(3):
            k.obox('oak', (x, y + h * 0.4 - 0.055 * j, 0.0475), gira('z', g), (w * (0.7 - 0.12 * j), 0.007, 0.0012))


PECAS = {f'env_vila_int_taverna_{n}_01': f for n, f in (('chao', chao), ('fundo', fundo), ('lateral', lateral), ('galeria', galeria))}
PECAS.update({f'prop_int_{f.__name__}_01': f for f in (lareira, balcao, mesa, mesa_longa, banco, prateleira, cortina)})
PECAS.update({f'prop_prato_{f.__name__}_01': f for f in (sopa, pao, assado, hidromel, banquete)})


PECAS['prop_int_mural_01'] = mural


def build(asset):
    k = Kit(asset, 6100 + len(asset))
    PECAS[asset](k)
    return k.b
