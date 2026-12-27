"""Tesouro da cena 1 da abertura (27/12/2026): moedas redondas, monte de ouro e candelabro. 16 unidades = 1 m, antes da escala da cena."""
from __future__ import annotations

from math import cos, radians, sin
import random

from mr_lib import aldeoes
from mr_lib.carroca_guerra import Em
from mr_lib.cavalo import Kit

aldeoes.PALETA.update(moeda="c8922e", moedac="e8bd55", moedae="8f5f1c", cera="e6d6ae", cerac="f3e8c8", prata="aab1b8")
OURO = ('moeda', 'moeda', 'moedac', 'moedae')


def moeda(b, r, c, raio=8.0, esp=1.7, rot=(0, 0, 0), mat=None, cunho=True, barras=4):
    """Disco de oito lados: quatro barras cruzadas, com borda e cunho saltado."""
    m = mat or r.choice(OURO); x, y, z = c; q = radians(90 / barras); lado, comp = 2 * raio * sin(q), 2 * raio * cos(q)
    for i in range(barras): b(m, (x, y, z), (lado, esp + .02 * i, comp), (rot[0], rot[1] + 180 / barras * i, rot[2]))
    if cunho: b('moedac' if m != 'moedac' else 'moeda', (x, y + esp * .5 + .12, z), (raio * .8, .35, raio * .8), (rot[0], rot[1] + 45, rot[2]))


def pilha(semente, n, torta):
    def faz(k):
        r = random.Random(semente); b = Em(k, k.joint('Base', 'root', (0, 0, 0))); x = z = 0.0
        for i in range(n):
            x += r.uniform(-torta, torta); z += r.uniform(-torta, torta); moeda(b, r, (x, .9 + 1.86 * i, z), 8 + r.uniform(-.25, .25), 1.6, (0, r.uniform(0, 45), 0), cunho=i == n - 1)
        for _ in range(2): a = r.uniform(0, 360); moeda(b, r, (13 * sin(radians(a)), 1.4, 13 * cos(radians(a))), 8, 1.5, (0, a, 0))
    return faz


def monte(k):
    """Monte de ouro: moedas deitadas em todo ângulo sobre um miolo, com taça, colar e pedras."""
    r = random.Random(12); b = Em(k, k.joint('Base', 'root', (0, 0, 0)))
    for q in range(3):
        for y, l in ((3, 58), (8, 46), (13, 34), (18, 21)): b('moedae', (0, y, 0), (l, 6, l * .74), (0, 60 * q + 3 * y, 0))
    # Camadas de fora para dentro: cada moeda deita na encosta, com pouca variação, e cobre o miolo.
    for n, R, y, inc in ((22, 42, 1.6, 6), (20, 35, 6.5, 30), (17, 28, 11.5, 32), (13, 20.5, 16.5, 32), (9, 12.5, 20.6, 26), (4, 5, 23.6, 10)):
        for i in range(n):
            a = 360 * (i + r.uniform(-.25, .25)) / n; t = radians(a)
            moeda(b, r, (R * sin(t), y + r.uniform(-.6, 1.4), R * .78 * cos(t)), 7.6, 1.6, (inc * cos(t) + r.uniform(-9, 9), 0, -inc * sin(t) + r.uniform(-9, 9)), cunho=i % 2 == 0, barras=3)
    # taça tombada
    for i, (l, e) in enumerate(((11, 2), (4, 4), (3.4, 6), (9, 3), (13, 5), (14.5, 5))): b('moedac' if i % 2 else 'moeda', (16 + 3.8 * i, 22 - 1.5 * i, 14), (l, e, l), (0, 0, -68)); b('moedae', (16 + 3.8 * i, 22 - 1.5 * i, 14), (l * .72, e * .96, l * 1.18), (0, 45, -68))
    for i, m in enumerate(('rubi', 'gem', 'rubi', 'gem')): a = 75 * i + 20; b(m, (30 * sin(radians(a)), 14, 25 * cos(radians(a))), (5, 5, 5), (35, a, 45))


def candelabro(k):
    """Candelabro de três braços; a chama e a luz entram na cena, em cima de cada pavio."""
    b = Em(k, k.joint('Base', 'root', (0, 0, 0)))
    for i, (y, l, h) in enumerate(((1.4, 26, 2.8), (4, 19, 2.4), (7, 10, 4), (16, 4.2, 16), (25, 7.5, 3), (36, 4, 20), (47, 8, 3))):
        for g in (0, 45): b('moeda' if i % 2 else 'moedac', (0, y, 0), (l, h, l * .74), (0, g, 0))
    for s in (-1, 1):
        for x, y, L, g in ((7, 45, 13, -22), (16, 44, 9, 18), (20.5, 50, 9, 74)): b('moeda', (s * x, y, 0), (L, 2.8, 2.8), (0, 0, s * g))
        b('moedae', (s * 13, 41, 0), (3.4, 3.4, 3.4), (45, 0, 45))
    for x, y, h in ((-21, 56, 20), (0, 52, 27), (21, 56, 15)):
        for g in (0, 45): b('moedac', (x, y, 0), (10, 2.2, 7.4), (0, g, 0)); b('cera', (x, y + 1 + h / 2, 0), (5.2, h, 5.2 * .8), (0, g, 0))
        b('cerac', (x + 2.4, y + h * .62, .9), (1.5, h * .6, 1.6)); b('cerac', (x - 1.4, y + 2.4, 2.4), (2.2, 3, 1.5)); b('iron', (x, y + h + 1.8, 0), (.7, 2.4, .7))


PECAS = dict(prop_abertura_moedas_pilha_01=pilha(3, 13, .35), prop_abertura_moedas_pilha_02=pilha(4, 7, .7), prop_abertura_moedas_monte_01=monte, prop_abertura_candelabro_01=candelabro)


def build(asset: str):
    k = Kit(asset); PECAS[asset](k); return k.b
