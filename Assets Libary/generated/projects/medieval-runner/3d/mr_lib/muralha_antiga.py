"""Peças da muralha antiga de Corvalto, cena 4 da abertura (27/12/2026). 16 unidades = 1 m, frente em +Z, chão em Y = 0."""
from __future__ import annotations

from math import cos, radians, sin
import random

from mr_lib import aldeoes
from mr_lib.carroca_guerra import Em
from mr_lib.cavalo import Kit

aldeoes.PALETA.update(antiga="7f8078", antigac="9a9a8e", antigae="565852", sulco="33352f", limo="4f6236", limoc="6f8445", limoe="33432a", ramo="4a3a28")
PEDRA = ('antiga', 'antiga', 'antigac', 'antigae')
LIMO = ('limo', 'limo', 'limoc', 'limoe')


def juramento(k):
    """Pedra do juramento: laje de 2,4 x 2,9 m com moldura, as sete marcas dos guardiões em cima e o campo liso para o texto (Label3D na cena)."""
    r = random.Random(7); b = Em(k, k.joint('Base', 'root', (0, 0, 0)))
    b('antiga', (0, 22, 0), (37, 44, 7)); b('antigac', (0, 18, .7), (30, 24, 7)); b('antigae', (0, 1.6, .5), (44, 5, 13)); b('antiga', (-1, 5, .2), (41, 3.4, 10))
    for s in (-1, 1):
        for i in range(5): b(r.choice(PEDRA), (s * 17.6, 8.5 + 8 * i, .8), (4.4, 7.7, 8.4), (0, 0, r.uniform(-1.2, 1.2)))
    for i in range(6): b(r.choice(PEDRA), (-15.6 + 6.25 * i, 44.6 + (1.8 if 0 < i < 5 else 0), .6), (6.1, 5.2 + (2 if i in (2, 3) else 0), 8.6), (0, 0, r.uniform(-2, 2)))
    # Sete guardiões: elmo e lança riscados na pedra, o do meio mais alto.
    for i in range(7):
        x, h = -12.6 + 4.2 * i, 5.0 + (1.4 if i == 3 else 0); b('sulco', (x, 35.4 + h / 2 - 2.5, 3.6), (2.5, h, .7)); b('antigac', (x, 35.2 + h - 2.2, 4.0), (1.5, 1.4, .8)); b('sulco', (x + 1.75, 36, 3.6), (.5, 7.6, .6))
    b('sulco', (0, 31.2, 4.2), (28, .6, .6)); b('sulco', (0, 6.8, 4.2), (28, .6, .6))
    for _ in range(26):      # musgo sobe do chão e mora nos cantos
        s = r.choice((-1, 1)); y = 48 * r.random() ** 2.2; b(r.choice(LIMO), (s * r.uniform(14.5, 20), y + 1, r.uniform(2, 5.4)), (r.uniform(2, 6), r.uniform(1.2, 3.4), r.uniform(1.2, 3)), (0, r.uniform(-20, 20), r.uniform(-12, 12)))
    for x, y, L, g in ((9, 12, 9, 62), (12.4, 19, 7, 80), (-11, 27, 6, -55)): b('sulco', (x, y, 4.3), (L, .35, .4), (0, 0, g))


def hera(k):
    """Cortina de hera de 3,5 x 4,5 m, pendurada da junta de cima; encosta na parede em z = 0."""
    r = random.Random(17); b = Em(k, k.joint('Base', 'root', (0, 0, 0)))
    for i in range(9):
        x = -24 + 6 * i + r.uniform(-1.5, 1.5); n = int(r.uniform(5, 13) + 5 * (1 - abs(i - 4) / 4)); y = 0
        for q in range(n):
            nx = x + r.uniform(-1.8, 1.8); b('ramo', ((x + nx) / 2, y - 2.2, .5), (.7, 5, .7), (0, 0, (nx - x) * 11)); x = nx; y -= 4.2
            for _ in range(2): l = r.uniform(2.6, 4.8) * (1 - .4 * q / n); b(r.choice(LIMO), (x + r.uniform(-2.6, 2.6), y + r.uniform(-1.5, 1.5), 1.2 + r.uniform(0, 1.3)), (l, l * .9, .7), (r.uniform(-28, 8), r.uniform(-25, 25), 45 + r.uniform(-20, 20)))


def pedras(k):
    """Blocos caídos da muralha, meio enterrados, com musgo e capim. 3,5 m de largura."""
    r = random.Random(27); b = Em(k, k.joint('Base', 'root', (0, 0, 0)))
    for x, z, l, h, p, g in ((-15, 0, 17, 11, 13, 14), (3, -4, 15, 9, 12, -22), (15, 5, 11, 7, 10, 38), (-3, 9, 9, 5, 8, 60), (22, -3, 8, 5, 7, 10), (-25, 7, 7, 4, 6, -30), (0, -3, 11, 7, 9, 12)):
        y = h * .38 + (9.4 if (x, z) == (0, -3) else 0); t = (r.uniform(-9, 9), g, r.uniform(-9, 9)); b(r.choice(PEDRA), (x, y, z), (l, h, p), t); b(r.choice(LIMO), (x + 1, y + h * .5, z), (l * .72, 1.4, p * .7), t); b('limoe', (x - 1, .7, z + p * .45), (l * .9, 2.2, 3), (0, g, 0))
    for _ in range(22): a = r.uniform(0, 360); b(r.choice(('limo', 'limoc')), (27 * sin(radians(a)) * r.uniform(.5, 1), 2.4, 13 * cos(radians(a))), (.7, r.uniform(4, 8), .7), (r.uniform(-18, 18), 0, r.uniform(-18, 18)))


PECAS = dict(prop_abertura_pedra_juramento_01=juramento, prop_abertura_hera_01=hera, prop_abertura_pedras_musgo_01=pedras)


def build(asset: str):
    k = Kit(asset); PECAS[asset](k); return k.b
