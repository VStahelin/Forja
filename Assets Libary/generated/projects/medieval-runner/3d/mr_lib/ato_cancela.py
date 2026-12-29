"""Peças do ato 1 de Stonepass, A Cancela (26/12/2026): cancela, mobs do pedágio, posto de descanso, frasco,
Carroça-Forte e o cocheiro dela. Método dos monstros: caixas rígidas em juntas, 16 unidades por metro, frente em
+Z, pintura orgânica do pinta2.

Peças que o Godot prende numa junta (saco, chapéu) já vêm nas coordenadas do corpo do goblin de monstros.py.
A Carroça-Forte tem as mesmas juntas e encaixes da prop_carroca_guerra_01, e a tombada segue o jeito da
prop_carroca_quebrada_01: o repouso é ela caída, e o clipe Break começa com ela em pé.
"""
from __future__ import annotations

from math import cos, sin, pi, radians, tau

from mr_lib import aldeoes
from mr_lib.aldeoes import HUMANO
from mr_lib.carroca_guerra import Em, _Chao, eixo, lanterna, roda, saco, varais, EIXO_F, EIXO_T, RF, RT, XR
from mr_lib.cavalo import Kit
from mr_lib.corpo2 import corpo, pano, rebites, tiras
from mr_lib.monstros import GOB, cara_goblin

aldeoes.PALETA.update(fire="ffb347", caldo="b0702e", pedra="6f6c66", pedrac="858076", cal="c9bda2", casca="8a4a26", tostado="b8662e")


def aro(b, mat, c, r, larg, esp, n=10, eixo='y', de=0, ate=None):
    """Anel de n placas em volta de um eixo: aro de barril, borda de caldeirão, pedra redonda."""
    x, y, z = c
    L = 2 * r * sin(pi / n) * 1.06
    for i in range(de, ate or n):
        a = 360 * i / n
        ca, sa = cos(radians(a)), sin(radians(a))
        if eixo == 'y':
            b(mat, (x + r * sa, y, z + r * ca), (L, larg, esp), (0, a, 0))
        else:
            b(mat, (x, y + r * ca, z + r * sa), (larg, esp, L), (a, 0, 0))


def fatia(t, eixo):
    """Uma das quatro fatias que, giradas de 45 em 45 graus, fecham um cilindro de oito lados."""
    i = {0: 2, 1: 2, 2: 1}[eixo]
    return tuple(v * 0.42 if j == i else v for j, v in enumerate(t))


# ---------------------------------------------------------------- mobs
def saco_comida(k):
    """Saco de despensa maior que o goblin, com pernil, pães e linguiça saindo pela boca."""
    b = Em(k, k.joint('Saco', 'root', (0, 10, -4)))
    z = -5.6
    b('linen', (0, 8.6, z), (8.2, 6.6, 6.4), (6, 0, 4))
    b('linen', (0, 9.4, z - 0.3), (7.2, 7.6, 7.2), (6, 34, 4))
    b('linen', (-0.3, 6.0, z - 0.2), (6.6, 2.6, 5.8), (6, 12, 4))
    b('linen', (0.2, 13.4, z + 0.3), (6.0, 2.4, 5.0), (6, 10, 4))
    aro(b, 'leather', (0.3, 14.8, z + 0.5), 2.3, 0.8, 0.7, 8)
    aro(b, 'linen', (0.3, 15.9, z + 0.6), 2.8, 1.8, 0.8, 8)
    b('ochre', (-2.0, 8.4, z - 3.5), (2.6, 2.8, 0.5), (6, 0, -10))
    b('wool', (2.3, 10.6, z - 3.4), (2.0, 1.8, 0.5), (6, 0, 14))
    for x, y in ((-3.1, 9.9), (-1.0, 9.9), (-3.0, 7.0), (-0.9, 6.9)):
        b('leather', (x, y, z - 3.85), (0.3, 0.8, 0.3), (0, 0, 40))
    # pernil com o osso para cima
    b('casca', (-1.3, 18.0, z + 0.2), (3.4, 4.0, 3.0), (0, 20, 16))
    b('tostado', (-1.6, 19.3, z + 0.2), (2.8, 2.4, 3.4), (0, 48, 16))
    b('osso', (-2.4, 21.9, z + 0.2), (0.9, 3.4, 0.9), (0, 0, 16))
    for d in (-0.6, 0.6):
        b('osso', (-2.9 + d, 23.6, z + 0.2), (1.1, 1.1, 1.1), (0, 30, 16))
    # pães compridos com os cortes
    for x, zz, L, r in ((1.7, 1.2, 8.0, -14), (2.3, -0.8, 6.8, -24)):
        b('mustard', (x, 18.4, z + zz), (1.7, L, 1.7), (0, 25, r))
        for i in range(3):
            b('cal', (x + 0.32 * (i - 1) - 0.1, 18.2 + 1.7 * i, z + zz + 0.86), (1.2, 0.4, 0.3), (0, 25, r + 28))
    # linguiças penduradas para fora
    for i, (x, y, r) in enumerate(((3.6, 14.6, -26), (4.5, 12.5, -10), (4.7, 10.2, 8), (4.2, 8.1, 20))):
        b('casca', (x, y, z + 1.4), (1.2, 2.2, 1.2), (0, 0, r))
        b('leather', (x + 0.1, y - 1.2, z + 1.4), (0.4, 0.5, 0.4), (0, 0, r))
    for s in (-1, 1):
        b('leather', (s * 2.0, 11.2, -1.4), (0.9, 0.8, 5.4), (-14, 0, 0))
        b('leather', (s * 2.0, 9.4, 2.5), (0.9, 5.6, 0.5))


def chapeu_cobrador(k):
    """Chapéu alto do pedágio por cima do elmo: aba larga, fita vermelha, moeda na frente e pena quebrada."""
    b = Em(k, k.joint('Chapeu', 'root', (0, 17, 1)))
    x, y, z = 0.1, 17.7, 1.0
    for g, t in ((0, 10.6), (45, 10.2)):
        b('luto', (x, y, z), (t, 0.7, t), (4, g, 3))
    aro(b, 'leather', (x, y + 0.1, z), 5.1, 0.9, 0.6, 8)
    for i, (h, t) in enumerate(((1.9, 7.3), (4.4, 7.0), (6.9, 7.4), (8.6, 7.8))):
        for g in (0, 45, 90, 135):
            b('luto' if i < 3 else 'lutoc', (x + 0.12 * i, y + h, z - 0.16 * i), fatia((t * (1 if g == 0 else 0.95), 2.7 if i < 3 else 0.8, t * (1 if g == 0 else 0.95)), 1), (-4, g, -3))
    for g in (0, 45, 90, 135):
        b('red', (x, y + 1.5, z), fatia((7.7 if g == 0 else 7.35, 1.5, 7.7 if g == 0 else 7.35), 1), (-2, g, -1))
    b('lutoc', (x - 2.3, y + 5.2, z + 3.6), (2.0, 1.8, 0.4), (0, 0, 12))
    for g in (0, 45, 90, 135):
        b('ouro', (x + 0.4, y + 3.4, z + 4.0), fatia((3.0, 3.0, 0.6), 2), (0, 0, g))
    b('brass', (x + 0.4, y + 3.4, z + 4.4), (1.2, 1.2, 0.4), (0, 0, 45))
    b('pena', (x + 4.0, y + 4.4, z - 0.6), (0.4, 5.0, 1.6), (-10, 0, -16))
    b('pena', (x + 5.6, y + 7.4, z - 1.4), (0.4, 3.0, 1.3), (-30, 0, -58))


def vara_pedagio(k):
    """Vara listrada de 4,3 m, com a empunhadura na origem e a ponta para cima. O Godot a gira para fechar a pista."""
    b = Em(k, k.joint('Vara', 'root', (0, 0, 0)))
    n, L = 11, 68.0
    for i in range(n):
        h = L / n
        t = 2.0 - 0.06 * i
        b('red' if i % 2 else 'cal', (0.12 * (-1) ** i, 2.0 + h * (i + 0.5), 0), (t, h * 1.01, t), (0, 0, 0.5 * (-1) ** i))
    b('leather', (0, -0.6, 0), (2.3, 5.0, 2.3))
    b('carv', (0, -5.6, 0), (2.0, 6.0, 2.0))
    for g in (0, 45, 90, 135):
        b('iron', (0, -9.6, 0), fatia((4.6, 4.4, 4.6), 1), (0, g, 0))
    b('steel', (0, -7.2, 0), (3.2, 0.8, 3.2), (0, 20, 0))
    for y in (14.8, 39.4, 64.0):
        b('iron', (0, y, 0), (2.5, 1.1, 2.5))
    # ponta: argola, lanterna de aviso e a moeda do pedágio pendurada no meio
    b('iron', (0, 71.2, 0), (2.4, 2.4, 2.4), (0, 45, 0))
    b('steel', (0, 73.6, 0), (1.0, 3.0, 1.0), (0, 45, 0))
    for g in (0, 45, 90, 135):
        b('ouro', (0, 47.0, 1.6), fatia((5.2, 5.2, 0.7), 2), (0, 0, g))
    b('brass', (0, 47.0, 2.1), (2.0, 2.0, 0.5), (0, 0, 45))
    for y in (26.0, 58.0):
        for i in range(3):
            b('red', (-1.6 - 0.2 * i, y - 1.0 + 1.6 * i, 0.2 * (i - 1)), (2.6 - 0.5 * i, 1.3, 0.35), (0, 8 * i, -14 + 9 * i))


def _parte(k, nome):
    """O nome da parte vai no fim do nome de cada caixa: o Godot separa por ele (peca_run.gd, PIVOS)."""
    if not hasattr(k, 'parte'):
        original = k.b.add_mesh
        k.b.add_mesh = lambda n, *a, **q: original(n + ('_' + k.parte if k.parte else ''), *a, **q)
    k.parte = nome


def poste_pedagio(k):
    """Poste da cancela do cobrador: duas forquilhas com o eixo a 0,95 m, base de pedra e a alavanca do lado de fora (+X)."""
    b = Em(k, k.joint('Poste', 'root', (0, 0, 0)))
    _parte(k, '')
    for i, (x, z, t, h) in enumerate(((-2.3, 2.6, 4.6, 4.4), (2.4, 2.4, 4.2, 5.2), (2.2, -2.5, 4.8, 4.0), (-2.5, -2.4, 4.4, 5.0), (0.2, 3.9, 3.6, 3.0), (-0.3, -3.9, 3.8, 3.2))):
        b('pedra' if i % 2 else 'pedrac', (x, h / 2 - 0.4, z), (t, h, t * 0.86), (3 * (-1) ** i, 11 * (i % 3) - 9, 3 * (-1) ** (i // 2)))
    b('pedra', (0, 1.8, 0), (6.4, 4.6, 6.4), (0, 4, 0))
    for s in (-1, 1):
        z = s * 2.5
        b('carv', (0, 9.6, z), (3.4, 19.4, 1.8), (0, 0, 0.8 * s))
        b('carvc', (0, 13.6, s * 3.5), (2.2, 7.2, 0.7), (0, 0, 0.8 * s))
        b('iron', (0, 19.4, z), (4.0, 1.1, 2.5))
        b('steel', (0, 20.6, z), (1.5, 1.8, 1.5), (0, 45, 0))
        b('iron', (0, 6.6, z), (3.9, 1.3, 2.3))
        for g in (0, 45, 90, 135):
            b('iron', (0, 15.2, s * 4.0), fatia((3.6, 3.6, 0.8), 2), (0, 0, g))
        b('brass', (0, 15.2, s * 4.6), (1.5, 1.5, 0.7), (0, 0, 45))
    b('steel', (0, 15.2, 0), (1.1, 1.1, 8.4), (0, 0, 45))
    b('carvc', (0, 5.6, 0), (3.0, 1.6, 3.4))
    # aviso do pedágio na forquilha da frente, virado para quem chega
    b('red', (0, 11.0, 4.0), (3.0, 3.2, 0.5), (0, 0, 3))
    for g in (0, 45, 90, 135):
        b('ouro', (0, 11.0, 4.4), fatia((2.3, 2.3, 0.4), 2), (0, 0, g))
    # caixa da alavanca, com o rasgo e a corda que sobe até o eixo
    b('carvc', (3.0, 3.4, -2.6), (3.2, 4.6, 3.6), (0, 0, -2))
    b('iron', (3.0, 5.7, -2.6), (3.6, 0.7, 4.0), (0, 0, -2))
    b('leather', (1.9, 10.6, -4.0), (0.6, 9.6, 0.6), (0, 0, 9))
    _parte(k, 'Alavanca')
    b('iron', (3.0, 8.0, -2.6), (0.9, 5.6, 0.9))
    b('steel', (3.0, 5.2, -2.6), (1.7, 1.7, 1.9), (0, 0, 45))
    b('leather', (3.0, 11.2, -2.6), (1.3, 3.0, 1.3))
    b('brass', (3.0, 13.0, -2.6), (1.7, 1.2, 1.7), (0, 45, 0))


def vara_posto(k):
    """A vara listrada do poste, com o eixo na origem e a ponta para cima: 4,7 m e contrapeso curto. Quebra em três:
    o toco (Corpo) fica no eixo, Meio e Ponta voam."""
    b = Em(k, k.joint('Vara', 'root', (0, 0, 0)))

    def lascas(y, s):
        for i in range(4):
            b('wood', (0.5 * (i % 2 * 2 - 1), y + s * (0.7 + 0.35 * i), 0.45 * (i // 2 * 2 - 1)), (0.7, 2.6 + 0.5 * i, 0.7), (5 * (i - 1.5), 0, 6 * (1.5 - i)))

    def listras(de, ate, n, cor):
        h = (ate - de) / n
        for i in range(n):
            y = de + h * (i + 0.5)
            t = 2.5 - 0.011 * y
            b('red' if (i + cor) % 2 else 'cal', (0.1 * (-1) ** i, y, 0), (t, h * 1.01, t), (0, 0, 0.4 * (-1) ** i))

    _parte(k, '')
    b('carv', (0, 0.6, 0), (2.9, 7.6, 2.5))
    b('steel', (0, 0, 0), (2.2, 2.2, 3.0), (0, 0, 45))
    for g in (0, 45, 90, 135):
        b('iron', (0, -5.0, 0), fatia((4.2, 3.6, 3.0), 1), (0, g, 0))
    b('steel', (0, -3.0, 0), (3.1, 0.7, 2.9))
    listras(4.4, 10.0, 1, 1)
    lascas(10.0, 1)
    _parte(k, 'Meio')
    listras(10.0, 40.0, 5, 0)
    lascas(10.0, -1)
    lascas(40.0, 1)
    for y in (12.0, 38.0):
        b('iron', (0, y, 0), (2.9, 1.1, 2.9))
    for g in (0, 45, 90, 135):
        b('ouro', (0, 25.0, 1.7), fatia((5.0, 5.0, 0.7), 2), (0, 0, g))
    b('brass', (0, 25.0, 2.2), (1.9, 1.9, 0.5), (0, 0, 45))
    _parte(k, 'Ponta')
    listras(40.0, 71.0, 5, 1)
    lascas(40.0, -1)
    b('iron', (0, 55.0, 0), (2.5, 1.1, 2.5))
    b('iron', (0, 71.8, 0), (2.7, 2.4, 2.7), (0, 45, 0))
    b('steel', (0, 74.0, 0), (1.1, 2.6, 1.1), (0, 45, 0))
    for y in (47.0, 63.0):
        for i in range(3):
            b('red', (-1.5 - 0.2 * i, y - 1.0 + 1.6 * i, 0.2 * (i - 1)), (2.6 - 0.5 * i, 1.3, 0.35), (0, 8 * i, -14 + 9 * i))


# ---------------------------------------------------------------- cancela
def _poste(b, s, alto=25.0):
    x = s * 16.6
    b('carv', (x, alto / 2, 0), (3.0, alto, 3.0), (0, 4 * s, 0))
    b('carvc', (x, 2.4, 0), (4.4, 4.8, 4.4), (0, 4 * s, 0))
    b('iron', (x, 5.0, 0), (4.0, 1.0, 4.0), (0, 4 * s, 0))
    for i, (dx, dz, t) in enumerate(((2.0, 2.4, 3.2), (-2.2, 2.0, 2.6), (0.6, -2.8, 3.4), (-2.4, -1.6, 2.4))):
        b('pedra' if i % 2 else 'pedrac', (x + dx, t * 0.32, dz), (t, t * 0.72, t * 0.9), (4, 37 * i, 5))
    if alto > 20:
        b('iron', (x, alto + 0.4, 0), (3.8, 1.2, 3.8), (0, 4 * s, 0))
        b('steel', (x, alto + 2.4, 0), (1.4, 3.4, 1.4), (0, 45, 0))
        b('iron', (x, 17.0, 0.4), (3.8, 3.6, 4.2))


def cancela(k):
    """Uma faixa fechada, 2,3 m: barra listrada, tábuas em xis, corrente e a placa com a moeda do pedágio."""
    b = Em(k, k.joint('Cancela', 'root', (0, 0, 0)))
    for s in (-1, 1):
        _poste(b, s)
    for i in range(7):
        b('red' if i % 2 else 'cal', (-14.4 + 4.8 * i, 17.0 + 0.1 * (i % 3), 1.0), (4.84, 3.4, 2.6), (1.5 * (-1) ** i, 0, 0))
    for x in (-9.6, 9.6):
        b('iron', (x, 17.0, 1.0), (1.1, 4.0, 3.2))
    for s in (-1, 1):
        b('wood' if s > 0 else 'carvc', (0, 9.4, 0.2 + s * 0.8), (32.6, 2.8, 1.3), (0, 0, s * 19))
        b('iron', (s * 12.6, 9.4 + 4.3 * s * s, 1.8), (1.0, 1.0, 0.6), (0, 0, 45))
    b('carvc', (0, 3.4, -0.4), (31.0, 2.6, 1.4), (0, 0, 1.2))
    for i, x in enumerate((-12.2, -4.4, 3.8, 11.8)):
        b('osso' if i % 2 else 'wood', (x, 21.2, 0.8), (1.2, 5.6, 1.2), (-14, 0, 5 * (-1) ** i))
    # placa do pedágio
    b('carv', (0, 12.6, 2.6), (12.6, 9.0, 1.1), (0, 0, -2))
    for d in (-2.9, 0, 2.9):
        b('wood', (0, 12.6 + d, 3.2), (11.8, 2.7, 0.7), (0, 0, -2))
    for g in (0, 45, 90, 135):
        b('ouro', (0, 12.6, 4.0), fatia((5.6, 5.6, 0.8), 2), (0, 0, g))
    b('brass', (0, 12.6, 4.6), (2.2, 2.2, 0.5), (0, 0, 45))
    for s in (-1, 1):
        for q in (-1, 1):
            b('steel', (s * 5.2, 12.6 + q * 3.4 - 0.18 * s, 3.8), (0.8, 0.8, 0.5))
        for i in range(3):
            b('steel' if i % 2 else 'iron', (s * (7.6 + 2.6 * i), 14.0 - 0.9 * (1 - abs(i - 1)), 3.0), (2.4, 0.9 if i % 2 else 1.4, 1.4 if i % 2 else 0.9))


def cancela_quebrada(k):
    """Só destroços baixos: tocos nas pontas e pedaços no chão, para o herói passar por cima."""
    b = Em(k, k.joint('Destrocos', 'root', (0, 0, 0)))
    for s, h in ((-1, 8.0), (1, 11.0)):
        _poste(b, s, h)
        for i in range(4):
            b('wood', (s * 16.6 + 0.9 * (i % 2 * 2 - 1), h + 1.0 + 0.5 * i, 0.9 * (i // 2 * 2 - 1)), (0.9, 3.2 + 0.7 * i, 0.9), (8 * (i - 1.5), 0, 9 * (1.5 - i)))
    for i, (x, z, g, L) in enumerate(((-8.5, 3.0, 24, 9.0), (4.0, 7.0, -38, 9.6), (10.0, -4.0, 66, 7.4), (-3.0, -7.5, 100, 8.4))):
        for j in range(2):
            a = radians(g)
            d = (j - 0.5) * L / 2
            b('red' if (i + j) % 2 else 'cal', (x + d * cos(a), 1.2, z - d * sin(a)), (L / 2, 2.3, 2.3), (6 * i, g, 0))
        for s in (-1, 1):
            b('wood', (x + s * (L / 2 + 0.8) * cos(a), 1.1, z - s * (L / 2 + 0.8) * sin(a)), (2.6, 0.9, 0.9), (0, g + 14 * s, 0))
    for i, (x, z, g, L) in enumerate(((-11.0, -4.0, -18, 13.0), (7.5, 1.5, 12, 15.0), (-1.0, 10.0, 74, 10.0), (12.0, 7.0, -60, 8.0))):
        b('carvc' if i % 2 else 'wood', (x, 0.6 + 0.2 * (i % 2), z), (L, 1.1, 2.5), (0, g, 2 * (-1) ** i))
    b('carv', (-4.5, 0.8, 1.5), (9.0, 1.2, 6.0), (4, 32, 0))
    for g in (0, 45, 90, 135):
        b('ouro', (-4.5, 1.7, 1.5), fatia((4.8, 0.6, 4.8), 1), (4, 32 + g, 0))
    for i, (x, z) in enumerate(((0.5, 4.0), (3.0, -2.5), (-7.0, 7.5), (8.5, 10.0), (-12.5, 2.5))):
        b('iron' if i % 2 else 'steel', (x, 0.5, z), (1.6, 0.7, 1.0), (0, 53 * i, 0))


# ---------------------------------------------------------------- posto de descanso
def _pedras_do_fogo(b, r=8.4, n=10):
    for i in range(n):
        a = 360 * i / n + 6 * (-1) ** i
        t = 4.6 + 0.8 * ((i * 7) % 3)
        b('pedra' if i % 3 else 'pedrac', (r * sin(radians(a)), t * 0.3, r * cos(radians(a))), (t, t * 0.72, t * 0.78), (3, a, 4 * (-1) ** i))


def posto_caldo(k):
    """Fogueira com tripé, caldeirão de caldo, concha, tigelas num toco e a lenha do lado."""
    b = Em(k, k.joint('Fogo', 'root', (0, 0, 0)))
    _pedras_do_fogo(b)
    b('piche', (0, 0.5, 0), (13.0, 1.0, 13.0), (0, 22, 0))
    for i in range(6):
        a = 60 * i + 14
        b('carve' if i % 2 else 'carv', (3.4 * sin(radians(a)), 2.6, 3.4 * cos(radians(a))), (1.9, 1.9, 9.0), (28, a, 0))
    for i in range(9):
        a, r = 40 * i, 1.4 + 0.42 * i
        b('fire', (r * sin(radians(a)), 3.0 + 1.5 * (i % 3), r * cos(radians(a))), (1.7, 3.8 - 0.5 * (i % 3), 1.7), (8, a, 10 * (-1) ** i))
    # tripé de paus amarrados
    for a in (30, 150, 270):
        s, c = sin(radians(a)), cos(radians(a))
        b('carvc', (6.2 * s, 15.6, 6.2 * c), (1.5, 33.0, 1.5), (-21, a, 0))
    b('leather', (0, 30.4, 0), (3.4, 2.4, 3.4), (0, 30, 0))
    for i in range(4):
        b('steel' if i % 2 else 'iron', (0, 28.0 - 2.1 * i, 0), (0.7 if i % 2 else 1.5, 2.3, 1.5 if i % 2 else 0.7))
    # caldeirão
    for g in (0, 45, 90, 135):
        b('iron', (0, 10.2, 0), fatia((7.2, 2.4, 7.2), 1), (0, g, 0))
        b('iron', (0, 13.4, 0), fatia((10.4, 4.6, 10.4), 1), (0, g, 0))
        b('iron', (0, 16.6, 0), fatia((9.6, 2.2, 9.6), 1), (0, g, 0))
        b('caldo', (0, 17.9, 0), fatia((8.0, 0.7, 8.0), 1), (0, g, 0))
    aro(b, 'iron', (0, 18.0, 0), 4.9, 1.5, 0.9, 10)
    for s in (-1, 1):
        b('steel', (s * 5.4, 16.8, 0), (1.0, 2.4, 1.6))
        b('steel', (s * 2.7, 20.6, 0), (6.4, 0.7, 0.7), (0, 0, s * -38))
    for x, z, m in ((-1.8, 1.2, 'folhac'), (1.6, 1.8, 'carne'), (0.4, -2.0, 'cal'), (2.4, -1.0, 'folhac'), (-2.2, -1.4, 'carne')):
        b(m, (x, 18.4, z), (1.5, 0.8, 1.2), (0, 40 * x, 0))
    b('wood', (3.6, 22.0, 2.4), (0.9, 9.0, 0.9), (24, 0, -28))
    # toco com tigelas e pão, banco de tora e lenha
    for g in (0, 45, 90, 135):
        b('carv', (13.5, 3.4, 5.0), fatia((6.8, 6.8, 6.8), 1), (0, g, 0))
        b('wood', (13.5, 6.9, 5.0), fatia((6.0, 0.5, 6.0), 1), (0, g, 0))
    for x, z in ((12.2, 6.4), (15.0, 4.6)):
        for g in (0, 45, 90, 135):
            b('carvc', (x, 7.9, z), fatia((2.7, 1.5, 2.7), 1), (0, g, 0))
        b('caldo', (x, 8.7, z), (1.9, 0.3, 1.9))
    b('mustard', (13.0, 8.0, 2.6), (3.6, 1.7, 2.0), (0, 24, 0))
    for i, (y, z) in enumerate(((1.4, -6.0), (1.4, -8.8), (3.9, -7.4), (1.4, -11.4))):
        for g in (0, 45, 90, 135):
            b('carvc' if i % 2 else 'carv', (11.5, y, z), fatia((12.0, 2.5, 2.5), 0), (g, 3 * i, 0))
        b('cal', (17.6, y, z), (0.3, 1.6, 1.6), (45, 3 * i, 0))


def posto_amolar(k):
    """Rebolo de pedra num cavalete, com cocho d'água, banco e espadas encostadas. A junta Rebolo gira."""
    b = Em(k, k.joint('Cavalete', 'root', (0, 0, 0)))
    for z in (-7.6, 7.6):
        for s in (-1, 1):
            b('carv', (s * 3.6, 6.8, z), (2.2, 14.6, 2.2), (0, 0, s * 14))
        b('carvc', (0, 13.0, z), (6.4, 2.4, 2.6))
        b('iron', (0, 14.6, z), (3.0, 1.4, 3.0))
    for s in (-1, 1):
        b('carvc', (s * 4.6, 5.0, 0), (1.8, 2.2, 17.0))
    # cocho de água embaixo da pedra
    b('carv', (0, 4.6, 0), (6.6, 1.0, 12.4))
    for s in (-1, 1):
        b('wood', (s * 3.3, 6.2, 0), (0.9, 3.4, 12.8), (0, 0, s * -8))
        b('wood', (0, 6.2, s * 6.2), (6.4, 3.4, 0.9))
    b('geloe', (0, 6.9, 0), (5.6, 0.5, 11.4))
    r = Em(k, k.joint('Rebolo', 'root', (0, 15.0, 0)))
    for i in range(4):
        r('pedrac' if i % 2 else 'pedra', (0, 15.0, 0), (3.4 - 0.05 * i, 6.6, 15.4), (45 * i, 0, 0))
    aro(r, 'pedrac', (0, 15.0, 0), 7.7, 3.5, 1.4, 14, 'x')
    r('iron', (0, 15.0, 0), (4.2, 3.4, 3.4), (22, 0, 0))
    r('steel', (0, 15.0, 0), (13.6, 1.2, 1.2), (45, 0, 0))
    r('iron', (6.9, 17.4, 0), (1.0, 5.8, 1.4))
    r('wood', (8.6, 19.8, 0), (3.6, 1.4, 1.4))
    # suporte com lâminas prontas e um pano
    for s in (-1, 1):
        b('carv', (s * 7.0 - 1.0, 8.4, -13.4), (1.8, 17.0, 1.8), (-4, 0, 0))
    b('carvc', (-1.0, 14.6, -13.0), (17.0, 1.8, 1.8))
    b('carvc', (-1.0, 4.0, -13.0), (17.0, 1.6, 1.6))
    for i, x in enumerate((-6.0, -1.4, 3.2)):
        b('steel', (x, 9.4, -11.6), (1.7 - 0.2 * i, 14.0, 0.6), (-9, 0, 3 * (i - 1)))
        b('brass' if i != 1 else 'iron', (x + 0.4 * (i - 1), 16.6, -12.7), (4.6, 1.0, 1.1), (-9, 0, 3 * (i - 1)))
        b('leather', (x + 0.5 * (i - 1), 18.8, -13.0), (1.1, 3.8, 1.1), (-9, 0, 3 * (i - 1)))
        b('brass', (x + 0.6 * (i - 1), 21.0, -13.3), (1.6, 1.4, 1.6), (0, 45, 0))
    b('red', (6.0, 12.0, -12.2), (3.0, 6.0, 0.5), (-4, 0, 3))
    for g in (0, 45, 90, 135):
        b('carvc', (-11.0, 3.0, 5.0), fatia((6.0, 6.0, 6.0), 1), (0, g, 0))
        b('wood', (-11.0, 6.2, 5.0), fatia((6.6, 0.8, 6.6), 1), (0, g, 0))
    b('pedrac', (-11.4, 7.2, 5.4), (4.4, 1.3, 1.9), (0, 28, 0))
    b('iron', (-9.8, 7.0, 3.4), (3.6, 0.6, 1.0), (0, -34, 0))


# ---------------------------------------------------------------- consumíveis
def assado(k):
    """Pernil assado num espeto curto, com a casca em gomos e ervas em volta."""
    b = Em(k, k.joint('Assado', 'root', (0, 0, 0)))
    for g in (0, 45, 90, 135):
        b('carvc', (0, 0.6, 0), fatia((9.6, 1.0, 7.0), 1), (0, g, 0))
    for i, (x, z) in enumerate(((-4.0, 1.8), (-3.0, -2.6), (3.4, 2.6), (4.4, -1.4), (0.4, 3.4))):
        b('folhac' if i % 2 else 'folha', (x, 1.4, z), (2.6, 0.5, 1.5), (8, 50 * i, 12))
    for i, (x, w) in enumerate(((-2.8, 4.4), (-0.8, 5.6), (1.2, 5.2), (2.8, 3.8))):
        for g in (0, 45, 90, 135):
            b('tostado' if i % 2 else 'casca', (x, 3.9, 0), fatia((2.2, w * 0.94, w), 0), (g, 0, 4))
    for i in range(4):
        b('mustard', (-2.2 + 1.5 * i, 6.7 - 0.25 * abs(i - 1), 0.3), (0.5, 0.5, 3.0), (0, 24, 0))
    b('osso', (5.6, 4.4, 0), (4.6, 1.2, 1.2), (0, 0, 8))
    for z in (-0.7, 0.7):
        b('osso', (8.0, 4.8, z), (1.6, 1.6, 1.4), (0, 0, 8))
    b('carne', (-4.0, 3.8, 0), (0.7, 3.2, 3.2), (45, 0, 4))
    b('osso', (-4.4, 3.8, 0), (0.5, 1.2, 1.2), (20, 0, 4))


def frasco_cura(k):
    """Frasco da boticária: bojo de vidro com poção vermelha, malha de couro, rolha e etiqueta com folha."""
    b = Em(k, k.joint('Frasco', 'root', (0, 5, 0)))
    for g in (0, 45, 90, 135):
        b('rubi', (0, 4.0, 0), fatia((6.6, 5.0, 6.6), 1), (0, g, 0))
        b('rubi', (0, 1.6, 0), fatia((5.2, 1.6, 5.2), 1), (0, g, 0))
        b('carne', (0, 6.8, 0), fatia((5.4, 1.2, 5.4), 1), (0, g, 0))
        b('gelo', (0, 7.9, 0), fatia((3.6, 1.6, 3.6), 1), (0, g, 0))
        b('gelo', (0, 9.8, 0), fatia((2.4, 3.0, 2.4), 1), (0, g, 0))
        b('brass', (0, 11.4, 0), fatia((3.2, 0.8, 3.2), 1), (0, g, 0))
        b('leather', (0, 0.6, 0), fatia((5.8, 1.0, 5.8), 1), (0, g, 0))
    b('wood', (0, 12.8, 0), (1.9, 2.4, 1.9), (0, 20, 0))
    aro(b, 'leather', (0, 5.9, 0), 3.55, 0.7, 0.5, 8)
    for i in range(4):
        a = 90 * i + 45
        b('leather', (3.6 * sin(radians(a)), 3.5, 3.6 * cos(radians(a))), (0.8, 5.4, 0.5), (0, a, 0))
    b('perg', (0, 3.6, 3.6), (3.8, 3.2, 0.4), (0, 0, -4))
    b('folha', (0, 3.6, 3.9), (0.9, 2.2, 0.3), (0, 0, 24))
    b('folhac', (0.5, 3.8, 4.0), (0.8, 1.6, 0.3), (0, 0, -30))


# ---------------------------------------------------------------- Carroça-Forte
BX, Y0, Y1, ZB, ZF = 13.6, 16.0, 37.0, -25.6, 21.0     # meia largura, piso, teto, traseira e frente do cofre


def _porta(b):
    """Porta do cofre na traseira: ferro em camadas, roda de abrir, fecho do Ogro e moedas soldadas."""
    z = ZB - 1.4
    b('iron', (0, 26.0, z), (20.0, 18.0, 1.6))
    b('steel', (0, 26.0, z - 0.8), (17.0, 15.2, 0.8))
    b('iron', (0, 26.0, z - 1.3), (14.6, 12.8, 0.8))
    for s in (-1, 1):
        for y in (19.0, 26.0, 33.0):
            b('steel', (s * 8.9, y, z - 1.1), (1.2, 1.2, 0.7), (0, 0, 45))
        b('brass', (s * 9.9, 21.4 if s > 0 else 30.8, z - 0.9), (1.2, 3.8, 1.2))
    for g in (0, 45, 90, 135):
        b('brass', (0, 26.4, z - 2.6), (11.0, 1.1, 1.0), (0, 0, g))
    aro(lambda m, c, t, r: b(m, (c[0], c[2], z - 2.6), (t[0], t[2], t[1]), (0, 0, -r[1])), 'ouro', (0, 0, 26.4), 4.6, 1.2, 1.0, 10)
    b('ouro', (0, 26.4, z - 3.2), (3.4, 3.4, 1.2), (0, 0, 45))
    b('dark', (0, 26.4, z - 3.9), (0.9, 1.7, 0.4))
    for s in (-1, 1):
        b('osso', (s * 3.4, 19.6, z - 2.0), (1.3, 4.4, 1.2), (6, 0, s * -10))
        b('glow', (s * 2.6, 32.0, z - 2.0), (2.6, 1.0, 0.5), (0, 0, s * 12))
        b('steel', (s * 2.9, 33.0, z - 2.1), (4.2, 1.1, 1.0), (0, 0, s * 14))


def _cofre(b, porta=True):
    """Caixa blindada: chapas de ferro sobre a madeira, cantoneiras, rebites, teto com guarda-corpo e bandeira."""
    zc, zl = (ZB + ZF) / 2, ZF - ZB
    b('carv', (0, Y0 - 0.8, zc), (28.6, 1.8, zl + 1.0))
    for s in (-1, 1):
        for i, y in enumerate((19.6, 26.4, 33.2)):
            for j in range(4):
                z = ZB + zl * (j + 0.5) / 4
                b('iron' if (i + j) % 2 else 'steel', (s * BX, y, z), (1.6 + 0.2 * ((i + j) % 2), 6.7, zl / 4 * 0.98), (0, 0, s * 0.8 * (-1) ** j))
        for z in (ZB + 0.6, zc, ZF - 0.6):
            b('carvc', (s * (BX + 0.9), (Y0 + Y1) / 2, z), (1.8, Y1 - Y0 + 1.6, 2.6))
            for y in (18.4, 23.0, 30.0, 34.6):
                b('brass', (s * (BX + 2.0), y, z), (0.7, 1.0, 1.0), (45, 0, 0))
        # escudo do reino em cada lado, e fresta com grade
        for g in (0, 45, 90, 135):
            b('red', (s * (BX + 1.3), 26.8, -13.4), fatia((1.0, 8.6, 8.6), 0), (g, 0, 0))
            b('ouro', (s * (BX + 1.9), 26.8, -13.4), fatia((0.7, 4.6, 4.6), 0), (g, 0, 0))
        b('brass', (s * (BX + 2.4), 26.8, -13.4), (0.5, 1.8, 1.8), (45, 0, 0))
        b('dark', (s * (BX + 1.0), 30.4, 9.6), (0.8, 4.4, 9.0))
        for d in (-3, 0, 3):
            b('steel', (s * (BX + 1.5), 30.4, 9.6 + d), (0.7, 5.0, 0.8))
        for i, z in enumerate((-21.0, -6.0, 3.4, 16.0)):
            b('osso' if i % 2 else 'steel', (s * (BX + 2.2), 20.4, z), (4.8, 1.2, 1.2), (0, 0, s * 14))
    for y in (19.6, 26.4, 33.2):
        b('iron', (0, y, ZF), (26.6, 6.6, 1.6))
    # traseira: batente em volta da porta, ou o vão com o tesouro
    for s in (-1, 1):
        b('iron', (s * 11.9, 26.4, ZB), (3.6, 21.0, 2.2))
        rebites(_KK(b), None, [(s * 12.0, y, ZB - 1.3) for y in (18.4, 22.4, 30.4, 34.4)], 'brass', 1.0)
    b('iron', (0, 36.0, ZB), (24.0, 2.6, 2.2))
    b('steel', (0, 16.8, ZB), (24.0, 1.8, 2.4))
    if porta:
        _porta(b)
    b('dark', (0, 26.0, ZB + 3.6), (20.0, 18.0, 0.8))
    for i in range(16):
        x, y = -8.6 + 5.6 * (i % 4) + 0.6 * (i // 4), 18.0 + 1.7 * (i // 4)
        b('ouro' if i % 3 else 'brass', (x, y, ZB + 2.0 + 0.5 * (i % 2)), (4.8 - 0.4 * (i // 4), 1.7, 3.2), (5 * (i % 3), 14 * i, 6 * (-1) ** i))
    saco(b, (6.4, 23.4, ZB + 2.6), 0.8)
    # teto e guarda-corpo com seteiras baixas: os guardas aparecem do joelho para cima
    for i in range(5):
        b('carvc' if i % 2 else 'wood', (-11.4 + 5.7 * i, Y1 + 0.6, zc), (5.6, 1.5, zl + 2.4 - 0.7 * (i % 2)))
    for z in (ZB + 2, zc, ZF - 2):
        b('iron', (0, Y1 + 1.5, z), (29.4, 0.6, 2.0))
    for s in (-1, 1):
        b('carv', (s * 14.2, Y1 + 5.0, zc), (1.6, 1.8, zl))
        for z in (ZB + 1.4, ZB + 14, zc + 8, ZF - 1.4):
            b('carv', (s * 14.2, Y1 + 3.0, z), (1.8, 5.8, 1.8))
            b('iron', (s * 14.2, Y1 + 6.3, z), (2.3, 1.1, 2.3))
        for g in (0, 45, 90, 135):
            b('green' if s > 0 else 'red', (s * 7.4, Y1 + 2.8, ZB - 0.6), fatia((6.6, 6.6, 1.0), 2), (0, 0, g))
        b('iron', (s * 7.4, Y1 + 2.8, ZB - 1.3), (2.4, 2.4, 0.9), (0, 0, 45))


class _KK:
    def __init__(self, b):
        self.b = b

    def box(self, mat, grupo, c, t, rot=(0, 0, 0)):
        self.b(mat, c, t, rot)


def _boleia(b):
    """Banco do cocheiro no teto, na frente, com encosto baixo."""
    b('carvc', (0, Y1 + 5.6, 15.0), (15.0, 1.6, 7.0))
    for s in (-1, 1):
        b('carv', (s * 6.4, Y1 + 3.2, 15.0), (1.8, 4.6, 6.4))
    b('red', (0, Y1 + 6.7, 15.2), (13.6, 1.0, 6.2), (0, 0, 1))
    b('carv', (0, Y1 + 3.0, 24.6), (15.0, 1.6, 5.0), (-14, 0, 0))


def _bandeira(b):
    x, z = -12.6, ZF - 3.0
    b('carv', (x, Y1 + 13.0, z), (1.6, 26.0, 1.6))
    b('steel', (x, Y1 + 27.6, z), (1.2, 4.0, 1.2), (0, 45, 0))
    for i in range(5):
        L = 9.4 - 0.9 * (i % 2)
        b('red' if i % 2 else 'red', (x, Y1 + 19.6 - 0.35 * i, z - 2.4 - 3.0 * i), (0.6 + 0.1 * (i % 2), L, 3.1), (0, 9 * (-1) ** i, 0))
    for s in (-1, 1):
        for g in (0, 45, 90, 135):
            b('ouro', (x + s * 0.7, Y1 + 19.2, z - 7.6), fatia((0.5, 4.4, 4.4), 0), (g, 0, 0))


def forte(k):
    chassi = k.joint('Chassi', 'root', (0, 11, 0))
    varal = k.joint('Varais', chassi, (0, 13, 25))
    caixa = k.joint('Caixa', 'root', (0, 13, 0))
    b = Em(k, chassi)
    eixo(b, EIXO_T, RT)
    eixo(b, EIXO_F, RF)
    b('carv', (0, 11.6, 0), (3.0, 2.4, 36.0))
    v = Em(k, varal)
    for s in (-1, 1):
        varais(v, s)
    v('carv', (0, 13.4, 28.4), (17.6, 2.2, 2.2))
    v('iron', (0, 14.0, 28.4), (3.0, 2.4, 3.0))
    c = Em(k, caixa)
    b2 = c
    for z in (-22.5, 0.0, 19.0):
        b2('carv', (0, 13.7, z), (27.6, 1.9, 2.6))
    _cofre(c)
    _boleia(c)
    _bandeira(c)
    for s in (-1, 1):
        lanterna(Em(k, caixa, (0, 6.0, 0)), s)
    for nome, s, y, z, r in (('BL', 1, RT, EIXO_T, RT), ('BR', -1, RT, EIXO_T, RT), ('FL', 1, RF, EIXO_F, RF), ('FR', -1, RF, EIXO_F, RF)):
        j = k.joint('Roda_' + nome, chassi, (s * XR, y + 0.05, z))
        roda(Em(k, j), (s * XR, y + 0.05, z), r, s)
        for g in (0, 45, 90, 135):
            Em(k, j)('steel', (s * (XR + 1.9), y + 0.05, z), fatia((0.8, r * 0.95, r * 0.95), 0), (g, 0, 0))
    # Os guardas olham para quem persegue; o cocheiro olha para o cavalo.
    k.joint('Assento_1', caixa, (7.0, Y1 + 1.4, -15.0), (0, 180, 0))
    k.joint('Assento_2', caixa, (-7.0, Y1 + 1.4, -15.0), (0, 180, 0))
    k.joint('Assento_3', caixa, (0, Y1 + 6.9, 15.0))
    k.joint('Engate', varal, (0, 0, 45.0))


# nome: (pivô em pé, pivô caído, giro caído, altura do salto), como em carroca_guerra.DESTROCOS
TOMBO = {
    'Corpo': ((14, 11, 0), (12, 2.6, 0), (0, 0, -66), 0),
    'Roda_1': ((XR, RT, EIXO_T), (33, 1.8, -34), (0, 24, -84), 16),
    'Roda_2': ((XR, RF, EIXO_F), (-27, 1.9, 22), (0, -40, 85), 18),
    'Varal_1': ((7.4, 15, 40), (6, 1.5, 47), (0, 26, 0), 8),
    'Varal_2': ((-7.4, 15, 40), (-15, 1.6, 45), (0, -40, 0), 9),
    'Lascas': ((14, 11, -16), (24, 0.8, -30), (0, 0, 0), 14),
    'Moedas': ((0, 20, -26), (2, 0.7, -38), (0, 0, 0), 10),
}


def _monta_tombada(k, tabela):
    e = {}
    for nome, (m, f, rot, _) in tabela.items():
        k.joint(nome, 'root', f, rot)
        e[nome] = Em(k, nome, tuple(b - a for a, b in zip(m, f)))
    b = e['Corpo']
    d = b.d
    for z in (-22.5, 0.0, 19.0):
        b('carv', (0, 13.7, z), (27.6, 1.9, 2.6))
    b('carv', (0, 11.6, 0), (3.0, 2.4, 36.0))
    eixo(b, EIXO_T, RT)
    eixo(b, EIXO_F, RF)
    _cofre(b, porta=False)
    _boleia(b)
    for y, z, r in ((RT, EIXO_T, RT), (RF, EIXO_F, RF)):
        roda(b, (-XR, y, z), r, -1)
    # dobradiça da porta do lado que ficou para cima
    if not isinstance(k, _Chao):
        k.joint('Porta', 'Corpo', (-10.0 + d[0], 26.0 + d[1], ZB - 1.4 + d[2]))
        _porta(Em(k, 'Porta', d))
    roda(e['Roda_1'], (XR, RT, EIXO_T), RT, 1, 0, 8)
    roda(e['Roda_2'], (XR, RF, EIXO_F), RF, 1)
    varais(e['Varal_1'], 1, 'ponta')
    varais(e['Varal_2'], -1, 'ponta')
    for i, (x, z, g, L) in enumerate(((14, -16, 20, 9), (18, -13, -50, 7), (9, -21, 74, 8), (22, -21, 8, 6), (15, -24, -24, 5))):
        e['Lascas']('carvc' if i % 2 else 'iron', (x, 11 + 0.3 * i, z), (L, 0.9, 1.7), (0, g, 0))
    for i in range(12):
        a, r = 137 * i, 2.0 + 1.1 * i
        e['Moedas']('ouro' if i % 3 else 'brass', (r * sin(radians(a)), 20 + 0.45 * (i % 2), -26 + 0.7 * r * cos(radians(a))), (2.0, 0.5, 2.0), (0, 37 * i, 7 * (i % 2)))


def tombo():
    """TOMBO com cada peça apoiada no chão pelo ponto mais baixo."""
    m = _Chao()
    _monta_tombada(m, TOMBO)
    return {n: (a, (f[0], f[1] - m.y[n] + 0.06, f[2]), r, h) for n, (a, f, r, h) in TOMBO.items()}


def tombada(k):
    _monta_tombada(k, tombo())


# ---------------------------------------------------------------- cocheiro
F = 1.62
COCHEIRO = dict({n: (v * F if isinstance(v, (int, float)) and n not in ('corcunda', 'barriga', 'maos', 'pes', 'queixo', 'orelhas') else v) for n, v in GOB.items()},
                tronco_w=9.4, tronco_d=6.4, barriga=1.0, corcunda=1.2, cabeca=6.6, roupa='luto', peito='navy', cinto='leather', gola='red',
                calca='wool', bota='dark', manga='navy', antebraco='navy', punho='brass', mao='leather', cabelo='gobd')
CHICOTE = ['Chicote_%d' % i for i in range(1, 7)]
ELO = 9.0


def cocheiro(k):
    """Goblin velho e gordo do pedágio: casaca com dragonas, cartola, bigode, molho de chaves e chicote de seis elos."""
    c = dict(COCHEIRO)
    pelvis, body, head = corpo(k, c)
    cara_goblin(k, head, c, 0.95)
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    hy, sy, wy, sx = c['hip_y'], c['ombro_y'], c['wy'], c['ombro_x']
    f = hz + hs * 0.5
    pano(k, pelvis, hy + 1.0, 2.6, 9.6, 6.8, 'navy', 5, abre=0.12, barra='brass')
    # colete claro na barriga, botões e corrente de relógio
    k.box('mustard', body, (0, hy + 3.0, 4.6), (5.2, 6.0, 1.4), (4, 0, 0))
    for i in range(3):
        k.box('ouro', body, (0, hy + 1.2 + 1.9 * i, 5.5), (0.8, 0.8, 0.5), (0, 0, 45))
    for x, y in ((-1.6, 2.2), (-2.6, 1.8), (-3.4, 2.4)):
        k.box('ouro', body, (x, hy + y, 5.2), (0.9, 0.5, 0.4), (0, 0, 20))
    for s in (-1, 1):
        lado = 'L' if s > 0 else 'R'
        k.box('navy', body, (s * 3.7, hy + 4.0, 4.2), (2.6, 9.0, 1.4), (4, s * 14, s * -5))
        k.box('red', body, (s * 2.6, sy - 1.6, 4.5), (1.9, 4.4, 0.8), (-6, s * 10, s * 20))
        k.box('brass', 'Shoulder_' + lado, (s * (sx + 0.3), sy + 1.3, 0), (4.2, 1.0, 4.4), (0, 0, s * -14))
        for i in range(4):
            k.box('ouro', 'Shoulder_' + lado, (s * (sx + 2.1), sy - 0.4, -1.6 + 1.1 * i), (0.6, 2.0, 0.7), (0, 0, s * 8))
        # bigode branco comprido, com a ponta virada
        k.box('white', head, (s * hs * 0.24, cy - hs * 0.24, f + hs * 0.16), (hs * 0.42, hs * 0.13, hs * 0.14), (0, s * -10, s * -14))
        k.box('white', head, (s * hs * 0.5, cy - hs * 0.24, f + hs * 0.08), (hs * 0.26, hs * 0.1, hs * 0.1), (0, s * -24, s * 34))
        k.box('white', head, (s * hs * 0.49, cy - hs * 0.1, hz + hs * 0.16), (hs * 0.1, hs * 0.5, hs * 0.3))
    # cartola amassada com fita e a moeda do pedágio
    y = cy + hs * 0.36
    for g in (0, 45, 90, 135):
        k.box('luto', head, (0, y, hz), fatia((hs * 1.62, 0.8, hs * 1.62), 1), (4, g, 3))
        for i, (h, t) in enumerate(((1.9, 1.06), (4.6, 1.02), (7.2, 1.1))):
            k.box('luto', head, (0.2 * i, y + h, hz - 0.3 * i), fatia((hs * t, 2.9, hs * t), 1), (-4, g, -3))
        k.box('lutoc', head, (0.5, y + 8.9, hz - 0.8), fatia((hs * 1.16, 0.7, hs * 1.16), 1), (-4, g, -3))
        k.box('red', head, (0, y + 1.5, hz), fatia((hs * 1.12, 1.6, hs * 1.12), 1), (-2, g, -1))
        k.box('ouro', head, (0.2, y + 3.6, hz + hs * 0.6), fatia((3.2, 3.2, 0.6), 2), (0, 0, g))
    k.box('brass', head, (0.2, y + 3.6, hz + hs * 0.6 + 0.5), (1.3, 1.3, 0.4), (0, 0, 45))
    k.box('pena', head, (hs * 0.68, y + 5.0, hz - 1.0), (0.5, 7.0, 1.8), (-14, 0, -16))
    # molho de chaves do cofre no cinto
    k.box('iron', pelvis, (5.0, hy - 0.6, 2.4), (0.6, 2.4, 2.4), (20, 0, 0))
    for i, r in enumerate((-22, 0, 20)):
        k.box('brass' if i % 2 else 'steel', pelvis, (5.2, hy - 3.4, 2.4 + 0.9 * (i - 1)), (0.5, 3.6, 0.6), (r, 0, 0))
        k.box('brass' if i % 2 else 'steel', pelvis, (5.2, hy - 4.8, 2.7 + 1.2 * (i - 1)), (0.5, 0.7, 1.2), (r, 0, 0))
    k.box('leather', pelvis, (-5.2, hy - 1.4, 1.4), (2.0, 3.4, 3.2), (0, 0, -6))
    k.box('ouro', pelvis, (-5.2, hy + 0.5, 1.4), (1.6, 0.6, 2.4), (0, 20, -6))
    # chicote: cabo na mão e seis elos em junta, estendidos para a frente no repouso
    m = wy - 1.2
    k.box('carv', 'Wrist_R', (-sx, m, 2.2), (1.3, 1.3, 8.0))
    k.box('brass', 'Wrist_R', (-sx, m, -2.0), (1.8, 1.8, 1.2), (0, 0, 45))
    k.box('brass', 'Wrist_R', (-sx, m, 6.0), (1.7, 1.7, 0.9), (0, 0, 45))
    pai = 'Wrist_R'
    for i, nome in enumerate(CHICOTE):
        z = 6.4 + ELO * i
        pai = k.joint(nome, pai, (-sx, m, z))
        t = 1.25 - 0.14 * i
        for j in range(3):
            k.box('leather' if (i + j) % 2 else 'couroc', pai, (-sx, m, z + ELO * (j + 0.5) / 3), (t, t, ELO / 3 * 1.05), (0, 0, 45 * j))
    k.box('steel', pai, (-sx, m, z + ELO + 0.8), (1.5, 1.5, 2.2), (0, 0, 45))


def anima_cocheiro(editor):
    from mr_lib.batalha_anima import suave
    from mr_lib.run_piloto_anima import _chaves
    g = set(editor.group_names)
    hy = editor.rest_point('Pelvis')[1]

    def fio(graus, curva=0.0, lado=0.0):
        """Chicote com `graus` de descida no primeiro elo e `curva` em cada um dos outros."""
        return {n: (graus if i == 0 else curva, lado, 0) for i, n in enumerate(CHICOTE)}

    pe = {'Hip_L': (-26, 0, 6), 'Knee_L': (34, 0, 0), 'Ankle_L': (-8, 0, 0), 'Hip_R': (20, 0, -6), 'Knee_R': (18, 0, 0), 'Ankle_R': (-32, 0, 0)}
    enrolado = fio(62, 46)
    base = dict(Body=(6, 0, 0), Shoulder_L=(-12, 0, 16), Elbow_L=(-50, 0, 0), Shoulder_R=(-16, 0, -16), Elbow_R=(-52, 0, 0), **enrolado)

    def laco(nome, D, quadro, n=24):
        clip = editor.animation(nome, duration=D, loop=True)
        _chaves(clip, [(min(D, D * i / n), quadro(tau * i / n)) for i in range(n + 1)], g)

    laco('Idle', 1.6, lambda p: dict(base, Pelvis=((0, 0, 0), (0, -0.5 - 0.4 * sin(p), 0)), Body=(6 + 2.5 * sin(p), 3 * sin(p), 0), Head=(-4 - 2 * sin(p + .5), 0, 0),
                                    Shoulder_R=(-16 - 5 * sin(p), 0, -16), **fio(62 + 6 * sin(p + .6), 46 + 3 * sin(p + 1))))
    # Sentado na boleia: rédea na esquerda, e o chicote girando por cima da cabeça.
    laco('Ride_Idle', 1.0, lambda p: dict(Pelvis=((0, 0, 3 * sin(p)), (0, -hy * 0.62 + 0.5 * abs(sin(p)), 0)), Body=(10 + 4 * sin(2 * p), 6 * sin(p), 0), Head=(-8, 10 * sin(p), 0),
                                         Hip_L=(-84, 0, 12), Knee_L=(82, 0, 0), Hip_R=(-84, 0, -12), Knee_R=(82, 0, 0), Shoulder_L=(-52 + 6 * sin(2 * p), 0, 4), Elbow_L=(-30, 0, 0),
                                         Shoulder_R=(-150 + 16 * sin(p), 0, -20 + 16 * cos(p)), Elbow_R=(-24 + 12 * cos(p), 0, 0), **fio(24 + 16 * sin(p - .5), 16 + 10 * sin(p - 1), 12 * cos(p - .8))))
    # A pé: passo pesado e apressado, barriga jogando de lado, o chicote enrolado balançando na mão.
    laco('Walk', 0.8, lambda p: dict(base, Pelvis=((0, 6 * sin(p), 3 * sin(p)), (0.5 * sin(p), 0.7 * abs(cos(p)) - 0.6, 0)), Body=(12, -8 * sin(p), -2 * sin(p)), Head=(-8, 5 * sin(p), 0),
                                    Hip_L=(-32 * sin(p), 0, 5), Knee_L=(14 + 30 * max(0, cos(p)), 0, 0), Hip_R=(32 * sin(p), 0, -5), Knee_R=(14 + 30 * max(0, -cos(p)), 0, 0),
                                    Shoulder_L=(28 * sin(p), 0, 16), Elbow_L=(-46, 0, 0), Shoulder_R=(-14 - 18 * sin(p), 0, -16), **fio(62 + 8 * sin(p + .6), 46 + 4 * sin(p + 1))))
    # Sem fôlego: mãos nos joelhos, barriga arfando, chicote largado.
    laco('Stunned', 1.1, lambda p: dict(Pelvis=((0, 0, 0), (0, -2.0 - 0.5 * sin(p), -0.6)), Body=(40 + 6 * sin(p), 0, 3 * sin(p)), Head=(-8 + 8 * sin(p + .6), 6 * sin(p), 0),
                                       Shoulder_L=(-54, 0, 16), Elbow_L=(-14, 0, 0), Shoulder_R=(-54, 0, -16), Elbow_R=(-14, 0, 0),
                                       Hip_L=(-34, 0, 14), Knee_L=(48, 0, 0), Ankle_L=(-14, 0, 0), Hip_R=(-34, 0, -14), Knee_R=(48, 0, 0), Ankle_R=(-14, 0, 0), **fio(52, 5, 16)))
    # Arma o braço atrás com o fio voando e estala à frente, esticado.
    arma = dict(pe, Pelvis=((0, -22, 0), (0, -1.4, -1.6)), Body=(-18, -34, 6), Head=(10, 46, 0), Shoulder_R=(-176, 0, -26), Elbow_R=(-46, 0, 0), Shoulder_L=(-72, 0, 16), Elbow_L=(-16, 0, 0), **fio(-44, -26))
    treme = dict(arma, Body=(-24, -40, 6), **fio(-52, -34, 6))
    solta = dict(pe, Pelvis=((8, 18, 0), (0, -2.2, 3.4)), Body=(30, 30, -4), Head=(-20, -36, 0), Shoulder_R=(-76, 0, 6), Elbow_R=(-6, 0, 0), Shoulder_L=(34, 0, 30), Elbow_L=(-40, 0, 0), Hip_L=(-48, 0, 6), Knee_L=(42, 0, 0), **fio(4, 0))
    meio = dict(solta, Body=(6, 0, 0), Shoulder_R=(-130, 0, -8), **fio(-34, -14))
    mole = dict(solta, Body=(24, 24, 0), **fio(16, 7))
    suave(editor, g, 'Windup', [(0, base), (.24, arma, 'out'), (.6, treme, 'lin')])
    suave(editor, g, 'Strike', [(0, arma), (.05, meio, 'in'), (.1, solta, 'out'), (.2, solta), (.32, mole), (.5, base)], 60)
    chama = dict(pe, Body=(-10, 10, 0), Head=(-22, 0, 0), Shoulder_L=(-150, 0, 24), Elbow_L=(-20, 0, 0), Shoulder_R=(-20, 0, -24), Elbow_R=(-50, 0, 0), **enrolado)
    aponta = dict(chama, Body=(18, -16, 0), Head=(-10, 10, 0), Shoulder_L=(-84, 0, 6), Elbow_L=(0, 0, 0))
    suave(editor, g, 'Shoot', [(0, base), (.26, chama, 'out'), (.5, chama), (.64, aponta, 'in'), (.95, aponta), (1.2, base)])
    q = hy - 3.4
    chao = dict(Pelvis=((-90, 0, 0), (0, -q, 0)), Head=(6, 30, 0), Shoulder_L=(-150, 0, 50), Elbow_L=(-20, 0, 0), Shoulder_R=(-120, 0, -64), Elbow_R=(-20, 0, 0),
                Hip_L=(-20, 0, 16), Knee_L=(34, 0, 0), Hip_R=(-8, 0, -14), Knee_R=(16, 0, 0), **fio(-20, 4, 14))
    suave(editor, g, 'Death', [(0, base), (.1, dict(chao, Pelvis=((-20, 0, 0), (0, .8, -1))), 'out'), (.42, chao, 'in'), (.52, dict(chao, Pelvis=((-84, 0, 5), (0, -q + 1.8, 0))), 'out'), (.64, chao, 'in'), (1.0, chao)])

    # ---- golpes da luta no pátio (29/12/2026). O instante do estalo está em cocheiro.gd, BATE.
    from mr_lib.chicote import desenha, no_chao
    E = lambda b: dict(Hip_L=(-30 - b, 0, 10), Knee_L=(40 + b, 0, 0), Ankle_L=(-10, 0, 0), Hip_R=(22, 0, -10), Knee_R=(22, 0, 0), Ankle_R=(-38, 0, 0))
    D = lambda b: dict(Hip_R=(-30 - b, 0, -10), Knee_R=(40 + b, 0, 0), Ankle_R=(-10, 0, 0), Hip_L=(22, 0, 10), Knee_L=(22, 0, 0), Ankle_L=(-38, 0, 0))
    # Chicotada aberta: torce o corpo todo para a direita dele, passa o peso para o pé da frente e varre até a esquerda.
    junta = dict(D(0), Pelvis=((0, -18, 0), (-1.0, -1.6, -1.2)), Body=(4, -34, 6), Head=(2, 40, 0), Shoulder_R=(-62, 0, -74), Elbow_R=(-46, 0, 0), Shoulder_L=(-58, 0, 6), Elbow_L=(-60, 0, 0))
    torce = dict(junta, Pelvis=((-2, -30, 0), (-1.6, -2.4, -2.0)), Body=(-4, -52, 9), Head=(4, 62, 0), Shoulder_R=(-70, 0, -92), Elbow_R=(-30, 0, 0), Shoulder_L=(-74, 0, -6))
    vara = dict(E(6), Pelvis=((6, 6, 0), (.6, -2.6, 3.0)), Body=(20, 2, 0), Head=(-14, -6, 0), Shoulder_R=(-84, 0, -30), Elbow_R=(-6, 0, 0), Shoulder_L=(4, 0, 40), Elbow_L=(-50, 0, 0))
    segue = dict(E(12), Pelvis=((8, 30, 3), (1.6, -3.0, 4.2)), Body=(18, 46, -6), Head=(-10, -54, 0), Shoulder_R=(-76, 0, 34), Elbow_R=(-14, 0, 0), Shoulder_L=(40, 0, 44), Elbow_L=(-44, 0, 0))
    suave(editor, g, 'Lash', [(0, base), (.26, junta), (.62, torce, 'out'), (.76, vara, 'in'), (.88, segue, 'out'), (1.02, dict(segue, Body=(16, 50, -7))), (1.35, base)], 60)
    desenha(editor, 'Lash', CHICOTE, ELO, [(0, 0, 0, 0, 46), (.26, -110, 20, -14, 8), (.62, -165, -8, -10, 4), (.7, -96, 2, -24, 1), (.76, -4, 6, -11, 1), (.84, 66, 8, -6, 1, 'lin'),
                                           (.96, 104, 14, 12, 4), (1.12, 96, 40, 8, 6), (1.35, 0, 0, 0, 46)])
    # Volta de revés, no embalo da primeira: começa onde a outra terminou.
    puxa = dict(E(8), Pelvis=((2, 34, 0), (1.8, -2.6, 1.0)), Body=(0, 56, -8), Head=(2, -64, 0), Shoulder_R=(-92, 0, 56), Elbow_R=(-70, 0, 0), Shoulder_L=(28, 0, 40), Elbow_L=(-60, 0, 0))
    vara2 = dict(D(8), Pelvis=((6, 0, 0), (-.6, -2.6, 3.4)), Body=(20, 4, 0), Head=(-14, -4, 0), Shoulder_R=(-82, 0, -6), Elbow_R=(-8, 0, 0), Shoulder_L=(-30, 0, 30), Elbow_L=(-50, 0, 0))
    segue2 = dict(D(12), Pelvis=((8, -28, -3), (-1.6, -2.8, 3.6)), Body=(14, -40, 6), Head=(-8, 48, 0), Shoulder_R=(-64, 0, -84), Elbow_R=(-8, 0, 0), Shoulder_L=(-66, 0, 10), Elbow_L=(-50, 0, 0))
    suave(editor, g, 'Lash_Back', [(0, base), (.2, segue), (.42, puxa, 'out'), (.56, vara2, 'in'), (.68, segue2, 'out'), (.84, dict(segue2, Body=(12, -44, 7))), (1.15, base)], 60)
    desenha(editor, 'Lash_Back', CHICOTE, ELO, [(0, 0, 0, 0, 46), (.2, 96, 18, 12, 6), (.42, 160, -10, 10, 4), (.5, 92, 2, 24, 1), (.56, 2, 6, 11, 1), (.64, -68, 8, 6, 1, 'lin'),
                                                (.76, -104, 14, -12, 4), (.92, -90, 40, -8, 6), (1.15, 0, 0, 0, 46)])
    # Roda o chicote por cima da cabeça, abaixa e gira o corpo inteiro com ele deitado: o anel.
    ergue = dict(pe, Pelvis=((0, 0, 0), (0, -.6, 0)), Body=(-8, -10, 0), Head=(-12, 8, 0), Shoulder_R=(-164, 0, -16), Elbow_R=(-18, 0, 0), Shoulder_L=(-40, 0, 40), Elbow_L=(-50, 0, 0))
    baixa = lambda a: dict(Pelvis=((4, a, 0), (0, -3.6, 0)), Body=(12, -16, 4), Head=(-8, 14, 0), Shoulder_R=(-46, 0, -88), Elbow_R=(-4, 0, 0), Shoulder_L=(-20, 0, 74), Elbow_L=(-20, 0, 0),
                           Hip_L=(-42, 0, 14), Knee_L=(62, 0, 0), Ankle_L=(-20, 0, 0), Hip_R=(-42, 0, -14), Knee_R=(62, 0, 0), Ankle_R=(-20, 0, 0))
    suave(editor, g, 'Ring', [(0, base), (.24, ergue, 'out'), (.72, dict(ergue, Body=(-12, 10, 0), Shoulder_R=(-170, 0, -8))), (.86, baixa(-50), 'out'), (1.16, baixa(330), 'io'), (1.3, baixa(360), 'out'),
                              (1.65, dict(base, Pelvis=((0, 360, 0), (0, 0, 0))))], 60)
    desenha(editor, 'Ring', CHICOTE, ELO, [(0, 0, 0, 0, 46), (.2, -40, 0, -12, 4), (.72, 680, -6, -16, 4, 'lin'), (.86, 924, 4, -14, 1), (1.16, 1304, 6, -16, 1), (1.3, 1334, 12, -4, 2), (1.65, 1440, 0, 0, 46)])
    # Enche a mão na bolsa do pedágio e joga o ouro para o alto.
    cata = dict(pe, Pelvis=((0, 8, 0), (0, -1.8, -.6)), Body=(16, 22, 4), Head=(6, -10, 0), Shoulder_L=(6, 0, -14), Elbow_L=(-74, 0, 0), Shoulder_R=(-20, 0, -30), Elbow_R=(-44, 0, 0))
    joga = dict(E(0), Pelvis=((-4, -10, 0), (0, .8, 1.6)), Body=(-16, -22, -4), Head=(-26, 12, 0), Shoulder_L=(-172, 0, 18), Elbow_L=(-6, 0, 0), Shoulder_R=(16, 0, -34), Elbow_R=(-40, 0, 0))
    suave(editor, g, 'Toss', [(0, base), (.3, cata), (.44, dict(cata, Body=(20, 26, 4))), (.6, joga, 'in'), (.8, dict(joga, Body=(-12, -20, -4)), 'out'), (1.15, base)], 60)
    desenha(editor, 'Toss', CHICOTE, ELO, [(0, 0, 0, 0, 46), (.6, -20, 70, -10, 6), (1.15, 0, 0, 0, 46)])
    # Assobia com os dedos na boca e o peito cheio, e aponta por onde o cavalo vem.
    enche = dict(pe, Pelvis=((0, 0, 0), (0, .2, -1.0)), Body=(-14, 0, 0), Head=(-8, 0, 0), Shoulder_L=(-104, 0, -34), Elbow_L=(-112, 0, 0), Shoulder_R=(-10, 0, -40), Elbow_R=(-40, 0, 0))
    sopra = dict(enche, Pelvis=((4, 0, 0), (0, -1.4, .8)), Body=(20, 0, 0), Head=(-4, 0, 0), Shoulder_L=(-88, 0, -34), Elbow_L=(-116, 0, 0))
    suave(editor, g, 'Whistle', [(0, base), (.32, enche, 'out'), (.5, sopra, 'in'), (.8, dict(sopra, Body=(16, 0, 0))), (.96, dict(sopra, Shoulder_L=(-90, 0, 8), Elbow_L=(0, 0, 0))), (1.3, base)], 60)
    desenha(editor, 'Whistle', CHICOTE, ELO, [(0, 0, 0, 0, 46), (.5, -16, 72, -8, 5), (1.3, 0, 0, 0, 46)])
    for nome in ('Idle', 'Walk', 'Stunned', 'Windup', 'Strike', 'Shoot', 'Death'):
        no_chao(editor, nome, CHICOTE, ELO)


def anima_tombada(editor):
    """Break (1,1 s): da carroça em pé à tombada. Open (0,9 s): a porta do cofre escancara, com ela já caída."""
    D, N = 1.1, 24
    clip = editor.animation('Break', duration=D, loop=False)
    for i, (nome, (m, f, rot, h)) in enumerate(tombo().items()):
        corpo_ = nome == 'Corpo'
        fim = 0.72 if corpo_ else 0.62 + 0.3 * ((i * 7) % 5) / 5
        for j in range(N + 1):
            u = j / N
            s = min(1.0, u / fim)
            q = s * s if corpo_ else 1 - (1 - s) ** 1.5
            y, quica = h * 4 * s * (1 - s), 0.0
            if s >= 1 and u < 1:
                b = min(1, (u - fim) / (1 - fim) * 1.3)
                y, quica = 0.1 * h * sin(pi * b), sin(pi * b) if corpo_ else 0.0
            d = [(a - c) * (1 - q) for a, c in zip(m, f)]
            if not corpo_:
                d[1] = (m[1] - f[1]) * (1 - s * s) + y
            clip.group(nome).key(D * u, position=tuple(d))
            clip.group(nome).key(D * u, rotation=tuple(-r * (1 - q) + (5 * quica if r and corpo_ else 0) for r in rot))
    clip = editor.animation('Open', duration=0.9, loop=False)
    for t, a in ((0, 0), (0.12, 8), (0.42, 128), (0.56, 108), (0.7, 122), (0.9, 118)):
        clip.group('Porta').key(t, rotation=(0, a, 0))


PECAS = dict(prop_run_saco_comida_01=saco_comida, prop_run_chapeu_cobrador_01=chapeu_cobrador, prop_run_vara_pedagio_01=vara_pedagio,
             prop_run_poste_pedagio_01=poste_pedagio, prop_run_vara_posto_01=vara_posto,
             prop_run_cancela_01=cancela, prop_run_cancela_quebrada_01=cancela_quebrada, prop_run_posto_caldo_01=posto_caldo,
             prop_run_posto_amolar_01=posto_amolar, prop_run_assado_01=assado, prop_run_frasco_cura_01=frasco_cura,
             prop_carroca_forte_01=forte, prop_carroca_forte_tombada_01=tombada, char_inimigo_cocheiro_01=cocheiro)


def build(asset: str):
    k = Kit(asset)
    PECAS[asset](k)
    return k.b


def ciclos(editor, asset):
    if 'cocheiro' in asset:
        anima_cocheiro(editor)
    elif 'tombada' in asset:
        anima_tombada(editor)
    else:
        from mr_lib.carroca_guerra_anima import _roll
        _roll(editor)
