"""Lojas da vila que crescem por nível (24/12/2026): barracas e mercadorias do Mercado, e peças novas do Ferreiro.

Kit de sólidos da muralha, medidas em metros, 32 px/m, base em Y = 0, frente em +Z. Cada peça é um objeto
solto na praça. Pano listrado em rubro e linho cru; ferro, latão e carvalho iguais aos da vila.
- mercado_barraca: nível 1, 2,4 m de largura. mercado_barraca_02: nível 2, 4,2 m, cobertura de duas águas.
- mercado_balanca, _lingotes, _verduras, _sacos, _potes, _placa, _expositor: o que enche as barracas.
- ferreiro_rebolo, _tina, _manequim, _escudos, _altar: níveis 2 a 5 da oficina.
"""
from __future__ import annotations

import math

from mr_lib.muralha import Kit
from mr_lib.run_cargas import tronco
from mr_lib.run_props import X, Y, Z, gira


def toldo(k, x0, x1, perfil, n, cores=('red', 'gut'), esp=0.024):
    """Pano em faixas ao longo de X, descendo pelos pontos (y, z) de `perfil`."""
    w = (x1 - x0) / n
    for i in range(n):
        x = x0 + w * (i + 0.5)
        for (ya, za), (yb, zb) in zip(perfil, perfil[1:]):
            L = math.hypot(yb - ya, zb - za)
            k.beam3(cores[i % len(cores)], (x, ya, za), (x, yb, zb), (0, (zb - za) / L, -(yb - ya) / L), w, esp)


def bandeira(k, x0, x1, y, z, n, cores=('red', 'gut'), alt=0.15, bico=0.10, d=0.024):
    """Barra pendurada do toldo, com um bico por faixa."""
    w = (x1 - x0) / n
    for i in range(n):
        a, b, mat = x0 + w * i, x0 + w * (i + 1), cores[i % len(cores)]
        k.prism(mat, [(a, y, z), (b, y, z), (b, y - alt, z), ((a + b) / 2, y - alt - bico, z), (a, y - alt, z)], (0, 0, d))


def tabuas_x(k, x0, x1, y0, y1, z0, z1, n, mat='plank'):
    """Tampo ou parede de tábuas corridas em X, repartidas em Z."""
    for i in range(n):
        a = z0 + (z1 - z0) * i / n
        s = k.rng.uniform(-0.02, 0.02)
        k.aabb(mat, x0 + s, x1 + s, y0, y1 + k.rng.uniform(-0.004, 0.004), a + 0.004, a + (z1 - z0) / n - 0.004)


def frente_tabuas(k, x0, x1, y0, y1, z, n, d=0.035):
    w = (x1 - x0) / n
    for i in range(n):
        k.aabb('plank' if i % 3 else 'oak', x0 + w * i + 0.005, x0 + w * (i + 1) - 0.005, y0 + k.rng.uniform(0, 0.03), y1, z, z + d)


def saco(k, x, z, r, h, y=0.0, mat='gut', cheio=None):
    tronco(k, mat, (x, z), y, y + h * 0.30, r * 0.86, r, 8, 12)
    tronco(k, mat, (x, z), y + h * 0.30, y + h * 0.72, r, r * 0.88, 8, 12)
    if cheio:
        tronco(k, mat, (x, z), y + h * 0.72, y + h * 0.92, r * 0.90, r * 0.98, 8, 12)
        tronco(k, cheio, (x, z), y + h * 0.90, y + h * 1.0, r * 0.86, r * 0.45, 8, 12)
    else:
        tronco(k, mat, (x, z), y + h * 0.72, y + h * 0.88, r * 0.88, r * 0.34, 8, 12)
        tronco(k, 'leather', (x, z), y + h * 0.86, y + h * 0.92, r * 0.36, r * 0.36, 8, 12)
        tronco(k, mat, (x, z), y + h * 0.92, y + h * 1.06, r * 0.30, r * 0.52, 8, 12)


def pote(k, x, z, r, h, mat, y=0.0, tampa='leather'):
    tronco(k, mat, (x, z), y, y + h * 0.28, r * 0.66, r, 8, 0)
    tronco(k, mat, (x, z), y + h * 0.28, y + h * 0.66, r, r * 0.92, 8, 0)
    tronco(k, mat, (x, z), y + h * 0.66, y + h * 0.80, r * 0.92, r * 0.52, 8, 0)
    tronco(k, tampa, (x, z), y + h * 0.80, y + h, r * 0.60, r * 0.56, 8, 0)


def lanterna(k, x, y, z, s=1.0):
    """Lanterna pendurada; `y` é o topo do gancho."""
    k.aabb('iron', x - 0.010, x + 0.010, y - 0.14 * s, y, z - 0.010, z + 0.010)
    a = y - 0.14 * s
    k.aabb('iron', x - 0.055 * s, x + 0.055 * s, a - 0.03 * s, a, z - 0.055 * s, z + 0.055 * s)
    k.aabb('iron', x - 0.095 * s, x + 0.095 * s, a - 0.065 * s, a - 0.03 * s, z - 0.095 * s, z + 0.095 * s)
    k.aabb('iron', x - 0.095 * s, x + 0.095 * s, a - 0.315 * s, a - 0.285 * s, z - 0.095 * s, z + 0.095 * s)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.aabb('iron', x + sx * 0.068 * s, x + sx * 0.090 * s, a - 0.285 * s, a - 0.065 * s, z + sz * 0.068 * s, z + sz * 0.090 * s)
    k.aabb('fire', x - 0.05 * s, x + 0.05 * s, a - 0.283 * s, a - 0.13 * s, z - 0.05 * s, z + 0.05 * s)


def lingote(k, mat, x, y, z, ang=0, L=0.26):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def p(a, h, b):
        return (x + a * c + b * s, y + h, z - a * s + b * c)
    base = [p(-L / 2, 0, -0.055), p(-L / 2, 0, 0.055), p(-L / 2, 0.06, 0.036), p(-L / 2, 0.06, -0.036)]
    k.prism(mat, base, (L * c, 0, -L * s))


def caixote(k, w, h, d):
    """Caixote aberto de ripas, com cantoneiras."""
    k.aabb('oak', -w / 2, w / 2, 0.0, 0.035, -d / 2, d / 2)
    for i in range(3):
        a = 0.03 + (h - 0.03) * i / 3
        b = a + (h - 0.03) / 3 - 0.018
        for s in (-1, 1):
            k.aabb('plank', -w / 2, w / 2, a, b, s * d / 2 - 0.014, s * d / 2 + 0.014)
            k.aabb('plank', s * w / 2 - 0.014, s * w / 2 + 0.014, a, b, -d / 2, d / 2)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.aabb('oak', sx * w / 2 - 0.03, sx * w / 2 + 0.03, 0, h + 0.015, sz * d / 2 - 0.03, sz * d / 2 + 0.03)


# ---------------------------------------------------------------- mercado
def mercado_barraca(k):
    """Nível 1: barraquinha de feira. Quatro esteios, toldo de uma água e um balcão de tábuas."""
    w, zf, zb = 1.15, 0.62, -0.62
    k.part = 'Esteios'
    for x in (-w, w):
        k.aabb('oak', x - 0.05, x + 0.05, 0, 2.16, zf - 0.05, zf + 0.05)
        k.aabb('oak', x - 0.05, x + 0.05, 0, 2.44, zb - 0.05, zb + 0.05)
        k.beam3('oak', (x, 2.355, zb - 0.10), (x, 2.075, zf + 0.42), X, 0.07, 0.07)
        k.beam3('oak', (x, 1.70, zf), (x, 2.12, zf + 0.34), X, 0.055, 0.055)
        k.aabb('oak', x - 0.035, x + 0.035, 0.50, 0.58, zb, zf)
        for z in (zf, zb):
            k.aabb('iron', x - 0.058, x + 0.058, 0.04, 0.12, z - 0.058, z + 0.058)
    k.aabb('oak', -w - 0.10, w + 0.10, 2.08, 2.16, zf - 0.04, zf + 0.04)
    k.aabb('oak', -w - 0.10, w + 0.10, 2.34, 2.42, zb - 0.04, zb + 0.04)
    k.part = 'Toldo'
    toldo(k, -w - 0.17, w + 0.17, [(2.50, zb - 0.16), (2.30, zb + 0.55), (2.165, zf + 0.48)], 9)
    bandeira(k, -w - 0.17, w + 0.17, 2.18, zf + 0.47, 9)
    k.part = 'Balcao'
    tabuas_x(k, -w - 0.10, w + 0.10, 0.88, 0.925, zf - 0.26, zf + 0.28, 3)
    k.aabb('oak', -w, w, 0.80, 0.88, zf - 0.03, zf + 0.03)
    frente_tabuas(k, -w + 0.05, w - 0.05, 0.12, 0.82, zf + 0.02, 9)
    k.part = 'Fundo'
    for y in (0.62, 1.22):
        k.aabb('plank', -w, w, y, y + 0.04, zb - 0.02, zb + 0.30)
    # Mercadoria pouca: ainda sobra tábua vazia.
    for x, r, h, m in ((-0.85, 0.085, 0.22, 'barro'), (-0.62, 0.07, 0.19, 'ochre'), (0.72, 0.09, 0.24, 'barro')):
        pote(k, x, zb + 0.14, r, h, m, 1.26)
    k.aabb('leather', 0.05, 0.42, 0.66, 0.80, zb + 0.03, zb + 0.26)
    k.aabb('gut', 0.09, 0.38, 0.80, 0.88, zb + 0.05, zb + 0.24)
    k.part = 'Lanterna'
    lanterna(k, 0.0, 2.10, zf - 0.02, 0.9)


def mercado_barraca_02(k):
    """Nível 2: barraca grande de duas águas, com pés de pedra, prateleira cheia e balcão em L."""
    w, zf, zb, alto, meio = 2.05, 1.0, -1.0, 2.38, 3.12
    k.part = 'Esteios'
    for x in (-w, 0.0, w):
        for z in (zf, zb):
            if x == 0.0 and z == zf:
                continue
            k.aabb('base', x - 0.17, x + 0.17, 0, 0.20, z - 0.17, z + 0.17)
            k.aabb('trim', x - 0.13, x + 0.13, 0.20, 0.30, z - 0.13, z + 0.13)
            k.aabb('oak', x - 0.075, x + 0.075, 0.28, alto, z - 0.075, z + 0.075)
            k.aabb('iron', x - 0.085, x + 0.085, 0.36, 0.43, z - 0.085, z + 0.085)
    for z in (zf, zb):
        k.aabb('oak', -w - 0.22, w + 0.22, alto - 0.02, alto + 0.12, z - 0.07, z + 0.07)
        for s in (-1, 1):
            k.beam3('oak', (s * w, 1.86, z), (s * (w - 0.50), alto, z), Z, 0.085, 0.085)
    for x in (-w, w):
        k.aabb('oak', x - 0.065, x + 0.065, alto, alto + 0.11, zb - 0.12, zf + 0.12)
        k.aabb('oak', x - 0.055, x + 0.055, alto + 0.08, meio - 0.02, -0.055, 0.055)
        for s in (-1, 1):
            k.beam3('oak', (x, alto + 0.05, s * 1.02), (x, meio - 0.13, 0.0), X, 0.08, 0.08)
    k.aabb('oak', -w - 0.24, w + 0.24, meio - 0.06, meio + 0.03, -0.045, 0.045)
    k.part = 'Toldo'
    for s in (-1, 1):
        toldo(k, -w - 0.30, w + 0.30, [(meio + 0.055, 0.0), (meio - 0.42, s * 0.62), (alto + 0.02, s * 1.42)], 15)
    bandeira(k, -w - 0.30, w + 0.30, alto + 0.035, zf + 0.41, 15, alt=0.18, bico=0.12)
    bandeira(k, -w - 0.30, w + 0.30, alto + 0.035, zb - 0.43, 15, alt=0.12, bico=0.08)
    for x in (-w - 0.24, w + 0.24):
        for s in (-1, 1):
            k.obox('brass', (x, meio + 0.07, 0), gira('x', 45), (0.045, 0.06, 0.06))
    k.part = 'Balcao'
    tabuas_x(k, -w - 0.12, 0.92, 0.93, 0.985, zf - 0.24, zf + 0.36, 3)
    k.aabb('oak', -w - 0.08, 0.88, 0.84, 0.93, zf - 0.20, zf + 0.30)
    frente_tabuas(k, -w + 0.08, 0.84, 0.05, 0.86, zf + 0.20, 11)
    k.aabb('iron', -w + 0.06, 0.86, 0.66, 0.71, zf + 0.232, zf + 0.246)
    k.aabb('oak', 0.80, 0.92, 0.0, 0.86, zf - 0.18, zf + 0.26)
    for i in range(3):     # lado esquerdo do L
        a = zb + 0.42 + (zf - 0.24 - zb - 0.42) * i / 3
        k.aabb('plank', -w - 0.10, -w + 0.42, 0.93, 0.98, a + 0.004, a + (zf - 0.24 - zb - 0.42) / 3 - 0.004)
        k.aabb('plank', -w - 0.02, -w + 0.02, 0.06, 0.92, a + 0.006, a + (zf - 0.24 - zb - 0.42) / 3 - 0.006)
    # Caminho de mesa com franja, no trecho nobre do balcão
    k.aabb('navy', -0.62, 0.12, 0.986, 0.998, zf - 0.23, zf + 0.375)
    k.aabb('navy', -0.62, 0.12, 0.62, 0.998, zf + 0.362, zf + 0.376)
    k.aabb('mustard', -0.62, 0.12, 0.58, 0.64, zf + 0.360, zf + 0.380)
    k.part = 'Prateleira'
    for x in (-1.92, -0.64, 0.64, 1.92):
        k.aabb('oak', x - 0.04, x + 0.04, 0.0, 2.16, zb + 0.06, zb + 0.42)
    for i, y in enumerate((0.42, 0.98, 1.52)):
        k.aabb('plank', -1.94, 1.94, y, y + 0.045, zb + 0.05, zb + 0.44)
    k.aabb('oak', -1.98, 1.98, 2.12, 2.18, zb + 0.04, zb + 0.44)
    for i in range(13):
        k.aabb('oak' if i % 4 == 0 else 'plank', -1.94 + 0.2985 * i, -1.94 + 0.2985 * (i + 1) - 0.008, 0.10, 2.12, zb + 0.03, zb + 0.06)
    z = zb + 0.25
    for i, x in enumerate((-1.74, -1.50, -1.26, -1.00, -0.78)):
        pote(k, x, z, 0.085 + 0.012 * (i % 2), 0.24 + 0.05 * (i % 3), ('barro', 'ochre', 'steel', 'barro', 'mustard')[i], 1.565)
    for i, x in enumerate((-0.46, -0.24, -0.02, 0.20, 0.42)):
        tronco(k, ('folha', 'red', 'runa', 'mustard', 'magia')[i], (x, z), 1.565, 1.72, 0.075, 0.07, 6, 0)
        tronco(k, 'vidro', (x, z), 1.72, 1.80, 0.07, 0.03, 6, 0)
        tronco(k, 'plank', (x, z), 1.80, 1.845, 0.032, 0.032, 6, 0)
    for i in range(6):     # peças de pano enroladas
        c = ('navy', 'red', 'mustard', 'gut', 'red', 'navy')[i]
        k.aabb(c, 0.76 + 0.19 * i, 0.93 + 0.19 * i, 1.565, 1.70 + 0.07 * (i % 2), zb + 0.09, zb + 0.41)
        if i in (1, 3):
            k.aabb('mustard' if c != 'mustard' else 'red', 0.78 + 0.19 * i, 0.91 + 0.19 * i, 1.70 + 0.07, 1.90, zb + 0.10, zb + 0.40)
    for i in range(3):     # pilha de ferro
        for j in range(3 - i):
            lingote(k, 'steel' if (i + j) % 2 else 'iron', -1.66 + 0.15 * j + 0.075 * i, 1.026 + 0.065 * i, z, 90, 0.27)
    k.aabb('plank', -1.10, -0.76, 1.026, 1.24, zb + 0.10, zb + 0.40)
    k.aabb('iron', -1.11, -0.75, 1.12, 1.15, zb + 0.095, zb + 0.405)
    k.aabb('brass', -0.96, -0.90, 1.11, 1.18, zb + 0.40, zb + 0.415)
    for i in range(4):
        k.obox('pao', (-0.42 + 0.27 * i, 1.09, z), gira('y', 18 - 13 * i), (0.115, 0.062, 0.08))
        k.obox('gut', (-0.42 + 0.27 * i, 1.155, z), gira('y', 18 - 13 * i + 30), (0.06, 0.006, 0.012))
    for x in (0.86, 1.18, 1.52):
        pote(k, x, z, 0.12, 0.34, 'barro', 1.026, 'gut')
    for i, x in enumerate((-1.68, -1.26, -0.30, 0.18, 0.95, 1.50)):
        k.aabb('leather' if i % 2 else 'plank', x - 0.17, x + 0.17, 0.465, 0.72 + 0.06 * (i % 3), zb + 0.09, zb + 0.41)
        k.aabb('iron' if i % 2 == 0 else 'mustard', x - 0.175, x + 0.175, 0.56, 0.59, zb + 0.085, zb + 0.415)
    # O que fica pendurado na viga da frente
    k.part = 'Pendurados'
    for i, x in enumerate((-1.55, -1.32, -1.10)):
        k.aabb('leather', x - 0.008, x + 0.008, 2.16, 2.38, zf - 0.008, zf + 0.008)
        for j in range(3):
            k.obox('carne' if i % 2 == 0 else 'mustard', (x, 2.13 - 0.105 * j, zf), gira('y', 45 + 30 * j), (0.036, 0.048, 0.036))
    for x in (-0.55, 1.45):
        lanterna(k, x, 2.37, zf, 1.0)
    k.beam3('brass', (0.30, 2.38, zf), (0.30, 2.18, zf), Z, 0.012, 0.012)
    tronco(k, 'brass', (0.30, zf), 1.99, 2.15, 0.13, 0.055, 8, 0)


def mercado_balanca(k):
    """Balança de dois pratos: ferro de um lado, ouro do outro. É o câmbio do nível 1."""
    k.part = 'Balanca'
    k.aabb('oak', -0.15, 0.15, 0, 0.045, -0.09, 0.09)
    k.aabb('brass', -0.05, 0.05, 0.045, 0.07, -0.05, 0.05)
    k.aabb('brass', -0.014, 0.014, 0.07, 0.50, -0.014, 0.014)
    a = gira('z', 6)
    k.obox('brass', (0, 0.47, 0.022), a, (0.27, 0.013, 0.012))
    k.obox('ouro', (0, 0.53, 0), gira('z', 45), (0.024, 0.024, 0.02))
    for s, mat in ((-1, 'iron'), (1, 'ouro')):
        x, y = s * 0.26, 0.47 + s * 0.027
        for d in (-1, 1):
            k.beam3('brass', (x, y, 0.02), (x + d * 0.085, y - 0.24, 0.02), Z, 0.007, 0.007)
        tronco(k, 'brass', (x, 0.02), y - 0.275, y - 0.24, 0.06, 0.105, 8, 0)
        if mat == 'iron':
            lingote(k, 'steel', x, y - 0.242, 0.02, 0, 0.13)
        else:
            for i in range(4):
                k.obox('ouro', (x - 0.035 + 0.024 * i, y - 0.228 + 0.012 * (i % 2), 0.02 + 0.03 * (-1) ** i), gira('y', 27 * i), (0.026, 0.008, 0.026))


def mercado_lingotes(k):
    k.part = 'Caixa'
    caixote(k, 0.62, 0.30, 0.44)
    for i in range(3):
        lingote(k, 'iron' if i % 2 else 'steel', 0, 0.17, -0.13 + 0.13 * i, 0, 0.50)
    for i in range(4):
        lingote(k, 'steel' if i % 2 else 'iron', -0.20 + 0.135 * i, 0.235, 0.0, 90 + 4 * i, 0.36)
    lingote(k, 'steel', 0.03, 0.30, 0.02, 16, 0.32)


def mercado_verduras(k):
    k.part = 'Caixa'
    caixote(k, 0.72, 0.28, 0.48)
    k.aabb('leather', -0.34, 0.34, 0.04, 0.19, -0.22, 0.22)
    for i in range(11):       # maçãs à esquerda, repolhos à direita
        x, z = -0.27 + 0.105 * (i % 4), -0.15 + 0.14 * (i // 4)
        k.obox('red' if i % 4 else 'mustard', (x, 0.235 + 0.015 * (i % 3), z), gira('y', 31 * i), (0.046, 0.044, 0.046))
        k.aabb('oak', x - 0.006, x + 0.006, 0.28, 0.315 + 0.01 * (i % 2), z - 0.006, z + 0.006)
    for z in (-0.12, 0.11):
        tronco(k, 'folha', (0.22, z), 0.18, 0.27, 0.085, 0.112, 8, 10)
        tronco(k, 'veneno', (0.22, z), 0.27, 0.34, 0.095, 0.045, 8, 35)


def mercado_sacos(k):
    k.part = 'Sacos'
    saco(k, -0.27, 0.02, 0.25, 0.56)
    saco(k, 0.27, -0.06, 0.26, 0.50, cheio='mustard')
    saco(k, 0.02, 0.36, 0.22, 0.38, cheio='pao', mat='ochre')


def mercado_potes(k):
    k.part = 'Potes'
    pote(k, -0.20, -0.04, 0.20, 0.62, 'barro')
    pote(k, 0.23, -0.10, 0.17, 0.46, 'ochre', tampa='gut')
    pote(k, 0.10, 0.24, 0.13, 0.33, 'barro', tampa='gut')


def mercado_placa(k):
    """Poste de letreiro com a balança recortada em latão. Sem texto."""
    k.part = 'Poste'
    k.aabb('base', -0.15, 0.15, 0, 0.16, -0.15, 0.15)
    k.aabb('oak', -0.06, 0.06, 0.1, 2.72, -0.06, 0.06)
    k.aabb('iron', -0.07, 0.07, 2.70, 2.76, -0.07, 0.07)
    k.beam3('oak', (-0.10, 2.52, 0), (1.02, 2.52, 0), Z, 0.085, 0.08)
    k.beam3('oak', (0.03, 2.08, 0), (0.44, 2.49, 0), Z, 0.06, 0.055)
    k.part = 'Letreiro'
    for x in (0.28, 0.88):
        k.aabb('iron', x - 0.010, x + 0.010, 2.34, 2.49, -0.010, 0.010)
    k.aabb('oak', 0.17, 0.99, 1.70, 2.36, -0.032, 0.032)
    k.aabb('red', 0.215, 0.945, 1.745, 2.315, -0.040, 0.040)
    for s in (-1, 1):
        z = s * 0.046
        k.aabb('brass', 0.565, 0.595, 1.82, 2.24, z - 0.008, z + 0.008)
        k.aabb('brass', 0.33, 0.83, 2.16, 2.19, z - 0.011, z + 0.011)
        k.aabb('brass', 0.50, 0.66, 1.80, 1.835, z - 0.008, z + 0.008)
        for x in (0.35, 0.81):
            for d in (-1, 1):
                k.beam3('brass', (x, 2.17, z), (x + d * 0.075, 1.98, z), Z, 0.012, 0.012)
            k.prism('brass', [(x - 0.10, 1.985, z - 0.008), (x + 0.10, 1.985, z - 0.008), (x + 0.05, 1.93, z - 0.008), (x - 0.05, 1.93, z - 0.008)], (0, 0, 0.016))


def mercado_expositor(k):
    """Coluna baixa com almofada: a peça rara da visita fica em cima, a 0,96 m."""
    k.part = 'Expositor'
    k.aabb('oak', -0.27, 0.27, 0, 0.09, -0.27, 0.27)
    k.aabb('plank', -0.21, 0.21, 0.09, 0.78, -0.21, 0.21)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.aabb('oak', sx * 0.20 - 0.035, sx * 0.20 + 0.035, 0.09, 0.80, sz * 0.20 - 0.035, sz * 0.20 + 0.035)
    k.aabb('brass', -0.245, 0.245, 0.14, 0.17, -0.245, 0.245)
    k.aabb('oak', -0.28, 0.28, 0.79, 0.85, -0.28, 0.28)
    k.aabb('navy', -0.10, 0.10, 0.40, 0.86, 0.236, 0.292)
    k.prism('navy', [(-0.10, 0.40, 0.240), (0.10, 0.40, 0.240), (0, 0.28, 0.240)], (0, 0, 0.05))
    k.aabb('red', -0.215, 0.215, 0.85, 0.90, -0.215, 0.215)
    k.aabb('red', -0.18, 0.18, 0.90, 0.945, -0.18, 0.18)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.obox('ouro', (sx * 0.215, 0.875, sz * 0.215), gira('y', 45), (0.022, 0.026, 0.022))


# ---------------------------------------------------------------- ferreiro
def ferreiro_rebolo(k):
    """Nível 2: pedra de afiar com manivela e pingadeira."""
    k.part = 'Cavalete'
    for x in (-0.17, 0.17):
        for s in (-1, 1):
            k.beam3('oak', (x, 0.0, s * 0.34), (x, 0.74, s * 0.05), X, 0.075, 0.06)
        k.aabb('oak', x - 0.028, x + 0.028, 0.26, 0.33, -0.24, 0.24)
        k.aabb('iron', x - 0.036, x + 0.036, 0.66, 0.74, -0.05, 0.05)
    k.aabb('oak', -0.17, 0.17, 0.27, 0.32, -0.22, -0.16)
    k.aabb('oak', -0.17, 0.17, 0.27, 0.32, 0.16, 0.22)
    k.part = 'Pedra'
    n, r, y = 12, 0.36, 0.70
    base = [(-0.065, y + r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n)) for i in range(n)]
    k.prism('trim', base, (0.13, 0, 0))
    k.aabb('iron', -0.27, 0.27, y - 0.022, y + 0.022, -0.022, 0.022)
    for s in (-1, 1):
        k.aabb('iron', s * 0.066, s * 0.085, y - 0.08, y + 0.08, -0.08, 0.08)
    k.obox('iron', (0.27, y - 0.09, 0.05), gira('x', -28), (0.014, 0.12, 0.018))
    k.aabb('plank', 0.27, 0.41, y - 0.215, y - 0.175, 0.08, 0.12)
    k.part = 'Pingadeira'
    k.aabb('oak', -0.03, 0.03, 0.92, 1.22, -0.34, -0.28)
    k.beam3('oak', (0, 0.55, -0.20), (0, 0.98, -0.31), X, 0.06, 0.06)
    k.aabb('iron', -0.075, 0.075, 1.20, 1.32, -0.33, -0.16)


def ferreiro_tina(k):
    """Nível 3: tina de têmpera rúnica. A água acesa é o elemento que as armas recebem."""
    k.part = 'Tina'
    n, r, h = 12, 0.46, 0.62
    for i in range(n):
        a = math.tau * i / n
        k.obox('plank' if i % 3 else 'oak', (math.sin(a) * r, h / 2, math.cos(a) * r), gira('y', math.degrees(a)), (r * 0.268, h / 2 + 0.01 * (i % 2), 0.028))
        for y in (0.12, 0.48):
            k.obox('iron', (math.sin(a) * (r + 0.032), y, math.cos(a) * (r + 0.032)), gira('y', math.degrees(a)), (r * 0.282, 0.030, 0.010))
    tronco(k, 'agua', (0, 0), 0.40, 0.505, r - 0.03, r - 0.03, 12, 0)
    k.part = 'Runas'
    for i in range(7):
        a, q = math.radians(52 * i), 0.08 + 0.045 * i
        k.obox('magia' if i % 3 == 0 else 'fire', (math.sin(a) * q, 0.512, math.cos(a) * q), gira('y', 40 * i), (0.055, 0.008, 0.016)) if i % 3 == 0 else k.obox('runa', (math.sin(a) * q, 0.512, math.cos(a) * q), gira('y', 40 * i), (0.06, 0.008, 0.016))
    k.obox('steel', (0.12, 0.74, 0.10), gira('z', 14), (0.032, 0.36, 0.011))
    k.obox('brass', (0.03, 1.10, 0.10), gira('z', 14), (0.11, 0.018, 0.022))
    k.obox('leather', (0.005, 1.20, 0.10), gira('z', 14), (0.018, 0.085, 0.018))
    k.obox('brass', (-0.019, 1.30, 0.10), gira('z', 14), (0.028, 0.028, 0.028))


def ferreiro_manequim(k):
    """Nível 4: armadura inteira num cepo de madeira."""
    k.part = 'Cepo'
    k.obox('oak', (0, 0.04, 0), gira('y', 45), (0.34, 0.04, 0.05))
    k.obox('oak', (0, 0.045, 0), gira('y', -45), (0.34, 0.04, 0.05))
    k.aabb('oak', -0.05, 0.05, 0.04, 1.60, -0.05, 0.05)
    k.part = 'Saia'
    for i in range(4):
        y = 0.92 - 0.10 * i
        k.aabb('steel' if i % 2 else 'iron', -0.22 - 0.018 * i, 0.22 + 0.018 * i, y - 0.10, y + 0.012, -0.145 - 0.012 * i, 0.145 + 0.012 * i)
    k.aabb('red', -0.11, 0.11, 0.42, 0.94, 0.17, 0.20)
    k.aabb('mustard', -0.112, 0.112, 0.42, 0.47, 0.168, 0.206)
    k.part = 'Peito'
    k.aabb('leather', -0.23, 0.23, 0.92, 0.99, -0.155, 0.155)
    k.aabb('brass', -0.05, 0.05, 0.915, 0.995, 0.15, 0.175)
    k.aabb('plate', -0.24, 0.24, 0.98, 1.36, -0.15, 0.15)
    k.aabb('steel', -0.185, 0.185, 1.06, 1.34, 0.145, 0.185)
    k.aabb('plate', -0.03, 0.03, 1.02, 1.35, 0.17, 0.205)
    k.aabb('steel', -0.15, 0.15, 1.35, 1.42, -0.11, 0.12)
    for s in (-1, 1):
        k.obox('plate', (s * 0.30, 1.33, 0), gira('z', -s * 18), (0.095, 0.055, 0.14))
        k.obox('steel', (s * 0.335, 1.25, 0), gira('z', -s * 10), (0.075, 0.05, 0.125))
        k.aabb('brass', s * 0.215, s * 0.235, 1.30, 1.33, 0.145, 0.165)
        k.aabb('iron', s * 0.28, s * 0.39, 0.98, 1.20, -0.06, 0.06)
    k.part = 'Elmo'
    k.aabb('plate', -0.135, 0.135, 1.50, 1.76, -0.145, 0.145)
    k.aabb('steel', -0.10, 0.10, 1.76, 1.81, -0.11, 0.11)
    k.aabb('void', -0.11, 0.11, 1.625, 1.655, 0.14, 0.152)
    k.aabb('brass', -0.018, 0.018, 1.51, 1.79, 0.14, 0.16)
    k.aabb('red', -0.025, 0.025, 1.80, 1.93, -0.20, 0.10)
    k.aabb('red', -0.022, 0.022, 1.58, 1.84, -0.25, -0.16)


def ferreiro_escudos(k):
    """Nível 2: painel de pé com três escudos e duas lâminas à venda."""
    k.part = 'Painel'
    for x in (-0.72, 0.72):
        k.aabb('oak', x - 0.05, x + 0.05, 0, 1.92, -0.05, 0.05)
        k.beam3('oak', (x, 0.03, -0.40), (x, 1.10, -0.03), X, 0.06, 0.06)
    for i in range(5):
        k.aabb('plank', -0.70, 0.70, 0.62 + 0.24 * i, 0.85 + 0.24 * i, -0.025, 0.015)
    k.aabb('oak', -0.80, 0.80, 1.84, 1.92, -0.07, 0.07)
    k.part = 'Escudos'
    for x, pano, marca in ((-0.42, 'red', 'mustard'), (0.42, 'navy', 'gut')):
        k.prism(pano, [(x - 0.20, 1.72, 0.03), (x + 0.20, 1.72, 0.03), (x + 0.20, 1.44, 0.03), (x, 1.12, 0.03), (x - 0.20, 1.44, 0.03)], (0, 0, 0.035))
        k.aabb('steel', x - 0.215, x + 0.215, 1.70, 1.74, 0.025, 0.075)
        for s in (-1, 1):
            k.aabb('steel', x + s * 0.185, x + s * 0.215, 1.43, 1.72, 0.025, 0.075)
            k.beam3('steel', (x + s * 0.20, 1.45, 0.05), (x, 1.12, 0.05), Z, 0.03, 0.05)
        k.aabb(marca, x - 0.025, x + 0.025, 1.24, 1.69, 0.064, 0.074)
        k.aabb(marca, x - 0.17, x + 0.17, 1.51, 1.56, 0.064, 0.074)
    n = 10
    base = [(0.24 * math.cos(math.tau * i / n), 0.92 + 0.24 * math.sin(math.tau * i / n), 0.02) for i in range(n)]
    k.prism('iron', base, (0, 0, 0.03))
    k.prism('plank', [(p[0] * 0.86, 0.92 + (p[1] - 0.92) * 0.86, 0.05) for p in base], (0, 0, 0.014))
    k.obox('steel', (0, 0.92, 0.075), gira('z', 45), (0.065, 0.065, 0.03))
    for s in (-1, 1):
        k.obox('steel', (s * 0.46, 0.80, 0.05), gira('z', s * 8), (0.028, 0.23, 0.010))
        k.obox('brass', (s * 0.427, 1.035, 0.05), gira('z', s * 8), (0.075, 0.016, 0.018))
        k.obox('leather', (s * 0.413, 1.10, 0.05), gira('z', s * 8), (0.016, 0.055, 0.016))


def ferreiro_altar(k):
    """Nível 5: a lâmina lendária cravada na pedra, com veios de ouro acesos."""
    k.part = 'Pedra'
    k.aabb('base', -0.52, 0.52, 0, 0.16, -0.44, 0.44)
    k.aabb('block', -0.42, 0.42, 0.16, 0.32, -0.34, 0.34)
    r = k.rng
    for x, z, a, h, w in ((-0.14, 0.02, 12, 0.24, 0.19), (0.15, -0.05, -18, 0.20, 0.18), (0.02, 0.14, 40, 0.13, 0.16)):
        k.obox('trim', (x, 0.32 + h, z), gira('y', a), (w, h, w * 0.85))
    for x, z, a in ((-0.36, 0.28, 20), (0.36, 0.24, -35), (0.34, -0.26, 50)):
        k.obox('block', (x, 0.22, z), gira('y', a), (0.09, 0.09, 0.08))
    k.part = 'Veios'
    for i in range(5):
        k.obox('fire', (-0.17 + 0.085 * i, 0.46 + 0.05 * (i % 2), 0.279 - 0.012 * abs(i - 2)), gira('z', 35 * (-1) ** i), (0.055, 0.009, 0.012))
    k.aabb('fire', -0.06, 0.06, 0.795, 0.808, -0.045, 0.045)
    k.part = 'Lamina'
    k.aabb('plate', -0.052, 0.052, 0.78, 1.46, -0.014, 0.014)
    k.aabb('ouro', -0.014, 0.014, 0.80, 1.42, -0.020, 0.020)
    k.aabb('ouro', -0.20, 0.20, 1.45, 1.505, -0.035, 0.035)
    for s in (-1, 1):
        k.obox('ouro', (s * 0.205, 1.50, 0), gira('z', 45), (0.032, 0.032, 0.03))
    k.aabb('leather', -0.024, 0.024, 1.50, 1.72, -0.024, 0.024)
    k.obox('ouro', (0, 1.76, 0), gira('z', 45), (0.042, 0.042, 0.032))
    k.obox('red', (0, 1.76, 0), gira('z', 45), (0.022, 0.022, 0.040))


def build(asset: str):
    nome = asset.replace('prop_', '', 1)[:-3]
    if asset == 'prop_mercado_barraca_02':
        nome = 'mercado_barraca_02'
    k = Kit(asset, 2412 + sum(map(ord, asset)))
    globals()[nome](k)
    return k.b
