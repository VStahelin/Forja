"""Interior do Salão das Guildas (22/12/2026): nave de pedra que combina com a fachada da praça.

Mesmos vitrais apontados, pedra fria e brasão de chevrons da fachada (env_vila_salao_guildas_01).
Metros, chão em Y = 0, câmera em +Z olhando para -Z, sem parede da frente. As cinco classes ficam em
pedestais em cima do estrado: x = -3,5 / -1,75 / 0 / 1,75 / 3,5, topo a 0,50 m.
"""
from __future__ import annotations

import math

from mr_lib.interiores import X, Z, gira, lajes
from mr_lib.muralha import Face, Kit

L, FUNDO, FRENTE, TOPO = 7.0, -7.0, 3.6, 6.9


def curva(c, spring, r, rise, t, dr=0.0):
    return (c + (r + dr) * math.sin(t * 1.08) / math.sin(1.08), spring + (rise + dr * 1.2) * math.sin((1 - abs(t)) * 1.14) / math.sin(1.14))


def meia(spring, r, rise, y):
    """Meia largura do arco apontado na altura y."""
    s = math.asin(min(1.0, max(0.0, (y - spring) / rise * math.sin(1.14)))) / 1.14
    return r * math.sin((1 - s) * 1.08) / math.sin(1.08)


def parede(k, f, a0, a1, janelas):
    furos = [(c - r, c + r, base, spring + rise) for c, base, spring, r, rise in janelas]
    y, fila = 0.0, 0
    while y < TOPO - 0.05:
        h = min((0.52, 0.44, 0.48)[fila % 3], TOPO - y)
        a = a0 - (0.5 if fila % 2 else 0)
        while a < a1:
            w = k.rng.uniform(0.7, 1.2)
            trechos = [(max(a, a0), min(a + w, a1))]
            for p0, p1, g0, g1 in furos:
                if y + h > g0 + 0.02 and y < g1 - 0.02:
                    trechos = [t for p, q in trechos for t in ((p, min(q, p0)), (max(p, p1), q))]
            for p, q in trechos:
                if q - p > 0.08:
                    f.block(k.rng.choice(('block', 'block', 'block', 'base')), p + 0.012, q - 0.012, y + 0.012, y + h - 0.012, -0.12, k.rng.uniform(0.0, 0.035))
            a += w
        # Completa a fiada em cima e embaixo de cada vão, para o fundo escuro não aparecer.
        for p0, p1, g0, g1 in furos:
            for b0, b1 in ((g1, y + h), (y, g0)):
                if y < b0 < y + h or y < b1 < y + h:
                    if b1 - b0 > 0.02:
                        f.block('block', p0 + 0.004, p1 - 0.004, max(b0, y) + 0.004, min(b1, y + h) - 0.012, -0.12, 0.012)
        y, fila = y + h, fila + 1
    u = a0
    for p0, p1, g0, g1 in sorted(furos):
        f.block('core', u, p0, 0, TOPO, -0.24, -0.03)
        f.block('core', p0, p1, 0, g0, -0.24, -0.03)
        f.block('core', p0, p1, g1, TOPO, -0.24, -0.03)
        u = p1
    f.block('core', u, a1, 0, TOPO, -0.24, -0.03)
    f.block('base', a0, a1, 0, 0.42, -0.02, 0.10)
    f.block('trim', a0, a1, 0.42, 0.54, -0.02, 0.15)
    for j in janelas:
        vitral(k, f, *j)


def vitral(k, f, c, base, spring, r, rise):
    topo = spring + rise
    # Vidros em placas, dois tons, atrás do chumbo.
    linhas = 6
    for i in range(linhas):
        for j in range(4):
            y0, x0 = base + (topo - base) * i / linhas, c - r + 2 * r * j / 4
            f.block('vidro' if (i * 3 + j * 2 + i // 2) % 5 else 'noite', x0, x0 + r / 2, y0, y0 + (topo - base) / linhas, -0.22, -0.18)
    for i in range(1, linhas):
        y = base + (topo - base) * i / linhas
        f.block('iron', c - r, c + r, y - 0.02, y + 0.02, -0.17, -0.12)
    f.block('iron', c - 0.032, c + 0.032, base, topo, -0.17, -0.10)
    for s in (-1, 1):
        k.beam3('iron', f.P(c, spring + rise * 0.42, -0.13), f.P(c + s * r * 0.8, spring - 0.02, -0.13), f.n, 0.05, 0.06)
    # Cantos acima do arco, em degraus de pedra escondidos pela moldura.
    for i in range(7):
        y0, y1 = spring + rise * i / 7, spring + rise * (i + 1) / 7
        w = meia(spring, r, rise, y0)
        for s in (-1, 1):
            if r - w > 0.02:
                f.block('block', c + s * w, c + s * r, y0, y1, -0.11, 0.0)
    n = 10
    for i in range(n):
        a, b = curva(c, spring, r, rise, -1 + 2 * i / n, 0.07), curva(c, spring, r, rise, -1 + 2 * (i + 1) / n, 0.07)
        k.beam3('trim', f.P(*a, 0.02), f.P(*b, 0.02), f.n, 0.2, 0.2 + 0.02 * (i % 2))
    m = 4
    for i in range(m):
        for s in (-1, 1):
            u, y = c + s * (r + 0.07), base + (spring - base) * i / m
            f.block('trim', u - 0.1, u + 0.1, y, y + (spring - base) / m, -0.1, 0.11 + 0.015 * (i % 2))
    f.block('trim', c - r - 0.26, c + r + 0.26, base - 0.16, base, -0.1, 0.2)


def octo(k, mat, x, z, r, y0, y1):
    k.prism(mat, [(x + r * math.sin(math.radians(22.5 + 45 * i)), y0, z + r * math.cos(math.radians(22.5 + 45 * i))) for i in range(8)], (0, y1 - y0, 0))


SPRING = 3.35


def pilar(k, x, z):
    octo(k, 'base', x, z, 0.66, 0, 0.22)
    octo(k, 'trim', x, z, 0.56, 0.22, 0.42)
    y = 0.42
    for i in range(4):
        h = (SPRING - 0.4 - 0.42) / 4
        octo(k, 'block' if i % 2 else 'base', x, z, 0.40 + 0.006 * (i % 2), y, y + h - 0.012)
        y += h
    octo(k, 'trim', x, z, 0.46, SPRING - 0.4, SPRING - 0.3)
    octo(k, 'block', x, z, 0.52, SPRING - 0.3, SPRING - 0.12)
    octo(k, 'trim', x, z, 0.62, SPRING - 0.12, SPRING + 0.02)


def arco(k, a, b, rise, w=0.34, d=0.42, n=14, mats=('block', 'trim')):
    """Arco apontado de a até b (x, z), saindo do capitel. Aduelas alternadas."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    R = math.hypot(dx, dz) / 2
    u, lado = (dx / R / 2, 0, dz / R / 2), (-dz / R / 2, 0, dx / R / 2)
    cx, cz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    pts = []
    for i in range(n + 1):
        t, y = curva(0, SPRING, R, rise, -1 + 2 * i / n)
        pts.append((cx + u[0] * t, y + 0.1, cz + u[2] * t))
    for i in range(n):
        k.beam3(mats[i % 2], pts[i], pts[i + 1], lado, w + 0.012 * (i % 2), d + 0.02 * (i % 2))


def estandarte(k, f, c, topo, w, h, pano):
    f.block('oak', c - w / 2 - 0.12, c + w / 2 + 0.12, topo, topo + 0.07, 0.10, 0.17)
    for s in (-1, 1):
        f.block('brass', c + s * (w / 2 + 0.12) - 0.045, c + s * (w / 2 + 0.12) + 0.045, topo - 0.02, topo + 0.09, 0.09, 0.18)
    f.block(pano, c - w / 2, c + w / 2, topo - h, topo, 0.115, 0.135)
    y = topo - h
    k.prism(pano, [f.P(c - w / 2, y, 0.115), f.P(c + w / 2, y, 0.115), f.P(c, y - 0.32, 0.115)], tuple(v * 0.02 for v in f.n))
    for s in (-1, 1):
        f.block('brass', c + s * (w / 2 - 0.05) - 0.02, c + s * (w / 2 - 0.05) + 0.02, y, topo - 0.06, 0.13, 0.145)
    for i in range(2):
        yy = topo - h * 0.42 - i * 0.24
        for s in (-1, 1):
            k.beam3('brass', f.P(c, yy + 0.2, 0.145), f.P(c + s * 0.22, yy, 0.145), f.n, 0.085, 0.024)


def fundo(k):
    k.part = 'Fundo'
    f = Face(k, (0, 0, FUNDO), X, Z)
    parede(k, f, -L, L, [(-3.3, 2.2, 3.7, 0.5, 0.85), (0.0, 2.0, 4.1, 0.8, 1.25), (3.3, 2.2, 3.7, 0.5, 0.85)])


def lateral(k):
    """Parede oeste; a leste é a mesma peça espelhada em X no Godot."""
    for s, nome in ((-1, 'Oeste'),):
        k.part = nome
        lado = Face(k, (s * L, 0, 0), Z, (-s, 0, 0))
        parede(k, lado, FUNDO + 0.05, FRENTE, [(-2.9, 1.7, 3.5, 0.6, 1.0), (0.9, 1.7, 3.5, 0.6, 1.0)])


def estrutura(k):
    cols = (-4.75, -1.0)
    k.part = 'Arcos'
    for z in cols:
        arco(k, (-4.95, z), (4.95, z), 2.95, 0.4, 0.5, 18)
        for s in (-1, 1):
            arco(k, (s * 4.95, z), (s * L, z), 1.5, 0.3, 0.4, 8)
    for s in (-1, 1):
        arco(k, (s * 4.95, cols[0]), (s * 4.95, cols[1]), 2.1, 0.32, 0.4, 10)
    k.part = 'Nervuras'
    arco(k, (-4.95, cols[0]), (4.95, cols[1]), 3.1, 0.2, 0.2, 18, ('trim', 'trim'))
    arco(k, (-4.95, cols[1]), (4.95, cols[0]), 3.12, 0.2, 0.2, 18, ('trim', 'trim'))
    k.part = 'Abobada'
    k.aabb('core', -L, L, TOPO, TOPO + 0.15, FUNDO, FRENTE)


def chao(k):
    lajes(k, -L, L, FUNDO, FRENTE)
    # Estrado de dois degraus e os cinco pedestais.
    k.part = 'Estrado'
    for i, (zf, x) in enumerate(((-1.55, 4.42), (-1.95, 4.3))):
        y0, y1 = 0.18 * i, 0.18 * (i + 1)
        a = -x
        while a < x - 0.05:
            b = min(a + k.rng.uniform(0.9, 1.4), x)
            if x - b < 0.4:
                b = x
            k.aabb(k.rng.choice(('trim', 'trim', 'block')), a + 0.006, b - 0.006, y0, y1, zf - 0.55, zf)
            a = b
    a = -4.28
    while a < 4.2:
        b = min(a + k.rng.uniform(1.0, 1.5), 4.28)
        if 4.28 - b < 0.5:
            b = 4.28
        for z0, z1 in ((-3.6, -2.5), (-4.9, -3.6)):
            k.aabb(k.rng.choice(('block', 'base')), a + 0.01, b - 0.01, 0.0, 0.355, z0 + 0.01, z1 - 0.01)
        a = b


# Peças soltas: cada uma é um nó próprio na cena do Salão, para mover à vontade.
def peca_pilar(k):
    k.part = 'Pilar'
    pilar(k, 0, 0)


def peca_pedestal(k):
    k.part = 'Pedestal'
    octo(k, 'base', 0, 0, 0.66, -0.01, 0.07)
    octo(k, 'trim', 0, 0, 0.57, 0.07, 0.14)


def peca_estandarte(k):
    """Costas em z = 0, topo da vara em y = 0."""
    k.part = 'Estandarte'
    estandarte(k, Face(k, (0, 0, -0.09), X, Z), 0, -0.07, 0.82, 1.75, 'navy')


def peca_tapete(k):
    k.part = 'Tapete'
    k.aabb('red', -0.8, 0.8, 0.0, 0.03, -2.5, 2.5)
    for s in (-1, 1):
        k.aabb('brass', s * 0.7 - 0.03, s * 0.7 + 0.03, 0.02, 0.036, -2.49, 2.49)


PECAS = {f'env_vila_int_salao_{n}_01': f for n, f in (('fundo', fundo), ('lateral', lateral), ('estrutura', estrutura), ('chao', chao))}
PECAS.update({f'prop_int_{n}_01': f for n, f in (('pilar', peca_pilar), ('pedestal', peca_pedestal), ('estandarte', peca_estandarte), ('tapete', peca_tapete))})


def build(asset):
    k = Kit(asset, 5107)
    PECAS[asset](k)
    return k.b
