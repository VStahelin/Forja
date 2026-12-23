"""Interiores da vila (22/12/2026): cenário 3D que fica atrás da interface de cada local.

Kit de sólidos da muralha, em metros, 32 px/m. Chão em Y = 0. A câmera do jogo fica em +Z olhando
para -Z, então não há parede da frente. O terço esquerdo recebe a ação; o resto fica atrás dos painéis.
- env_vila_int_ferreiro_sala_01: piso, paredes, teto, ferramentas e balcão da oficina.
- env_vila_int_ferreiro_forja_01: fornalha com coifa, brasas e fole.
- prop_int_bigorna_01: bigorna no cepo, com a mesa a 0,86 m (a peça escolhida pousa ali).
"""
from __future__ import annotations

import math

from mr_lib.muralha import Kit

X, Y, Z = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)


def gira(eixo, graus):
    a = math.radians(graus)
    c, s = math.cos(a), math.sin(a)
    return {'y': ((c, 0, -s), Y, (s, 0, c)), 'x': (X, (0, c, s), (0, -s, c)), 'z': ((c, s, 0), (-s, c, 0), Z)}[eixo]


def lajes(k, x0, x1, z0, z1):
    """Piso de lajes gastas em fiadas desencontradas, com altura e largura variadas."""
    k.part = 'Piso'
    k.aabb('core', x0, x1, -0.16, -0.06, z0, z1)
    z, fila = z0, 0
    while z < z1 - 0.05:
        dz = min(k.rng.uniform(0.55, 0.8), z1 - z)
        x = x0 - (0.45 if fila % 2 else 0)
        while x < x1:
            dx = k.rng.uniform(0.65, 1.25)
            a, b = max(x, x0), min(x + dx, x1)
            if b - a > 0.08:
                t = k.rng.uniform(-0.018, 0.012)
                k.aabb(k.rng.choice(('base', 'base', 'block')), a + 0.012, b - 0.012, -0.14, t, z + 0.012, z + dz - 0.012)
            x += dx
        z, fila = z + dz, fila + 1


def alvenaria(k, eixo, plano, dentro, a0, a1, topo, furos=()):
    """Parede de pedra. `eixo` 'x' corre em X com z = plano; 'z' corre em Z com x = plano. `dentro` é o lado da sala."""
    def caixa(mat, a, b, y0, y1, fora, frente):
        f0, f1 = plano - dentro * fora, plano + dentro * frente
        if eixo == 'x':
            k.aabb(mat, a, b, y0, y1, f0, f1)
        else:
            k.aabb(mat, f0, f1, y0, y1, a, b)
    y, fila = 0.0, 0
    while y < topo - 0.05:
        h = min((0.42, 0.34, 0.38)[fila % 3], topo - y)
        a = a0 - (0.35 if fila % 2 else 0)
        while a < a1:
            w = k.rng.uniform(0.45, 0.95)
            trechos = [(max(a, a0), min(a + w, a1))]
            for f0, f1, g0, g1 in furos:
                if y + h > g0 + 0.02 and y < g1 - 0.02:
                    trechos = [t for p, q in trechos for t in ((p, min(q, f0)), (max(p, f1), q))]
            for p, q in trechos:
                if q - p > 0.07:
                    caixa(k.rng.choice(('block', 'block', 'block', 'base')), p + 0.011, q - 0.011, y + 0.011, y + h - 0.011, 0.14, k.rng.uniform(0.0, 0.035))
            a += w
        y, fila = y + h, fila + 1
    if not furos:
        caixa('core', a0, a1, 0, topo, 0.2, -0.03)
    else:
        f0, f1, g0, g1 = furos[0]
        caixa('core', a0, f0, 0, topo, 0.2, -0.03)
        caixa('core', f1, a1, 0, topo, 0.2, -0.03)
        caixa('core', f0, f1, 0, g0, 0.2, -0.03)
        caixa('core', f0, f1, g1, topo, 0.2, -0.03)
        # janela: noite azul no fundo, grade de ferro, moldura e peitoril
        caixa('noite', f0, f1, g0, g1, 0.24, -0.20)
        for i in range(1, 4):
            u = f0 + (f1 - f0) * i / 4
            caixa('iron', u - 0.018, u + 0.018, g0, g1, 0.10, -0.06)
        caixa('iron', f0, f1, (g0 + g1) / 2 - 0.018, (g0 + g1) / 2 + 0.018, 0.09, -0.05)
        caixa('oak', f0 - 0.12, f1 + 0.12, g1, g1 + 0.17, 0.12, 0.06)
        caixa('trim', f0 - 0.10, f1 + 0.10, g0 - 0.13, g0, 0.12, 0.09)
        for u in (f0, f1):
            caixa('oak', u - 0.06, u + 0.06, g0, g1, 0.12, 0.045)


def martelo(k, x, y, z, L=0.42, mat='iron', r=0.0):
    a = gira('z', r)
    k.obox('oak', (x, y - L / 2, z), a, (0.018, L / 2, 0.018))
    k.obox(mat, (x, y - 0.02, z), a, (0.085, 0.038, 0.038))


def tenaz(k, x, y, z, L=0.5):
    for s in (-1, 1):
        k.obox('iron', (x + s * 0.028, y - L * 0.36, z), gira('z', s * 4), (0.011, L * 0.36, 0.011))
        k.obox('iron', (x - s * 0.022, y - L * 0.84, z), gira('z', -s * 9), (0.013, L * 0.14, 0.013))
    k.aabb('steel', x - 0.022, x + 0.022, y - L * 0.74, y - L * 0.68, z - 0.02, z + 0.025)


def barril(k, x, z, r=0.29, h=0.82, cheio=None):
    for i in range(10):
        a = math.tau * i / 10
        for y0, y1, f in ((0.0, h * 0.3, 0.92), (h * 0.3, h * 0.7, 1.0), (h * 0.7, h, 0.92)):
            k.obox('plank' if i % 3 else 'oak', (x + math.sin(a) * r * f, (y0 + y1) / 2, z + math.cos(a) * r * f), gira('y', math.degrees(a)), (r * 0.335, (y1 - y0) / 2, 0.022))
    for y in (h * 0.14, h * 0.86):
        for i in range(10):
            a = math.tau * i / 10
            k.obox('iron', (x + math.sin(a) * (r * 0.92 + 0.022), y, z + math.cos(a) * (r * 0.92 + 0.022)), gira('y', math.degrees(a)), (r * 0.325, 0.03, 0.012))
    k.aabb(cheio or 'oak', x - r * 0.72, x + r * 0.72, h * 0.8, h * 0.88, z - r * 0.72, z + r * 0.72)


def ferreiro_sala(k):
    x0, x1, z0, z1, topo = -4.6, 4.8, -3.3, 2.9, 3.3
    lajes(k, x0, x1, z0, z1)
    k.part = 'Fundo'
    alvenaria(k, 'x', z0, 1, x0, x1, topo, [(0.55, 1.55, 1.45, 2.35)])
    k.part = 'Lateral'
    alvenaria(k, 'z', x0, 1, z0 + 0.15, z1, topo, [(-0.75, 0.35, 1.40, 2.35)])
    k.part = 'Direita'
    alvenaria(k, 'z', x1, -1, z0 + 0.15, z1, topo)
    # Esteios e vigas do telhado
    k.part = 'Vigas'
    for x in (-1.62, 1.95):
        k.aabb('oak', x - 0.13, x + 0.13, 0.0, topo, z0 - 0.02, z0 + 0.20)
        k.aabb('trim', x - 0.19, x + 0.19, 0.0, 0.22, z0 - 0.02, z0 + 0.27)
        k.beam3('oak', (x, 2.35, z0 + 0.12), (x, 3.02, z0 + 0.85), X, 0.15, 0.15)
    for z in (-3.05, -1.65, -0.25, 1.15, 2.5):
        k.aabb('oak', x0, x1, 2.98, 3.22, z - 0.12, z + 0.12)
    for x in (-3.4, -1.62, 0.2, 1.95, 3.6):
        k.aabb('oak', x - 0.09, x + 0.09, 3.20, 3.36, z0, z1)
    k.part = 'Forro'
    x = x0
    while x < x1:
        w = k.rng.uniform(0.24, 0.36)
        k.aabb('plank', x + 0.006, min(x + w, x1) - 0.006, 3.36, 3.41 + k.rng.uniform(0, 0.02), z0, z1)
        x += w
    # Painel de ferramentas entre a fornalha e o esteio do meio
    k.part = 'Ferramentas'
    zf = z0 + 0.05
    for i in range(4):
        k.aabb('plank', -1.42, 0.30, 1.32 + 0.27 * i, 1.58 + 0.27 * i, zf, zf + 0.05)
    for y in (1.30, 2.42):
        k.aabb('oak', -1.48, 0.36, y - 0.045, y + 0.045, zf, zf + 0.08)
    for i, x in enumerate((-1.28, -1.06, -0.84, -0.60, -0.38, -0.14, 0.12)):
        k.aabb('iron', x - 0.012, x + 0.012, 2.24, 2.27, zf + 0.04, zf + 0.13)
        if i in (0, 3, 5):
            tenaz(k, x, 2.24, zf + 0.10, 0.62 if i else 0.74)
        else:
            martelo(k, x, 2.24, zf + 0.10, 0.40 + 0.05 * (i % 3), 'steel' if i == 2 else 'iron')
    for x in (-1.22, -0.92, -0.62):   # ferraduras prontas
        for s in (-1, 1):
            k.obox('steel', (x + s * 0.055, 1.48, zf + 0.07), gira('z', s * 10), (0.017, 0.075, 0.014))
        k.aabb('steel', x - 0.062, x + 0.062, 1.535, 1.575, zf + 0.055, zf + 0.085)
    # Bancada baixa sob o painel, com lingotes e uma lâmina por acabar
    k.part = 'Bancada'
    k.aabb('plank', -1.40, 0.42, 0.80, 0.89, z0 + 0.06, z0 + 0.70)
    for x in (-1.30, 0.32):
        for z in (z0 + 0.14, z0 + 0.62):
            k.aabb('oak', x - 0.055, x + 0.055, 0, 0.80, z - 0.055, z + 0.055)
    k.aabb('oak', -1.30, 0.32, 0.22, 0.29, z0 + 0.12, z0 + 0.62)
    for i, (x, y) in enumerate(((-1.10, 0.89), (-0.88, 0.89), (-0.99, 0.985))):
        k.prism('steel' if i == 2 else 'iron', [(x - 0.09, y, z0 + 0.22), (x + 0.09, y, z0 + 0.22), (x + 0.065, y + 0.09, z0 + 0.22), (x - 0.065, y + 0.09, z0 + 0.22)], (0, 0, 0.36))
    k.obox('steel', (-0.25, 0.905, z0 + 0.42), gira('y', 14), (0.36, 0.012, 0.045))
    k.obox('iron', (0.16, 0.905, z0 + 0.32), gira('y', 14), (0.07, 0.016, 0.018))
    for i in range(3):
        k.obox('coal', (-0.9 + 0.5 * i, 0.38, z0 + 0.38), gira('y', 20 * i), (0.17, 0.10, 0.15))
    # Lado direito: prateleiras e barris, meio escondidos pela interface
    k.part = 'Estoque'
    for y in (0.95, 1.55):
        k.aabb('plank', 2.35, 4.55, y, y + 0.06, z0 + 0.05, z0 + 0.48)
        for x in (2.5, 4.4):
            k.beam3('oak', (x, y - 0.28, z0 + 0.06), (x, y - 0.01, z0 + 0.40), X, 0.06, 0.06)
    for i in range(6):
        k.aabb(('iron', 'brass', 'steel')[i % 3], 2.5 + 0.33 * i, 2.72 + 0.33 * i, 1.61, 1.70 + 0.05 * (i % 3), z0 + 0.14, z0 + 0.38)
    for i in range(4):
        k.aabb('leather', 2.55 + 0.5 * i, 2.92 + 0.5 * i, 1.01, 1.18 + 0.06 * (i % 2), z0 + 0.12, z0 + 0.42)
    barril(k, 2.75, z0 + 0.62)
    barril(k, 3.42, z0 + 0.50, 0.26, 0.74)
    barril(k, -3.95, 1.05, 0.31, 0.80, 'agua')
    for i in range(3):   # barras de ferro no barril da direita
        k.obox('iron', (2.68 + 0.08 * i, 0.95, z0 + 0.60 + 0.05 * (i % 2)), gira('z', 6 - 5 * i), (0.02, 0.52, 0.02))
    # Balcão na frente, perto da câmera
    k.part = 'Balcao'
    k.aabb('plank', -0.95, 2.9, 0.86, 0.95, 2.02, 2.52)
    k.aabb('oak', -0.99, 2.94, 0.80, 0.86, 1.99, 2.55)
    for i in range(9):
        k.aabb('plank', -0.93 + 0.42 * i, -0.93 + 0.42 * i + 0.405, 0.0, 0.80, 2.04, 2.09)
    for x in (-0.93, 0.95, 2.85):
        k.aabb('oak', x - 0.06, x + 0.06, 0, 0.80, 1.98, 2.10)
    for i in range(3):
        k.aabb('iron', -0.93 + 1.88 * i - 0.075, -0.93 + 1.88 * i + 0.075, 0.70, 0.76, 1.965, 2.0)
    # Lanterna de corrente no teto
    k.part = 'Lanterna'
    lx, lz = -0.55, 0.35
    for i in range(6):
        k.obox('iron', (lx, 2.93 - 0.075 * i, lz), gira('y', 90 * (i % 2)), (0.022, 0.04, 0.008))
    k.aabb('iron', lx - 0.13, lx + 0.13, 2.44, 2.49, lz - 0.13, lz + 0.13)
    k.aabb('iron', lx - 0.11, lx + 0.11, 2.12, 2.16, lz - 0.11, lz + 0.11)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.aabb('iron', lx + sx * 0.10 - 0.013, lx + sx * 0.10 + 0.013, 2.16, 2.44, lz + sz * 0.10 - 0.013, lz + sz * 0.10 + 0.013)
    k.aabb('fire', lx - 0.05, lx + 0.05, 2.17, 2.34, lz - 0.05, lz + 0.05)


def ferreiro_forja(k):
    """Fornalha de canto. Origem no meio da base; boca virada para +Z; coifa sobe até o forro."""
    hw, hd = 1.15, 0.72
    k.part = 'Base'
    for y0, y1, n in ((0.0, 0.36, 4), (0.36, 0.72, 5)):
        for i in range(n):
            a, b = -hw + 2 * hw * i / n, -hw + 2 * hw * (i + 1) / n
            k.aabb('base' if y0 == 0 else 'block', a + 0.01, b - 0.01, y0 + 0.01, y1 - 0.01, -hd, hd + k.rng.uniform(-0.01, 0.03))
        for s in (-1, 1):
            k.aabb('block', s * (hw - 0.05), s * (hw + 0.02), y0 + 0.015, y1 - 0.015, -hd + 0.1, hd - 0.12)
    k.aabb('void', -0.30, 0.30, 0.08, 0.50, hd - 0.02, hd + 0.045)
    k.aabb('trim', -0.42, 0.42, 0.50, 0.64, hd - 0.05, hd + 0.085)
    for i in range(6):
        a = -hw - 0.06 + (2 * hw + 0.12) * i / 6
        k.aabb('trim', a + 0.008, a + (2 * hw + 0.12) / 6 - 0.008, 0.72, 0.86, hd - 0.26, hd + 0.09)
    for s in (-1, 1):
        k.aabb('trim', s * (hw - 0.20), s * (hw + 0.06), 0.725, 0.862, -hd, hd - 0.27)
    k.part = 'Brasas'
    k.aabb('coal', -hw + 0.2, hw - 0.2, 0.70, 0.79, -hd + 0.05, hd - 0.26)
    for i in range(46):
        x, z = k.rng.uniform(-0.82, 0.82), k.rng.uniform(-0.55, 0.36)
        quente = math.hypot(x / 0.62, (z + 0.12) / 0.38) < k.rng.uniform(0.6, 1.05)
        t = k.rng.uniform(0.045, 0.085)
        k.obox('fire' if quente else 'coal', (x, 0.80 + (0.10 if quente else 0.03) * k.rng.random(), z), gira('y', k.rng.uniform(0, 90)), (t, t * 0.7, t))
    # Fundo e lados da boca, enegrecidos
    k.part = 'Boca'
    for y in range(3):
        for i in range(4):
            a = -hw + 2 * hw * i / 4
            k.aabb('fuligem', a + 0.01, a + hw / 2 - 0.01, 0.86 + 0.3 * y + 0.01, 1.16 + 0.3 * y - 0.01, -hd, -hd + 0.16 + k.rng.uniform(0, 0.03))
        for s in (-1, 1):
            k.aabb('fuligem' if y == 0 else 'block', s * (hw - 0.22), s * hw, 0.86 + 0.3 * y + 0.01, 1.16 + 0.3 * y - 0.01, -hd + 0.05, 0.20)
    # Coifa: verga de pedra e tronco de pirâmide em fiadas até a chaminé
    k.part = 'Coifa'
    k.aabb('oak', -hw - 0.12, hw + 0.12, 1.76, 1.95, 0.12, 0.34)
    for s in (-1, 1):
        k.aabb('trim', s * (hw - 0.25), s * (hw + 0.06), 1.60, 1.76, -hd, 0.30)
        k.aabb('iron', s * 0.75 - 0.03, s * 0.75 + 0.03, 1.74, 1.97, 0.10, 0.36)
    n = 5
    for j in range(n):
        u, v = j / n, (j + 1) / n
        y0, y1 = 1.95 + 1.42 * u, 1.95 + 1.42 * v
        w0, w1 = hw + 0.04 - 0.62 * u, hw + 0.04 - 0.62 * v
        f0, f1 = 0.30 - 0.52 * u, 0.30 - 0.52 * v
        m = 4 if j % 2 else 3
        for i in range(m):
            a0, a1 = -w0 + 2 * w0 * i / m + 0.01, -w0 + 2 * w0 * (i + 1) / m - 0.01
            b0, b1 = -w1 + 2 * w1 * i / m + 0.01, -w1 + 2 * w1 * (i + 1) / m - 0.01
            v8 = [(a0, y0 + 0.01, -hd), (a1, y0 + 0.01, -hd), (a1, y0 + 0.01, f0), (a0, y0 + 0.01, f0),
                  (b0, y1 - 0.01, -hd), (b1, y1 - 0.01, -hd), (b1, y1 - 0.01, f1), (b0, y1 - 0.01, f1)]
            k.solid('fuligem' if j == 0 else 'block', v8, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    # Fole ao lado direito, com cavalete e bico entrando na brasa
    k.part = 'Fole'
    fx, fy = hw + 0.62, 1.02
    for x in (fx - 0.30, fx + 0.34):
        for z in (-0.42, 0.24):
            k.aabb('oak', x - 0.05, x + 0.05, 0, 0.88, z - 0.05, z + 0.05)
        k.aabb('oak', x - 0.045, x + 0.045, 0.84, 0.93, -0.48, 0.30)
    k.aabb('oak', fx - 0.30, fx + 0.34, 0.30, 0.37, -0.12, -0.05)
    for i in range(5):     # gomos de couro abrindo para a direita
        u = i / 4
        k.aabb('leather' if i % 2 else 'dobra', fx - 0.34 + 0.16 * i, fx - 0.18 + 0.16 * i, fy - 0.10 - 0.10 * u + 0.02, fy + 0.10 + 0.17 * u, -0.40 + 0.12 * (1 - u), 0.22 - 0.12 * (1 - u))
    k.obox('plank', (fx + 0.06, fy - 0.12, -0.09), gira('z', -5), (0.44, 0.028, 0.35))
    k.obox('plank', (fx + 0.06, fy + 0.235, -0.09), gira('z', 13), (0.44, 0.028, 0.35))
    k.obox('oak', (fx + 0.62, fy + 0.36, -0.09), gira('z', 13), (0.18, 0.026, 0.03))
    k.aabb('iron', hw - 0.12, fx - 0.32, fy - 0.07, fy + 0.03, -0.14, -0.04)


def bigorna(k):
    k.part = 'Cepo'
    for i in range(8):
        a = 45 * i
        r = math.radians(a)
        k.obox('oak' if i % 2 else 'plank', (math.sin(r) * 0.17, 0.25, math.cos(r) * 0.17), gira('y', a), (0.125, 0.25, 0.10))
    k.aabb('plank', -0.2, 0.2, 0.44, 0.515, -0.2, 0.2)
    for i in range(8):
        r = math.radians(45 * i)
        k.obox('iron', (math.sin(r) * 0.275, 0.40, math.cos(r) * 0.275), gira('y', 45 * i), (0.118, 0.03, 0.012))
    k.part = 'Bigorna'
    k.aabb('iron', -0.20, 0.20, 0.515, 0.585, -0.14, 0.14)
    k.aabb('iron', -0.13, 0.13, 0.585, 0.70, -0.085, 0.085)
    k.aabb('iron', -0.24, 0.27, 0.70, 0.83, -0.115, 0.115)
    k.aabb('steel', -0.235, 0.265, 0.828, 0.86, -0.11, 0.11)
    k.solid('iron', [(-0.24, 0.72, -0.10), (-0.24, 0.72, 0.10), (-0.24, 0.85, 0.10), (-0.24, 0.85, -0.10), (-0.56, 0.80, -0.015), (-0.56, 0.80, 0.015), (-0.56, 0.845, 0.015), (-0.56, 0.845, -0.015)],
            [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    k.aabb('void', 0.19, 0.225, 0.861, 0.8625, -0.02, 0.02)


PECAS = {'env_vila_int_ferreiro_sala_01': ferreiro_sala, 'env_vila_int_ferreiro_forja_01': ferreiro_forja, 'prop_int_bigorna_01': bigorna}


def build(asset):
    k = Kit(asset, 4200 + len(asset))
    PECAS[asset](k)
    return k.b
