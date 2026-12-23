"""Peças que transformam um inimigo comum em elite na run piloto (22/12/2026).

Metros, frente +Z. Menos o totem, cada peça está nas coordenadas do corpo do inimigo de
inimigos_3d.py: no Godot ela entra como filha de <Junta>_content com escala 16 e sem deslocamento.

  armadura_javali  Body     placas em faixas, crista de cravos e saia vermelha
  fronte_javali    Head     placa de testa com chifre de ferro
  estandarte       Body     mastro nas costas do Capitão escudeiro
  mascara_piche    Head     máscara com filtros, visor aceso e chaminé do Mestre do piche
  marreta          Wrist_R  cabeça de ferro que engloba a clava do Brutamonte cobrador
  totem            solto    centrado na origem, 0,74 m; o jogo usa em escala 2,2
"""
from __future__ import annotations

import math

from mr_lib.muralha import Kit
from mr_lib.run_props import gira, X, Y, Z


def cravo(k, mat, base, ponta, r):
    """Cravo de base quadrada: pirâmide de `base` até `ponta`."""
    d = [b - a for a, b in zip(base, ponta)]
    n = math.sqrt(sum(v * v for v in d))
    d = [v / n for v in d]
    ref = (0, 0, 1) if abs(d[2]) < 0.8 else (1, 0, 0)
    u = (d[1] * ref[2] - d[2] * ref[1], d[2] * ref[0] - d[0] * ref[2], d[0] * ref[1] - d[1] * ref[0])
    m = math.sqrt(sum(v * v for v in u))
    u = [v / m for v in u]
    w = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
    v = [tuple(base[i] + r * (a * u[i] + b * w[i]) for i in range(3)) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    k.solid(mat, v + [tuple(ponta)], [(0, 1, 2, 3), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])


def chapa(k, mat, a, b, z0, z1, e):
    """Chapa entre dois pontos do plano XY, de z0 a z1, com espessura e."""
    k.beam3(mat, (a[0], a[1], (z0 + z1) / 2), (b[0], b[1], (z0 + z1) / 2), Z, e, z1 - z0)


def armadura_javali(k):
    k.part = 'Armadura'
    # Três faixas sobrepostas da garupa à cernelha: cada uma desce em dois lances por lado.
    for i, (z0, z1, topo, larg) in enumerate(((-0.70, -0.42, 0.99, 0.34), (-0.45, -0.15, 1.05, 0.40), (-0.18, 0.14, 1.11, 0.43))):
        for s in (-1, 1):
            p = [(s * 0.05, topo + 0.03), (s * larg * 0.80, topo - 0.05), (s * (larg + 0.03), topo - 0.24), (s * (larg + 0.01), topo - 0.44)]
            for j in range(3):
                chapa(k, 'iron' if (i + j) % 2 else 'steel', p[j], p[j + 1], z0 + 0.012 * j, z1 - 0.012 * j, 0.045)
            k.aabb('brass', s * (larg + 0.045), s * (larg + 0.065), topo - 0.29, topo - 0.25, (z0 + z1) / 2 - 0.02, (z0 + z1) / 2 + 0.02)
            # Saia de pano rasgada por baixo da chapa.
            for n in range(2):
                zc = z0 + (z1 - z0) * (0.27 + 0.46 * n)
                k.aabb('red', s * (larg - 0.038 + 0.004 * n), s * (larg - 0.013 + 0.004 * n), topo - 0.597 + 0.047 * ((i + n) % 2) + 0.005 * i, topo - 0.375 - 0.007 * n, zc - 0.047, zc + 0.043)
        k.aabb('brass', -0.06, 0.06, topo + 0.01, topo + 0.06, z0 + 0.02, z1 - 0.02)
        cravo(k, 'steel', (0, topo + 0.05, (z0 + z1) / 2), (0, topo + 0.24, (z0 + z1) / 2 - 0.09), 0.042)
    # Espaldeiras com cravos: é o que o jogador vê quando ele vem de frente.
    for s in (-1, 1):
        k.obox('steel', (s * 0.41, 0.90, 0.30), gira('z', s * -20), (0.045, 0.20, 0.17))
        k.obox('iron', (s * 0.44, 0.74, 0.30), gira('z', s * -8), (0.030, 0.10, 0.14))
        for y, z in ((0.99, 0.22), (0.99, 0.38), (0.83, 0.30)):
            cravo(k, 'gut', (s * 0.44, y, z), (s * 0.64, y + 0.07, z + 0.05), 0.036)


def fronte_javali(k):
    k.part = 'Fronte'
    # A testa desce para o focinho: a placa acompanha essa inclinação em dois lances.
    k.obox('steel', (0, 1.005, 0.62), gira('x', 20), (0.165, 0.030, 0.17))
    k.obox('iron', (0, 0.885, 0.87), gira('x', 32), (0.115, 0.028, 0.15))
    k.obox('brass', (0, 1.035, 0.62), gira('x', 20), (0.030, 0.030, 0.165))
    k.obox('brass', (0, 0.905, 0.87), gira('x', 32), (0.024, 0.030, 0.145))
    cravo(k, 'steel', (0, 1.02, 0.70), (0, 1.34, 0.98), 0.060)
    for s in (-1, 1):
        k.obox('iron', (s * 0.235, 0.86, 0.56), gira('z', s * -10), (0.026, 0.13, 0.12))
        cravo(k, 'gut', (s * 0.25, 0.90, 0.56), (s * 0.44, 1.02, 0.62), 0.034)


def estandarte(k):
    k.part = 'Estandarte'
    zc = -0.30
    k.aabb('oak', -0.026, 0.026, 0.72, 2.80, zc - 0.026, zc + 0.026)
    for y in (0.86, 1.24):
        k.aabb('leather', -0.16, 0.16, y - 0.03, y + 0.03, zc - 0.045, zc + 0.075)
        k.aabb('brass', -0.045, 0.045, y - 0.045, y + 0.045, zc - 0.060, zc - 0.040)
    k.aabb('oak', -0.43, 0.43, 2.60, 2.645, zc + 0.026, zc + 0.070)
    for s in (-1, 1):
        k.aabb('brass', s * 0.43, s * 0.475, 2.585, 2.66, zc + 0.012, zc + 0.084)
    # Pano em cinco tiras de comprimento diferente, com leve ondulação em Z e barra dourada.
    for i, fim in enumerate((1.98, 1.86, 1.78, 1.88, 1.96)):
        x = -0.32 + 0.16 * i
        dz = zc + 0.048 + (0.014 if i % 2 else 0.0)
        k.aabb('red', x - 0.08, x + 0.08, fim + 0.07, 2.63, dz - 0.012, dz + 0.012)
        k.aabb('ouro', x - 0.08, x + 0.08, fim, fim + 0.07, dz - 0.014, dz + 0.014)
        k.aabb('leather', x - 0.03, x + 0.03, 2.58, 2.665, zc + 0.018, zc + 0.080)
    # Brasão dos dois lados: caveira de presas sobre machados cruzados.
    for s, z in ((1, zc + 0.082), (-1, zc + 0.024)):
        for g in (-1, 1):
            k.obox('steel', (0, 2.27, z), gira('z', g * 42), (0.020, 0.24, 0.007))
        w = z + s * 0.012
        k.aabb('gut', -0.115, 0.115, 2.24, 2.42, w - 0.012, w + 0.012)
        k.aabb('gut', -0.070, 0.070, 2.15, 2.25, w - 0.010, w + 0.010)
        for g in (-1, 1):
            k.aabb('void', g * 0.030, g * 0.082, 2.29, 2.345, w - 0.016, w + 0.016)
            k.aabb('gut', g * 0.085, g * 0.120, 2.13, 2.25, w - 0.014, w + 0.014)
    cravo(k, 'steel', (0, 2.80, zc), (0, 3.02, zc), 0.050)
    k.aabb('brass', -0.045, 0.045, 2.77, 2.82, zc - 0.045, zc + 0.045)


def mascara_piche(k):
    k.part = 'Mascara'
    # Capuz de couro justo, aberto na frente.
    k.aabb('leather', -0.215, 0.215, 1.135, 1.215, -0.17, 0.215)
    k.aabb('leather', -0.205, 0.205, 0.80, 1.15, -0.175, -0.135)
    # Focinheira de ferro que cobre nariz e boca.
    k.aabb('iron', -0.170, 0.170, 0.745, 0.945, 0.150, 0.325)
    # Bico que guarda o nariz e testeira que cobre os óculos levantados do goblin comum.
    k.prism('iron', [(-0.062, 0.93, 0.20), (0.062, 0.93, 0.20), (0.040, 0.93, 0.405), (-0.040, 0.93, 0.405)], (0, 0.085, 0))
    k.aabb('leather', -0.208, 0.208, 1.092, 1.180, 0.130, 0.300)
    for x in (-0.150, 0.0, 0.150):
        k.aabb('brass', x - 0.017, x + 0.017, 1.120, 1.154, 0.290, 0.312)
    k.prism('steel', [(-0.105, 0.770, 0.325), (0.105, 0.770, 0.325), (0.075, 0.945, 0.325), (-0.075, 0.945, 0.325)], (0, 0, 0.085))
    for y in (0.805, 0.850, 0.895):
        k.aabb('void', -0.058, 0.058, y - 0.011, y + 0.011, 0.400, 0.418)
    # Filtros: latas de latão voltadas para fora, com tela escura.
    for s in (-1, 1):
        e = gira('y', s * 48)
        c = (s * 0.215, 0.825, 0.330)
        d = (s * math.sin(math.radians(48)), 0, math.cos(math.radians(48)))
        k.obox('brass', c, e, (0.075, 0.075, 0.075))
        k.obox('iron', tuple(c[i] + d[i] * 0.070 for i in range(3)), e, (0.088, 0.088, 0.020))
        k.obox('void', tuple(c[i] + d[i] * 0.090 for i in range(3)), e, (0.058, 0.058, 0.010))
        # Visor redondo aceso sobre os olhos.
        for g, mat, r, z in ((0, 'brass', 0.070, 0.246), (45, 'brass', 0.070, 0.244), (0, 'fire', 0.048, 0.270)):
            k.obox(mat, (s * 0.095, 1.030, z), gira('z', g), (r, r, 0.022))
    k.aabb('leather', -0.212, 0.212, 1.005, 1.055, -0.165, 0.205)
    # Chaminé torta: solta a fumaça do piche e muda a silhueta de longe.
    k.obox('iron', (0.11, 1.270, -0.05), gira('z', -10), (0.045, 0.085, 0.045))
    k.obox('iron', (0.15, 1.400, -0.05), gira('z', -24), (0.040, 0.075, 0.040))
    k.obox('brass', (0.178, 1.468, -0.05), gira('z', -24), (0.055, 0.018, 0.055))
    k.obox('fire', (0.184, 1.484, -0.05), gira('z', -24), (0.030, 0.012, 0.030))


def marreta(k):
    k.part = 'Marreta'
    x, y = -0.475, MAO_Y
    k.aabb('iron', x - 0.235, x + 0.235, y - 0.30, y + 0.30, 0.60, 1.135)
    k.obox('iron', (x, y, 0.868), gira('y', 45), (0.215, 0.285, 0.215))
    for s in (-1, 1):
        k.aabb('steel', x - 0.285, x + 0.285, y + s * 0.30, y + s * 0.44, 0.55, 1.185)
        k.aabb('brass', x - 0.250, x + 0.250, y + s * 0.235, y + s * 0.285, 0.585, 1.150)
        for a in (-1, 1):
            for b in (-1, 1):
                cravo(k, 'steel', (x + a * 0.16, y + s * 0.44, 0.868 + b * 0.18), (x + a * 0.16, y + s * 0.53, 0.868 + b * 0.18), 0.050)
    # Marca do pedágio na ponta: moeda dourada com furo.
    k.obox('ouro', (x, y, 1.145), X_Y_Z, (0.125, 0.125, 0.020))
    k.obox('ouro', (x, y, 1.143), gira('z', 45), (0.125, 0.125, 0.020))
    k.aabb('void', x - 0.045, x + 0.045, y - 0.045, y + 0.045, 1.150, 1.176)
    # Colar que prende a cabeça ao cabo.
    k.aabb('steel', x - 0.120, x + 0.120, y - 0.120, y + 0.120, 0.50, 0.61)
    k.aabb('leather', x - 0.105, x + 0.105, y - 0.105, y + 0.105, 0.36, 0.42)


X_Y_Z = (X, Y, Z)
MAO_Y = 0.59


def totem(k):
    k.part = 'Totem'
    # Pedra de baixo, tronco entalhado, crânio de chifres e cristal.
    k.obox('trim', (0, -0.325, 0), gira('y', 45), (0.120, 0.045, 0.120))
    k.aabb('trim', -0.135, 0.135, -0.29, -0.23, -0.135, 0.135)
    k.aabb('oak', -0.095, 0.095, -0.23, 0.04, -0.095, 0.095)
    k.obox('oak', (0, -0.095, 0), gira('y', 45), (0.090, 0.130, 0.090))
    for y in (-0.175, -0.010):
        k.aabb('leather', -0.108, 0.108, y - 0.016, y + 0.016, -0.108, 0.108)
    for s in (-1, 1):
        for a, b in (((s * 0.100, -0.135, 0), (0.008, 0.012, 0.045)), ((s * 0.100, -0.090, 0), (0.008, 0.034, 0.012))):
            k.obox('magia', a, X_Y_Z, b)
            k.obox('magia', (a[2], a[1], a[0]), X_Y_Z, (b[2], b[1], b[0]))
    # Crânio nas duas faces, porque o totem gira.
    k.aabb('gut', -0.105, 0.105, 0.045, 0.200, -0.105, 0.105)
    k.aabb('gut', -0.070, 0.070, 0.000, 0.060, -0.118, 0.118)
    for z in (-1, 1):
        for s in (-1, 1):
            k.aabb('magia', s * 0.025, s * 0.075, 0.095, 0.145, z * 0.100, z * 0.112)
        k.aabb('void', -0.012, 0.012, 0.060, 0.088, z * 0.100, z * 0.113)
        for t in (-0.042, 0.0, 0.042):
            k.aabb('void', t - 0.006, t + 0.006, 0.006, 0.040, z * 0.112, z * 0.122)
    for s in (-1, 1):
        k.beam3('gut', (s * 0.095, 0.155, 0), (s * 0.185, 0.195, 0), Z, 0.052, 0.052)
        k.beam3('gut', (s * 0.175, 0.180, 0), (s * 0.215, 0.290, 0), Z, 0.040, 0.040)
        cravo(k, 'gut', (s * 0.213, 0.282, 0), (s * 0.195, 0.365, 0), 0.016)
    v = [(0, 0.400, 0), (0, 0.185, 0)] + [(0.062 * math.cos(math.radians(90 * i)), 0.270, 0.062 * math.sin(math.radians(90 * i))) for i in range(4)]
    k.solid('magia', v, [f for i in range(4) for f in ((0, 2 + i, 2 + (i + 1) % 4), (1, 2 + (i + 1) % 4, 2 + i))])


PECAS = dict(armadura_javali=armadura_javali, fronte_javali=fronte_javali, estandarte=estandarte,
             mascara_piche=mascara_piche, marreta=marreta, totem=totem)


def build(asset: str):
    k = Kit(asset, 9950)
    PECAS[asset.replace('prop_run_', '')[:-3]](k)
    return k.b
