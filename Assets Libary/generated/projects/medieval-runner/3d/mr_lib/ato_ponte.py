"""Peças do ato 3 de Stonepass, A Ponte (26/12/2026): guarda-ponte, tamboreiro, devedores acorrentados e a ponte velha.
Mesmo método de ato_obra.py: caixas rígidas, 16 unidades por metro, frente em +Z, pintura do pinta2.

Peças presas numa junta (elmo, escudo, tambor, baqueta, cabeça, trapo) já vêm nas coordenadas do corpo que as veste.
Peças da mureta têm 4 m ao longo de X, com a face da estrada em +Z. A borda do buraco cerca um vão de 2,33 x 2 m.
"""
from __future__ import annotations

from math import cos, sin, radians

from mr_lib import aldeoes
from mr_lib.ato_cancela import aro, fatia
from mr_lib.ato_obra import OITO, cilindro
from mr_lib.carroca_guerra import Em
from mr_lib.cavalo import Kit

aldeoes.PALETA.update(fuligem="3a322c", tijolo="8a5240", reboco="a39a86")


# ---------------------------------------------------------------- guarda-ponte
def elmo_ponte(k):
    """Elmo da guarda antiga: casco de aço por cima do elmo podre do esqueleto, nasal, protetor de nuca e crista azul."""
    b = Em(k, k.joint('Elmo', 'root', (0, 26, 0)))
    x, z = 0.1, 0.0
    for g in OITO:
        b('steel', (x, 27.6, z), fatia((6.4, 2.6, 6.4), 1), (0, g, 0))
        b('steel', (x, 29.4, z), fatia((5.2, 1.6, 5.2), 1), (0, g, 0))
        b('plate', (x, 30.5, z), fatia((3.2, 1.0, 3.2), 1), (0, g, 0))
        b('brass', (x, 26.5, z), fatia((6.9, 0.8, 6.9), 1), (0, g, 0))
    b('steel', (x, 25.4, 3.2), (0.9, 3.4, 0.7), (-4, 0, 0))
    for s in (-1, 1):
        b('steel', (x + s * 2.9, 24.4, 0.9), (0.6, 4.2, 2.6), (0, 0, s * 4))
        b('brass', (x + s * 3.2, 26.4, 0.9), (0.5, 1.0, 1.0), (45, 0, 0))
    for i in range(3):
        b('iron' if i % 2 else 'steel', (x, 24.9 - 1.1 * i, -2.9 - 0.5 * i), (5.6 + 0.4 * i, 1.4, 0.8), (18, 0, 0))
    for i in range(9):
        a = radians(-62 + 20 * i)
        b('navy' if i % 2 else 'blue', (x, 29.2 + 3.4 * cos(a) * 0.9, z - 4.0 * sin(a)), (1.2, 3.4 - 0.12 * i, 1.7), (-20 * i + 62, 0, 0))
    b('brass', (x, 30.6, z), (0.8, 0.9, 6.4))


def escudo_ponte(k):
    """Escudo de torre da guarda, 0,75 x 1,5 m, azul gasto com o arco da ponte em latão. Preso no punho esquerdo."""
    b = Em(k, k.joint('Escudo', 'root', (3.9, 12.5, 2)))
    x, y, z = 2.6, 12.6, 3.4
    for i, dx in enumerate((-4.8, -2.4, 0, 2.4, 4.8)):
        L = (21.6, 23.6, 24.4, 23.0, 19.6)[i]
        b('navy' if i % 2 else 'blue', (x + dx, y + (24.4 - L) * (0.24 if i < 3 else -0.3), z - 0.16 * dx * dx * 0.5), (2.5, L, 1.2), (0, 7 * dx, 0))
    for s in (-1, 1):
        b('steel', (x + s * 6.2, y - 0.4, z - 2.6), (0.9, 20.0, 1.7), (0, s * 36, 0))
    for yy in (y + 11.6, y - 11.0):
        for i, dx in enumerate((-4.4, 0, 4.4)):
            b('steel', (x + dx, yy - 0.05 * dx * dx, z + 0.3 - 0.07 * dx * dx), (4.7, 1.4, 1.5), (0, 6 * dx, 0))
    # arco da ponte e três ondas de rio
    for i in range(7):
        a = radians(-78 + 26 * i)
        b('brass', (x + 3.7 * sin(a), y + 0.6 + 3.7 * cos(a), z + 0.75), (1.0, 2.0, 0.7), (0, 0, -(-78 + 26 * i) + 90))
    b('brass', (x, y + 5.6, z + 0.75), (9.4, 1.0, 0.7))
    for dx in (-3.6, 0, 3.6):
        b('brass', (x + dx, y + 7.0, z + 0.7), (1.2, 1.7, 0.7))
        b('plate', (x + dx, y - 3.2 - 0.6 * (dx == 0), z + 0.7), (2.8, 0.8, 0.5), (0, 0, 14 if dx <= 0 else -14))
    for dx, dy in ((-4.6, 9.4), (4.6, 9.0), (-4.6, -8.6), (4.4, -8.4)):
        b('steel', (x + dx, y + dy, z + 0.5), (1.0, 1.0, 0.9), (0, 0, 45))
    # talhos, flecha cravada e correia por trás
    b('carve', (x - 2.2, y - 7.6, z + 0.6), (4.6, 0.6, 0.5), (0, 0, 32))
    b('carve', (x + 3.4, y + 2.2, z + 0.5), (3.4, 0.5, 0.5), (0, 0, -48))
    b('wood', (x + 3.2, y - 6.6, z + 3.4), (0.5, 0.5, 6.0), (18, 12, 0))
    b('pena', (x + 3.8, y - 5.6, z + 6.2), (1.6, 0.3, 1.8), (18, 12, 0))
    b('leather', (x + 1.2, y + 0.2, z - 1.6), (3.6, 1.6, 1.2))


# ---------------------------------------------------------------- tamboreiro
def tambor_marcha(k):
    """Tambor de guerra pendurado na barriga do brutamonte, com a pele virada para cima e para a frente."""
    b = Em(k, k.joint('Tambor', 'root', (0, 15, 12)))
    cx, cy, cz, t = 0, 14.6, 14.2, 34       # t: quanto o eixo tomba para a frente
    ca, sa = cos(radians(t)), sin(radians(t))

    def no_eixo(h, a=0.0, r=0.0):
        # h ao longo do eixo; a em volta dele, a partir da frente
        u, v = r * sin(radians(a)), r * cos(radians(a))
        return (cx + u, cy + h * ca - v * sa, cz + h * sa + v * ca)

    for h, d in ((-4.6, 13.6), (-1.6, 16.6), (1.8, 17.4), (4.8, 16.8)):
        for g in OITO:
            b('carvc' if h in (-4.6, 1.8) else 'red', no_eixo(h), fatia((d, 3.5, d), 1), (t, g, 0) if g == 0 else _gira(t, g))
    for g in OITO:
        b('linen', no_eixo(6.9), fatia((15.8, 0.9, 15.8), 1), _gira(t, g))
        b('perg', no_eixo(7.4), fatia((8.6, 0.6, 8.6), 1), _gira(t, g))
        b('brass', no_eixo(-6.6), fatia((11.0, 1.2, 11.0), 1), _gira(t, g))
    for i in range(12):
        a = 30 * i
        for h, m, w in ((6.4, 'brass', 1.7), (-3.4, 'iron', 1.4)):
            b(m, no_eixo(h, a, 8.6 if h > 0 else 7.6), (4.7, w, 1.1), _gira(t, a))
        b('cal', no_eixo(1.6, a + 15, 8.9), (0.7, 9.6, 0.7), _gira(t, a + 15, 14 * (-1) ** i))
    for i in range(6):
        b('osso', no_eixo(6.6, 60 * i + 15, 9.4), (1.5, 2.8, 1.5), _gira(t, 60 * i + 15))
    # caveira de boi na frente e correias nos ombros
    f = no_eixo(1.0, 0, 9.4)
    b('osso', f, (4.6, 4.2, 2.0), (t, 0, 0))
    b('osso', (f[0], f[1] - 3.0, f[2] - 0.8), (2.8, 3.4, 1.8), (t, 0, 0))
    for s in (-1, 1):
        b('dark', (f[0] + s * 1.2, f[1] + 0.5, f[2] + 1.0), (1.2, 1.2, 0.6), (t, 0, 45))
        b('osso', (f[0] + s * 4.0, f[1] + 2.2, f[2]), (4.6, 1.3, 1.3), (t, 0, s * 26))
        b('cerda', (f[0] + s * 6.4, f[1] + 4.2, f[2]), (1.2, 3.4, 1.0), (t, 0, s * -10))
        b('leather', (s * 6.4, 22.6, 9.6), (2.0, 13.4, 1.3), (-38, 0, s * 4))
        b('brass', (s * 6.6, 18.6, 12.6), (2.6, 2.6, 1.2), (-38, 0, 0))


def _gira(t, g, z=0):
    """Euler XYZ da Forja para: girar g em volta do eixo do tambor e depois tombar t em X."""
    from math import asin, atan2, degrees
    ct, st, cg, sg, cz, sz = cos(radians(t)), sin(radians(t)), cos(radians(g)), sin(radians(g)), cos(radians(z)), sin(radians(z))
    # R = Rx(t) * Ry(g) * Rz(z), decomposto na ordem Rz * Ry * Rx.
    r = [[cg * cz, -cg * sz, sg],
         [st * sg * cz + ct * sz, -st * sg * sz + ct * cz, -st * cg],
         [-ct * sg * cz + st * sz, ct * sg * sz + st * cz, ct * cg]]
    return (degrees(atan2(r[2][1], r[2][2])), degrees(asin(max(-1, min(1, -r[2][0])))), degrees(atan2(r[1][0], r[0][0])))


def baqueta(k):
    """Baqueta de osso com cabeça de couro, no punho esquerdo do brutamonte, apontada para a frente."""
    b = Em(k, k.joint('Baqueta', 'root', (7.6, 9.4, 0)))
    x, y = 7.6, 9.2
    b('osso', (x, y, 5.6), (1.5, 1.5, 15.0), (0, 0, 20))
    b('leather', (x, y, 0.2), (2.0, 2.0, 4.4), (0, 0, 20))
    b('osso', (x, y, -2.6), (2.5, 2.5, 1.6), (0, 0, 45))
    for g in OITO:
        b('pele', (x, y, 14.6), fatia((5.6, 5.6, 5.0), 2), (0, 0, g))
        b('red', (x, y, 12.0), fatia((4.2, 4.2, 1.2), 2), (0, 0, g))
    b('pele', (x, y, 17.4), (3.2, 3.2, 1.4), (0, 0, 45))


# ---------------------------------------------------------------- devedores
def cabeca_devedor(k):
    """Cabeça sem capuz: rosto magro, olheiras, cabelo ralo comprido, barba e coleira de ferro."""
    b = Em(k, k.joint('Cabeca', 'root', (0, 22.2, 0.8)))
    b('palido', (0, 22.5, 0.7), (2.4, 2.4, 2.4))
    b('palido', (0, 26.0, 0.8), (4.7, 4.6, 4.8))
    b('palido', (0, 28.2, 0.5), (4.1, 1.2, 4.2))
    b('palido', (0, 23.9, 1.7), (3.3, 1.8, 2.8))
    b('palido', (0, 25.7, 3.5), (0.9, 1.7, 1.1), (-12, 0, 0))
    b('palido', (0, 27.2, 3.2), (4.2, 0.7, 0.6))
    for s in (-1, 1):
        b('fuligem', (s * 1.15, 26.3, 3.2), (1.5, 1.2, 0.4), (0, 0, s * -8))
        b('white', (s * 1.1, 26.3, 3.42), (0.8, 0.5, 0.3))
        b('eye', (s * 1.0, 26.25, 3.56), (0.4, 0.5, 0.2))
        b('palido', (s * 2.5, 25.9, 0.6), (0.6, 1.5, 1.2))
        b('fuligem', (s * 1.9, 24.8, 2.9), (0.8, 1.5, 0.6), (0, 0, s * 10))
        for i in range(3):
            b('hairg' if i % 2 else 'lutoc', (s * (2.4 + 0.15 * i), 25.4 - 0.7 * i, -0.3 - 1.0 * i), (0.7, 5.8 + i, 1.2), (6, 0, s * (4 + 3 * i)))
    for i, x in enumerate((-1.8, -0.6, 0.7, 1.9)):
        b('hairg' if i % 2 else 'lutoc', (x, 24.6 - 0.4 * (i % 2), -2.2), (1.3, 7.8 - (i % 3), 0.9), (-8, 0, 3 * x))
    b('lutoc', (0.3, 28.9, -0.6), (3.4, 0.6, 3.2), (8, 10, 4))
    b('hairg', (0, 23.2, 2.9), (2.8, 1.6, 1.0))
    for i, x in enumerate((-1.0, 0.0, 1.0)):
        b('lutoc' if i % 2 else 'hairg', (x, 21.7 - 0.5 * (i == 1), 3.1), (0.9, 3.0, 0.8), (-6, 0, 4 * x))
    b('dark', (0, 24.1, 3.2), (1.6, 0.4, 0.4))
    aro(b, 'iron', (0, 21.7, 0.6), 2.7, 1.5, 0.8, 8)
    b('steel', (0, 21.4, 3.7), (1.3, 1.5, 0.6))


def trapo_devedor(k):
    """Saco de aniagem rasgado por cima da veste, com a tabuleta da dívida riscada no peito e corda na cintura."""
    b = Em(k, k.joint('Trapo', 'root', (0, 17, 0)))
    for i, x in enumerate((-3.0, -1.0, 1.0, 3.0)):
        L = 12.6 - 2.1 * (i * 3 % 4) * 0.7
        b('linen' if i % 2 else 'apron', (x, 21.0 - L / 2, 3.1), (2.1, L, 0.7), (3, 0, 1.5 * (-1) ** i))
        b('apron' if i % 2 else 'linen', (x, 21.0 - L / 2 - 0.4, -3.2), (2.1, L + 1.4, 0.7), (-4, 0, -1.5 * (-1) ** i))
    for s in (-1, 1):
        b('linen', (s * 2.8, 21.4, 0), (2.4, 0.8, 7.0), (0, 0, s * -7))
    aro(b, 'cal', (0, 13.6, 0), 3.9, 0.9, 0.8, 8)
    b('cal', (1.6, 11.6, 4.0), (0.7, 3.6, 0.7), (0, 0, 12))
    b('wood', (0, 17.6, 4.0), (5.6, 4.2, 0.7), (0, 0, -6))
    for i in range(5):
        b('carve' if i < 4 else 'red', (-1.7 + 0.8 * i if i < 4 else -0.4, 17.7, 4.45), (0.35, 2.4, 0.3) if i < 4 else (0.4, 4.2, 0.3), (0, 0, -6 if i < 4 else 62))
    for s in (-1, 1):
        b('cal', (s * 2.0, 20.2, 3.7), (0.4, 3.0, 0.4), (0, 0, s * 28))


def elos_corrente(k):
    """Um metro de corrente grossa ao longo de X, com seis elos alternados. O jogo repete a peça entre os dois devedores."""
    b = Em(k, k.joint('Elos', 'root', (0, 0, 0)))
    for i in range(6):
        x = -6.67 + 2.667 * i
        em_pe = i % 2 == 0
        for s in (-1, 1):
            d = (0, s * 1.0, 0) if em_pe else (0, 0, s * 1.0)
            b('steel' if em_pe else 'iron', (x + d[0], d[1], d[2]), (3.1, 0.75, 0.75))
            b('steel' if em_pe else 'iron', (x + s * 1.6, 0, 0), (0.75, 2.4, 0.75) if em_pe else (0.75, 0.75, 2.4))


def grilhao(k):
    """Algema de ferro no punho direito do devedor, com meio elo solto."""
    b = Em(k, k.joint('Grilhao', 'root', (-4.1, 11.9, 0)))
    aro(b, 'iron', (-4.1, 12.4, 0), 2.1, 2.2, 0.9, 8)
    b('steel', (-4.1, 12.4, 2.6), (1.4, 1.6, 0.9))
    b('steel', (-4.1, 11.0, 2.8), (0.7, 2.6, 0.7))


def bola_ferro(k):
    """Bola de ferro com meio metro e argola: o peso de quem ficou sozinho na corrente."""
    b = Em(k, k.joint('Bola', 'root', (0, 4, 0)))
    for h, d in ((-3.4, 4.6), (-2.2, 7.0), (0, 8.6), (2.2, 7.0), (3.4, 4.6)):
        cilindro(b, 'iron', (0, 4.3 + h, 0), d, 1.8 if abs(h) > 1 else 2.8, 1, 9 * h)
    for i in range(5):
        a = radians(72 * i + 20)
        b('ferrugem', (4.0 * sin(a), 3.2 + 1.1 * (i % 3), 4.0 * cos(a)), (1.8, 1.2, 0.7), (0, 72 * i + 20, 14))
    b('steel', (0, 8.6, 0), (2.2, 1.2, 2.2))
    for s in (-1, 1):
        b('steel', (s * 1.2, 10.0, 0), (0.7, 2.6, 0.7))
    b('steel', (0, 11.2, 0), (3.0, 0.7, 0.7))


# ---------------------------------------------------------------- a ponte
def _bloco(b, i, c, t, rot=(0, 0, 0)):
    b(('pedra', 'pedrac', 'pedra', 'reboco')[i % 4], c, t, rot)


def parapeito_ponte(k):
    """Mureta de 4 m: base saliente, vãos em arco com coluna curta, tampo de lajes gastas, musgo e um marco no meio."""
    b = Em(k, k.joint('Parapeito', 'root', (0, 0, 0)))
    for i in range(4):
        _bloco(b, i, (-24 + 16 * i, 2.0, 0), (15.8, 4.0, 10.0 - 0.6 * (i % 2)), (0, 0.8 * (-1) ** i, 0))
    for s in (-1, 1):
        for i in range(4):
            x = s * (8.5 + 6.4 * i)
            b('pedrac' if i % 2 else 'pedra', (x, 8.6, 0), (3.0, 9.6, 4.6), (0, 3 * (-1) ** i, 0))
            b('pedra', (x, 5.0, 0), (4.2, 1.6, 5.8))
            b('pedra', (x, 12.6, 0), (4.4, 1.6, 5.8))
        for i in range(3):
            b('reboco', (s * (11.7 + 6.4 * i), 12.6, 0), (3.0, 1.8, 4.0), (0, 0, 0))
    b('pedra', (0, 10.0, 0), (8.6, 20.0, 9.0), (0, 2, 0))
    b('pedrac', (0, 21.0, 0), (10.0, 2.6, 10.4), (0, 2, 0))
    b('pedra', (0, 23.4, 0), (6.2, 2.6, 6.4), (0, 12, 1))
    b('carve', (0, 12.0, 4.6), (4.4, 7.2, 0.5))
    b('pedrac', (0, 12.0, 4.8), (1.4, 5.0, 0.6))
    for i, (x, L, r) in enumerate(((-26, 12.0, 0.6), (-13.4, 12.6, -0.8), (13.0, 11.4, 0.9), (25.6, 12.4, -0.5))):
        _bloco(b, i + 1, (x, 15.4 + 0.3 * (i % 2), 0), (L, 2.8, 8.4), (0, r, r))
    for i, (x, y, z, w) in enumerate(((-28, 17.1, 1, 6), (-10, 17.0, -2, 4), (18, 17.1, 1.6, 7), (-20, 4.2, 4.2, 6), (22, 4.2, 4.4, 8), (3, 24.6, 0, 3))):
        b('moss', (x, y, z), (w, 0.7, 3.4), (0, 9 * i, 0))
    for x, L in ((-17, 5), (9.4, 7), (28, 4)):
        b('folha', (x, 14.6 - L / 2, 4.5), (1.3, L, 0.5), (0, 0, 5))


def parapeito_quebrado(k):
    """O mesmo trecho depois da queda: tocos nas pontas, base mordida e pedras soltas. No meio não há nada."""
    b = Em(k, k.joint('Quebrado', 'root', (0, 0, 0)))
    for s in (-1, 1):
        b('pedra', (s * 27.6, 2.0, 0), (8.6, 4.0, 9.8), (0, 2 * s, 0))
        b('pedrac', (s * 20.4, 1.6, -0.8), (5.8, 3.2, 7.4), (3, 9 * s, -s * 5))
        b('pedrac', (s * 29.6, 8.4, 0), (3.2, 9.4, 4.6), (0, 0, s * 2))
        b('pedra', (s * 24.4, 6.4, 0.2), (3.0, 5.4, 4.4), (4, 10, s * -8))
        b('reboco', (s * 24.2, 9.4, 0.2), (2.2, 1.6, 3.2), (12, 24, 9))
        b('pedra', (s * 29.8, 14.4, 0), (4.6, 2.8, 8.0), (0, 3, s * -5))
        b('moss', (s * 29, 4.2, 3.6), (5, 0.7, 2.6), (0, 14, 0))
    for i in range(9):
        t = 4.4 - 0.8 * (i % 3)
        _bloco(b, i, (-15.5 + 3.9 * i, t * 0.3, 1.8 * sin(2.1 * i) - 1.0), (t, t * 0.66, t * 0.8), (14 * (i % 3), 47 * i, 10 * (-1) ** i))
    b('iron', (-13, 3.4, -1.6), (0.7, 7.6, 0.7), (-34, 0, 22))
    b('iron', (15, 2.8, -2.0), (0.7, 6.4, 0.7), (-46, 0, -16))
    # tábua de aviso com pano vermelho, amarrada por quem ainda cuida da ponte
    b('carvc', (21.4, 9.0, 3.6), (1.4, 18.0, 1.4), (4, 0, 7))
    for i in range(3):
        b('red', (17.6 - 2.6 * i, 15.6 - 0.6 * i, 3.9 + 0.5 * i), (2.8, 4.6 - 0.9 * i, 0.5), (0, 14 * i, 6))


def torre_ponte(k):
    """Torreão sobre o pilar, 5,4 m: base larga, nicho com rei de pedra sem rosto, ameias e estandarte da cobrança."""
    b = Em(k, k.joint('Torre', 'root', (0, 0, 0)))
    y = 0
    for f in range(7):
        larg = 46 - 1.4 * f if f else 52
        alto = 9.2
        for i in range(3):
            w = larg / 3
            for z in ((-1, 1) if f in (2, 3, 4, 5) else (0,)):
                if z == 1 and i == 1:
                    continue                    # nicho aberto na frente
                _bloco(b, i + f, (-w + w * i + (1.2 if f % 2 else -1.2) * (i == 1), y + alto / 2, 8.4 * z - (0 if z else 0)),
                       (w - 0.2 - 0.6 * ((i + f) % 3), alto - 0.2, 15.0 if z else 32.0 - 0.8 * f), (0, 0.7 * (-1) ** (i + f), 0))
        y += alto
    b('pedrac', (0, 66.0, 0), (50.0, 3.6, 34.0))
    b('pedra', (0, 63.0, 0), (46.0, 2.8, 31.0))
    for x in (-20.6, -7.0, 7.0, 20.6):
        for z in (-13.0, 13.0):
            _bloco(b, int(x + z + 40), (x, 71.4 + (2 if x == 7.0 else 0), z), (8.2, 8.2 + (4 if x == 7.0 else 0), 7.0), (0, 2, 1.5 * (x == -20.6)))
    # rei de pedra no nicho
    b('pedra', (0, 22.0, 9.4), (12.6, 6.4, 11.0))
    b('pedrac', (0, 30.0, 8.6), (8.4, 11.0, 6.6))
    b('pedrac', (0, 37.4, 8.6), (10.4, 5.0, 6.0))
    b('pedrac', (0, 42.4, 9.0), (4.8, 5.4, 4.8), (0, 6, 3))
    for x in (-1.9, 0, 1.9):
        b('ouro', (x, 46.0, 9.6), (1.1, 2.6, 1.1))
    b('ouro', (0, 44.8, 9.2), (5.4, 1.2, 5.2), (0, 6, 3))
    for s in (-1, 1):
        b('pedrac', (s * 4.6, 32.6, 11.4), (2.8, 8.6, 3.0), (-34, 0, s * -18))
    b('steel', (0, 30.0, 14.4), (1.7, 17.0, 1.0))
    b('brass', (0, 36.8, 14.6), (6.0, 1.3, 1.3))
    # estandarte de cobrança ao lado do nicho
    b('carvc', (16.0, 58.0, 17.6), (12.6, 1.6, 1.6))
    for i in range(4):
        L = 26 - 3.2 * ((i * 3) % 4)
        b('red' if i % 2 else 'burnt', (11.6 + 2.9 * i, 57 - L / 2, 17.8), (2.9, L, 0.7), (1, 0, 0.7 * (-1) ** i))
    for g in OITO:
        b('ouro', (16.0, 47.0, 18.5), fatia((5.4, 5.4, 0.7), 2), (0, 0, g))
    for i, (x, yy, L) in enumerate(((-18, 60, 22), (-12, 60, 13), (20, 26, 14), (-21, 24, 10))):
        b('folha' if i % 2 else 'moss', (x, yy - L / 2, 16.4 + 0.5 * (yy < 40)), (3.2, L, 0.8), (0, 0, 3 * (-1) ** i))
    # braseiro na base, do outro lado do nicho
    b('iron', (-16, 14.0, 20.4), (1.4, 1.4, 8.0))
    for g in OITO:
        b('iron', (-16, 15.4, 24.4), fatia((6.4, 3.0, 6.4), 1), (0, g, 0))
    for i in range(5):
        b('fire', (-16 + 1.5 * sin(1.3 * i), 19.0 + 0.9 * (i % 3), 24.4 + 1.5 * cos(2.0 * i)), (1.7, 5.2 - 0.7 * i, 1.7), (6, 40 * i, 8 * (-1) ** i))


def borda_buraco(k):
    """Beirada mordida em volta do vão de uma laje que caiu: pedras de calçamento tortas, terra e um vergalhão."""
    b = Em(k, k.joint('Borda', 'root', (0, 0, 0)))
    X, Z = 18.7, 16.0
    for lado in range(4):
        n = 6 if lado < 2 else 5
        for i in range(n):
            u = (i + 0.5) / n * 2 - 1
            fundo = 1.4 + 1.5 * ((i * 7 + lado * 3) % 4) / 3
            t = 5.6 + 0.8 * ((i + lado) % 3)
            if lado < 2:
                s = 1 if lado else -1
                c, tam, rot = (u * X, -0.7, s * (Z - fundo * 0.5)), (t, 3.0, 2.2 + fundo), (s * (8 + 5 * (i % 3)), 6 * (-1) ** i, 4 * (-1) ** i)
            else:
                s = 1 if lado == 3 else -1
                c, tam, rot = (s * (X - fundo * 0.5), -0.7, u * Z), (2.2 + fundo, 3.0, t), (3 * (-1) ** i, 6 * (-1) ** i, -s * (8 + 5 * (i % 3)))
            _bloco(b, i + lado, c, tam, rot)
            b('terra' if i % 2 else 'fuligem', (c[0] * 0.985, -4.4 - (i % 3), c[2] * 0.985), (tam[0] * 0.8, 5.2, tam[2] * 0.8), (0, 13 * i, 0))
    for i in range(12):
        a = radians(30 * i + 11)
        t = 2.4 - 0.5 * (i % 3)
        _bloco(b, i, ((X + 1.6 + (i % 3)) * max(-1, min(1, 1.35 * sin(a))), 0.6, (Z + 1.4 + (i % 2)) * max(-1, min(1, 1.35 * cos(a)))), (t, t * 0.6, t * 0.8), (10, 40 * i, 12))
    b('iron', (-9, -3.0, -Z + 3.4), (0.8, 0.8, 9.0), (-18, 12, 0))
    b('iron', (7, -4.0, Z - 3.6), (0.8, 0.8, 8.0), (24, -9, 0))


PECAS = dict(prop_run_elmo_ponte_01=elmo_ponte, prop_run_escudo_ponte_01=escudo_ponte, prop_run_tambor_marcha_01=tambor_marcha, prop_run_baqueta_01=baqueta,
             prop_run_cabeca_devedor_01=cabeca_devedor, prop_run_trapo_devedor_01=trapo_devedor, prop_run_elos_corrente_01=elos_corrente, prop_run_grilhao_01=grilhao,
             prop_run_bola_ferro_01=bola_ferro, prop_run_parapeito_ponte_01=parapeito_ponte, prop_run_parapeito_quebrado_01=parapeito_quebrado,
             prop_run_torre_ponte_01=torre_ponte, prop_run_borda_buraco_01=borda_buraco)


def build(asset: str):
    k = Kit(asset)
    PECAS[asset](k)
    return k.b


def ciclos(editor, asset):
    pass
