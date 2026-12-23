"""Magias, alma de experiência, posto de arqueiro e pedaços 3D dos efeitos da run (22/12/2026).

Metros, 32 px/m. Magias centradas na origem, frente +Z (vêm contra o herói) e rastro em -Z.
Alma, estilhaço, poeira: centrados. Cristal de gelo e raio: base em Y = 0. Posto: base no chão, frente +Z
(lado da pista), montado por cima do muro, piso a 3,80 m; o arqueiro fica em (0; 3,83; -0,20).
"""
from __future__ import annotations

import math

from mr_lib.muralha import Kit
from mr_lib.run_cargas import tronco
from mr_lib.run_elites import cravo
from mr_lib.run_props import gira, X, Y, Z

E = (X, Y, Z)


def gema(k, mat, c, alto, baixo, r, n=4, giro=0.0):
    x, y, z = c
    v = [(x, y + alto, z), (x, y - baixo, z)] + [(x + r * math.cos(math.radians(giro + 360 * i / n)), y, z + r * math.sin(math.radians(giro + 360 * i / n))) for i in range(n)]
    k.solid(mat, v, [f for i in range(n) for f in ((0, 2 + i, 2 + (i + 1) % n), (1, 2 + (i + 1) % n, 2 + i))])


def caveira_culto(k):
    k.part = 'Caveira'
    k.aabb('gut', -0.130, 0.130, -0.030, 0.150, -0.130, 0.110)
    k.aabb('gut', -0.105, 0.105, 0.140, 0.180, -0.105, 0.080)
    k.aabb('gut', -0.085, 0.085, -0.095, -0.020, -0.040, 0.118)
    # Mandíbula aberta: grita enquanto voa.
    k.obox('gut', (0, -0.128, 0.034), gira('x', -14), (0.075, 0.022, 0.075))
    for s in (-1, 1):
        k.aabb('void', s * 0.028, s * 0.100, 0.012, 0.082, 0.100, 0.116)
        k.aabb('magia', s * 0.042, s * 0.086, 0.024, 0.068, 0.108, 0.124)
        k.beam3('gut', (s * 0.115, 0.120, -0.02), (s * 0.205, 0.165, -0.06), Z, 0.050, 0.050)
        cravo(k, 'gut', (s * 0.200, 0.160, -0.058), (s * 0.235, 0.285, -0.12), 0.022)
    k.aabb('void', -0.014, 0.014, -0.022, 0.008, 0.106, 0.120)
    for x in (-0.054, -0.018, 0.018, 0.054):
        k.aabb('void', x - 0.005, x + 0.005, -0.094, -0.060, 0.112, 0.124)
    # Rastro: véu escuro comprido com duas línguas acesas por dentro.
    for x, y, c, r in ((0.0, 0.07, 0.46, 0.105), (-0.085, 0.01, 0.34, 0.070), (0.090, 0.03, 0.38, 0.070)):
        cravo(k, 'navy', (x, y, -0.10), (x * 1.6, y + 0.07, -0.10 - c), r)
    for x, y, c in ((-0.035, 0.135, 0.26), (0.045, -0.015, 0.22)):
        cravo(k, 'magia', (x, y, -0.12), (x * 1.8, y + 0.06, -0.12 - c), 0.030)


def orbe_xama(k):
    k.part = 'Orbe'
    gema(k, 'veneno', (0, 0, 0), 0.135, 0.135, 0.135, 6)
    k.obox('veneno', (0, 0, 0), gira('y', 30), (0.082, 0.082, 0.082))
    # Garras de osso e aro de couro com penas, como o cajado do xamã.
    for i in range(3):
        a = 120 * i + 90
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.beam3('gut', (0.150 * c, 0.150 * s, -0.115), (0.185 * c, 0.185 * s, 0.020), (-s, c, 0), 0.040, 0.036)
        cravo(k, 'gut', (0.184 * c, 0.184 * s, 0.012), (0.075 * c, 0.075 * s, 0.170), 0.018)
        k.beam3('leather', (0.02 * c, 0.02 * s, -0.128), (0.165 * c, 0.165 * s, -0.112), (-s, c, 0), 0.034, 0.044)
        for d, mat, L in ((-16, 'red', 0.20), (14, 'ochre', 0.26)):
            u, w = math.cos(math.radians(a + d)), math.sin(math.radians(a + d))
            k.beam3(mat, (0.13 * u, 0.13 * w, -0.13), (0.19 * u, 0.19 * w, -0.13 - L), (-w, u, 0), 0.050, 0.010)
    for z, r in ((-0.22, 0.042), (-0.33, 0.030), (-0.42, 0.020)):
        gema(k, 'veneno', (0.02 * (-1) ** int(z * 100), 0.01, z), r * 1.4, r * 1.4, r)


def alma_xp(k):
    # Chama com miolo: 24 triângulos, porque muitas aparecem juntas.
    k.part = 'Alma'
    gema(k, 'runa', (0, -0.025, 0), 0.150, 0.075, 0.066)
    cravo(k, 'runa', (0.030, 0.0, 0.0), (0.078, 0.095, 0.012), 0.024)
    cravo(k, 'runa', (-0.030, -0.01, 0.0), (-0.074, 0.070, -0.012), 0.022)


def estilhaco(k):
    k.part = 'Pedra'
    v = [(-0.085, -0.050, -0.060), (0.075, -0.062, -0.050), (0.060, -0.048, 0.072), (-0.062, -0.040, 0.066), (-0.040, 0.066, -0.030), (0.046, 0.054, 0.022)]
    k.solid('coal', v, [(0, 1, 2, 3), (0, 1, 5), (0, 5, 4), (1, 2, 5), (2, 3, 5), (3, 4, 5), (3, 0, 4)])
    for c, g in (((0.022, 0.034, 0.030), 25), ((-0.040, 0.010, -0.034), 70)):
        k.obox('fire', c, gira('y', g), (0.024, 0.020, 0.018))


def cristal_gelo(k):
    # Coroa de pontas que nasce do chão: seis inclinadas para fora e uma no centro.
    k.part = 'Gelo'
    cravo(k, 'runa', (0, 0, 0), (0.04, 0.86, 0.02), 0.115)
    for i, (h, r) in enumerate(((0.58, 0.085), (0.40, 0.070), (0.66, 0.090), (0.36, 0.064), (0.52, 0.080), (0.44, 0.070))):
        a = math.radians(60 * i + 12)
        c, s = math.cos(a), math.sin(a)
        cravo(k, 'vidro' if i % 2 else 'runa', (0.21 * c, 0, 0.21 * s), (0.42 * c, h, 0.42 * s), r)


def raio(k):
    # Ziguezague de 3,2 m com dois galhos; largo nos dois eixos para ler de qualquer lado.
    k.part = 'Raio'
    p = [(0.0, 0.0), (0.16, 0.52), (-0.09, 0.80), (0.15, 1.44), (-0.12, 1.78), (0.10, 2.48), (-0.04, 3.20)]
    for i in range(len(p) - 1):
        L = 0.050 + 0.012 * i
        k.beam3('runa', (p[i][0], p[i][1], 0.03 * (-1) ** i), (p[i + 1][0], p[i + 1][1], 0.03 * (-1) ** (i + 1)), Z, L, L)
    for a, m, b, w in (((0.14, 1.42), (0.38, 1.20), (0.44, 0.90), 0.034), ((-0.10, 1.80), (-0.36, 1.62), (-0.40, 1.30), 0.034)):
        k.beam3('runa', (*a, 0), (*m, 0.05), Z, w, w)
        k.beam3('runa', (*m, 0.05), (*b, 0.02), Z, w * 0.7, w * 0.7)
    for i in range(5):
        a = math.radians(72 * i + 10)
        cravo(k, 'runa', (0.03 * math.cos(a), 0.02, 0.03 * math.sin(a)), (0.34 * math.cos(a), 0.10, 0.34 * math.sin(a)), 0.026)


def poeira(k):
    k.part = 'Poeira'
    for c, r, g in (((0, 0, 0), 0.150, 15), ((0.150, -0.035, 0.040), 0.105, 40), ((-0.140, -0.030, -0.030), 0.115, 65), ((0.025, 0.095, -0.060), 0.095, 30)):
        x, y, z = c
        for a, b, r0, r1 in ((-0.72, -0.05, 0.55, 1.0), (-0.06, 0.45, 1.0, 0.86), (0.44, 0.85, 0.84, 0.42)):
            tronco(k, 'paper', (x, z), y + r * a, y + r * b, r * r0, r * r1, 6, g)


def posto_arqueiro(k):
    k.part = 'Posto'
    PISO = 3.80  # o muro da run chega a 3,7 m
    # Pés com esquadros, travessas em X e calços de pedra.
    for sx in (-1, 1):
        for z, topo in ((0.50, 4.620), (-0.90, 5.620)):
            k.aabb('oak', sx * 0.93 - 0.075, sx * 0.93 + 0.075, 0.0, topo + (0.0 if z > 0 else 0.03 * sx), z - 0.075, z + 0.075)
            k.obox('trim', (sx * 0.93, 0.09, z), gira('y', 12 * sx), (0.170, 0.100, 0.170))
            k.aabb('iron', sx * 0.93 - 0.088, sx * 0.93 + 0.088, PISO - 0.30, PISO - 0.22, z - 0.088, z + 0.088)
        k.beam3('oak', (sx * 1.02, 0.55, 0.46), (sx * 1.02, 3.350, -0.86), X, 0.090, 0.050)
        k.beam3('oak', (sx * 0.84, 0.60, -0.86), (sx * 0.84, 4.400, 0.46), X, 0.090, 0.050)
    k.beam3('oak', (-0.90, 1.75, 0.585), (0.90, 3.35, 0.585), Z, 0.095, 0.050)
    k.beam3('oak', (-0.90, 3.35, 0.635), (0.90, 1.75, 0.635), Z, 0.095, 0.050)
    k.obox('iron', (0, 2.55, 0.672), gira('z', 45), (0.075, 0.075, 0.018))
    # Piso de tábuas desencontradas sobre duas vigas.
    for z in (0.44, -0.84):
        k.aabb('oak', -1.14, 1.14, PISO - 0.20, PISO - 0.07, z - 0.065, z + 0.065)
    for i in range(8):
        x = -0.945 + 0.27 * i
        k.aabb('plank', x - 0.125, x + 0.125, PISO - 0.07, PISO + 0.012 * (i % 2), -1.04 - 0.05 * (i % 3), 0.70 + 0.045 * (i % 2))
    # Parapeito da frente: tábuas em pé com pontas e uma falha no meio, por onde ele atira.
    for i in range(9):
        x = -0.88 + 0.22 * i
        h = (0.70, 0.78, 0.66, 0.50, 0.44, 0.50, 0.72, 0.64, 0.76)[i]
        k.prism('plank' if i % 2 else 'oak', [(x - 0.095, PISO - 0.16, 0.592 + 0.006 * (i % 2)), (x + 0.095, PISO - 0.16, 0.592 + 0.006 * (i % 2)), (x + 0.095, PISO + h - 0.09, 0.592 + 0.006 * (i % 2)),
                                             (x, PISO + h, 0.592 + 0.006 * (i % 2)), (x - 0.095, PISO + h - 0.09, 0.592 + 0.006 * (i % 2))], (0, 0, 0.055))
    k.aabb('iron', -1.00, 1.00, PISO + 0.20, PISO + 0.265, 0.655, 0.682)
    for sx in (-1, 1):
        k.aabb('oak', sx * 0.93 - 0.045, sx * 0.93 + 0.045, PISO + 0.44, PISO + 0.53, -0.84, 0.44)
        k.aabb('plank', sx * 0.93 - 0.022, sx * 0.93 + 0.022, PISO + 0.12, PISO + 0.32, -0.83, 0.43)
    # Cobertura de pano rasgado, caída para a frente, em cinco tiras.
    k.aabb('oak', -1.10, 1.10, 5.500, 5.590, -0.86, -0.78)
    for sx in (-1, 1):
        k.beam3('oak', (sx * 0.93, 5.560, -0.88), (sx * 0.93, 5.220, 0.62), X, 0.070, 0.060)
        k.beam3('oak', (sx * 0.93, 4.580, 0.50), (sx * 0.93, 5.270, 0.44), X, 0.070, 0.070)
    for i in range(5):
        x = -0.88 + 0.44 * i
        k.beam3('red' if i % 2 == 0 else 'ochre', (x, 5.640 + 0.006 * (i % 2), -0.95), (x, 5.272 + 0.006 * (i % 2), 0.68), X, 0.030, 0.430)
        fim = (0.24, 0.34, 0.18, 0.30, 0.22)[i]
        k.aabb('red' if i % 2 == 0 else 'ochre', x - 0.212, x + 0.212, 5.290 - fim, 5.285, 0.672 + 0.008 * (i % 2), 0.696 + 0.008 * (i % 2))
    # Escada atrás, aljava de flechas, lanterna e caveira de aviso.
    for sx in (-1, 1):
        k.beam3('oak', (sx * 0.24, 0.0, -1.56), (sx * 0.24, PISO + 0.30, -1.13), X, 0.060, 0.055)
    for i in range(11):
        t = (i + 0.8) / 11.6
        k.aabb('plank', -0.29, 0.29, 4.1 * t - 0.026, 4.1 * t + 0.026, -1.56 + 0.43 * t - 0.030, -1.56 + 0.43 * t + 0.030)
    k.aabb('leather', 0.60, 0.78, PISO + 0.02, PISO + 0.44, 0.34, 0.50)
    for x, z in ((0.64, 0.38), (0.72, 0.40), (0.68, 0.46)):
        k.aabb('oak', x - 0.012, x + 0.012, PISO + 0.40, PISO + 0.66, z - 0.012, z + 0.012)
        k.aabb('pena', x - 0.030, x + 0.030, PISO + 0.58, PISO + 0.68, z - 0.006, z + 0.006)
    k.beam3('iron', (-0.93, 4.500, 0.56), (-0.93, 4.560, 0.90), X, 0.034, 0.034)
    k.aabb('iron', -0.948, -0.912, 4.400, 4.550, 0.862, 0.892)
    k.aabb('iron', -1.020, -0.840, 4.355, 4.400, 0.787, 0.967)
    k.aabb('fire', -0.985, -0.875, 4.175, 4.355, 0.822, 0.932)
    k.aabb('iron', -1.020, -0.840, 4.135, 4.178, 0.787, 0.967)
    k.aabb('gut', -0.095, 0.095, PISO - 0.02, PISO + 0.15, 0.690, 0.790)
    k.aabb('gut', -0.060, 0.060, PISO - 0.09, PISO, 0.690, 0.775)
    for s in (-1, 1):
        k.aabb('void', s * 0.022, s * 0.070, PISO + 0.035, PISO + 0.090, 0.780, 0.797)


PECAS = dict(caveira_culto=caveira_culto, orbe_xama=orbe_xama, alma_xp=alma_xp, estilhaco=estilhaco, cristal_gelo=cristal_gelo,
             raio=raio, poeira=poeira, posto_arqueiro=posto_arqueiro)


def build(asset: str):
    k = Kit(asset, 9990)
    PECAS[asset.replace('prop_run_', '')[:-3]](k)
    return k.b
