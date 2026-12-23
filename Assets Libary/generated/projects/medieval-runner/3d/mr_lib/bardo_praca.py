"""Apresentação do bardo na praça (22/12/2026): o banjo, o bardo que canta e a plateia sentada.

O banjo usa o kit de sólidos da muralha (metros, origem no centro da caixa, braço para +Y, pele para +Z).
As pessoas são variantes dos modelos v2 (herois2 e aldeoes2), com as mesmas juntas:

- prop_praca_banjo_01: banjo de cinco cordas, com aro de latão, cravelha curta no meio do braço e fita.
- char_praca_bardo_01: o Bardo com correia para o banjo e boca que abre (junta Boca).
- char_praca_mulher_sentada_01, char_praca_moca_sentada_01: a aldeã com a saia dobrada sobre o colo.
- char_praca_homem_sentado_01: o aldeão sem o saco das costas, para encostar no banco.
- char_praca_anao_sentado_01: o anão sem a picareta e sem o saiote.

Os ciclos ficam em bardo_praca_anima.py.
"""
from __future__ import annotations

import math

from mr_lib import aldeoes2, herois2
from mr_lib.aldeoes import Kit
from mr_lib.muralha import Kit as Solidos

X, Y, Z = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)


def _disco(k, mat, r, z0, z1, n=12):
    k.prism(mat, [(r * math.cos(math.tau * (i + 0.5) / n), r * math.sin(math.tau * (i + 0.5) / n), z0) for i in range(n)], (0, 0, z1 - z0))


def banjo(k):
    k.part = 'Banjo'
    # Caixa: fundo de carvalho, aro, anel de latão e pele clara um pouco acima do anel.
    _disco(k, 'plank', 0.150, -0.060, -0.044)
    _disco(k, 'oak', 0.138, -0.044, 0.016)
    _disco(k, 'brass', 0.156, 0.012, 0.030)
    _disco(k, 'pena', 0.140, 0.028, 0.038)
    for i in range(12):
        a = math.tau * i / 12
        c, s = math.cos(a), math.sin(a)
        k.obox('brass', (c * 0.150, s * 0.150, -0.008), ((c, s, 0), (-s, c, 0), Z), (0.007, 0.008, 0.026))
    # Braço com escala escura, trastes que se apertam e marcas claras.
    k.beam3('oak', (0, 0.11, -0.004), (0, 0.60, -0.004), Z, 0.044, 0.044)
    k.aabb('oak', -0.030, 0.030, 0.12, 0.17, -0.036, 0.014)
    k.aabb('void', -0.022, 0.022, 0.135, 0.60, 0.018, 0.030)
    y = 0.60
    passo = 0.058
    while y > 0.17:
        k.aabb('brass', -0.0225, 0.0225, y - 0.003, y + 0.003, 0.030, 0.034)
        y -= passo
        passo *= 0.94
    for y in (0.46, 0.355, 0.262):
        k.aabb('pena', -0.007, 0.007, y - 0.007, y + 0.007, 0.030, 0.0325)
    # Cravelha curta da quinta corda, no lado de cima do braço.
    k.aabb('oak', -0.036, -0.020, 0.37, 0.40, -0.014, 0.022)
    k.aabb('pena', -0.062, -0.036, 0.378, 0.392, -0.004, 0.010)
    # Mão do instrumento inclinada para trás, com pestana, quatro cravelhas e topo recortado.
    k.aabb('pena', -0.024, 0.024, 0.598, 0.610, 0.016, 0.038)
    inc = (0, math.cos(0.26), -math.sin(0.26))
    nrm = (0, math.sin(0.26), math.cos(0.26))
    k.obox('oak', (0, 0.672, -0.006), (X, inc, nrm), (0.034, 0.072, 0.013))
    for s in (-1, 1):
        k.obox('oak', (s * 0.022, 0.748, -0.027), (X, inc, nrm), (0.015, 0.018, 0.013))
        for y in (0.645, 0.700):
            z = -0.006 - (y - 0.672) * math.tan(0.26)
            k.aabb('brass', s * 0.034, s * 0.048, y - 0.006, y + 0.006, z - 0.006, z + 0.006)
            k.aabb('pena', s * 0.048, s * 0.068, y - 0.012, y + 0.012, z - 0.006, z + 0.006)
    # Cavalete, estandarte e cinco cordas.
    k.aabb('oak', -0.034, 0.034, -0.064, -0.054, 0.038, 0.054)
    k.aabb('brass', -0.020, 0.020, -0.150, -0.112, 0.038, 0.048)
    for i in range(5):
        x = (i - 2) * 0.0085
        k.beam3('gut', (x * 1.2, -0.115, 0.047), (x * 1.5, -0.059, 0.057), (0, -0.2, 0.98), 0.003, 0.003)
        k.beam3('gut', (x * 1.5, -0.059, 0.057), (x, 0.37 if i == 0 else 0.604, 0.041), Z, 0.003, 0.003)
    # Fita vermelha amarrada na mão do instrumento.
    k.aabb('red', -0.038, 0.038, 0.614, 0.628, -0.024, 0.026)
    k.obox('red', (0.050, 0.570, 0.004), ((0.94, 0.34, 0), (-0.34, 0.94, 0), Z), (0.010, 0.056, 0.004))
    k.obox('red', (0.036, 0.555, -0.014), ((0.99, 0.14, 0), (-0.14, 0.99, 0), Z), (0.009, 0.060, 0.004))


class Variante(Kit):
    """Kit que descarta blocos do modelo original e troca materiais, para derivar uma peça sem copiá-la."""

    def __init__(self, asset, fora=None, cores=None):
        super().__init__(asset)
        self.fora, self.cores = fora, cores or {}

    def box(self, mat, group, center, size, rot=(0, 0, 0)):
        if self.fora and self.fora(mat, group, center, size):
            return
        super().box(self.cores.get(mat, mat), group, center, size, rot)

    def livre(self):
        self.fora = None
        return self


def bardo(asset):
    k = Variante(asset)
    herois2.bardo(k)
    c = dict(herois2.HEROI)
    # Correia do banjo: cruza o peito do ombro esquerdo ao quadril direito e volta pelas costas.
    for z, r in ((2.95, 3), (-2.75, -3)):
        k.box('leather', 'Body', (0.1, 17.4, z), (0.95, 9.4, 0.4), (r * -1, 0, -34))
    k.box('leather', 'Body', (2.75, 21.3, 0.1), (1.0, 0.5, 5.4), (0, 0, -20))
    k.box('brass', 'Body', (1.3, 19.2, 3.2), (1.3, 1.0, 0.3), (0, 0, -34))
    # Boca aberta: fica escondida dentro do rosto e avança nas sílabas.
    hs = c['cabeca']
    cy, hz = c['pescoco_y'] + 0.9 + hs * 0.52, 0.25
    k.joint('Boca', 'Head', (0, cy - hs * 0.3, hz))
    k.box('dark', 'Boca', (0, cy - hs * 0.325, hz + hs * 0.29), (hs * 0.31, hs * 0.20, hs * 0.2))
    k.box('red', 'Boca', (0, cy - hs * 0.385, hz + hs * 0.30), (hs * 0.21, hs * 0.06, hs * 0.2))
    return k.b


COXA = 62.0     # quanto a coxa sobe no ciclo sentado; a saia acompanha


def _saia_sentada(k, cor, barra, hy, hx):
    """Colo e queda da saia, no espaço do modelo em pé: a coxa sai do quadril COXA graus para a frente."""
    import mr_lib.corpo2 as c2
    L = hy * 0.48
    a = math.radians(COXA)
    frente, cai = math.sin(a), math.cos(a)
    joelho = (hy - L * cai, L * frente)
    k.box(cor, 'Pelvis', (0, hy - 0.1, -0.2), (6.3, 2.6, 4.5))
    for i in range(5):
        u = (i + 0.5) / 5 - 0.5
        folga = 1.75 + 0.18 * (i % 2)
        m = L * 0.52
        k.box(cor, 'Pelvis', (u * 6.2, hy - m * cai + folga * frente, m * frente + folga * cai), (1.5, L + 2.0, 0.8), (-COXA, 0, u * 6))
        # Queda dos joelhos até a canela, em gomos com barra irregular.
        h = 6.2 - 0.4 * ((i * 2) % 3)
        z = joelho[1] + 1.95 + 0.2 * (i % 2)
        k.box(cor, 'Pelvis', (u * 6.7, joelho[0] + 1.3 - h / 2, z), (1.62, h, 0.75), (-5, 0, u * 9))
        k.box(barra, 'Pelvis', (u * 7.1, joelho[0] + 1.6 - h, z + 0.35), (1.68, 0.9, 0.86), (-5, 0, u * 9))
        k.box('linen', 'Pelvis', (u * 6.3, joelho[0] + 1.0 - h, z - 0.35), (1.5, 1.1, 0.6), (-5, 0, u * 6))
    for s in (-1, 1):
        k.box(cor, 'Pelvis', (s * 3.2, hy - 1.0, 1.7), (0.75, 2.6, 4.0), (24, 0, 0))
        k.box(cor, 'Pelvis', (s * 3.35, joelho[0] - 1.1, joelho[1] + 0.2), (0.75, 5.4, 3.6), (0, 0, s * 4))
        k.box(barra, 'Pelvis', (s * 3.55, joelho[0] - 3.7, joelho[1] + 0.2), (0.86, 0.9, 3.7), (0, 0, s * 4))
    # Avental sobre o colo, com a barra vermelha da aldeã.
    for x in (-1.2, 0.0, 1.2):
        m = L * 0.5
        k.box('white', 'Pelvis', (x, hy - m * cai + 2.42 * frente, m * frente + 2.42 * cai), (1.3, L + 1.2, 0.5), (-COXA, 0, 0))
        k.box('white', 'Pelvis', (x * 1.05, joelho[0] - 0.4, joelho[1] + 2.75), (1.36, 3.8, 0.5), (-5, 0, x * 1.5))
        k.box('red', 'Pelvis', (x * 1.08, joelho[0] - 1.9, joelho[1] + 3.0), (1.4, 0.5, 0.46), (-5, 0, x * 1.5))


def _aldea(asset, cores):
    k = Variante(asset, lambda mat, g, c, s: g == 'Pelvis' and c[1] < 12.0 and mat in ('green', 'ochre', 'linen', 'white', 'red'), cores)
    aldeoes2.mulher(k)
    _saia_sentada(k.livre(), 'green', 'ochre', 12.6, 1.45)
    return k.b


def mulher(asset):
    return _aldea(asset, None)


def moca(asset):
    return _aldea(asset, {'green': 'blue', 'red': 'ochre', 'hairr': 'hairb', 'ochre': 'red', 'mustard': 'red'})


def homem(asset):
    # Sem o saco e as espigas das costas, e sem a ferramenta que atravessaria o banco.
    k = Variante(asset, lambda mat, g, c, s: (g == 'Body' and c[2] < -2.6) or (g == 'Pelvis' and mat in ('wood', 'steel')))
    aldeoes2.homem(k)
    return k.b


def anao(asset):
    k = Variante(asset, lambda mat, g, c, s: (g == 'Body' and c[2] < -3.75) or (g == 'Pelvis' and mat in ('leather', 'brass') and c[1] < 6.5))
    aldeoes2.anao(k)
    k.livre()
    for i in range(5):
        u = (i + 0.5) / 5 - 0.5
        k.box('leather', 'Pelvis', (u * 8.2, 7.9, 3.3), (1.6, 0.6, 3.4), (12, 0, 0))
        k.box('brass', 'Pelvis', (u * 8.2, 7.9, 4.6), (0.6, 0.6, 0.6), (12, 0, 0))
    return k.b


PESSOAS = dict(char_praca_bardo_01=bardo, char_praca_mulher_sentada_01=mulher, char_praca_moca_sentada_01=moca,
               char_praca_homem_sentado_01=homem, char_praca_anao_sentado_01=anao)


def build(asset: str):
    if asset == 'prop_praca_banjo_01':
        k = Solidos(asset, 9900)
        banjo(k)
        return k.b
    return PESSOAS[asset](asset)
