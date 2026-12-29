"""Peças do ato 2 de Stonepass, A Obra (26/12/2026): mobs do canteiro, cenário da obra, Bate-Estaca e Mestre Breu.
Mesmo método de ato_cancela.py: caixas rígidas em juntas, 16 unidades por metro, frente em +Z, pintura do pinta2.

Peças presas numa junta (capacete, corda, tocha) já vêm nas coordenadas do corpo. O carrinho nasce no chão, com a
empunhadura em z = 0, e o goblin fica atrás dele. No Bate-Estaca o jogo move duas juntas: Carro (de lado, sobre os
trilhos) e Tronco (sobe e desce, filha do Carro). O repouso é o tronco levantado: descer ALTO põe a ponta no chão.
"""
from __future__ import annotations

from math import cos, sin, radians, tau

from mr_lib.rosto import Rosto, sem_feicoes
from mr_lib import aldeoes
from mr_lib.aldeoes import HUMANO
from mr_lib.ato_cancela import aro, fatia
from mr_lib.carroca_guerra import Em, roda
from mr_lib.cavalo import Kit
from mr_lib.corpo2 import corpo, pano, rebites, tiras

aldeoes.PALETA.update(fuligem="3a322c", tijolo="8a5240", reboco="a39a86")
OITO = (0, 45, 90, 135)


def cilindro(b, mat, c, d, h, eixo=1, rot=0):
    """Cilindro de oito lados, de diâmetro d e comprimento h no eixo dado."""
    for g in OITO:
        t = [d, d, d]
        t[eixo] = h
        r = [0, 0, 0]
        r[eixo] = g + rot
        b(mat, c, fatia(t, eixo), tuple(r))


def corda(b, de, ate, t=0.7, n=5, folga=0.0, mat='linen'):
    """Corda em n pedaços no plano XY ou YZ, com barriga de `folga`."""
    from math import atan2, degrees, hypot
    p = [tuple(a + (c - a) * i / n - (folga * 4 * (i / n) * (1 - i / n) if k == 1 else 0) for k, (a, c) in enumerate(zip(de, ate))) for i in range(n + 1)]
    for i, (a, c) in enumerate(zip(p, p[1:])):
        dx, dy, dz = (v - u for u, v in zip(a, c))
        m = tuple((u + v) / 2 for u, v in zip(a, c))
        L = (dx * dx + dy * dy + dz * dz) ** 0.5
        if abs(dz) > abs(dx):
            b(mat, m, (t, L * 1.05, t), (degrees(atan2(dz, dy)), 0, 0))
        else:
            b(mat, m, (t, L * 1.05, t), (0, 0, -degrees(atan2(dx, dy))))


# ---------------------------------------------------------------- mobs
def capacete_obra(k):
    """Casco de couro cozido do canteiro por cima do elmo do goblin, com vela acesa na frente e jugular."""
    b = Em(k, k.joint('Capacete', 'root', (0, 17, 1)))
    x, y, z = 0.1, 17.6, 1.0
    for i, (h, d) in enumerate(((0.4, 8.8), (2.0, 8.2), (3.5, 6.6), (4.7, 4.2))):
        for g in OITO:
            b('mustard' if i % 2 == 0 else 'ochre', (x, y + h, z - 0.1 * i), fatia((d, 1.8, d), 1), (3, g, 2))
    for g in OITO:
        b('ochre', (x, y - 0.5, z), fatia((10.8, 0.8, 10.8), 1), (3, g, 2))
    b('leather', (x, y + 3.2, z), (1.3, 4.6, 8.6), (3, 0, 2))
    for i in range(8):
        a = radians(45 * i + 22)
        b('brass', (x + 4.4 * sin(a), y + 0.3, z + 4.4 * cos(a)), (0.6, 0.6, 0.6), (0, 45 * i + 22, 0))
    b('iron', (x, y + 1.6, z + 4.6), (2.6, 1.0, 1.6))
    b('cal', (x, y + 3.2, z + 4.8), (1.2, 2.6, 1.2), (0, 20, 0))
    b('cal', (x + 0.6, y + 2.3, z + 5.3), (0.6, 1.6, 0.6), (0, 0, 8))
    b('fire', (x, y + 5.2, z + 4.8), (0.9, 1.7, 0.9), (0, 45, 0))
    b('fire', (x, y + 6.2, z + 4.7), (0.45, 1.0, 0.45), (0, 45, 6))
    for s in (-1, 1):
        b('leather', (x + s * 4.0, y - 2.6, z + 0.4), (0.4, 4.6, 1.0), (0, 0, s * 8))


def corda_andaime(k):
    """Rolo de corda a tiracolo com gancho de ferro, para quem trabalha pendurado."""
    b = Em(k, k.joint('Corda', 'root', (0, 9, 0)))
    from math import atan2, degrees
    for v, (rx, ry, m) in enumerate(((3.7, 5.2, 'linen'), (4.1, 5.7, 'cal'), (3.4, 4.8, 'linen'))):
        for i in range(12):
            a = tau * i / 12
            x, y = rx * sin(a), ry * cos(a)
            dx, dy = rx * cos(a), -ry * sin(a)
            b(m, (x + 0.4 * v, 9.8 + y, 2.7 - 0.55 * v if y < 3 else 1.4 - 0.4 * v), (1.0, 3.2, 1.0), (0, 0, -degrees(atan2(dx, dy))))
    b('leather', (3.2, 6.0, 3.0), (2.4, 1.3, 2.0), (0, 0, 30))
    b('steel', (4.6, 4.0, 3.2), (0.7, 3.4, 0.7))
    b('steel', (4.0, 2.2, 3.2), (1.9, 0.7, 0.7))
    b('steel', (3.2, 2.9, 3.2), (0.6, 1.7, 0.6), (0, 0, 12))
    b('iron', (4.6, 5.9, 3.2), (1.6, 0.6, 1.4))


def tocha(k):
    """Archote do Acendedor, preso no punho direito do cultista e apontado para a frente da mão."""
    b = Em(k, k.joint('Tocha', 'root', (-4.1, 11.9, 0)))
    x, y = -4.1, 11.2
    b('carv', (x, y, 5.0), (1.2, 1.2, 17.0), (0, 0, 10))
    b('leather', (x, y, 0.4), (1.6, 1.6, 4.2), (0, 0, 10))
    b('carvc', (x, y, -4.0), (1.7, 1.7, 1.4), (0, 0, 45))
    for z in (11.6, 14.0, 16.4):
        for g in OITO:
            b('linen' if z == 14.0 else 'piche', (x, y, z), fatia((3.4, 3.4, 2.5), 2), (0, 0, g))
    for g in range(6):
        a = radians(60 * g)
        b('iron', (x + 2.1 * cos(a), y + 2.1 * sin(a), 15.0), (0.6, 0.6, 7.6), (0, 0, 60 * g))
    for g in OITO:
        b('iron', (x, y, 11.0), fatia((4.4, 4.4, 0.8), 2), (0, 0, g))
    for i, (d, z, t, L) in enumerate(((0, 19.4, 2.9, 4.6), (0.9, 18.6, 1.8, 4.0), (-0.9, 18.8, 1.7, 5.0), (0.2, 22.4, 1.6, 4.4), (-0.2, 25.2, 0.8, 2.6))):
        b('fire', (x + d, y + 0.5 * (-1) ** i, z), (t, t, L), (0, 6 * d, 45 + 20 * i))


def carrinho(k):
    """Carrinho de mão blindado de tábuas, 1,9 m, cheio de pedra: a frente dele é o escudo do goblin."""
    c = k.joint('Carrinho', 'root', (0, 6.5, 24))
    b = Em(k, c)
    for s in (-1, 1):
        b('carv', (s * 6.0, 9.6, 12.0), (1.6, 1.7, 29.0), (-6, s * -5, 0))
        b('leather', (s * 7.2, 8.3, -0.2), (2.1, 2.1, 4.6), (-6, s * -5, 0))
        b('carvc', (s * 6.2, 4.6, 8.6), (1.6, 9.2, 1.7), (7, 0, s * 5))
        b('iron', (s * 6.4, 0.5, 9.0), (2.4, 0.9, 2.6))
        # laterais da caçamba, em duas tábuas inclinadas
        for i, y in enumerate((12.6, 16.2)):
            b('wood' if i else 'carvc', (s * (7.7 + 0.9 * i), y, 17.2), (1.2, 3.7, 19.6 + i), (0, 0, s * -14))
        for z in (9.8, 24.6):
            b('iron', (s * 8.9, 14.4, z), (0.8, 7.4, 1.5), (0, 0, s * -14))
    for i in range(4):
        b('carvc' if i % 2 else 'wood', (-5.2 + 3.45 * i, 10.8, 17.0), (3.4, 1.1, 19.0))
    b('wood', (0, 14.4, 7.2), (15.4, 7.0, 1.2), (-12, 0, 0))
    # frente: porta velha pregada como escudo, com ferragem, pontas e a marca do reino
    for i in range(5):
        b('wood' if i % 2 else 'carvc', (-7.4 + 3.7 * i, 14.6 + 0.4 * (i % 2), 28.0), (3.66, 18.8 - 0.7 * (i % 3), 1.5), (8, 0, 1.0 * (-1) ** i))
    for y in (8.6, 20.4):
        b('iron', (0, y, 28.9 + (y - 14) * 0.14), (19.4, 1.7, 1.0), (8, 0, 0))
        for x in (-7.6, -2.6, 2.6, 7.6):
            b('steel', (x, y, 29.6 + (y - 14) * 0.14), (0.9, 0.9, 0.8), (8, 0, 45))
    for g in OITO:
        b('iron', (0, 14.6, 29.3), fatia((7.4, 7.4, 1.0), 2), (8, 0, g))
        b('red', (0, 14.6, 29.9), fatia((5.4, 5.4, 0.7), 2), (8, 0, g))
    b('ouro', (0, 14.6, 30.4), (2.4, 2.4, 0.6), (8, 0, 45))
    for x, r in ((-8.6, 9), (0.0, -4), (8.6, -9)):
        b('osso' if x else 'steel', (x, 25.4, 27.0), (1.4, 4.8, 1.4), (22, 0, r))
    # carga de pedra e tijolo
    for i in range(15):
        a = 137 * i
        r = 1.1 + 0.42 * i
        t = 5.0 - 0.8 * (i % 4)
        b(('pedra', 'pedrac', 'tijolo', 'reboco')[i % 4], (max(-6, min(6, r * sin(radians(a)))), 18.4 - 0.30 * i + 1.2 * (i % 2), 17.0 + 1.2 * r * cos(radians(a))),
          (t, t * 0.66, t * 0.8), (9 * (i % 3), a, 11 * (-1) ** i))
    b('carv', (3.4, 22.4, 14.6), (1.0, 13.0, 1.0), (30, 0, 14))
    b('steel', (2.0, 27.6, 17.6), (4.4, 5.0, 0.7), (30, 0, 14))
    # roda
    j = Em(k, k.joint('Roda', c, (0, 5.6, 23.4)))
    roda(j, (0, 5.6, 23.4), 5.6, 1)


def entulho(k):
    """Monte de entulho que o carrinho derrama: pedra, tijolo e tábuas, com 2 m de largura e baixo."""
    b = Em(k, k.joint('Entulho', 'root', (0, 0, 0)))
    for g in OITO:
        b('terra', (0, 0.7, 0), fatia((28.0, 1.4, 20.0) if g in (0, 90) else (22.0, 1.4, 18.0), 1), (0, g, 0))
    for i in range(34):
        a, r = radians(137.5 * i), 2.25 * i ** 0.5
        t = 5.8 - 2.6 * i / 34 - 0.7 * (i % 3)
        y = max(1.0, 7.0 - 0.56 * r * 1.0)
        b(('pedra', 'pedrac', 'tijolo', 'reboco', 'tijolo')[i % 5], (1.25 * r * sin(a), y, 0.86 * r * cos(a)), (t, t * 0.62, t * 0.76), (17 * (i % 4) - 20, 53 * i, 13 * (i % 3) - 13))
    for x, y, z, g, r, L in ((-5, 7.4, 2, 34, 18, 18), (6, 6.0, -3, -28, -22, 16), (1, 4.0, 7, 80, 8, 15)):
        b('wood', (x, y, z), (L, 1.0, 2.8), (6, g, r))
        b('iron', (x, y + 0.6, z), (1.0, 0.5, 3.0), (6, g, r))
    b('iron', (-9.0, 4.4, -4.0), (0.8, 9.0, 0.8), (24, 0, 32))


# ---------------------------------------------------------------- cenário da obra
def _xis(b, x, y, z, larg, alto, mat='carvc', t=1.6, eixo='x'):
    from math import atan2, degrees, hypot
    L, g = hypot(larg, alto) * 0.98, degrees(atan2(alto, larg))
    for s in (-1, 1):
        if eixo == 'x':
            b(mat, (x, y, z + 0.6 * s), (L, t, t), (0, 0, s * g))
        else:
            b(mat, (x + 0.6 * s, y, z), (t, t, L), (s * g, 0, 0))


def andaime(k):
    """Andaime de 4 m de largura e 5,6 m de altura encostado no muro: dois pisos, escada, roldana, baldes e lona."""
    b = Em(k, k.joint('Andaime', 'root', (0, 0, 0)))
    X, Z = 30.0, 11.0
    for x in (-X, 0, X):
        for z in (-Z, Z):
            b('carv', (x, 45, z), (2.8, 90 if z > 0 else 84, 2.8), (0, 5 * (x > 0), 0.6 * (1 if x > 0 else -1)))
            b('pedra', (x, 1.6, z), (6.0, 3.2, 6.0), (0, 14 * (x > 0) + 5, 0))
            for y in (30, 60):
                b('linen', (x, y - 1.6, z), (3.8, 3.4, 3.8), (0, 5, 0))
    for y in (32.0, 62.0):
        for z in (-Z, Z):
            b('carvc', (0, y - 2.0, z), (66.0, 2.2, 2.2), (0, 0, 0.5))
        for i in range(6):
            b('wood' if i % 2 else 'carvc', (1.5 * (-1) ** i, y, -Z + 0.4 + 4.3 * i), (66.0 - 3 * (i % 3), 1.5, 4.2), (0, 0.6 * (-1) ** i, 0.4 * (-1) ** i))
        b('carvc', (0, y + 12.0, Z + 1.4), (64.0, 1.7, 1.5), (0, 0, -0.8))
    _xis(b, -15, 46.0, Z + 1.0, 28, 26)
    _xis(b, 15, 16.0, Z + 1.0, 28, 26)
    for s in (-1, 1):
        _xis(b, s * X, 46, 0, 20, 26, eixo='z')
    # escada entre o chão e o primeiro piso
    for s in (-1, 1):
        b('carvc', (-15 + s * 4.0, 18.0, Z + 6.5), (1.5, 40.0, 1.5), (-13, 0, 0))
    for i in range(7):
        b('wood', (-15, 3.5 + 5.0 * i, Z + 9.6 - 1.15 * i), (9.0, 1.2, 1.4))
    # materiais nos pisos
    for i in range(9):
        b('tijolo' if i % 2 else 'reboco', (16 + 5.2 * (i % 3), 34.6 + 3.2 * (i // 3), -3 + 1.3 * (i % 2)), (4.9, 3.0, 7.4), (0, 4 * (-1) ** i, 0))
    for x, y in ((-20, 64), (8, 64)):
        cilindro(b, 'carvc', (x, y + 4, 1), 7.4, 8.0)
        aro(b, 'iron', (x, y + 6.4, 1), 3.8, 0.9, 0.5, 8)
        cilindro(b, 'piche' if x > 0 else 'reboco', (x, y + 8.2, 1), 6.2, 0.6)
    # lona rasgada no alto e viga com roldana e balde pendurado para o lado da estrada
    for i in range(6):
        L = 17 - 2.6 * (i * 5 % 3)
        b('ochre' if i % 3 else 'linen', (-27 + 6.0 * i, 80 - L / 2 + 6, Z + 2.2 + 0.5 * (i % 2)), (5.9, L, 0.8), (5, 0, 2 * (-1) ** i))
    b('carv', (20, 88.0, 8.0), (3.0, 3.2, 40.0))
    b('iron', (20, 84.6, 24.0), (2.6, 4.6, 4.6), (45, 0, 0))
    corda(b, (20, 83, 25.6), (20, 58, 25.8), 0.8, 4)
    cilindro(b, 'wood', (20, 53.0, 25.8), 6.4, 7.4)
    for y in (51, 55.4):
        aro(b, 'iron', (20, y, 25.8), 3.3, 0.9, 0.5, 8)
    b('iron', (-30, 75, Z + 3.4), (1.0, 1.0, 5.0))
    b('iron', (-30, 71.4, Z + 5.6), (3.4, 0.7, 3.4))
    b('fire', (-30, 68.6, Z + 5.6), (2.4, 4.0, 2.4), (0, 45, 0))
    b('iron', (-30, 65.8, Z + 5.6), (3.4, 0.9, 3.4))


def guindaste(k):
    """Guindaste de roda de pisar, 7,4 m: mastro, lança sobre a estrada com bloco pendurado e a roda grande ao lado."""
    b = Em(k, k.joint('Guindaste', 'root', (0, 0, 0)))
    for i, (x, z) in enumerate(((-15, -11), (15, -11), (-15, 11), (15, 11))):
        b('pedra' if i % 2 else 'pedrac', (x, 2.4, z), (9, 4.8, 9), (0, 9 * i, 0))
    for s in (-1, 1):
        b('carv', (0, 6.0, s * 11), (42, 4.2, 4.2), (0, 0, 0.4))
        b('carv', (s * 14, 6.6, 0), (4.2, 4.0, 30))
        b('carvc', (s * 8.4, 26, 0), (3.0, 44, 3.0), (0, 0, s * 22))
        b('carvc', (0, 26, s * 7.6), (3.0, 44, 3.0), (s * -20, 0, 0))
    b('carv', (0, 52, 0), (6.4, 96, 6.4), (0, 4, 0))
    for y in (14, 46, 78, 97):
        b('iron', (0, y, 0), (7.6, 2.2, 7.6), (0, 4, 0))
    # lança em +Z: o jogo a vira para a estrada
    b('carv', (0, 100, 21), (4.6, 5.0, 86), (-9, 0, 0))
    b('carvc', (0, 82, 21), (3.2, 3.2, 52), (-42, 0, 0))
    b('iron', (0, 106.4, 62), (5.6, 6.0, 4.0), (-9, 0, 0))
    for g in OITO:
        b('iron', (0, 103.0, 63.5), fatia((2.0, 7.0, 7.0), 0), (g, 0, 0))
    b('pedrac', (0, 95.0, -20), (11, 11, 11), (4, 12, 0))
    b('iron', (0, 95.0, -20), (11.8, 2.0, 11.8), (4, 12, 0))
    corda(b, (0, 101, 66), (0, 74, 66.4), 0.9, 4)
    b('iron', (0, 72.0, 66.4), (3.0, 4.0, 1.4))
    for s in (-1, 1):
        b('linen', (s * 4.0, 67.6, 66.4), (0.9, 12.0, 0.9), (0, 0, s * 44))
    b('pedra', (0, 56.6, 66.4), (17, 13, 12), (0, 16, 2))
    b('linen', (0, 56.6, 66.4), (1.4, 13.8, 12.8), (0, 16, 2))
    b('linen', (0, 56.6, 66.4), (17.8, 1.4, 12.8), (0, 16, 2))
    # roda de pisar
    cx, cy, cz, R = 19.5, 27.0, 0.0, 19.0
    for s in (-1, 1):
        aro(b, 'carvc', (cx + s * 5.4, cy, cz), R, 1.8, 2.6, 16, 'x')
        for g in OITO:
            b('carv', (cx + s * 5.4, cy, cz), (1.5, R * 2, 1.7), (g + 11, 0, 0))
    for i in range(16):
        a = radians(22.5 * i)
        b('wood', (cx, cy + (R - 0.4) * cos(a), cz + (R - 0.4) * sin(a)), (12.0, 1.2, 5.6), (22.5 * i, 0, 0))
    cilindro(b, 'iron', (cx - 4, cy, cz), 4.4, 24, 0)
    corda(b, (4.6, 34, 3.6), (1.6, 97, 6.0), 0.8, 4)


def caldeirao_piche(k):
    """Caldeirão de piche fervendo sobre fornalha de tijolo, com pás e barris. 2,6 m de largura."""
    b = Em(k, k.joint('Caldeirao', 'root', (0, 0, 0)))
    n = 10
    for fila in range(3):
        for i in range(n):
            if fila < 2 and i in (0,):
                continue
            a = 360 * (i + 0.5 * (fila % 2)) / n
            b(('tijolo', 'reboco', 'tijolo', 'pedra')[(i + fila) % 4], (14.6 * sin(radians(a)), 2.6 + 4.7 * fila, 14.6 * cos(radians(a))), (9.4, 4.6, 5.6), (0, a, 2 * (-1) ** i))
    b('piche', (0, 0.8, 0), (22, 1.4, 22), (0, 20, 0))
    for i in range(10):
        a, r = 36 * i, 3 + 0.9 * i
        b('fire', (r * sin(radians(a)), 3.6 + 1.2 * (i % 3), r * cos(radians(a))), (2.8, 6.6 - (i % 3), 2.8), (8, a, 10 * (-1) ** i))
    for i in range(4):
        b('carve', (3 * (i - 1.5), 2.6, 10 + (i % 2)), (2.4, 2.4, 14), (4, 12 * (i - 1.5), 0))
    for h, d in ((15.0, 20), (19.4, 26), (24.0, 28), (28.0, 26)):
        cilindro(b, 'iron', (0, h, 0), d, 4.6)
    aro(b, 'steel', (0, 31.2, 0), 13.4, 2.4, 2.0, 12)
    cilindro(b, 'piche', (0, 30.4, 0), 23, 1.6)
    for x, z, t in ((3, 4, 4.4), (-5, 1, 3.4), (1, -6, 3.8), (6, -3, 2.4)):
        b('piche', (x, 31.4, z), (t, 1.6, t), (0, 30 * x, 0))
    for i, L in enumerate((13, 8, 16, 9, 11)):
        a = 72 * i + 20
        b('piche', (14.2 * sin(radians(a)), 30 - L / 2, 14.2 * cos(radians(a))), (3.0, L, 1.0), (0, a, 0))
    for s in (-1, 1):
        b('steel', (s * 15.2, 26, 0), (1.6, 6.4, 4.0))
    b('wood', (7, 40, 5), (1.7, 30, 1.7), (18, 0, -24))
    for i, (x, z) in enumerate(((25, 8), (24, -7), (-25, -3))):
        cilindro(b, 'carvc', (x, 7.4, z), 10.6, 14.8, 1, 10 * i)
        for y in (3.0, 11.8):
            aro(b, 'iron', (x, y, z), 5.5, 1.3, 0.6, 8)
        cilindro(b, 'piche', (x, 15.0, z), 8.6, 0.7)
        b('piche', (x + 3, 11.6, z + 4.6), (2.2, 6.6, 0.8), (0, 30, 0))
    b('piche', (21, 0.3, 17), (13, 0.6, 9), (0, 24, 0))


def pilha_obra(k):
    """Pilha de material: toras, blocos talhados, cavalete com serra e cesto de tijolo. 2,8 m de largura."""
    b = Em(k, k.joint('Pilha', 'root', (0, 0, 0)))
    for i, (y, z) in enumerate(((3.2, -7), (3.2, -0.4), (3.2, 6.2), (8.8, -3.7), (8.8, 2.9), (14.4, -0.4))):
        cilindro(b, 'carvc' if i % 2 else 'carv', (-6 + (i % 3), y, z), 6.4, 34, 0, 7 * i)
        for s in (-1, 1):
            b('cal', (-6 + (i % 3) + s * 17.1, y, z), (0.4, 4.2, 4.2), (45, 0, 0))
    for x in (-17, 5):
        b('linen', (x, 9.6, 0), (1.4, 17.6, 1.0), (0, 0, 2))
        b('carv', (x, 6.0, 10.6), (2.2, 12.6, 2.2), (-6, 0, 0))
    for i, (x, y, z, t) in enumerate(((20, 4.4, -4, 9), (20, 4.4, 6, 8.4), (29, 4.2, 1, 8.4), (22, 12.4, 0, 8.0))):
        b('pedra' if i % 2 else 'pedrac', (x, y, z), (t, t * 0.94, t), (0, 7 * i - 8, 1.5 * (-1) ** i))
    b('steel', (26, 16, 8), (0.6, 12, 3.6), (24, 20, -30))
    for i in range(6):
        b('tijolo' if i % 2 else 'reboco', (19 + 4.2 * (i % 3), 17.2 + 2.2 * (i // 3), 0.6), (4.0, 2.1, 6.2), (0, 10, 0))
    b('iron', (-6, 18.4, 3), (17, 2.6, 0.5), (8, 6, 3))
    b('wood', (3, 19.2, 3.6), (3.4, 4.4, 1.2), (8, 6, 10))


def pedra_erguida(k):
    """Lajes do calçamento arrancadas e empurradas para cima pelo golpe do Bate-Estaca. 1,9 m de altura."""
    b = Em(k, k.joint('Pedra', 'root', (0, 0, 0)))
    for i, (x, z, w, h, d, rx, rz) in enumerate((
            (0, 0, 11, 30, 8, 4, 3), (-7, 2, 8, 22, 7, 8, 16), (7, -1, 8, 24, 7, -6, -14), (-3, 7, 9, 16, 5, 22, 6), (5, 7, 7, 13, 5, 26, -12),
            (-11, -4, 6, 13, 6, -8, 28), (11, 4, 6, 12, 6, 10, -30), (0, -7, 9, 18, 5, -20, -3))):
        b('pedrac' if i % 2 else 'pedra', (x, h * 0.42, z), (w, h, d), (rx, 11 * i, rz))
        b('reboco', (x + 0.4, h * 0.72, z + d * 0.42), (w * 0.62, h * 0.24, 1.2), (rx, 11 * i, rz))
    for i in range(14):
        a = 137 * i
        r = 9.5 + 0.5 * i
        t = 4.0 - 0.7 * (i % 3)
        b('terra' if i % 3 else 'pedra', (r * sin(radians(a)), 0.9, r * cos(radians(a)) * 0.9), (t, t * 0.6, t * 0.8), (9 * (i % 3), a, 12 * (-1) ** i))


# ---------------------------------------------------------------- Bate-Estaca
ALTO = 44.0       # quanto o tronco desce até bater
TX, TZ = 64.0, -4.0


def _torre(b, s):
    x = s * TX
    for z in (-15, 13):
        b('carv', (x, 48, TZ + z), (6.0, 96, 6.0), (0, 0, 0))
        b('iron', (x, 4.6, TZ + z), (7.8, 9.2, 7.8))
        b('iron', (x, 60, TZ + z), (7.2, 2.6, 7.2))
        b('pedra', (x + s * 5, 3, TZ + z), (9, 6, 11), (0, 12 * s, 0))
    for y in (17, 46, 75):
        _xis(b, x, y, TZ - 1, 26, 26, eixo='z', t=2.4)
        b('carvc', (x, y + 14.5, TZ - 1), (4.6, 3.6, 30))
    for i in range(6):
        b('wood' if i % 2 else 'carvc', (x - s * 1.0, 8 + 7.4 * i, TZ + 16.8), (12.5, 7.2, 1.8), (0, 0, 1.2 * (-1) ** i))
    for x2 in (-4, 4):
        b('iron', (x + x2, 27, TZ + 18), (1.6, 44, 1.0))


def _maquina(b, quebrada=False):
    for s in (-1, 1):
        _torre(b, s)
    # muro de tábuas e pedra que fecha o desfiladeiro entre as torres
    for i in range(16):
        x = -54 + 7.2 * i
        if quebrada and 5 <= i <= 10:
            continue
        b(('carvc', 'wood', 'carv')[i % 3], (x, 19 + 1.6 * (i * 7 % 4), TZ - 11), (7.0, 38 + 3.2 * (i * 7 % 4), 2.6), (0, 0, 0.8 * (-1) ** i))
    for y in (11, 31):
        if not quebrada:
            b('iron', (0, y, TZ - 9), (118, 3.0, 1.6))
    for i in range(12):
        x = -57 + 10.4 * i
        t = 10.4 - 1.4 * (i % 3)
        b('pedra' if i % 2 else 'pedrac', (x, t * 0.38, TZ - 5 + 1.4 * (i % 2)), (t, t * 0.8, t * 0.8), (3, 14 * i, 0))
        if i % 2 and not (quebrada and 3 < i < 9):
            b('carv', (x, 11, TZ + 2), (2.4, 24, 2.4), (52, 0, 5 * (-1) ** i))


def bate_estaca(k):
    """Máquina de 8,6 m de largura e 6,4 m de altura que atravessa a estrada, com a varanda do Mestre no meio."""
    m = k.joint('Maquina', 'root', (0, 0, 0))
    b = Em(k, m)
    _maquina(b)
    for z in (-6, 6):
        b('carv', (0, 98, TZ + z + 6), (140, 5.0, 4.6))
        b('steel', (0, 101, TZ + z + 6), (136, 1.2, 2.2))
    for x in (-64, 64):
        b('carvc', (x, 100, TZ + 2), (8, 7, 34))
    # varanda do Mestre: piso, guarda-corpo, escada e dois caldeirões de piche
    for i in range(5):
        b('wood' if i % 2 else 'carvc', (0, 54, TZ - 28 + 5.0 * i), (58 - 2 * (i % 2), 2.0, 4.9), (0, 0.4 * (-1) ** i, 0))
    for x in (-26, 26):
        b('carv', (x, 27, TZ - 26), (4.4, 54, 4.4))
        b('carv', (x, 27, TZ - 8.6), (4.4, 54, 4.4))
        b('carvc', (x, 63, TZ - 6), (3.0, 18, 3.0))
        cilindro(b, 'iron', (x * 0.72, 59.4, TZ - 18), 12.0, 8.6)
        aro(b, 'steel', (x * 0.72, 64, TZ - 18), 6.0, 1.5, 1.0, 10)
        cilindro(b, 'piche', (x * 0.72, 63.8, TZ - 18), 10.4, 1.0)
        b('piche', (x * 0.72 + 2, 58, TZ - 11.7), (3.0, 11, 0.8))
        b('iron', (x, 74, TZ - 5), (4.4, 1.0, 4.4))
        b('glow', (x, 77.4, TZ - 5), (3.0, 5.4, 3.0), (0, 45, 0))
        b('iron', (x, 81, TZ - 5), (4.4, 1.0, 4.4))
    b('carvc', (0, 69, TZ - 5.4), (54, 2.4, 2.4))
    b('carvc', (0, 62, TZ - 5.4), (54, 1.8, 1.8))
    # estandarte do reino na varanda
    for i in range(5):
        b('red', (-11 + 5.5 * i, 46.5 - 1.2 * (i % 2), TZ - 4.0), (5.4, 15 + 2.4 * (i % 2), 0.9), (0, 0, 0.6 * (-1) ** i))
    for g in OITO:
        b('ouro', (0, 47, TZ - 3.2), fatia((9.4, 9.4, 0.8), 2), (0, 0, g))
    b('brass', (0, 47, TZ - 2.7), (4.0, 4.0, 0.7), (0, 0, 45))
    # engrenagem na torre da direita da tela e contrapeso na outra
    g_ = Em(k, k.joint('Engrenagem', m, (-TX + 2, 62, TZ + 20)))
    c = (-TX + 2, 62, TZ + 20)
    for g in OITO:
        g_('carv', c, fatia((23, 23, 3.4), 2), (0, 0, g))
        g_('iron', c, fatia((12, 12, 5.0), 2), (0, 0, g))
    for i in range(12):
        a = radians(30 * i)
        g_('carvc', (c[0] + 13 * sin(a), c[1] + 13 * cos(a), c[2]), (3.8, 5.6, 3.6), (0, 0, -30 * i))
    g_('steel', c, (4, 4, 7), (0, 0, 45))
    p = Em(k, k.joint('Contrapeso', m, (TX - 2, 98, TZ + 20)))
    corda(p, (TX - 2, 98, TZ + 20), (TX - 2, 54, TZ + 20.2), 1.2, 4)
    p('pedra', (TX - 2, 43, TZ + 20), (15, 21, 11), (0, 0, 1))
    for y in (37, 49):
        p('iron', (TX - 2, y, TZ + 20), (16.4, 2.6, 12.4), (0, 0, 1))
    # carro que corre nos trilhos, com as guias do tronco
    carro = k.joint('Carro', m, (0, 98, TZ + 6))
    c = Em(k, carro)
    c('carvc', (0, 104, TZ + 6), (24, 5, 22))
    c('iron', (0, 107, TZ + 6), (26, 1.6, 7))
    for s in (-1, 1):
        for z in (-6, 6):
            for g in OITO:
                c('iron', (s * 9, 103.6, TZ + 6 + z + (4 if z > 0 else -4)), fatia((6.4, 6.4, 1.8), 2), (0, 0, g))
        c('carv', (s * 10.0, 82, TZ + 6), (3.0, 44, 3.6))
        c('iron', (s * 10.0, 61, TZ + 6), (4.0, 3.0, 4.6))
        c('steel', (s * 8.3, 82, TZ + 6), (0.8, 42, 2.0))
    for g in OITO:
        c('iron', (0, 109.6, TZ + 6), fatia((4, 11, 11), 0), (g, 0, 0))
    # tronco com cabeça de ferro: a cara de um aríete, três garras e cintas
    t = Em(k, k.joint('Tronco', carro, (0, ALTO, TZ + 6)))
    z = TZ + 6
    cilindro(t, 'carv', (0, ALTO + 34, z), 13.6, 44)
    cilindro(t, 'carvc', (0, ALTO + 33, z), 14.0, 9, 1, 22)
    for y in (18, 28, 46, 54):
        aro(t, 'iron', (0, ALTO + y, z), 7.2, 2.6, 1.0, 8)
    cilindro(t, 'iron', (0, ALTO + 9.4, z), 16.6, 13)
    cilindro(t, 'steel', (0, ALTO + 2.6, z), 18.6, 4.0)
    for i in range(8):
        a = radians(45 * i)
        t('steel', (7.4 * sin(a), ALTO + 0.9, z + 7.4 * cos(a)), (3.4, 2.4, 3.4), (0, 45 * i, 0))
        t('brass', (8.7 * sin(a), ALTO + 12.6, z + 8.7 * cos(a)), (1.8, 1.8, 1.8), (45, 45 * i, 0))
    for s in (-1, 1):
        t('osso', (s * 9.6, ALTO + 12, z + 5.0), (3.0, 3.0, 9.0), (-34, s * 40, 0))
        t('glow', (s * 3.4, ALTO + 11.0, z + 8.6), (3.2, 1.6, 0.8), (0, 0, s * 14))
        t('steel', (s * 3.6, ALTO + 12.6, z + 8.6), (5.0, 1.5, 1.6), (0, 0, s * 16))
    t('dark', (0, ALTO + 6.6, z + 8.5), (8.6, 2.6, 0.8))
    for i in range(5):
        t('osso', (-3.4 + 1.7 * i, ALTO + 6.8 + 0.6 * (i % 2), z + 9.0), (1.1, 2.0, 0.7), (0, 0, 5 * (-1) ** i))
    corda(t, (0, ALTO + 56, z), (0, ALTO + 64, z + .1), 1.6, 2)
    k.joint('Varanda', m, (0, 55, TZ - 18))
    for i, (x, zz) in enumerate(((-44, TZ + 22), (44, TZ + 22), (0, TZ + 16))):
        k.joint('Conserto_%d' % (i + 1), m, (x, 0, zz))


def bate_estaca_quebrada(k):
    """A mesma máquina depois da parte 3: vigas partidas, tronco tombado, varanda no chão. O meio fica baixo."""
    b = Em(k, k.joint('Maquina', 'root', (0, 0, 0)))
    _maquina(b, True)
    # vigas dos trilhos quebradas, penduradas nas torres
    for s in (-1, 1):
        for z in (-6, 6):
            b('carv', (s * 47, 84, TZ + z + 6), (38, 5.0, 4.6), (0, 0, s * 42))
            for i in range(3):
                b('wood', (s * (32 - 1.2 * i), 69 - 3 * i, TZ + z + 5 + i), (1.5, 9 - 2 * i, 1.5), (0, 0, s * (46 + 12 * i)))
        b('carvc', (s * 64, 100, TZ + 2), (8, 7, 34))
        b('steel', (s * 47, 87, TZ + 6), (34, 1.2, 2.2), (0, 0, s * 42))
        corda(b, (s * 60, 96, TZ + 16), (s * 56, 50, TZ + 17), 1.1, 5)
    # tronco tombado de través, com a cabeça de ferro
    for g in OITO:
        b('carv', (6, 9, TZ + 2), fatia((62, 14, 14), 0), (g, 14, 5))
        b('iron', (-29, 6.4, TZ + 11), fatia((14, 17, 17), 0), (g, 14, 5))
        b('steel', (-37, 5.8, TZ + 13), fatia((4, 19, 19), 0), (g, 14, 5))
    for x in (-10, 8, 26):
        for g in OITO:
            b('iron', (x + 4, 9 + x * 0.08, TZ + 3 - x * 0.24), fatia((3, 16, 16), 0), (g, 14, 5))
    # varanda caída e tábuas soltas
    for i in range(9):
        b('wood' if i % 2 else 'carvc', (-30 + 8 * i, 5 + 3.4 * (i % 3), TZ - 14 + 2 * (i % 4)), (32 - 4 * (i % 3), 2.0, 4.8), (8 * (i % 3) - 6, 31 * i, 14 * (-1) ** i))
    for i in range(12):
        a = 137 * i
        r = 9 + 3.4 * i
        t = 7.4 - 1.3 * (i % 3)
        b(('pedra', 'pedrac', 'iron')[i % 3], (r * sin(radians(a)), t * 0.3, TZ + 4 + 0.35 * r * cos(radians(a))), (t, t * 0.6, t * 0.8), (6 * (i % 3), a, 9 * (-1) ** i))
    for x in (-19, 21):
        cilindro(b, 'iron', (x, 6, TZ + 14), 12, 9, 0, 9)
        b('piche', (x + 6, 0.5, TZ + 19), (17, 1.0, 10), (0, 18, 0))
    for i in range(3):
        b('red', (30 + 5 * i, 8 - 2 * i, TZ + 13), (5.4, 1.0, 12), (20, 24, 12))


# ---------------------------------------------------------------- Mestre Breu
BREU = dict(HUMANO, hip_y=13.0, ombro_y=25.4, pescoco_y=26.0, hip_x=2.7, ombro_x=7.4, tronco_w=11.2, tronco_d=7.4, perna_w=3.6, braco_w=3.7,
            cabeca=5.8, barriga=0.95, corcunda=1.6, maos=1.25, queixo=1.0, roupa='fuligem', peito='linen', cinto='iron', gola='fuligem', calca='wool',
            bota='dark', manga='linen', antebraco='skin', punho='leather', mao='leather', cabelo='piche', orelhas=False)


def breu(k):
    """Mestre de obras coberto de piche: avental de couro, barba escorrendo, panela de ferro com velas na cabeça, óculos
    de vidro, balde de piche no cinto e uma marreta de cabo comprido."""
    c = dict(BREU)
    pelvis, body, head = sem_feicoes(k, corpo, c)
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    cara = Rosto(k, head, cy, hs, hz, sobe=0.125, olho_x=0.23, sob_y=0.155)      # a barba é o queixo, o bigode é o canto da boca
    hy, sy, wy, ey, sx = c['hip_y'], c['ombro_y'], c['wy'], c['ey'], c['ombro_x']
    f = hz + hs * 0.5
    # avental em duas partes, com escorridos e remendo
    k.box('leather', body, (0, hy + 6.4, 5.6), (8.6, 10.4, 0.9), (4, 0, 0))
    pano(k, pelvis, hy + 1.6, 4.0, 10.0, 8.6, 'leather', 5, tras=False, lados=False, abre=0.1, barra='piche')
    for s in (-1, 1):
        k.box('couroc', body, (s * 3.4, sy - 1.6, 4.4), (1.5, 6.0, 1.0), (-14, 0, s * 8))
        k.box('brass', body, (s * 3.5, sy - 3.6, 5.6), (1.6, 1.6, 0.7), (0, 0, 45))
        k.box('couroc', body, (s * 4.8, hy + 4.0, 3.4), (0.9, 1.4, 6.0), (0, s * -20, 0))
    for x, y, w, L in ((-2.4, hy + 6.8, 2.8, 7.0), (0.6, hy + 4.6, 2.0, 9.0), (2.8, hy + 7.6, 1.7, 5.0)):
        k.box('piche', body, (x, y, 6.15), (w, L, 0.5), (4, 0, 0))
    k.box('ochre', body, (2.6, hy + 3.4, 6.2), (2.6, 2.4, 0.4), (4, 0, 8))
    # barba de piche em mechas que pingam, bigode e sobrancelhas pesadas
    for i in range(7):
        a = i / 6 - 0.5
        L = 6.6 - 5.5 * abs(a) + 0.8 * (i % 2)
        k.box('piche', 'Jaw', (a * hs * 1.02, cy - hs * 0.34 - L / 2, f + 0.5 - 2.6 * abs(a)), (hs * 0.22, L, 1.6), (-10, a * 60, a * 22))
        k.box('dark', 'Jaw', (a * hs * 0.96, cy - hs * 0.36 - L * 0.94, f + 0.9 - 2.6 * abs(a)), (hs * 0.11, 1.6, 0.9), (-10, a * 60, a * 22))
    for s in (-1, 1):
        k.box('piche', cara.osso['Mouth', s], (s * hs * 0.2, cy - hs * 0.22, f + hs * 0.13), (hs * 0.4, hs * 0.14, hs * 0.14), (0, 0, s * -16))
        k.box('piche', head, (s * hs * 0.5, cy - hs * 0.1, hz + 0.2), (hs * 0.13, hs * 0.72, hs * 0.5))
        # óculos: aro de latão e vidro aceso pela fornalha
        for g in OITO:
            k.box('brass', head, (s * hs * 0.23, cy + hs * 0.07, f + 0.3), fatia((hs * 0.42, hs * 0.42, 0.9), 2), (0, 0, g))
            k.box('glow', head, (s * hs * 0.23, cy + hs * 0.07, f + 0.75), fatia((hs * 0.28, hs * 0.28, 0.4), 2), (0, 0, g))
    k.box('leather', head, (0, cy + hs * 0.07, hz), (hs * 1.06, hs * 0.13, hs * 1.04))
    k.box('skin', head, (0, cy - hs * 0.06, f + hs * 0.14), (hs * 0.27, hs * 0.2, hs * 0.24), (12, 0, 0))
    # panela de ferro virada na cabeça, com alça, velas e piche escorrido
    y = cy + hs * 0.5
    for i, (h, d) in enumerate(((0.0, 1.42), (1.7, 1.3), (3.4, 1.2))):
        for g in OITO:
            k.box('iron', head, (0, y + h, hz - 0.1), fatia((hs * d, 1.9, hs * d), 1), (-3, g, 2))
    for g in OITO:
        k.box('steel', head, (0, y - 0.7, hz), fatia((hs * 1.56, 0.9, hs * 1.56), 1), (-3, g, 2))
    for s in (-1, 1):
        k.box('iron', head, (s * hs * 0.82, y + 1.4, hz), (1.8, 0.9, 3.4), (0, 0, s * 12))
    for x, z, h in ((-2.0, 0.6, 2.8), (0.4, -1.0, 3.8), (2.3, 1.0, 2.2)):
        k.box('cal', head, (x, y + 4.2 + h / 2, hz + z), (1.3, h, 1.3), (0, 30 * x, 0))
        k.box('cal', head, (x + 0.6, y + 4.6, hz + z + 0.4), (0.8, 1.2, 0.8))
        k.box('glow', head, (x, y + 5.0 + h, hz + z), (0.9, 1.9, 0.9), (0, 45, 0))
    for x, L in ((-2.6, 2.8), (0.2, 1.8), (2.4, 3.4)):
        k.box('piche', head, (x, y + 3.6 - L / 2, f + 1.1), (1.2, L, 0.5))
    # ombreiras de tábua e mangas arregaçadas, braços sujos
    for lado, s in (('L', 1), ('R', -1)):
        for i in range(3):
            k.box('carvc' if i % 2 else 'wood', 'Shoulder_' + lado, (s * (sx + 0.6 + 1.0 * i), sy + 1.5 - 1.3 * i, 0), (3.6, 1.1, 7.0 - 0.6 * i), (0, 0, s * (-20 - 13 * i)))
            for z in (-2.4, 2.4):
                k.box('iron', 'Shoulder_' + lado, (s * (sx + 0.9 + 1.0 * i), sy + 2.1 - 1.3 * i, z), (0.8, 0.8, 0.8), (0, 0, s * (-20 - 13 * i)))
        k.box('linen', 'Shoulder_' + lado, (s * sx, ey + 1.0, 0), (4.6, 1.6, 4.9), (0, 0, s * 3))
        k.box('piche', 'Elbow_' + lado, (s * sx, wy + 2.6, 0.3), (3.8, 3.0, 4.2))
        k.box('piche', 'Elbow_' + lado, (s * (sx + 0.4), ey - 2.2, 1.0), (3.0, 1.6, 2.6), (0, 0, s * 20))
        k.box('iron', 'Knee_' + lado, (s * c['hip_x'], c['ky'], 2.0), (3.6, 3.2, 1.2), (-6, 0, 0))
    # nas costas: rolo de projetos, trena e colher de pedreiro
    for i, (x, r) in enumerate(((-2.6, 18), (-0.4, 8), (1.8, -10))):
        cilindro(Em(k, body), 'perg' if i % 2 == 0 else 'cal', (x, sy - 3.6 + i, -6.4), 2.6, 13 - i)
    k.box('leather', body, (-0.4, sy - 4.8, -6.6), (8.4, 2.0, 3.6), (0, 0, 3))
    k.box('leather', body, (0, hy + 7.4, -4.4), (1.8, 13.0, 0.9), (0, 0, 32))
    # balde de piche e ferramentas no cinto
    cilindro(Em(k, pelvis), 'wood', (6.6, hy - 3.6, 1.0), 5.2, 5.4)
    aro(Em(k, pelvis), 'iron', (6.6, hy - 2.4, 1.0), 2.7, 0.8, 0.5, 8)
    cilindro(Em(k, pelvis), 'piche', (6.6, hy - 0.8, 1.0), 4.4, 0.5)
    k.box('steel', pelvis, (-6.2, hy - 2.8, 1.6), (0.7, 5.6, 3.0), (14, 0, 4))
    k.box('wood', pelvis, (-6.2, hy + 0.6, 0.8), (1.2, 2.8, 1.2), (14, 0, 4))
    # marreta: cabo de 2 m e cabeça de ferro com cintas
    m = wy - 1.7
    b = Em(k, 'Wrist_R')
    b('carv', (-sx, m, 9.0), (1.8, 1.8, 34.0), (0, 0, 12))
    b('leather', (-sx, m, -1.0), (2.2, 2.2, 8.0), (0, 0, 12))
    b('leather', (-sx, m, 12.0), (2.2, 2.2, 5.0), (0, 0, 12))
    b('iron', (-sx, m, -8.4), (2.6, 2.6, 1.8), (0, 0, 45))
    for g in OITO:
        b('iron', (-sx, m, 26.0), fatia((9.4, 17.0, 9.4), 1), (0, g, 0))
        for s in (-1, 1):
            b('steel', (-sx, m + s * 8.6, 26.0), fatia((10.6, 3.0, 10.6), 1), (0, g, 0))
            b('brass', (-sx, m + s * 5.6, 26.0), fatia((10.0, 1.1, 10.0), 1), (0, g, 0))
    b('steel', (-sx, m, 31.4), (3.6, 3.6, 2.4), (0, 0, 45))
    b('piche', (-sx + 1.0, m + 4.0, 30.8), (3.6, 7.0, 0.8))
    # rosto (mr_lib/rosto.py): sobrancelha por cima do aro, tampa de latão que desce no vidro, pupila atrás do vidro aceso
    for s in (-1, 1):
        cara.bloco('piche', s * 0.24, 0.225, 0.34, 0.07, -0.03, 0.285, (0, 0, 0), ('Brow', s))
        cara.bloco('couroc', s * 0.23, 0.255, 0.31, 0.18, -0.02, 0.238, (0, 0, 0), ('Lid', s))
        cara.bloco('dark', s * 0.225, 0.06, 0.085, 0.125, 0.0, 0.224, (0, 0, 0), ('Eye', s))
        cara.bloco('skin', s * 0.30, -0.175, 0.24, 0.09, -0.06, 0.09, (0, 0, 0), ('Cheek', s))
    cara.bloco('dark', 0, -0.40, 0.34, 0.22, -0.06, 0.026)
    cara.bloco('pena', 0, -0.335, 0.22, 0.045, -0.03, 0.040)
    cara.bloco('skin', 0, -0.395, 0.44, 0.21, -0.2, 0.066, (0, 0, 0), 'Jaw')


def anima_breu(editor):
    from mr_lib.batalha_anima import suave
    from mr_lib.run_piloto_anima import _chaves
    g = set(editor.group_names)
    hy = editor.rest_point('Pelvis')[1]
    pe = dict(Hip_L=(-24, 0, 8), Knee_L=(34, 0, 0), Ankle_L=(-10, 0, 0), Hip_R=(18, 0, -8), Knee_R=(20, 0, 0), Ankle_R=(-32, 0, 0))
    # A marreta descansa no ombro direito.
    base = dict(Body=(6, 0, 0), Head=(-4, 0, 0), Shoulder_L=(-14, 0, 16), Elbow_L=(-46, 0, 0), Shoulder_R=(-18, 0, -14), Elbow_R=(-116, 0, 0), Wrist_R=(-18, 0, 0))

    def laco(nome, D, quadro, n=24):
        clip = editor.animation(nome, duration=D, loop=True)
        _chaves(clip, [(D * i / n, quadro(tau * i / n)) for i in range(n + 1)], g)

    laco('Idle', 1.8, lambda p: dict(base, Pelvis=((0, 0, 0), (0, -0.5 - 0.4 * sin(p), 0)), Body=(6 + 3 * sin(p), 3 * sin(p), 0), Head=(-4 - 3 * sin(p + .5), 8 * sin(p), 0),
                                    Shoulder_R=(-18 - 5 * sin(p), 0, -14), Shoulder_L=(-14 + 5 * sin(p), 0, 16)))
    laco('Walk', 0.9, lambda p: dict(base, Pelvis=((0, 6 * sin(p), 3 * sin(p)), (0.6 * sin(p), 0.7 * abs(cos(p)) - 0.6, 0)), Body=(12, -8 * sin(p), 0),
                                    Hip_L=(-34 * sin(p), 0, 4), Knee_L=(14 + 30 * max(0, cos(p)), 0, 0), Hip_R=(34 * sin(p), 0, -4), Knee_R=(14 + 30 * max(0, -cos(p)), 0, 0),
                                    Shoulder_L=(30 * sin(p), 0, 14)))
    laco('Stunned', 1.2, lambda p: dict(Pelvis=((0, 0, 0), (0, -2.8 - 0.6 * sin(p), -0.8)), Body=(36 + 6 * sin(p), 0, 3 * sin(p)), Head=(-4 + 9 * sin(p + .6), 8 * sin(p), 0),
                                       Shoulder_L=(-58, 0, 14), Elbow_L=(-16, 0, 0), Shoulder_R=(-44, 0, -10), Elbow_R=(-10, 0, 0), Wrist_R=(70, 0, 0),
                                       Hip_L=(-38, 0, 14), Knee_L=(54, 0, 0), Ankle_L=(-16, 0, 0), Hip_R=(-38, 0, -14), Knee_R=(54, 0, 0), Ankle_R=(-16, 0, 0)))
    # Marretada de cima.
    arma = dict(pe, Pelvis=((-6, -10, 0), (0, -0.8, -1.8)), Body=(-24, -12, 0), Head=(16, 10, 0), Shoulder_R=(-178, 0, -8), Elbow_R=(-50, 0, 0), Wrist_R=(10, 0, 0), Shoulder_L=(-160, 0, 6), Elbow_L=(-66, 0, 0))
    solta = dict(pe, Pelvis=((12, 8, 0), (0, -3.6, 3.4)), Body=(50, 8, 0), Head=(-32, -8, 0), Shoulder_R=(-58, 0, 4), Elbow_R=(-6, 0, 0), Wrist_R=(74, 0, 0), Shoulder_L=(-52, 0, -10), Elbow_L=(-20, 0, 0),
                 Hip_L=(-58, 0, 8), Knee_L=(58, 0, 0))
    suave(editor, g, 'Windup', [(0, base), (.3, arma, 'out'), (.8, dict(arma, Body=(-30, -16, 0)), 'lin')])
    suave(editor, g, 'Strike', [(0, arma), (.09, solta, 'in'), (.17, dict(solta, Pelvis=((9, 8, 0), (0, -2.8, 3.2)))), (.24, solta), (.42, solta), (.72, base)], 60)
    # Varrida de lado a lado, na altura do peito.
    lado = dict(pe, Pelvis=((0, -30, 0), (0, -1.6, -0.6)), Body=(8, -58, 0), Head=(-4, 72, 0), Shoulder_R=(-70, -46, 0), Elbow_R=(-24, 0, 0), Wrist_R=(64, 0, 0), Shoulder_L=(-70, -30, 0), Elbow_L=(-58, 0, 0))
    varre = dict(pe, Pelvis=((0, 34, 0), (0, -2.2, 1.6)), Body=(14, 62, 0), Head=(-8, -70, 0), Shoulder_R=(-78, 52, 0), Elbow_R=(-8, 0, 0), Wrist_R=(74, 0, 0), Shoulder_L=(-40, 30, 20), Elbow_L=(-50, 0, 0))
    suave(editor, g, 'Sweep_Windup', [(0, base), (.3, lado, 'out'), (1.0, dict(lado, Body=(8, -66, 0)), 'lin')])
    suave(editor, g, 'Sweep', [(0, lado), (.06, dict(lado, Body=(10, -20, 0), Shoulder_R=(-76, 0, 0), Pelvis=((0, 0, 0), (0, -2, .6))), 'in'), (.15, varre, 'lin'), (.36, varre), (.66, base)], 60)
    # Luta a pé de perto. O tempo do contato de cada clipe é o de mestre_breu.gd (GOLPES).
    # Corte da direita para a esquerda, volta da esquerda para a direita e esmagada: cada um parte da pose em que o outro acaba.
    dir_ = dict(pe, Pelvis=((0, -34, 0), (-0.8, -1.4, -1.6)), Body=(-4, -52, -6), Head=(4, 74, 0), Shoulder_R=(-104, -40, -16), Elbow_R=(-44, 0, 0), Wrist_R=(34, 0, 0), Shoulder_L=(-84, -26, 0), Elbow_L=(-64, 0, 0))
    meio = dict(pe, Pelvis=((6, 0, 0), (0, -2.6, 2.4)), Body=(24, 4, 0), Head=(-18, 0, 0), Shoulder_R=(-74, 0, 0), Elbow_R=(-6, 0, 0), Wrist_R=(74, 0, 0), Shoulder_L=(-58, 0, 0), Elbow_L=(-40, 0, 0))
    esq = dict(pe, Pelvis=((4, 36, 0), (0.8, -2.0, 2.0)), Body=(12, 58, 6), Head=(-10, -72, 0), Shoulder_R=(-88, 50, 10), Elbow_R=(-20, 0, 0), Wrist_R=(60, 0, 0), Shoulder_L=(-34, 26, 26), Elbow_L=(-58, 0, 0),
               Hip_L=(-44, 0, 8), Knee_L=(48, 0, 0), Hip_R=(26, 0, -8), Knee_R=(14, 0, 0))
    esq2 = dict(esq, Pelvis=((-2, 40, 0), (0.8, -1.2, 0.6)), Body=(2, 66, 6), Shoulder_R=(-104, 58, 14), Elbow_R=(-40, 0, 0))
    fim_d = dict(pe, Pelvis=((4, -30, 0), (-0.8, -2.2, 2.6)), Body=(14, -50, -4), Head=(-10, 66, 0), Shoulder_R=(-74, -44, -10), Elbow_R=(-8, 0, 0), Wrist_R=(70, 0, 0), Shoulder_L=(-60, -20, 0), Elbow_L=(-50, 0, 0),
                 Hip_R=(-46, 0, -8), Knee_R=(50, 0, 0), Ankle_R=(-6, 0, 0), Hip_L=(24, 0, 8), Knee_L=(16, 0, 0), Ankle_L=(-34, 0, 0))
    suave(editor, g, 'Cut_R', [(0, base), (.34, dir_, 'out'), (.5, dict(dir_, Body=(-6, -60, -6)), 'lin'), (.55, meio, 'in'), (.61, esq, 'lin'), (.75, esq2, 'out')], 60)
    suave(editor, g, 'Cut_L', [(0, esq2), (.38, dict(esq2, Body=(0, 72, 8), Pelvis=((-4, 44, 0), (0.8, -0.8, -0.4))), 'out'), (.5, meio, 'in'), (.56, fim_d, 'lin'), (.72, fim_d)], 60)
    suave(editor, g, 'Smash', [(0, fim_d), (.3, arma, 'out'), (.6, dict(arma, Body=(-34, -14, 0), Pelvis=((-8, -10, 0), (0, 0.6, -2.4))), 'lin'), (.7, solta, 'in'), (.78, dict(solta, Pelvis=((9, 8, 0), (0, -2.6, 3.2))), 'out'), (.85, solta), (1.15, solta), (1.5, base)], 60)
    # Empurrão com o cabo atravessado: contra-ataque curto.
    encolhe = dict(pe, Pelvis=((-4, -16, 0), (0, -2.2, -2.0)), Body=(-8, -24, 0), Head=(6, 26, 0), Shoulder_R=(-34, -30, -6), Elbow_R=(-118, 0, 0), Wrist_R=(-10, 70, 0), Shoulder_L=(-40, -20, 0), Elbow_L=(-112, 0, 0))
    estica = dict(pe, Pelvis=((8, 10, 0), (0, -2.8, 4.4)), Body=(22, 12, 0), Head=(-20, -10, 0), Shoulder_R=(-84, -14, -4), Elbow_R=(-14, 0, 0), Wrist_R=(0, 84, 0), Shoulder_L=(-86, 0, 6), Elbow_L=(-12, 0, 0), Hip_L=(-58, 0, 6), Knee_L=(54, 0, 0))
    suave(editor, g, 'Shove', [(0, base), (.24, encolhe, 'out'), (.37, dict(encolhe, Body=(-12, -28, 0)), 'lin'), (.44, estica, 'in'), (.6, estica), (.9, base)], 60)
    # Guarda: marreta atravessada na frente do peito. Aguenta, treme e quebra.
    guarda = dict(pe, Pelvis=((2, 0, 0), (0, -2.6, -0.4)), Body=(14, 0, 0), Head=(-12, 0, 0), Shoulder_R=(-62, 6, 0), Elbow_R=(-68, 0, 0), Wrist_R=(0, 88, 0), Shoulder_L=(-66, 0, 4), Elbow_L=(-62, 0, 0))
    laco('Guard', 1.2, lambda p: dict(guarda, Body=(14 + 2 * sin(p), 2 * sin(p), 0), Pelvis=((2, 0, 0), (0, -2.6 - 0.3 * sin(p), -0.4))))
    suave(editor, g, 'Guard_Hit', [(0, guarda), (.05, dict(guarda, Pelvis=((-6, 4, 0), (0, -3.2, -2.4)), Body=(2, 6, 0), Head=(6, 0, 0), Shoulder_R=(-48, 6, 0), Elbow_R=(-88, 0, 0)), 'out'), (.24, guarda)], 60)
    abre = dict(Pelvis=((-14, 12, 0), (0, -1.8, -3.4)), Body=(-26, 20, 8), Head=(-18, -20, 8), Shoulder_L=(-70, 0, 70), Elbow_L=(-24, 0, 0), Shoulder_R=(-120, 0, -62), Elbow_R=(-20, 0, 0), Wrist_R=(30, 0, 0),
                Hip_L=(-34, 0, 10), Knee_L=(30, 0, 0), Hip_R=(24, 0, -12), Knee_R=(34, 0, 0), Ankle_R=(-30, 0, 0))
    curva = dict(pe, Pelvis=((6, 0, 0), (0, -3.4, -1.6)), Body=(34, -6, 0), Head=(-2, 8, 6), Shoulder_L=(-50, 0, 20), Elbow_L=(-24, 0, 0), Shoulder_R=(-40, 0, -14), Elbow_R=(-14, 0, 0), Wrist_R=(66, 0, 0))
    suave(editor, g, 'Guard_Break', [(0, guarda), (.1, abre, 'out'), (.34, dict(abre, Body=(-30, 24, 10))), (.62, curva, 'in'), (1.1, dict(curva, Body=(38, 4, 0), Head=(6, -8, -6))), (1.4, base)], 60)
    # Salto com a marreta: agacha, voa e crava.
    agacha = dict(Pelvis=((10, 0, 0), (0, -5.0, -1.0)), Body=(30, -10, 0), Head=(-28, 8, 0), Shoulder_R=(16, 0, -20), Elbow_R=(-60, 0, 0), Wrist_R=(30, 0, 0), Shoulder_L=(20, 0, 20), Elbow_L=(-50, 0, 0),
                  Hip_L=(-74, 0, 12), Knee_L=(96, 0, 0), Ankle_L=(-26, 0, 0), Hip_R=(-74, 0, -12), Knee_R=(96, 0, 0), Ankle_R=(-26, 0, 0))
    voa = dict(arma, Pelvis=((-12, 0, 0), (0, 1.0, 0)), Body=(-34, 0, 0), Hip_L=(-50, 0, 10), Knee_L=(84, 0, 0), Hip_R=(10, 0, -10), Knee_R=(70, 0, 0), Ankle_R=(20, 0, 0))
    crava = dict(solta, Pelvis=((10, 6, 0), (0, -4.8, 3.0)), Body=(36, 8, 0), Head=(-26, -8, 0), Shoulder_R=(-76, 0, 4), Shoulder_L=(-68, 0, -10), Hip_L=(-88, 0, 10), Knee_L=(88, 0, 0), Hip_R=(-8, 0, -8), Knee_R=(84, 0, 0), Ankle_R=(10, 0, 0))
    suave(editor, g, 'Leap', [(0, base), (.4, agacha, 'out'), (.5, agacha), (.62, voa, 'out'), (.92, dict(voa, Body=(-38, 0, 0)), 'lin'), (1.0, crava, 'in'), (1.4, crava), (1.8, base)], 60)
    # Investida: baixa a cabeça com a marreta atravessada, corre (de 0,8 a 1,4 s é um laço de duas passadas) e se esborracha.
    bufa = dict(guarda, Pelvis=((10, -14, 0), (0, -4.2, -3.0)), Body=(30, -16, 0), Head=(-26, 22, 0), Hip_L=(-66, 0, 8), Knee_L=(74, 0, 0), Ankle_L=(-18, 0, 0), Hip_R=(16, 0, -8), Knee_R=(44, 0, 0), Ankle_R=(-40, 0, 0))
    def corre(u):
        p = tau * u
        return dict(guarda, Pelvis=((16, 9 * sin(p), 3 * sin(p)), (0.6 * sin(p), -2.4 + 1.8 * abs(cos(p)), 0)), Body=(30, -16 * sin(p), 0), Head=(-34, 6 * sin(p), 0),
                    Hip_L=(-20 - 46 * sin(p), 0, 4), Knee_L=(24 + 58 * max(0, cos(p)), 0, 0), Ankle_L=(-8, 0, 0), Hip_R=(-20 + 46 * sin(p), 0, -4), Knee_R=(24 + 58 * max(0, -cos(p)), 0, 0), Ankle_R=(-8, 0, 0))
    esborracha = dict(abre, Pelvis=((-20, -6, 0), (0, -2.4, -4.0)), Body=(-20, -10, -6), Head=(-26, 12, -8))
    suave(editor, g, 'Charge', [(0, base), (.3, bufa, 'out'), (.5, dict(bufa, Pelvis=((12, -18, 0), (0, -4.8, -4.0)), Body=(34, -20, 0))), (.68, bufa)]
          + [(.8 + .05 * i, corre(i / 12), 'lin') for i in range(13)]
          + [(1.48, dict(guarda, Pelvis=((20, 0, 0), (0, -3.0, 2.6)), Body=(24, 0, 0), Head=(10, 0, 0)), 'in'), (1.62, esborracha, 'out'), (1.86, dict(curva, Body=(30, 10, 0))), (2.1, dict(curva))], 60)
    # Giro: enrola para a direita dele e roda com a marreta esticada (de 0,9 a 1,5 s é um laço de uma volta). Termina tonto.
    abre_perna = dict(Hip_L=(-30, 0, 20), Knee_L=(46, 0, 0), Ankle_L=(-16, 0, 0), Hip_R=(-30, 0, -20), Knee_R=(46, 0, 0), Ankle_R=(-16, 0, 0))
    roda = lambda a: dict(abre_perna, Pelvis=((4, a, 0), (0, -2.8 + .5 * sin(radians(2 * a)), 0)), Body=(10, 26, 0), Head=(-10, 22, 0), Shoulder_R=(-80, 22, 0), Elbow_R=(-6, 0, 0), Wrist_R=(74, 0, 0),
                          Shoulder_L=(-64, 14, 10), Elbow_L=(-44, 0, 0))
    suave(editor, g, 'Spin', [(0, base), (.3, lado, 'out'), (.66, dict(lado, Body=(8, -70, 0), Pelvis=((0, -40, 0), (0, -2.6, -1.0)))), (.9, roda(0), 'in')]
          + [(.9 + .05 * i, roda(30 * i), 'lin') for i in range(1, 13)]
          + [(1.75, dict(curva, Pelvis=((6, 400, 5), (2.0, -3.2, 0)), Body=(26, 20, 8)), 'out'), (2.1, dict(curva, Pelvis=((6, 360, 0), (0, -3.4, -1.6))))], 60)
    # Balde de piche: busca atrás e despeja à frente, com a esquerda.
    pega = dict(Body=(-10, 44, 0), Head=(8, -34, 0), Shoulder_L=(58, 0, 20), Elbow_L=(-30, 0, 0), Shoulder_R=(-18, 0, -20), Elbow_R=(-116, 0, 0), Wrist_R=(-18, 0, 0))
    joga = dict(pega, Body=(30, -34, 0), Head=(-20, 26, 0), Shoulder_L=(-118, 0, 6), Elbow_L=(-4, 0, 0))
    suave(editor, g, 'Throw', [(0, base), (.34, pega, 'out'), (.5, joga, 'in'), (.75, joga), (1.05, base)])
    grita = dict(pe, Body=(-14, 0, 0), Head=(-24, 0, 0), Shoulder_L=(-150, 0, 34), Elbow_L=(-24, 0, 0), Shoulder_R=(-24, 0, -30), Elbow_R=(-100, 0, 0), Wrist_R=(-18, 0, 0))
    aponta = dict(grita, Body=(16, -14, 0), Head=(-8, 10, 0), Shoulder_L=(-86, 0, 4), Elbow_L=(0, 0, 0))
    suave(editor, g, 'Shoot', [(0, base), (.26, grita, 'out'), (.56, grita), (.7, aponta, 'in'), (1.0, aponta), (1.25, base)])
    # Queda da varanda: cai de braços abertos, bate de barriga e levanta.
    q = hy - 5.0
    ar = dict(Pelvis=((34, 0, 0), (0, 2, 0)), Body=(-18, 0, 0), Head=(-26, 0, 0), Shoulder_L=(-120, 0, 60), Elbow_L=(-20, 0, 0), Shoulder_R=(-120, 0, -60), Elbow_R=(-20, 0, 0),
              Hip_L=(24, 0, 14), Knee_L=(50, 0, 0), Hip_R=(-14, 0, -14), Knee_R=(70, 0, 0))
    chao = dict(Pelvis=((86, 0, 0), (0, -q, 0)), Head=(-34, 20, 0), Shoulder_L=(-150, 0, 40), Elbow_L=(-20, 0, 0), Shoulder_R=(-150, 0, -40), Elbow_R=(-20, 0, 0), Hip_L=(6, 0, 12), Knee_L=(20, 0, 0), Hip_R=(2, 0, -12), Knee_R=(10, 0, 0))
    joelho = dict(Pelvis=((20, 0, 0), (0, -q * 0.62, 0)), Body=(30, 0, 0), Head=(-10, 0, 0), Shoulder_L=(-60, 0, 14), Elbow_L=(-10, 0, 0), Shoulder_R=(-60, 0, -14), Elbow_R=(-30, 0, 0), Wrist_R=(50, 0, 0),
                  Hip_L=(-96, 0, 10), Knee_L=(96, 0, 0), Hip_R=(-10, 0, -8), Knee_R=(100, 0, 0), Ankle_R=(40, 0, 0))
    suave(editor, g, 'Fall', [(0, base), (.12, ar, 'out'), (.5, dict(ar, Shoulder_L=(-160, 0, 70), Shoulder_R=(-80, 0, -70)), 'lin'), (.62, chao, 'in'), (.74, dict(chao, Pelvis=((80, 0, 4), (0, -q + 2, 0))), 'out'),
                              (.86, chao, 'in'), (1.3, chao), (1.75, joelho), (2.2, base)])
    costas = dict(Pelvis=((-88, 0, 0), (0, -q, 0)), Head=(10, 28, 0), Shoulder_L=(-140, 0, 54), Elbow_L=(-20, 0, 0), Shoulder_R=(-120, 0, -66), Elbow_R=(-20, 0, 0), Hip_L=(-18, 0, 16), Knee_L=(34, 0, 0), Hip_R=(-6, 0, -16), Knee_R=(14, 0, 0))
    tonteia = dict(Pelvis=((-8, 20, 0), (0, -1.5, -1)), Body=(-14, 16, 8), Head=(-20, -30, 10), Shoulder_L=(-40, 0, 50), Elbow_L=(-50, 0, 0), Shoulder_R=(-20, 0, -40), Elbow_R=(-20, 0, 0), Wrist_R=(60, 0, 0), Hip_L=(-20, 0, 8), Knee_L=(30, 0, 0))
    suave(editor, g, 'Death', [(0, base), (.18, tonteia, 'out'), (.42, dict(tonteia, Pelvis=((-14, -16, 0), (0, -2, -2)), Head=(-10, 26, -10))), (.8, costas, 'in'), (.92, dict(costas, Pelvis=((-82, 0, 4), (0, -q + 2.4, 0))), 'out'), (1.04, costas, 'in'), (1.5, costas)])


PECAS = dict(prop_run_capacete_obra_01=capacete_obra, prop_run_corda_andaime_01=corda_andaime, prop_run_tocha_01=tocha, prop_run_carrinho_01=carrinho,
             prop_run_entulho_01=entulho, prop_run_andaime_01=andaime, prop_run_guindaste_01=guindaste, prop_run_caldeirao_piche_01=caldeirao_piche,
             prop_run_pilha_obra_01=pilha_obra, prop_run_pedra_erguida_01=pedra_erguida, prop_bate_estaca_01=bate_estaca,
             prop_bate_estaca_quebrada_01=bate_estaca_quebrada, char_inimigo_breu_01=breu)


def build(asset: str):
    k = Kit(asset)
    PECAS[asset](k)
    return k.b


def ciclos(editor, asset):
    from mr_lib.arma_na_mao import assenta
    from mr_lib.maos_no_chao import maos, mede
    anima_breu(editor)
    maos(editor)
    mede(editor)
    assenta(editor)     # a cabeça da marreta para no chão, em vez de sumir embaixo dele
