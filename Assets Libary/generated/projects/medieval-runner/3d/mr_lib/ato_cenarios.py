"""Cenário próprio de cada ato de Stonepass (26/12/2026): o que se vê do lado e ao fundo da estrada.
A Cancela: marco, placa, cerca, bandeirolas e guarita. A Obra: paredões e braseiro. A Ponte: arcos e torre ao longe.
Mesmo método de ato_obra.py: caixas rígidas, 16 unidades por metro, pintura do pinta2. A estrada fica em +Z.
Nenhuma peça tem texto: a cobrança aparece pela moeda e pelo vermelho do cobrador.
"""
from __future__ import annotations

from math import cos, radians, sin

from mr_lib import aldeoes
from mr_lib.ato_cancela import fatia
from mr_lib.ato_obra import OITO, cilindro, corda
from mr_lib.carroca_guerra import Em
from mr_lib.cavalo import Kit

aldeoes.PALETA.update(fuligem="3a322c", tijolo="8a5240", reboco="a39a86", fire="ffb347", pedra="6f6c66", pedrac="858076", cal="c9bda2",
                      rocha="6a5f52", rochac="7d7060", rochae="4c443c")


def _moeda(b, c, d, z=0.7):
    for g in OITO:
        b('ouro', c, fatia((d, d, z), 2), (0, 0, g))
    b('brass', (c[0], c[1], c[2] + z * 0.6), (d * 0.42, d * 0.42, z), (0, 0, 45))


# ---------------------------------------------------------------- A Cancela
def marco_estrada(k):
    """Marco de légua, 1,3 m: pedra em pé com topo redondo, coroa gasta em relevo e moeda pregada pelo cobrador."""
    b = Em(k, k.joint('Marco', 'root', (0, 0, 0)))
    b('pedra', (0, 1.2, 0), (15, 2.6, 11), (0, 4, 0))
    b('pedrac', (0, 8.6, 0), (10.4, 13.0, 6.4), (0, 0, 2))
    for g in OITO:
        b('pedrac', (-0.4, 15.4, 0), fatia((10.6, 10.6, 6.2), 2), (0, 0, g + 2))
    b('carve', (0, 9.4, 3.2), (7.4, 9.4, 0.5), (0, 0, 2))
    for x in (-2.0, 0, 2.0):
        b('pedra', (x - 0.4, 16.0 + (0.8 if x == 0 else 0), 3.3), (1.2, 3.0, 0.7), (0, 0, 2))
    b('pedra', (-0.4, 14.2, 3.3), (6.0, 1.2, 0.7), (0, 0, 2))
    _moeda(b, (0, 9.2, 3.8), 5.2)
    for i, (x, y, z, w) in enumerate(((-4, 2.8, 4, 5), (4.6, 2.7, -2, 4), (-3, 20.4, 0, 5))):
        b('moss', (x, y, z), (w, 0.8, 3.2), (0, 20 * i, 4))
    for i in range(5):
        b('pedra', (-7 + 3.6 * i, 0.8, 6.4 - (i % 2) * 2), (2.4, 1.6, 2.0), (8, 40 * i, 0))


def placa_pedagio(k):
    """Placa do pedágio, 2,4 m: dois mourões, tábua com moeda grande e seta entalhada, sem escrita, e lanterna apagada."""
    b = Em(k, k.joint('Placa', 'root', (0, 0, 0)))
    for s in (-1, 1):
        b('carvc', (s * 9.4, 18.6, 0), (2.4, 37.0, 2.4), (0, 0, s * 1.4))
        b('pedra', (s * 9.6, 1.6, 0), (5.4, 3.4, 5.0), (0, 20 * s, 0))
        b('iron', (s * 9.0, 35.0, 0), (3.0, 1.3, 3.0))
    for i in range(4):
        b('wood' if i % 2 else 'oak', (0.5 * (-1) ** i, 19.6 + 4.1 * i, 1.8), (24.0 - (i % 3), 4.0, 1.3), (0, 0, 0.8 * (-1) ** i))
    for s in (-1, 1):
        b('iron', (s * 9.2, 25.6, 2.7), (1.5, 15.6, 0.6))
    _moeda(b, (-3.6, 26.0, 2.9), 9.4)
    b('red', (6.0, 26.0, 2.8), (6.4, 2.2, 0.6))
    for s in (-1, 1):
        b('red', (8.4, 26.0 + s * 1.5, 2.9), (4.4, 2.0, 0.6), (0, 0, -s * 42))
    b('carvc', (0, 38.0, 0), (27, 1.8, 5.2), (14, 0, 0))
    b('oak', (0, 39.0, -1.4), (28, 1.0, 5.4), (-22, 0, 0))


def cerca_estrada(k):
    """Cerca de roça, 4 m: mourões tortos, três varas, uma partida, e um saco de moeda esquecido no mourão."""
    b = Em(k, k.joint('Cerca', 'root', (0, 0, 0)))
    for i, x in enumerate((-30, -10, 10, 30)):
        b('carvc', (x, 8.4, 0), (2.8, 17.2 + (i % 2) * 1.6, 2.8), (2 * (-1) ** i, 12 * i, 3 * (-1) ** i))
        b('carv', (x, 17.6 + (i % 2) * 0.8, 0), (2.0, 1.4, 2.0), (0, 45, 3 * (-1) ** i))
    for j, y in enumerate((5.4, 10.4, 15.0)):
        for i in range(3):
            if (i, j) == (1, 2):
                b('wood', (-5.6, y - 1.4, 1.6), (9.6, 1.7, 1.5), (0, 0, -18))
                b('wood', (6.4, y - 2.6, 1.6), (8.4, 1.7, 1.5), (0, 6, 30))
                continue
            b('wood' if (i + j) % 2 else 'oak', (-20 + 20 * i, y, 1.5 * (-1) ** (i + j)), (22.4, 1.8, 1.5), (0, 0, 1.6 * (-1) ** (i * 2 + j)))
    b('leather', (30.4, 12.4, 2.6), (3.6, 4.6, 3.0), (0, 0, 6))
    b('linen', (30.4, 15.0, 2.6), (2.2, 1.2, 2.0), (0, 20, 6))
    for i in range(8):
        b('folha' if i % 3 else 'palha', (-28 + 8 * i, 2.2, 2.2 * (-1) ** i), (0.8, 5.0 - (i % 3), 0.8), (12 * (-1) ** i, 0, 14 * (-1) ** (i // 2)))


def bandeirolas_cobrador(k):
    """Varal de 4 m com bandeirolas vermelhas e creme entre dois mastros, e a moeda do cobrador no mastro alto."""
    b = Em(k, k.joint('Varal', 'root', (0, 0, 0)))
    for x, h in ((-31, 46), (31, 40)):
        b('carvc', (x, h / 2, 0), (2.4, h, 2.4), (0, 0, -1.4 if x < 0 else 1.6))
        b('pedra', (x, 1.6, 0), (6.4, 3.4, 6.0), (0, 14, 0))
        b('brass', (x + (0.6 if x < 0 else -0.6), h + 0.6, 0), (3.0, 1.8, 3.0), (0, 45, 0))
    corda(b, (-31, 43, 0), (31, 37.5, 0), 0.8, 9, 6.0, 'cal')
    for i in range(9):
        t = (i + 0.7) / 9.4
        x, y = -31 + 62 * t, 43 - 5.5 * t - 24.0 * t * (1 - t)
        m = ('red', 'linen', 'burnt')[i % 3] if i != 5 else 'red'
        for j in range(3):
            b(m, (x, y - 1.6 - 2.3 * j, 0.3 * j), (4.6 - 1.4 * j, 2.5, 0.5), (5 * j, 0, 3 * (-1) ** i))
    _moeda(b, (-30.4, 38.0, 1.9), 6.4)
    b('red', (-28.6, 28.0, 0.3), (0.9, 13.0, 6.0), (0, 0, 4))


def guarita_pedagio(k):
    """Guarita do cobrador, 3,4 m: base de pedra, paredes de tábua, janela acesa com balcão, telhado e cancela erguida."""
    b = Em(k, k.joint('Guarita', 'root', (0, 0, 0)))
    for i in range(4):
        for s in (-1, 1):
            b('pedra' if (i + s) % 2 else 'pedrac', (-13.5 + 9 * i, 3.4, s * 9.4), (8.8, 7.0, 5.0), (0, 1.5 * (-1) ** i, 0))
    b('oak', (0, 7.2, 0), (35, 1.4, 22))
    for x in (-15.4, 15.4):
        for z in (-9.0, 9.0):
            b('carvc', (x, 24.0, z), (2.8, 33.0, 2.8))
        for i in range(6):
            b('wood' if i % 2 else 'oak', (x, 10.0 + 5.0 * i, 0), (1.6, 4.9, 16.4), (0, 0, 0))
    for i in range(7):
        x = -13.0 + 4.35 * i
        b('wood' if i % 2 else 'oak', (x, 23.0, -8.8), (4.2, 30.6, 1.4))
        b('oak' if i % 2 else 'wood', (x, 12.4, 9.0), (4.2, 9.6, 1.4))
        b('wood' if i % 2 else 'oak', (x, 36.0, 9.0), (4.2, 6.0, 1.4))
    b('fire', (0, 25.4, 1.0), (24.0, 14.0, 0.8))             # luz de dentro
    for x in (-10.6, 10.6):
        b('carvc', (x, 25.2, 9.4), (1.8, 16.4, 2.0))
    for x in (-3.6, 3.6):
        b('iron', (x, 25.2, 9.0), (0.9, 16.4, 0.9))
    b('oak', (0, 17.6, 12.4), (29.0, 1.6, 7.4), (4, 0, 0))   # balcão
    for i in range(4):
        b('ouro', (-7 + 2.6 * i, 19.0 + 0.4 * (i % 2), 12.6 + (i % 3) * 0.8), (2.0, 0.9 + 0.8 * (i % 2), 2.0), (0, 20 * i, 0))
    b('leather', (7.0, 20.4, 12.0), (4.6, 4.2, 4.0), (0, 20, 5))
    for s in (-1, 1):                                        # telhado de duas águas
        for i in range(5):
            b('tijolo' if (i + s) % 3 else 'burnt', (0, 41.4 + 2.5 * i, s * (14.8 - 3.1 * i)), (41 - (i % 2), 1.6, 5.0), (s * 38, 0, 0.5 * (-1) ** i))
        b('oak', (s * 17.0, 43.0, 0), (1.6, 9.0, 13.0))
    b('carvc', (0, 53.2, 0), (42, 2.2, 2.6))
    _moeda(b, (0, 36.4, 10.4), 7.0)
    b('pedra', (25.0, 5.0, 10.0), (6.4, 10.0, 6.4), (0, 6, 0))   # cancela erguida, ao lado
    for i in range(8):
        b('red' if i % 2 else 'cal', (25.4 + 0.5 * i, 12.0 + 5.4 * i, 10.0), (2.4, 5.6, 2.4), (0, 0, -5))
    b('iron', (24.6, 9.6, 10.0), (4.2, 3.0, 7.0))


# ---------------------------------------------------------------- A Obra
def _paredao(k, semente, escora):
    """Parede de rocha de 4 m x 6,4 m em lascas grandes e deitadas, com veios, degraus, marcas de picareta e escoras."""
    b = Em(k, k.joint('Paredao', 'root', (0, 0, 0)))

    def n(*v):                                               # ruído fixo de 0 a 1
        return (sin(sum(x * m for x, m in zip(v, (12.99, 78.23, 37.71))) + semente * 5.13) * 43758.5453) % 1.0

    y = 0.0
    for f in range(9):
        alto = 8.2 + 6.0 * n(f, 1)
        x = -33.0 - 7.0 * n(f, 2)
        i = 0
        while x < 33.0:
            larg = 13.0 + 13.0 * n(f, i, 3)
            fundo = 27.0 + 9.0 * n(f, i, 4) - 1.7 * f
            m = ('rocha', 'rochac', 'rocha', 'rochae')[int(4 * n(f, i, 5))]
            b(m, (x + larg / 2, y + alto / 2, -20.0 + fundo / 2), (larg + 0.8, alto + 1.4, fundo),
              (-5 + 8 * n(f, i, 6), -9 + 18 * n(f, i, 7), -4 + 8 * n(f, i, 8)))
            if n(f, i, 9) > 0.62:                            # lasca saliente
                b('rochac', (x + larg * 0.4, y + alto * 0.7, -20.0 + fundo), (larg * 0.5, alto * 0.5, 4.4), (16, 20 * n(i, f), 9))
            x += larg
            i += 1
        y += alto * 0.93
        if y > 100:
            break
    for i in range(9):                                       # picareta
        b('fuligem', (-24 + 6.2 * i, 18 + 26 * n(i, 11), 13.0 - 1.4 * n(i, 12)), (0.9, 6.4, 1.4), (-6, 0, 24 + 14 * n(i, 13)))
    for i in range(8):
        t = 5.4 - 3.0 * n(i, 14)
        b('rocha' if i % 2 else 'rochac', (-28 + 8 * i, t * 0.35, 16 + 4 * n(i, 15)), (t, t * 0.8, t), (20 * i, 47 * i, 10))
    if escora:
        for s in (-1, 1):
            b('carvc', (s * 23, 32, 17.4), (4.2, 65, 4.2), (-4, 0, s * -1.5))
            b('carvc', (s * 23, 14, 24.0), (3.2, 36, 3.2), (-32, 0, 0))
            b('iron', (s * 23, 60, 15.6), (5.2, 2.2, 5.2))
        for i, yy in enumerate((24, 58)):
            b('oak', (0, yy, 18.6 - 0.06 * yy), (56, 4.0, 3.2), (0, 0, 1.2 * (-1) ** i))
        for i in range(5):
            b('wood' if i % 2 else 'oak', (-17 + 8.6 * i, 41, 15.4), (7.8, 31 - 3 * (i % 2), 1.6), (-3, 0, 1.6 * (-1) ** i))
    else:
        for i in range(4):
            b('ferrugem', (-20 + 12 * i, 44 + 9 * (i % 2), 11), (1.0, 1.0, 9.0), (10, 0, 0))
        corda(b, (-20, 44, 15), (16, 53, 15), 0.9, 7, 4.0, 'linen')
        b('moss', (12, 66, 9), (15, 1.4, 7), (8, 10, 3))


def paredao_rocha(k):
    _paredao(k, 1, False)


def paredao_escorado(k):
    _paredao(k, 2, True)


def braseiro_obra(k):
    """Braseiro do canteiro, 1,1 m: tripé de ferro, cesto com brasa e fogo alto, lenha e balde embaixo."""
    b = Em(k, k.joint('Braseiro', 'root', (0, 0, 0)))
    for i in range(3):
        a = 120 * i + 20
        b('iron', (5.0 * sin(radians(a)), 6.4, 5.0 * cos(radians(a))), (1.3, 13.6, 1.3), (18 * cos(radians(a)), 0, -18 * sin(radians(a))))
    cilindro(b, 'iron', (0, 11.6, 0), 9.0, 1.4)
    cilindro(b, 'iron', (0, 17.4, 0), 12.4, 1.3)
    for i in range(8):
        a = 45 * i
        b('iron', (5.4 * sin(radians(a)), 14.4, 5.4 * cos(radians(a))), (1.1, 6.6, 0.8), (14 * cos(radians(a)), 0, -14 * sin(radians(a))))
    for i in range(7):
        a = radians(51 * i)
        b('fogo' if i % 2 else 'fuligem', (2.6 * sin(a), 14.6, 2.6 * cos(a)), (2.8, 3.0, 2.8), (20 * i, 30 * i, 0))
    for i in range(7):
        a, r = radians(137 * i), 0.55 * i
        b('fire' if i % 3 else 'fogo', (r * sin(a), 21.4 - 0.7 * i, r * cos(a)), (2.6, 9.0 - 0.8 * i, 2.6), (6 * cos(a), 40 * i, -6 * sin(a)))
    for i in range(4):
        b('carvc' if i % 2 else 'oak', (9.4 - 0.4 * i, 1.5 + 1.5 * (i // 2), -3 + 3.2 * (i % 2)), (2.6, 2.6, 13), (0, 8 * i, 45))
    for g in OITO:
        b('wood', (-9.4, 3.4, 2.6), fatia((6.6, 6.8, 6.6), 1), (0, g, 0))
        b('iron', (-9.4, 5.2, 2.6), fatia((7.0, 1.0, 7.0), 1), (0, g, 0))


# ---------------------------------------------------------------- A Ponte
def arco_ruina(k):
    """Vão da ponte antiga, 12 m, visto de longe: dois pilares, arco de aduelas e tabuleiro comido no meio. O chão é a água."""
    b = Em(k, k.joint('Arco', 'root', (0, 0, 0)))
    for s in (-1, 1):
        for f in range(9):
            larg = 34 - 0.8 * f
            b(('pedra', 'pedrac', 'reboco')[f % 3], (s * 80, 7.6 + 15.0 * f, 0), (larg, 14.8, 40 - f), (0, 1.0 * (-1) ** f, 0))
        b('pedrac', (s * 80, 6.0, 0), (44, 13, 54), (0, 3 * s, 0))
        b('pedra', (s * 80, 139, 0), (40, 6, 44))
        b('moss', (s * 76, 96, 19), (9, 34, 1.6), (0, 0, 4 * s))
    for i in range(13):
        a = -84 + 14 * i
        r = 70
        if i in (7,):
            continue
        b('pedrac' if i % 2 else 'reboco', (r * sin(radians(a)), 74 + r * cos(radians(a)), 0), (16.6, 14.0, 37), (0, 0, -a))
    for i in range(11):
        x = -95 + 19 * i
        if i in (5, 6):
            continue
        b('pedra' if i % 2 else 'pedrac', (x, 154.0, 0), (18.8, 14 + 2 * (i % 3), 38), (0, 0, 1.4 * (-1) ** i if i not in (4, 7) else (-7 if i == 4 else 8)))
        if i % 3 != 1:
            b('reboco', (x, 166 + (i % 2) * 3, 16), (15, 12 + 4 * (i % 2), 6), (0, 3 * i, 0))
            b('pedra', (x, 165, -16), (15, 10, 6), (0, -3 * i, 0))


def torre_ruina(k):
    """Torre de vigia longe na margem, 13 m: corpo quadrado rachado, topo quebrado, seteiras e uma janela ainda acesa."""
    b = Em(k, k.joint('Torre', 'root', (0, 0, 0)))
    for f in range(12):
        larg = 74 - 1.5 * f
        for s in (-1, 1):
            if f == 11 and s > 0:
                continue
            for z in (-1, 1):
                b(('pedra', 'pedrac', 'reboco', 'pedra')[(f + s + z) % 4], (s * larg / 4, 8.4 + 16.6 * f, z * larg / 4), (larg / 2 - 0.4, 16.4, larg / 2 - 0.4), (0, 0.8 * (-1) ** (f + s), 0))
    b('pedrac', (-2, 183, 0), (70, 6, 70), (0, 0, 2))
    for i in range(4):
        x = -27 + 16 * i
        b('pedra', (x, 192 + 6 * (i == 0), 27), (10, 16 + 12 * (i == 0), 10), (0, 0, 2 * (-1) ** i))
        b('pedrac', (x, 194, -27), (10, 20 - 5 * i, 10))
    for yy in (52, 92):
        b('dark', (-10, yy, 36.4 - yy * 0.045), (4, 18, 2.4))
    b('fire', (12, 128, 31.4), (8, 13, 1.6))
    b('carvc', (12, 128, 32.4), (1.2, 13, 1.2))
    b('carvc', (12, 128, 32.4), (8, 1.2, 1.2))
    for i in range(5):
        b('moss' if i % 2 else 'folha', (-26 + 13 * i, 40 + 21 * (i % 3), 36.6 - 1.6 * (i % 3)), (8, 34 - 5 * i, 1.6), (0, 0, 3 * (-1) ** i))
    for i in range(6):
        b('pedra', (30 + 4 * i, 5, 28 - 11 * i), (13 - i, 11 - i, 12), (10 * i, 35 * i, 12))


PECAS = dict(prop_run_marco_estrada_01=marco_estrada, prop_run_placa_pedagio_01=placa_pedagio, prop_run_cerca_estrada_01=cerca_estrada,
             prop_run_bandeirolas_cobrador_01=bandeirolas_cobrador, prop_run_guarita_pedagio_01=guarita_pedagio,
             prop_run_paredao_rocha_01=paredao_rocha, prop_run_paredao_escorado_01=paredao_escorado, prop_run_braseiro_obra_01=braseiro_obra,
             prop_run_arco_ruina_01=arco_ruina, prop_run_torre_ruina_01=torre_ruina)


def build(asset: str):
    k = Kit(asset)
    PECAS[asset](k)
    return k.b


def ciclos(editor, asset):
    pass
