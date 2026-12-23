"""Carroça de guerra dos cobradores e a versão quebrada (22/12/2026), 16 unidades por metro, frente em +Z.

prop_carroca_guerra_01: 1,75 m de caixa, 2,7 m com os cubos das rodas, 3,3 m de caixa e 5,6 m com os varais.
Juntas: Chassi, Varais, Caixa e Roda_FL/FR/BL/BR (pivô no eixo, giram em X). Pontos de encaixe, sem malha:
Assento_1 e Assento_2 (traseira), Assento_3 (em cima da carga), já virados para trás, e Engate, onde fica a
origem do cavalo. Rodas: dianteira com raio de 0,56 m e traseira com 0,69 m.

prop_carroca_quebrada_01: cada destroço é uma junta. O repouso é a carroça espalhada no chão; o clipe Break
começa com ela montada, no mesmo lugar da carroça inteira, e termina no repouso.
"""
from __future__ import annotations

from math import cos, sin, radians

from mr_lib.cavalo import Kit
from mr_lib.corpo2 import rebites

LADO, EIXO_T, EIXO_F, RT, RF, XR = 14.0, -16.0, 17.0, 11.0, 9.0, 17.2


class Em:
    """Repassa caixas para uma junta, deslocadas de `d` (peças da quebrada)."""

    def __init__(self, k, junta, d=(0, 0, 0)):
        self.k, self.j, self.d = k, junta, d

    def __call__(self, mat, c, t, rot=(0, 0, 0)):
        self.k.box(mat, self.j, tuple(a + b for a, b in zip(c, self.d)), t, rot)


def roda(b, c, r, s, de=0, ate=12):
    """Roda de doze cambas com aro de ferro, oito raios e cubo com cravo. `de`/`ate` cortam a roda."""
    x, y, z = c
    for i in range(de, ate):
        a = 30 * i + 15
        ca, sa = cos(radians(a)), sin(radians(a))
        L = 2 * r * sin(radians(15))
        b('carvc', (x, y + (r - 1.3) * ca, z + (r - 1.3) * sa), (2.3, 1.8, L * 0.96), (a, 0, 0))
        b('iron', (x, y + (r - 0.25) * ca, z + (r - 0.25) * sa), (2.6, 0.55, L * 1.03), (a, 0, 0))
        if i % 2 == 0:
            b('brass', (x + s * 1.25, y + (r - 1.3) * ca, z + (r - 1.3) * sa), (0.4, 0.7, 0.7), (a, 0, 0))
    for i in range(8):
        a = 45 * i + 8
        if not (30 * de <= a <= 30 * ate):
            continue
        ca, sa = cos(radians(a)), sin(radians(a))
        b('wood', (x, y + r * 0.5 * ca, z + r * 0.5 * sa), (1.2, r * 0.78, 1.5), (a, 0, 0))
    b('carv', (x, y, z), (3.6, 3.9, 3.9), (22, 0, 0))
    b('carv', (x, y, z), (3.5, 3.9, 3.9), (67, 0, 0))
    b('iron', (x + s * 1.5, y, z), (0.9, 4.3, 4.3), (22, 0, 0))
    b('iron', (x + s * 2.3, y, z), (1.4, 2.6, 2.6), (45, 0, 0))
    b('steel', (x + s * 3.5, y, z), (1.6, 1.2, 1.2), (20, 0, 0))


def estrado(b, tabuas=range(7)):
    for i in tabuas:
        x = -12.3 + 4.1 * i
        b('carvc' if i % 2 else 'wood', (x, 15.2, 0.3 * (-1) ** i), (3.9, 1.3, 52.0 - 0.8 * (i % 3)))
    for z in (-22.5, 0.0, 22.5):
        b('carv', (0, 13.7, z), (27.6, 1.9, 2.6))
    for s in (-1, 1):
        b('carv', (s * 9.6, 13.4, 0), (2.4, 2.4, 53.0))


def eixo(b, z, y):
    b('iron', (0, y, z), (34.0, 1.5, 1.5))
    b('carv', (0, y + 0.3, z), (25.0, 2.6, 3.2))
    for s in (-1, 1):
        b('carv', (s * 9.6, (y + 12.6) / 2 + 0.6, z), (2.8, 13.0 - y + 0.6, 3.6))
        b('iron', (s * 9.6, y + 0.4, z), (3.2, 1.0, 4.0))


def lateral(b, s):
    """Taipal de três tábuas desencontradas, com escoras, cantoneiras, estacas e um escudo tomado na estrada."""
    for i, (y, h, dz) in enumerate(((18.0, 3.6, 0.0), (21.8, 3.6, 0.8), (25.6, 3.4, -0.7))):
        b('wood' if i % 2 else 'carvc', (s * LADO, y, dz), (1.3, h, 51.6 - 1.4 * i), (0, 0, s * -0.8))
    for z in (-24.4, -8.6, 8.6, 24.4):
        b('carv', (s * (LADO + 1.0), 20.6, z), (1.8, 15.0, 2.4))
        b('iron', (s * (LADO + 1.25), 25.4, z), (1.9, 1.2, 2.9))
        b('iron', (s * (LADO + 1.25), 17.6, z), (1.9, 1.2, 2.9))
    b('carv', (s * (LADO + 0.2), 28.1, 0), (2.4, 1.4, 52.6))
    # estacas apontadas para fora
    for i, z in enumerate((-17.5, -12.5, -3.5, 3.0, 13.5, 19.0)):
        b('osso' if i % 3 == 1 else 'wood', (s * (LADO + 1.5), 30.2, z), (1.2, 5.4, 1.2), (0, 0, s * (-26 - 4 * (i % 2))))
    # escudo redondo no vão entre as rodas
    x = s * (LADO + 2.0)
    cor, cor2 = ('red', 'ochre') if s > 0 else ('green', 'white')
    for g in (0, 45):
        b(cor, (x, 21.2, -0.4), (1.1, 9.4, 9.4 if g else 9.6), (g, 0, 0))
    b(cor2, (x + s * 0.5, 21.2, -0.4), (0.7, 9.6, 1.8), (18, 0, 0))
    b('iron', (x + s * 0.7, 21.2, -0.4), (1.3, 3.0, 3.0), (45, 0, 0))
    b('steel', (x + s * 1.5, 21.2, -0.4), (1.0, 1.4, 1.4))
    for i in range(8):
        a = radians(45 * i + 22)
        b('iron', (x + s * 0.5, 21.2 + 4.7 * cos(a), -0.4 + 4.7 * sin(a)), (0.7, 0.9, 0.9), (45 * i + 22, 0, 0))


def traseira(b):
    """Tampa baixa, para os inimigos aparecerem de corpo inteiro: máscara do Ogro em ferro e dentes."""
    for y, h in ((17.6, 3.0), (20.6, 2.8)):
        b('wood' if y > 18 else 'carvc', (0, y, -25.8), (27.0, h, 1.4))
    b('carv', (0, 22.4, -25.9), (28.4, 1.2, 2.2))
    for x in (-10.5, 10.5):
        b('iron', (x, 19.2, -26.5), (1.6, 6.6, 0.8))
        rebites(_K(b), None, [(x, y, -27.0) for y in (17.2, 19.2, 21.2)], 'brass', 0.7)
    # máscara: testa, sobrancelhas, olhos, maxilar e presas
    b('iron', (0, 20.0, -26.9), (8.6, 5.4, 1.2))
    b('iron', (0, 16.6, -27.0), (7.0, 2.6, 1.4))
    for s in (-1, 1):
        b('steel', (s * 2.3, 22.0, -27.5), (4.0, 1.1, 1.0), (0, 0, s * 14))
        b('glow', (s * 2.1, 20.7, -27.5), (1.7, 1.0, 0.5), (0, 0, s * 10))
        b('osso', (s * 2.9, 18.6, -27.9), (1.2, 4.0, 1.2), (8, 0, s * -8))
        b('iron', (s * 5.2, 22.6, -26.8), (1.5, 4.2, 1.2), (0, 0, s * -34))
    b('steel', (0, 19.3, -27.7), (1.5, 2.4, 1.0))
    for x in (-1.5, 0, 1.5):
        b('osso', (x, 17.4, -27.8), (0.9, 1.3, 0.7))


class _K:
    """Adaptador para usar rebites() com um emissor."""

    def __init__(self, b):
        self.b = b

    def box(self, mat, grupo, c, t, rot=(0, 0, 0)):
        self.b(mat, c, t, rot)


def dianteira(b):
    for y in (18.0, 21.8, 25.6):
        b('carvc' if y != 21.8 else 'wood', (0, y, 25.8), (27.0, 3.6, 1.4))
    b('carv', (0, 28.1, 25.8), (29.0, 1.4, 2.4))
    for s in (-1, 1):
        b('iron', (s * 8.5, 22.0, 26.6), (1.8, 12.0, 0.8))


def lanterna(b, s):
    x, z = s * (LADO + 1.0), -24.4
    b('carv', (x, 34.0, z), (1.8, 14.0, 1.8))
    b('iron', (x + s * 1.2, 41.2, z - 1.4), (1.0, 1.0, 5.4), (0, s * -20, 0))
    x, z = x + s * 1.9, z - 3.6
    b('iron', (x, 40.0, z), (0.5, 1.8, 0.5))
    b('iron', (x, 38.8, z), (3.4, 0.9, 3.4))
    b('iron', (x, 39.5, z), (2.0, 0.8, 2.0))
    b('glow', (x, 36.6, z), (2.0, 3.4, 2.0))
    for a in (-1, 1):
        for c in (-1, 1):
            b('iron', (x + a * 1.35, 36.6, z + c * 1.35), (0.5, 3.8, 0.5))
    b('iron', (x, 34.6, z), (3.4, 0.8, 3.4))


def estandarte(b):
    """Haste com o pano rasgado dos cobradores: moeda do pedágio entre duas presas."""
    x, z = 0.0, 23.0
    b('carv', (x, 37.0, z), (1.8, 44.0, 1.8))
    b('carv', (x, 56.4, z - 0.8), (19.0, 1.5, 1.5))
    b('steel', (x, 60.4, z), (1.2, 4.2, 1.2), (0, 45, 0))
    for s in (-1, 1):
        b('osso', (s * 9.8, 57.6, z - 0.8), (1.3, 3.8, 1.3), (0, 0, s * -28))
        b('leather', (s * 6.0, 56.4, z - 0.8), (1.0, 1.9, 1.9))
    for i, L in enumerate((17.0, 20.5, 18.5, 21.5, 16.0)):
        px = -6.8 + 3.4 * i
        b('red', (px, 55.6 - L / 2, z - 1.7 - 0.25 * (i % 2)), (3.5, L, 0.6), (1.5 + (i % 2), 0, 0))
        b('dark', (px, 55.6 - L + 0.7, z - 2.0 - 0.25 * (i % 2)), (3.0, 1.2, 0.7), (2, 0, 0))
    for g in (0, 45):
        b('ouro', (0, 46.6, z - 2.9), (6.0, 6.0, 0.7), (0, 0, g))
    b('brass', (0, 46.6, z - 3.3), (2.2, 2.2, 0.6), (0, 0, 45))
    for s in (-1, 1):
        b('osso', (s * 4.9, 44.6, z - 2.8), (1.3, 3.6, 0.7), (0, 0, s * -30))
        b('osso', (s * 5.4, 47.6, z - 2.8), (1.0, 3.2, 0.7), (0, 0, s * 8))


def caixote(b, c, l, h=None, mat='wood'):
    x, y, z = c
    h = h or l
    b('carv', (x, y, z), (l - 0.8, h - 0.6, l - 0.8))
    for i in range(3):
        yy = y - h / 2 + h * (i + 0.5) / 3
        for s in (-1, 1):
            b(mat, (x + s * (l / 2 - 0.3), yy, z), (0.7, h / 3 * 0.9, l - 0.9))
            b(mat, (x, yy, z + s * (l / 2 - 0.3)), (l - 0.9, h / 3 * 0.9, 0.7))
        b(mat, (x - l / 3 + l / 3 * i, y + h / 2 - 0.2, z), (l / 3 * 0.92, 0.7, l - 0.4))
    for sx in (-1, 1):
        for sz in (-1, 1):
            b('carvc', (x + sx * (l / 2 - 0.4), y, z + sz * (l / 2 - 0.4)), (1.4, h + 0.3, 1.4))


def barril(b, c, r, h, rot=(0, 0, 0)):
    x, y, z = c
    for g in (0, 45):
        b('carvc', (x, y, z), (2 * r * 0.88, h, 2 * r * 0.88), (0, g, 0))
        b('wood', (x, y, z), (2 * r, h * 0.52, 2 * r), (0, g, 0))
        for s in (-1, 1):
            b('iron', (x, y + s * h * 0.34, z), (2 * r * 0.97, h * 0.09, 2 * r * 0.97), (0, g, 0))


def saco(b, c, t=1.0, mat='linen'):
    x, y, z = c
    b(mat, (x, y + 2.4 * t, z), (5.4 * t, 4.8 * t, 4.8 * t), (0, 12, 0))
    b(mat, (x, y + 2.0 * t, z), (4.8 * t, 3.6 * t, 5.6 * t), (0, 50, 0))
    b(mat, (x, y + 5.4 * t, z), (3.0 * t, 1.8 * t, 2.8 * t), (0, 20, 0))
    b('leather', (x, y + 5.9 * t, z), (2.2 * t, 0.7 * t, 2.1 * t), (0, 20, 0))
    b(mat, (x, y + 6.8 * t, z), (3.0 * t, 1.3 * t, 2.8 * t), (6, 30, 8))


def bau(b, c):
    x, y, z = c
    b('carvc', (x, y + 2.8, z), (11.0, 5.6, 7.0))
    b('carvc', (x, y + 6.6, z), (11.0, 2.0, 7.2))
    b('carvc', (x, y + 8.0, z), (10.8, 1.2, 4.8))
    for d in (-3.9, 3.9):
        b('brass', (x + d, y + 3.6, z), (1.5, 7.4, 7.6))
        b('brass', (x + d, y + 8.1, z), (1.6, 1.5, 5.2))
    b('ouro', (x, y + 5.4, z - 3.8), (2.2, 2.8, 0.8))
    b('dark', (x, y + 5.2, z - 4.2), (0.7, 1.1, 0.4))


def palanque(b):
    """Plataforma do terceiro inimigo: dois caixotes e uma tampa presa com corda."""
    caixote(b, (-5.2, 19.6, 3.0), 9.6, 7.6)
    caixote(b, (5.2, 19.6, 3.4), 9.4, 7.6, 'carvc')
    b('wood', (0, 24.0, 3.2), (21.0, 1.1, 10.4))
    b('carv', (0, 24.2, -1.8), (21.6, 1.4, 1.2))
    for x in (-7.6, 7.6):
        b('linen', (x, 20.0, 3.2), (0.8, 9.4, 11.4))


def carga(b):
    bau(b, (0, 15.9, 14.2))
    barril(b, (-9.2, 20.4, 17.8), 3.4, 9.0)
    saco(b, (9.4, 15.9, 18.4), 1.1)
    saco(b, (9.0, 15.9, 11.6), 0.9, 'wool')
    # moedas derramadas junto do baú
    for i, (x, z) in enumerate(((-6.6, 10.6), (-5.2, 9.6), (-7.6, 12.0), (4.9, 9.7), (6.0, 20.6))):
        b('ouro', (x, 16.2 + 0.5 * (i % 2), z), (1.7, 0.5, 1.7), (0, 31 * i, 6 * (i % 2)))


def varais(b, s, corte=None):
    """Varal em três trechos que sobem até a alça do cavalo. corte='toco' ou 'ponta' para a quebrada."""
    x = s * 7.4
    if corte != 'ponta':
        b('carvc', (x, 14.6, 31.0), (2.0, 2.2, 13.0), (-14, 0, 0))
        b('iron', (x, 13.4, 26.6), (2.8, 3.0, 2.2))
    if corte != 'toco':
        b('carvc', (x, 16.7, 43.0), (1.9, 2.0, 14.0), (-3, 0, 0))
        b('carvc', (x - s * 0.1, 17.0, 53.0), (1.7, 1.8, 8.6), (2, 0, 0))
        b('iron', (x - s * 0.1, 16.9, 57.4), (2.2, 2.2, 1.6))
        b('iron', (x, 16.6, 37.4), (2.4, 2.6, 1.4), (-6, 0, 0))


def guerra(k):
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
    estrado(c)
    for s in (-1, 1):
        lateral(c, s)
        lanterna(c, s)
    traseira(c)
    dianteira(c)
    estandarte(c)
    palanque(c)
    carga(c)
    for nome, s, y, z, r in (('BL', 1, RT, EIXO_T, RT), ('BR', -1, RT, EIXO_T, RT), ('FL', 1, RF, EIXO_F, RF), ('FR', -1, RF, EIXO_F, RF)):
        j = k.joint('Roda_' + nome, chassi, (s * XR, y + 0.05, z))
        roda(Em(k, j), (s * XR, y + 0.05, z), r, s)
    # Encaixes: os inimigos entram como filhos, já de frente para quem persegue.
    k.joint('Assento_1', caixa, (6.8, 15.9, -17.0), (0, 180, 0))
    k.joint('Assento_2', caixa, (-6.8, 15.9, -17.0), (0, 180, 0))
    k.joint('Assento_3', caixa, (0, 24.7, 3.0), (0, 180, 0))
    k.joint('Engate', varal, (0, 0, 45.0))


# nome: (pivô montado, pivô no chão, giro no chão, altura do salto)
DESTROCOS = {
    'Fundo': ((0, 14, 0), (0, 6.6, -1), (7, 5, -11), 3),
    'Roda_1': ((XR, RT, EIXO_T), (31, 1.7, -20), (0, 24, -84), 16),
    'Roda_2': ((-XR, RT, EIXO_T), (-21, 9.6, -22), (24, -16, 20), 6),
    'Roda_3': ((XR, RF, EIXO_F), (25, 1.8, 24), (0, 70, -86), 12),
    'Roda_4': ((-XR, RF, EIXO_F), (-27, 1.9, 27), (0, -40, 85), 14),
    'Taipal_1': ((LADO, 20, 0), (24.5, 2.4, 3), (0, 9, -83), 8),
    'Taipal_2': ((-LADO, 20, 0), (-17.5, 12.0, 2), (4, -4, 38), 5),
    'Tampa': ((0, 19, -25.8), (7, 3.0, -39), (80, 17, 0), 10),
    'Frente': ((0, 22, 25.8), (-6, 3.2, 36), (-82, -12, 0), 9),
    'Estandarte': ((0, 30, 23), (-12, 6.4, 24), (-64, 38, 0), 14),
    'Caixote_1': ((-5.2, 19.6, 3), (-34, 4.6, -4), (0, 28, 0), 20),
    'Caixote_2': ((5.2, 19.6, 3.4), (17, 5.8, -34), (0, -20, 25), 22),
    'Barril': ((-9.2, 20.4, 17.8), (-37, 3.6, 14), (0, 34, 88), 24),
    'Saco_1': ((9.4, 18, 18.4), (34, 2.2, 6), (0, 40, 0), 20),
    'Saco_2': ((9, 18, 11.6), (-10, 2.2, -36), (0, 70, 0), 24),
    'Varal_1': ((7.4, 15, 40), (15, 1.5, 47), (0, 26, 0), 8),
    'Varal_2': ((-7.4, 15, 40), (-15, 1.6, 45), (0, -40, 0), 9),
    'Tabua_1': ((-8.2, 15.2, 6), (-23, 1.0, -36), (0, 62, 0), 26),
    'Tabua_2': ((4.1, 15.2, -8), (38, 1.0, -8), (0, -25, 0), 28),
    'Tabua_3': ((8.2, 15.2, 8), (3, 1.0, 46), (0, 80, 0), 22),
    'Moedas': ((0, 17, 9), (16, 0.7, -16), (0, 0, 0), 18),
}


def _giro(r):
    x, y, z = (radians(v) for v in r)
    cx, sx, cy, sy, cz, sz = cos(x), sin(x), cos(y), sin(y), cos(z), sin(z)
    return ((cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx), (sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx), (-sy, cy * sx, cy * cx))


class _Chao:
    """Grava as caixas de cada destroço e devolve quanto a peça precisa subir ou descer para tocar o chão."""

    def __init__(self):
        self.y = {}

    def joint(self, nome, pai, pivo, rot=(0, 0, 0)):
        self.p = getattr(self, 'p', {})
        self.p[nome] = (pivo, _giro(rot))
        return nome

    def box(self, mat, g, c, t, rot=(0, 0, 0)):
        pivo, R = self.p[g]
        r = _giro(rot)
        for i in range(8):
            v = [t[a] / 2 * (1 if i >> a & 1 else -1) for a in range(3)]
            w = [c[a] + sum(r[a][b] * v[b] for b in range(3)) - pivo[a] for a in range(3)]
            y = pivo[1] + sum(R[1][b] * w[b] for b in range(3))
            self.y[g] = min(self.y.get(g, 1e9), y)


def destrocos():
    """DESTROCOS com a altura final corrigida: cada peça encosta no chão pelo ponto mais baixo."""
    m = _Chao()
    _monta(m, DESTROCOS)
    return {n: (a, (f[0], f[1] - m.y[n] + 0.06, f[2]), r, h) for n, (a, f, r, h) in DESTROCOS.items()}


def quebrada(k):
    _monta(k, destrocos())


def _monta(k, tabela):
    e = {}
    for nome, (m, f, rot, _) in tabela.items():
        k.joint(nome, 'root', f, rot)
        e[nome] = Em(k, nome, tuple(b - a for a, b in zip(m, f)))
    b = e['Fundo']
    estrado(b, (1, 3, 4, 6))
    b('carvc', (-12.3, 15.2, -13.0), (3.9, 1.3, 25.0), (0, 3, 0))
    b('wood', (0.0 - 4.1, 15.2, 17.0), (3.9, 1.3, 17.0), (0, -4, 0))
    for y, z in ((RT, EIXO_T), (RF, EIXO_F)):
        b('carv', (0, 12.2, z), (25.0, 2.6, 3.2))
        b('iron', (2, 11.0, z), (30.0, 1.4, 1.4), (0, 0, 2))
    roda(e['Roda_1'], (XR, RT, EIXO_T), RT, 1)
    roda(e['Roda_2'], (-XR, RT, EIXO_T), RT, -1, 3, 11)
    roda(e['Roda_3'], (XR, RF, EIXO_F), RF, 1, 0, 7)
    roda(e['Roda_4'], (-XR, RF, EIXO_F), RF, -1)
    lateral(e['Taipal_1'], 1)
    lateral(e['Taipal_2'], -1)
    traseira(e['Tampa'])
    dianteira(e['Frente'])
    estandarte(e['Estandarte'])
    caixote(e['Caixote_1'], (-5.2, 19.6, 3.0), 9.6, 7.6)
    caixote(e['Caixote_2'], (5.2, 19.6, 3.4), 9.4, 7.6, 'carvc')
    barril(e['Barril'], (-9.2, 20.4, 17.8), 3.4, 9.0)
    saco(e['Saco_1'], (9.4, 15.9, 18.4), 1.1)
    saco(e['Saco_2'], (9.0, 15.9, 11.6), 0.9, 'wool')
    varais(e['Varal_1'], 1, 'ponta')
    varais(e['Varal_2'], -1, 'ponta')
    for n, x, z, L in (('Tabua_1', -8.2, 6, 21), ('Tabua_2', 4.1, -8, 26), ('Tabua_3', 8.2, 8, 17)):
        t = e[n]
        t('wood', (x, 15.2, z), (3.9, 1.3, L))
        for s in (-1, 1):          # pontas lascadas
            for d in (-1.2, 0.1, 1.3):
                t('carvc', (x + d, 15.2, z + s * (L / 2 + 0.7 + 0.5 * d * s)), (0.9, 0.9, 2.4), (0, 9 * d, 0))
    for i, (x, z) in enumerate(((0, 0), (2.6, 1.4), (-2.4, 2.2), (4.6, -2.8), (-4.8, -1.6), (1.0, -3.8), (-1.6, 5.2), (6.4, 2.6))):
        e['Moedas']('ouro', (x, 16.7 + 0.45 * (i % 2), 9 + z), (1.8, 0.5, 1.8), (0, 37 * i, 7 * (i % 2)))


def build(asset: str):
    k = Kit(asset)
    dict(prop_carroca_guerra_01=guerra, prop_carroca_quebrada_01=quebrada)[asset](k)
    return k.b
