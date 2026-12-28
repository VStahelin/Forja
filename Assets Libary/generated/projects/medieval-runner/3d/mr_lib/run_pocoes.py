"""Poções da boticária na run (28/12/2026): um vidro por mistura, para arremessar e para fotografar o ícone do HUD.

Metros, 32 px/m, centrados na origem, no método de run_mecanicas.py. Cada uma tem silhueta própria, porque no HUD o
jogador reconhece a poção pela forma antes da cor. A lua é só o ícone de quem dorme.
Fotos e conversão: Medieval Runner Battle/art-work/pocoes.
"""
from __future__ import annotations

import math

from mr_lib.muralha import Kit
from mr_lib.run_cargas import tronco
from mr_lib.run_elites import cravo
from mr_lib.run_magias import gema
from mr_lib.run_props import Z, gira

C = (0, 0)


def gargalo(k, y, r, vidro='vidro', amarra='leather'):
    """Pescoço de vidro, cordão e rolha."""
    tronco(k, vidro, C, y, y + 0.085, r, r, 8)
    tronco(k, amarra, C, y + 0.012, y + 0.045, r + 0.018, r + 0.018, 8)
    tronco(k, vidro, C, y + 0.078, y + 0.104, r + 0.022, r + 0.022, 8)
    tronco(k, 'oak', C, y + 0.10, y + 0.165, r * 0.78, r * 0.95, 6)


def casca_quente(k):
    """Bojo de brasa dentro de uma casca de raiz rachada."""
    tronco(k, 'fire', C, -0.17, -0.04, 0.10, 0.160, 8)
    tronco(k, 'fire', C, -0.04, 0.09, 0.160, 0.075, 8)
    tronco(k, 'coal', C, -0.21, -0.155, 0.125, 0.125, 8)
    for i in range(6):
        a = math.radians(30 + 60 * i)
        c, s = math.cos(a), math.sin(a)
        k.beam3('oak', (0.120 * c, -0.20, 0.120 * s), (0.178 * c, -0.03, 0.178 * s), (-s, 0, c), 0.050, 0.036)
        k.beam3('oak', (0.178 * c, -0.05, 0.178 * s), (0.092 * c, 0.095, 0.092 * s), (-s, 0, c), 0.040, 0.034)
        if i % 2:
            cravo(k, 'iron', (0.180 * c, -0.03, 0.180 * s), (0.262 * c, 0.02, 0.262 * s), 0.024)
    gargalo(k, 0.085, 0.052)


def pe_de_pedra(k):
    """Vidro quadrado e baixo, calçado em pedra, com o líquido frio aceso."""
    for x in (-1, 1):
        for z in (-1, 1):
            k.obox('trim', (x * 0.105, -0.155, z * 0.105), gira('y', 6 * x * z), (0.072, 0.060, 0.072))
            k.aabb('trim', x * 0.115, x * 0.172, -0.10, 0.055, z * 0.115, z * 0.172)
    k.aabb('runa', -0.135, 0.135, -0.12, 0.045, -0.135, 0.135)
    k.aabb('trim', -0.180, 0.180, 0.040, 0.085, -0.180, 0.180)
    k.aabb('base', -0.120, 0.120, 0.080, 0.115, -0.120, 0.120)
    for x, h in ((-0.055, 0.10), (0.035, 0.13)):
        gema(k, 'vidro', (x, -0.05, 0.150), h * 0.6, h * 0.5, 0.030, 4, 45)
    gargalo(k, 0.11, 0.060, amarra='iron')


def sangue_grosso(k):
    """Gota comprida de líquido escuro, com garras de latão."""
    tronco(k, 'red', C, -0.20, -0.11, 0.055, 0.128, 8)
    tronco(k, 'red', C, -0.11, 0.00, 0.128, 0.105, 8)
    tronco(k, 'red', C, 0.00, 0.13, 0.105, 0.040, 8)
    tronco(k, 'brass', C, -0.235, -0.185, 0.095, 0.070, 8)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        c, s = math.cos(a), math.sin(a)
        k.beam3('brass', (0.070 * c, -0.21, 0.070 * s), (0.142 * c, -0.10, 0.142 * s), (-s, 0, c), 0.028, 0.026)
        cravo(k, 'brass', (0.140 * c, -0.105, 0.140 * s), (0.118 * c, 0.02, 0.118 * s), 0.018)
    # Escorrido no rótulo.
    k.aabb('gut', -0.060, 0.060, -0.095, 0.010, 0.098, 0.132)
    gema(k, 'red', (0, -0.050, 0.136), 0.050, 0.030, 0.026, 6)
    gargalo(k, 0.12, 0.040, amarra='brass')


def folego_de_raposa(k):
    """Cantil redondo e chato, deitado para trás, com o rabo da raposa amarrado."""
    k.obox('ochre', (0, -0.05, 0), gira('z', 0), (0.150, 0.082, 0.060))
    k.obox('ochre', (0, -0.05, 0), gira('z', 45), (0.118, 0.118, 0.066))
    k.obox('ochre', (0, -0.05, 0), gira('z', 0), (0.082, 0.150, 0.058))
    for s in (-1, 1):
        k.obox('leather', (0, -0.05, s * 0.066), gira('z', 45), (0.070, 0.070, 0.012))
        # Orelhas no ombro do cantil.
        cravo(k, 'carne', (s * 0.090, 0.055, 0), (s * 0.138, 0.185, 0), 0.044)
    k.obox('mustard', (0, -0.05, 0.080), gira('z', 45), (0.036, 0.036, 0.008))
    for i, (x, y, r) in enumerate(((0.165, -0.085, 0.045), (0.215, -0.045, 0.056), (0.245, 0.020, 0.052))):
        k.obox('carne', (x, y, 0), gira('z', -30 + 28 * i), (r, r * 0.95, r * 0.8))
    cravo(k, 'pena', (0.250, 0.055, 0), (0.225, 0.165, 0), 0.050)
    gargalo(k, 0.085, 0.045)


def tinta_da_cobranca(k):
    """Tinteiro do cobrador: base larga, moeda na frente e a pena no lugar da rolha."""
    tronco(k, 'navy', C, -0.18, -0.03, 0.185, 0.165, 6, 0)
    tronco(k, 'navy', C, -0.03, 0.045, 0.165, 0.075, 6, 0)
    tronco(k, 'ouro', C, -0.205, -0.165, 0.200, 0.200, 6, 0)
    tronco(k, 'ouro', C, -0.045, -0.020, 0.176, 0.172, 6, 0)
    tronco(k, 'brass', C, 0.040, 0.095, 0.070, 0.082, 8)
    tronco(k, 'void', C, 0.090, 0.100, 0.062, 0.062, 8)
    tronco(k, 'ouro', (0, 0.166), -0.105, -0.095, 0.012, 0.012, 6)
    k.obox('ouro', (0, -0.100, 0.166), gira('z', 0), (0.050, 0.050, 0.014))
    k.obox('ouro', (0, -0.100, 0.166), gira('z', 45), (0.050, 0.050, 0.013))
    k.obox('magia', (0, -0.100, 0.182), gira('z', 45), (0.022, 0.022, 0.006))
    # A pena, inclinada.
    a, b = (0.0, 0.08, 0.0), (0.150, 0.360, 0.0)
    k.beam3('gut', a, b, Z, 0.014, 0.014)
    for i in range(4):
        t = 0.34 + 0.16 * i
        p = tuple(a[j] + (b[j] - a[j]) * t for j in range(3))
        k.obox('pena' if i % 2 == 0 else 'gut', p, gira('z', -30), (0.050 - 0.006 * abs(i - 1), 0.034, 0.010))


def sonifero(k):
    """Bola de vidro roxa com uma lua de prata pendurada."""
    tronco(k, 'magia', C, -0.18, -0.10, 0.070, 0.148, 8)
    tronco(k, 'magia', C, -0.10, 0.00, 0.148, 0.148, 8)
    tronco(k, 'magia', C, 0.00, 0.085, 0.148, 0.060, 8)
    tronco(k, 'noite', C, -0.215, -0.165, 0.110, 0.090, 8)
    tronco(k, 'noite', C, -0.062, -0.036, 0.158, 0.158, 8)
    lua_de(k, 'plate', (0.0, -0.050, 0.172), 0.062, 0.012)
    gargalo(k, 0.078, 0.046, amarra='noite')


def lua_de(k, mat, c, r, meia):
    """Lua crescente de frente para +Z, aberta para a direita."""
    n = 7
    for i in range(n):
        a = math.radians(58 + 244 * i / (n - 1))
        w = 0.20 + 0.42 * math.sin(math.pi * i / (n - 1))
        x, y = c[0] + math.cos(a) * r * 0.74, c[1] + math.sin(a) * r * 0.90
        k.obox(mat, (x, y, c[2] + 0.0004 * i), gira('z', math.degrees(a)), (r * w * 0.62, r * 0.34, meia))


def lua(k):
    """Ícone de quem dorme."""
    lua_de(k, 'mustard', (0, 0, 0), 0.20, 0.036)
    lua_de(k, 'ouro', (0.004, 0, 0.034), 0.17, 0.014)
    for x, y, t in ((0.085, 0.040, 0.034), (0.150, 0.125, 0.024)):
        k.obox('pena', (x, y, 0.02), gira('z', 45), (t, t, 0.014))


PECAS = dict(casca_quente=casca_quente, pe_de_pedra=pe_de_pedra, sangue_grosso=sangue_grosso,
             folego_de_raposa=folego_de_raposa, tinta_da_cobranca=tinta_da_cobranca, sonifero=sonifero, lua=lua)


def build(asset: str):
    k = Kit(asset, 9960)
    k.part = 'Frasco'
    PECAS[asset.replace('prop_run_pocao_', '')[:-3]](k)
    return k.b
