"""Peças das novas mecânicas da run (23/12/2026): portal maldito, estandarte de desafio, especiais da Maga e do
Paladino e as formas evoluídas das seis armas da run.

Metros, 32 px/m. Portal e estandarte: base no chão, frente +Z. O portal tem a abertura dos atuais (2,0 x 2,8 m).
Projéteis: centrados na origem, ponta para -Z e rastro em +Z. A lança de luz tem a origem na ponta, virada para baixo.
O corvo separa AsaL e AsaR com os mesmos pivôs do corvo comum (peca_run.gd); o estandarte separa Bandeira.
"""
from __future__ import annotations

import math

from mr_lib.muralha import Kit
from mr_lib.run_cargas import tronco
from mr_lib.run_elites import cravo
from mr_lib.run_magias import gema
from mr_lib.run_props import gira, X, Y, Z

E = (X, Y, Z)


def elos(k, a, b, n, w=0.085, d=0.036):
    """Corrente grossa, para ler de longe: elos alternados de face e de lado."""
    for i in range(n):
        p, q = (tuple(a[j] + (b[j] - a[j]) * t for j in range(3)) for t in ((i + 0.06) / n, (i + 0.94) / n))
        k.beam3('steel' if i % 2 else 'iron', p, q, Z, w if i % 2 else d, d if i % 2 else w)


def cranio(k, c, t, olho):
    """Crânio de frente para +Z, com t = meia largura."""
    x, y, z = c
    k.aabb('gut', x - t, x + t, y - 0.15 * t, y + 1.25 * t, z - 0.8 * t, z + 0.62 * t)
    k.aabb('gut', x - 0.62 * t, x + 0.62 * t, y - 0.95 * t, y - 0.10 * t, z - 0.3 * t, z + 0.70 * t)
    for s in (-1, 1):
        k.aabb('void', x + s * 0.18 * t, x + s * 0.82 * t, y + 0.10 * t, y + 0.70 * t, z + 0.58 * t, z + 0.68 * t)
        if olho:
            k.aabb(olho, x + s * 0.32 * t, x + s * 0.68 * t, y + 0.22 * t, y + 0.56 * t, z + 0.62 * t, z + 0.76 * t)
    k.aabb('void', x - 0.12 * t, x + 0.12 * t, y - 0.22 * t, y + 0.08 * t, z + 0.64 * t, z + 0.76 * t)
    for d in (-0.36, 0.0, 0.36):
        k.aabb('void', x + (d - 0.05) * t, x + (d + 0.05) * t, y - 0.92 * t, y - 0.52 * t, z + 0.66 * t, z + 0.76 * t)


def portal_maldito(k):
    k.part = 'Portal'
    for s in (-1, 1):
        k.aabb('trim', s * 0.90, s * 1.62, 0.0, 0.30, -0.36, 0.36)
        for j in range(5):
            k.obox('base', (s * (1.27 + 0.012 * (-1) ** j), 0.535 + 0.47 * j, 0), gira('y', (3, -4, 2, -3, 4)[j] * s), (0.245, 0.225, 0.245))
        k.aabb('core', s * 1.08, s * 1.46, 0.28, 2.66, -0.19, 0.19)
        k.aabb('trim', s * 0.93, s * 1.60, 2.655, 2.83, -0.33, 0.33)
        # Runas de maldição rachando a pedra.
        for y, g in ((0.78, 24), (1.30, -30), (1.74, 18)):
            k.obox('magia', (s * 1.27, y, 0.262), gira('z', g * s), (0.026, 0.150, 0.012))
        # Braseiro de ferro com chama roxa.
        tronco(k, 'iron', (s * 1.27, 0), 2.835, 3.02, 0.15, 0.27, 8)
        for dx, dz, h, r in ((0, 0, 0.74, 0.135), (0.10, 0.06, 0.46, 0.085), (-0.11, -0.04, 0.52, 0.085)):
            cravo(k, 'magia', (s * 1.27 + dx, 3.01, dz), (s * 1.27 + dx * 1.5 + 0.03, 3.01 + h, dz), r)
        # Espinhos para fora e voltas de corrente na coluna.
        for y in (0.62, 1.50, 2.36):
            cravo(k, 'iron', (s * 1.50, y, 0), (s * 1.86, y + 0.12, 0), 0.075)
        for y in (0.56, 1.36, 2.10):
            elos(k, (s * 0.96, y + 0.30, 0.318), (s * 1.60, y, 0.318), 5)
        # Arco quebrado que sobe até o crânio.
        k.beam3('base', (s * 1.02, 2.98, 0), (s * 0.56, 3.20, 0), Z, 0.30, 0.46)
        k.beam3('base', (s * 0.54, 3.20, 0), (s * 0.10, 3.38, 0), Z, 0.32, 0.42)
        elos(k, (s * 1.12, 2.88, 0.36), (s * 0.68, 2.72, 0.36), 4)
        elos(k, (s * 0.68, 2.72, 0.36), (s * 0.24, 2.98, 0.36), 4)
        elos(k, (s * 0.80, 2.92, 0.0), (s * 0.80, 2.28, 0.0), 5)
        cravo(k, 'steel', (s * 0.80, 2.30, 0), (s * 0.80, 2.08, 0), 0.060)
        # Chifres do crânio, em três lances.
        for a, b, w in (((0.20, 3.50), (0.50, 3.66), 0.150), ((0.48, 3.64), (0.66, 3.88), 0.115)):
            k.beam3('gut', (s * a[0], a[1], 0.26), (s * b[0], b[1], 0.26), Z, w, w)
        cravo(k, 'gut', (s * 0.655, 3.86, 0.26), (s * 0.56, 4.18, 0.26), 0.055)
        cranio(k, (s * 1.04, 0.40, 0.44), 0.095, None)
    cranio(k, (0, 3.30, 0.26), 0.255, 'magia')


def estandarte_desafio(k):
    k.part = 'Mastro'
    tronco(k, 'trim', (0, 0), 0.0, 0.16, 0.46, 0.40, 8)
    tronco(k, 'base', (0, 0), 0.16, 0.32, 0.31, 0.25, 8)
    k.aabb('oak', -0.055, 0.055, 0.30, 3.30, -0.055, 0.055)
    for y in (0.36, 1.20, 3.16):
        k.aabb('brass', -0.075, 0.075, y, y + 0.08, -0.075, 0.075)
    gema(k, 'steel', (0, 3.46, 0), 0.34, 0.16, 0.11)
    k.beam3('oak', (-0.72, 2.98, 0.085), (0.72, 2.98, 0.085), Z, 0.075, 0.070)
    for s in (-1, 1):
        gema(k, 'brass', (s * 0.76, 2.98, 0.085), 0.075, 0.075, 0.070)
        # Tochas nas pontas: a peça precisa aparecer na pista escura.
        k.aabb('iron', s * 0.50, s * 0.62, 3.02, 3.12, 0.025, 0.145)
        cravo(k, 'fire', (s * 0.56, 3.11, 0.085), (s * 0.58, 3.42, 0.085), 0.058)
        # Machados cravados na base.
        k.beam3('oak', (s * 0.10, 0.28, 0.20), (s * 0.50, 1.02, 0.24), Z, 0.050, 0.045)
        k.prism('steel', [(s * 0.36, 0.95, 0.222), (s * 0.52, 0.84, 0.222), (s * 0.76, 0.98, 0.222), (s * 0.56, 1.22, 0.222)], (0, 0, 0.042))
    k.part = 'Bandeira'
    z = 0.145
    k.aabb('red', -0.56, 0.56, 2.80, 3.03, z, z + 0.026)
    k.aabb('pena', -0.52, 0.52, 1.72, 2.805, z + 0.002, z + 0.022)
    for s in (-1, 1):
        k.aabb('red', s * 0.47, s * 0.56, 1.66, 2.80, z - 0.002, z + 0.030)
    for i, h in enumerate((0.36, 0.24, 0.42, 0.22, 0.34)):
        x = -0.448 + 0.224 * i
        k.prism('red', [(x - 0.110, 1.725, z + 0.004), (x + 0.110, 1.725, z + 0.004), (x + 0.02, 1.725 - h, z + 0.004)], (0, 0, 0.024))
    # Emblema: duas espadas cruzadas sob uma estrela.
    for s in (-1, 1):
        k.beam3('navy', (-s * 0.27, 1.90, z + 0.032 + 0.007 * s), (s * 0.27, 2.52, z + 0.032 + 0.007 * s), Z, 0.085, 0.012)
        k.beam3('red', (-s * 0.30, 2.08, z + 0.052 + 0.007 * s), (-s * 0.12, 1.92, z + 0.052 + 0.007 * s), Z, 0.060, 0.012)
    k.obox('ouro', (0, 2.62, z + 0.034), gira('z', 45), (0.085, 0.085, 0.012))


def bola_fogo(k):
    k.part = 'Fogo'
    k.obox('coal', (0, 0, 0), gira('y', 20), (0.172, 0.172, 0.172))
    k.obox('fire', (0, 0, 0), gira('z', 45), (0.180, 0.180, 0.180))
    k.obox('fire', (0, 0, 0), gira('x', 45), (0.172, 0.176, 0.176))
    for i in range(6):
        a = math.radians(60 * i + 15)
        c, s = math.cos(a), math.sin(a)
        L = (0.72, 0.50, 0.84, 0.46, 0.66, 0.54)[i]
        cravo(k, 'fire' if i % 2 == 0 else 'red', (0.150 * c, 0.150 * s, 0.10), (0.215 * c, 0.215 * s + 0.05, 0.10 + L), 0.092)
        # Línguas viradas para trás em volta do núcleo.
        cravo(k, 'red' if i % 2 == 0 else 'ochre', (0.185 * c, 0.185 * s, -0.06), (0.360 * c, 0.360 * s, 0.24), 0.060)
    cravo(k, 'fire', (0, 0, 0.14), (0, 0.08, 1.12), 0.120)
    for x, y, z, t in ((0.20, 0.14, 0.78, 0.036), (-0.17, 0.20, 0.92, 0.028), (0.05, -0.18, 0.70, 0.032)):
        k.obox('coal', (x, y, z), gira('y', 35), (t, t, t))


def martelo_julgamento(k):
    k.part = 'Martelo'
    k.aabb('steel', -0.30, 0.30, 0.08, 0.46, -0.19, 0.19)
    for s in (-1, 1):
        k.aabb('ouro', s * 0.29, s * 0.38, 0.045, 0.495, -0.225, 0.225)
        k.aabb('iron', s * 0.37, s * 0.47, 0.095, 0.445, -0.175, 0.175)
        k.aabb('ouro', s * 0.115, s * 0.165, 0.06, 0.48, -0.21, 0.21)
        # Cruz de luz nas duas faces e feixes que saem da cabeça.
        k.aabb('fire', -0.030, 0.030, 0.12, 0.42, s * 0.185, s * 0.222)
        k.aabb('fire', -0.095, 0.095, 0.25, 0.31, s * 0.185, s * 0.216)
        for i, (h, w) in enumerate(((0.30, 0.034), (0.22, 0.028))):
            k.beam3('pena', (s * 0.05, 0.50 + 0.05 * i, 0), (s * (0.20 + 0.10 * i), 0.58 + h * 0.9, 0), Z, 0.085, 0.030 + 0.012 * i)
        k.aabb('fire', s * 0.468, s * 0.492, 0.20, 0.34, -0.07, 0.07)
    gema(k, 'ouro', (0, 0.53, 0), 0.20, 0.06, 0.075)
    k.aabb('ouro', -0.075, 0.075, -0.02, 0.09, -0.075, 0.075)
    k.aabb('oak', -0.042, 0.042, -0.62, 0.0, -0.042, 0.042)
    for y in (-0.52, -0.38, -0.24):
        k.aabb('leather', -0.052, 0.052, y, y + 0.075, -0.052, 0.052)
    gema(k, 'ouro', (0, -0.66, 0), 0.080, 0.120, 0.085)


def pedra_trovao(k):
    k.part = 'Runa'
    # Pedra partida em dois blocos com o raio aceso na fenda.
    for s in (-1, 1):
        k.obox('steel', (s * 0.105, 0.012 * s, 0), gira('y', 8 * s), (0.075, 0.165, 0.165))
        k.obox('iron', (s * 0.125, 0.012 * s, 0), gira('x', 45), (0.070, 0.140, 0.140))
        k.aabb('runa', s * 0.188, s * 0.206, -0.085, 0.085, -0.020, 0.020)
        k.aabb('runa', s * 0.186, s * 0.203, -0.020, 0.020, -0.080, 0.080)
    k.aabb('runa', -0.036, 0.036, -0.150, 0.150, -0.150, 0.150)
    for g in (20, 140, 260):
        def P(r, y, d):
            a = math.radians(g + d)
            return (r * math.cos(a), y, r * math.sin(a))
        pts = [P(0.19, 0.13, 0), P(0.31, 0.02, 14), P(0.25, -0.05, 30), P(0.38, -0.19, 46)]
        for i in range(3):
            k.beam3('runa', pts[i], pts[i + 1], Y if i == 1 else Z, 0.040 - 0.008 * i, 0.036 - 0.008 * i)
    cravo(k, 'runa', (0, 0.14, 0), (0.05, 0.33, 0), 0.040)


def barril_incendiario(k):
    k.part = 'Barril'
    tronco(k, 'oak', (0, 0), -0.25, 0.0, 0.160, 0.205, 8)
    tronco(k, 'oak', (0, 0), 0.0, 0.25, 0.205, 0.160, 8)
    for y, r in ((-0.21, 0.186), (-0.075, 0.212), (0.075, 0.212), (0.21, 0.186)):
        tronco(k, 'iron', (0, 0), y - 0.024, y + 0.024, r, r, 8)
    # Frestas acesas, piche escorrido e a boca em chamas.
    for i in range(4):
        a = math.radians(90 * i)
        k.obox('fire', (0.192 * math.cos(a), 0, 0.192 * math.sin(a)), gira('y', -90 * i), (0.012, 0.044, 0.036))
        k.obox('coal', (0.150 * math.cos(a + 0.785), 0.265, 0.150 * math.sin(a + 0.785)), gira('y', 45 + 90 * i), (0.040, 0.036, 0.050))
    for x, z, h, r in ((0, 0, 0.36, 0.090), (0.085, 0.03, 0.23, 0.055), (-0.075, -0.04, 0.26, 0.055)):
        cravo(k, 'fire', (x, 0.24, z), (x * 1.5, 0.24 + h, z), r)
    for x, z in ((0.03, 0.095), (-0.03, -0.095)):
        cravo(k, 'red', (x, 0.24, z), (x * 2.5, 0.47, z * 1.5), 0.045)


def mangual_triplo(k):
    k.part = 'Bola'
    k.obox('iron', (0, 0, 0), gira('y', 22), (0.155, 0.155, 0.155))
    k.obox('iron', (0, 0, 0), gira('x', 45), (0.140, 0.142, 0.142))
    k.obox('fire', (0, 0, 0), gira('z', 45), (0.132, 0.132, 0.132))
    for i in range(8):
        a = math.radians(45 * i)
        e = 0.42 if i % 2 else -0.42
        d = (math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e))
        cravo(k, 'steel', tuple(0.150 * v for v in d), tuple(0.330 * v for v in d), 0.046)
    for s in (-1, 1):
        cravo(k, 'steel', (0, s * 0.15, 0), (0, s * 0.35, 0), 0.052)


def lanca_luz(k):
    k.part = 'Lanca'
    k.aabb('ouro', -0.028, 0.028, 0.52, 1.72, -0.028, 0.028)
    for g in (0, 90):
        A = gira('y', g)
        def P(u, y):
            return (u * A[0][0], y, u * A[0][2])
        n = A[2]
        base = [P(0, 0.0), P(0.120, 0.36), P(0, 0.56), P(-0.120, 0.36)]
        k.prism('fire', [tuple(p[i] - 0.013 * n[i] for i in range(3)) for p in base], tuple(0.026 * v for v in n))
    k.obox('ouro', (0, 0.55, 0), gira('y', 45), (0.062, 0.045, 0.062))
    for s in (-1, 1):
        for i, (dx, y1) in enumerate(((0.36, 0.98), (0.29, 0.84), (0.20, 0.72))):
            k.beam3('pena', (s * 0.05, 0.62 + 0.012 * i, 0.002 * i), (s * dx, y1, 0.002 * i), Z, 0.074, 0.030 - 0.007 * i)
    for y in (0.96, 1.36):
        k.aabb('brass', -0.040, 0.040, y, y + 0.055, -0.040, 0.040)
    gema(k, 'fire', (0, 1.78, 0), 0.170, 0.080, 0.070)


def corvo_revoada(k):
    k.part = 'Corpo'
    k.aabb('navy', -0.075, 0.075, -0.070, 0.065, -0.17, 0.16)
    k.aabb('void', -0.062, 0.062, 0.010, 0.128, -0.28, -0.155)
    # Máscara de osso com bico comprido e olhos acesos.
    k.aabb('gut', -0.066, 0.066, 0.052, 0.134, -0.300, -0.200)
    cravo(k, 'gut', (0, 0.070, -0.295), (0, 0.035, -0.480), 0.036)
    for s in (-1, 1):
        k.aabb('magia', s * 0.060, s * 0.075, 0.078, 0.112, -0.282, -0.240)
        cravo(k, 'iron', (s * 0.035, -0.060, 0.02), (s * 0.045, -0.165, -0.05), 0.018)
    for x, g in ((-0.060, -10), (0.0, 0), (0.060, 10)):
        k.obox('void' if x else 'navy', (x * 1.2, -0.012 + 0.004 * (x != 0), 0.275), gira('y', g), (0.034, 0.010, 0.140))
    for x, y in ((-0.05, 0.03), (0.05, -0.03)):
        cravo(k, 'magia', (x, y, 0.15), (x * 2.2, y + 0.02, 0.50), 0.020)
    for nome, s in (('AsaL', 1), ('AsaR', -1)):
        k.part = nome
        k.aabb('navy', s * 0.070, s * 0.270, 0.008, 0.044, -0.115, 0.085)
        k.aabb('void', s * 0.265, s * 0.420, 0.012, 0.040, -0.090, 0.060)
        for i in range(4):
            x = 0.115 + 0.095 * i
            k.obox('void' if i % 2 else 'navy', (s * x, 0.004 + 0.003 * (i % 2), 0.150 + 0.018 * i), gira('y', s * 9 * i), (0.040, 0.009, 0.105))
        cravo(k, 'gut', (s * 0.410, 0.026, -0.060), (s * 0.520, 0.026, 0.02), 0.022)


def frasco_praga(k):
    k.part = 'Frasco'
    tronco(k, 'veneno', (0, 0), -0.190, -0.06, 0.110, 0.180, 8)
    tronco(k, 'veneno', (0, 0), -0.06, 0.095, 0.180, 0.085, 8)
    tronco(k, 'iron', (0, 0), -0.222, -0.176, 0.140, 0.125, 8)
    tronco(k, 'steel', (0, 0), 0.085, 0.190, 0.062, 0.062, 8)
    tronco(k, 'leather', (0, 0), 0.105, 0.140, 0.078, 0.078, 8)
    tronco(k, 'oak', (0, 0), 0.186, 0.250, 0.048, 0.056, 6)
    # Grade de ferro com espinhos e um crânio em cada lado da frente.
    for i in range(4):
        a = math.radians(45 + 90 * i)
        c, s = math.cos(a), math.sin(a)
        k.beam3('iron', (0.135 * c, -0.20, 0.135 * s), (0.192 * c, -0.06, 0.192 * s), (-s, 0, c), 0.030, 0.034)
        k.beam3('iron', (0.192 * c, -0.06, 0.192 * s), (0.080 * c, 0.115, 0.080 * s), (-s, 0, c), 0.030, 0.034)
        cravo(k, 'steel', (0.195 * c, -0.06, 0.195 * s), (0.290 * c, -0.04, 0.290 * s), 0.028)
    cranio(k, (0, -0.045, 0.150), 0.066, None)
    k.obox('gut', (0, -0.045, -0.172), gira('z', 45), (0.046, 0.046, 0.014))
    for x, y, z, t in ((0.12, 0.23, 0.04, 0.030), (-0.10, 0.30, -0.03, 0.022), (0.04, 0.36, 0.02, 0.018)):
        k.obox('veneno', (x, y, z), gira('y', 30), (t, t, t))


PECAS = dict(portal_maldito=portal_maldito, estandarte_desafio=estandarte_desafio, bola_fogo=bola_fogo, martelo_julgamento=martelo_julgamento,
             pedra_trovao=pedra_trovao, barril_incendiario=barril_incendiario, mangual_triplo=mangual_triplo, lanca_luz=lanca_luz,
             corvo_revoada=corvo_revoada, frasco_praga=frasco_praga)


def build(asset: str):
    k = Kit(asset, 9995)
    PECAS[asset.replace('prop_run_', '')[:-3]](k)
    return k.b
