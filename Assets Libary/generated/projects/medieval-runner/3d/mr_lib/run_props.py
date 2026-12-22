"""Peças da run de Stonepass (22/12/2026): baús, drops da pista e projéteis das armas da run.

Kit de sólidos da muralha, medidas em metros, 32 px/m. Baús e drops com a base em Y = 0; projéteis
centrados na origem, ponta para -Z (lado para onde o herói atira), menos a flecha inimiga (+Z).
A parte do nome depois do número (Tampa, AsaL, AsaR) é o que o Godot anima (peca_run.gd).
Materiais acesos no Godot: magia, runa, veneno e fire.
"""
from __future__ import annotations

import math

from mr_lib.muralha import Kit

X, Y, Z = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)


def gira(eixo, graus):
    a = math.radians(graus)
    c, s = math.cos(a), math.sin(a)
    if eixo == 'y':
        return ((c, 0, -s), Y, (s, 0, c))
    if eixo == 'x':
        return (X, (0, c, s), (0, -s, c))
    return ((c, s, 0), (-s, c, 0), Z)


def bau(k, madeira, cinta, fecho):
    k.part = 'Corpo'
    k.aabb(madeira, -0.44, 0.44, 0.04, 0.42, -0.28, 0.28)
    for x in (-0.33, 0.0, 0.33):
        k.aabb(cinta, x - 0.045, x + 0.045, 0.02, 0.43, -0.30, 0.30)
    k.aabb(cinta, -0.46, 0.46, 0.0, 0.06, -0.295, 0.295)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.aabb(cinta, sx * 0.40, sx * 0.47, 0.0, 0.40, sz * 0.24, sz * 0.31)
    k.aabb('fire', -0.38, 0.38, 0.425, 0.44, -0.22, 0.22)
    # Tampa abaulada em três tábuas, dobradiça atrás (z = -0,28, y = 0,44).
    k.part = 'Tampa'
    k.aabb(madeira, -0.45, 0.45, 0.45, 0.56, -0.29, 0.29)
    k.aabb(madeira, -0.445, 0.445, 0.56, 0.65, -0.21, 0.21)
    k.aabb(madeira, -0.44, 0.44, 0.65, 0.70, -0.11, 0.11)
    for x in (-0.33, 0.33):
        k.aabb(cinta, x - 0.05, x + 0.05, 0.445, 0.58, -0.31, 0.31)
        k.aabb(cinta, x - 0.05, x + 0.05, 0.58, 0.67, -0.23, 0.23)
        k.aabb(cinta, x - 0.05, x + 0.05, 0.67, 0.72, -0.13, 0.13)
    k.aabb(fecho, -0.08, 0.08, 0.34, 0.54, 0.29, 0.34)
    k.aabb('void', -0.02, 0.02, 0.39, 0.46, 0.335, 0.345)


def bau_madeira(k):
    bau(k, 'oak', 'iron', 'brass')


def bau_dourado(k):
    bau(k, 'ouro', 'brass', 'red')
    k.part = 'Tampa'
    k.obox('runa', (0.0, 0.73, 0.0), gira('y', 45), (0.055, 0.05, 0.055))


def moedas(k):
    k.part = 'Moedas'
    for i, (x, z, n) in enumerate(((0.0, 0.0, 5), (0.17, 0.06, 3), (-0.15, 0.09, 2), (0.03, -0.16, 3), (-0.12, -0.11, 1))):
        for j in range(n):
            k.obox('ouro' if (i + j) % 2 else 'brass', (x + 0.008 * (j % 2), 0.02 + 0.042 * j, z), gira('y', 25 * (i + j)), (0.075, 0.018, 0.075))
    k.obox('ouro', (0.24, 0.08, -0.08), gira('x', 70), (0.075, 0.018, 0.075))


def ferro(k):
    k.part = 'Lingotes'
    for i, (x, y) in enumerate(((-0.12, 0.0), (0.12, 0.0), (0.0, 0.11))):
        k.prism('steel' if i == 2 else 'iron', [(x - 0.10, y, -0.2), (x + 0.10, y, -0.2), (x + 0.07, y + 0.10, -0.2), (x - 0.07, y + 0.10, -0.2)], (0, 0, 0.4))


def oleo(k):
    k.part = 'Lamparina'
    k.aabb('brass', -0.11, 0.11, 0.0, 0.05, -0.11, 0.11)
    k.aabb('ochre', -0.09, 0.09, 0.05, 0.21, -0.09, 0.09)
    k.aabb('fire', -0.05, 0.05, 0.215, 0.33, -0.05, 0.05)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.aabb('iron', sx * 0.065, sx * 0.085, 0.21, 0.36, sz * 0.065, sz * 0.085)
    k.aabb('brass', -0.10, 0.10, 0.36, 0.40, -0.10, 0.10)
    k.aabb('iron', -0.07, 0.07, 0.50, 0.53, -0.014, 0.014)
    for s in (-1, 1):
        k.aabb('iron', s * 0.05, s * 0.075, 0.40, 0.51, -0.013, 0.013)


def saco(k, pano, corda):
    k.aabb(pano, -0.15, 0.15, 0.0, 0.17, -0.13, 0.13)
    k.obox(pano, (0, 0.12, 0), gira('y', 45), (0.125, 0.09, 0.125))
    k.aabb(pano, -0.09, 0.09, 0.17, 0.26, -0.08, 0.08)
    k.aabb(corda, -0.075, 0.075, 0.26, 0.295, -0.068, 0.068)
    k.aabb(pano, -0.10, 0.10, 0.295, 0.36, -0.09, 0.09)


def po_ferro(k):
    k.part = 'Saco'
    saco(k, 'gut', 'leather')
    for x, z in ((0.2, 0.06), (0.17, -0.12), (-0.2, 0.1)):
        k.obox('steel', (x, 0.025, z), gira('y', 30), (0.04, 0.025, 0.035))


def racao(k):
    k.part = 'Racao'
    k.obox('gut', (0, 0.012, 0), gira('y', 20), (0.23, 0.012, 0.2))
    k.obox('pao', (-0.06, 0.09, 0), gira('y', 25), (0.09, 0.065, 0.16))
    k.obox('pao', (-0.06, 0.165, 0), gira('y', 25), (0.065, 0.02, 0.12))
    k.prism('ouro', [(0.06, 0.025, -0.08), (0.22, 0.025, -0.02), (0.08, 0.025, 0.10)], (0, 0.09, 0))


def amolar(k):
    k.part = 'Pedra'
    k.aabb('steel', -0.09, 0.09, 0.05, 0.13, -0.2, 0.2)
    k.aabb('plank', -0.12, 0.12, 0.0, 0.055, -0.23, 0.23)
    k.obox('iron', (0.02, 0.15, 0.03), gira('y', 35), (0.018, 0.015, 0.19))


def trouxa(k):
    k.part = 'Trouxa'
    saco(k, 'leather', 'brass')
    # Cabo de espada e aro de escudo saindo da trouxa.
    k.obox('steel', (0.10, 0.33, 0.0), gira('z', -25), (0.022, 0.15, 0.012))
    k.obox('brass', (0.16, 0.45, 0.0), gira('z', -25), (0.07, 0.016, 0.02))
    k.obox('oak', (0.18, 0.51, 0.0), gira('z', -25), (0.016, 0.055, 0.016))


def pedra_runica(k):
    k.part = 'Runa'
    k.obox('steel', (0, 0, 0), gira('y', 45), (0.11, 0.10, 0.11))
    k.aabb('iron', -0.10, 0.10, -0.075, 0.075, -0.115, 0.115)
    for s in (-1, 1):
        k.aabb('runa', s * 0.158, s * 0.166, -0.05, 0.05, -0.014, 0.014)
        k.aabb('runa', -0.014, 0.014, -0.05, 0.05, s * 0.158, s * 0.166)
    k.aabb('runa', -0.05, 0.05, 0.10, 0.112, -0.014, 0.014)
    k.aabb('runa', -0.013, 0.013, 0.10, 0.114, -0.05, 0.05)


def bomba_piche(k):
    k.part = 'Jarro'
    k.aabb('barro', -0.12, 0.12, -0.12, 0.09, -0.12, 0.12)
    k.obox('barro', (0, -0.015, 0), gira('y', 45), (0.105, 0.08, 0.105))
    k.aabb('void', -0.075, 0.075, 0.09, 0.13, -0.075, 0.075)
    k.aabb('gut', -0.015, 0.015, 0.13, 0.20, -0.015, 0.015)
    k.aabb('fire', -0.03, 0.03, 0.20, 0.26, -0.03, 0.03)


def mangual(k):
    k.part = 'Bola'
    k.aabb('iron', -0.14, 0.14, -0.14, 0.14, -0.14, 0.14)
    k.obox('iron', (0, 0, 0), gira('y', 45), (0.13, 0.11, 0.13))
    for d in (X, Y, Z):
        for s in (-1, 1):
            c = tuple(s * 0.18 * v for v in d)
            h = tuple(0.055 if v else 0.03 for v in d)
            k.obox('steel', c, (X, Y, Z), h)


def lanca_ceu(k):
    # Ponta para baixo, origem na ponta.
    k.part = 'Lanca'
    k.aabb('oak', -0.022, 0.022, 0.30, 1.45, -0.022, 0.022)
    k.prism('steel', [(0.0, 0.0, -0.01), (0.075, 0.24, -0.01), (0.0, 0.34, -0.01), (-0.075, 0.24, -0.01)], (0, 0, 0.02))
    k.aabb('brass', -0.035, 0.035, 0.30, 0.37, -0.035, 0.035)
    k.aabb('fire', -0.03, 0.03, 1.45, 1.51, -0.03, 0.03)


def corvo(k):
    k.part = 'Corpo'
    k.aabb('void', -0.06, 0.06, -0.06, 0.05, -0.14, 0.14)
    k.aabb('void', -0.05, 0.05, 0.0, 0.10, -0.23, -0.13)
    k.aabb('ochre', -0.016, 0.016, 0.025, 0.055, -0.32, -0.23)
    k.aabb('void', -0.05, 0.05, -0.02, 0.01, 0.14, 0.29)
    for s in (-1, 1):
        k.aabb('magia', s * 0.05, s * 0.056, 0.05, 0.075, -0.20, -0.17)
    for nome, s in (('AsaL', 1), ('AsaR', -1)):
        k.part = nome
        k.aabb('void', s * 0.055, s * 0.22, 0.01, 0.035, -0.09, 0.10)
        k.aabb('void', s * 0.22, s * 0.38, 0.012, 0.032, -0.05, 0.12)


def frasco_veneno(k):
    k.part = 'Frasco'
    k.aabb('veneno', -0.095, 0.095, -0.11, 0.07, -0.095, 0.095)
    k.obox('veneno', (0, -0.02, 0), gira('y', 45), (0.09, 0.07, 0.09))
    k.aabb('steel', -0.04, 0.04, 0.07, 0.14, -0.04, 0.04)
    k.aabb('pao', -0.034, 0.034, 0.14, 0.19, -0.034, 0.034)
    k.aabb('leather', -0.05, 0.05, 0.085, 0.105, -0.05, 0.05)


def flecha(k):
    k.part = 'Flecha'
    k.aabb('oak', -0.016, 0.016, -0.016, 0.016, -0.36, 0.30)
    k.prism('steel', [(-0.05, 0.0, 0.29), (0.0, 0.0, 0.44), (0.05, 0.0, 0.29)], (0, 0.018, 0))
    k.aabb('red', -0.06, 0.06, -0.005, 0.005, -0.37, -0.22)
    k.aabb('red', -0.005, 0.005, -0.06, 0.06, -0.37, -0.22)


PECAS = dict(bau_madeira=bau_madeira, bau_dourado=bau_dourado, moedas=moedas, ferro=ferro, oleo=oleo, po_ferro=po_ferro,
             racao=racao, amolar=amolar, trouxa=trouxa, pedra_runica=pedra_runica, bomba_piche=bomba_piche,
             mangual=mangual, lanca_ceu=lanca_ceu, corvo=corvo, frasco_veneno=frasco_veneno, flecha=flecha)


def build(asset: str):
    k = Kit(asset, 9900)
    PECAS[asset.replace('prop_run_', '')[:-3]](k)
    return k.b
