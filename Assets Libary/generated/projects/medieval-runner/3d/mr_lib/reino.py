"""Peças do campo e do castelinho (27/12/2026): o reino da cena 2 da abertura e o alto do morro de Corvalto.

16 unidades por metro, frente em +Z, chão em Y = 0. Malhas próprias, com a alvenaria e a telha desenhadas na textura.
"""
from __future__ import annotations

from math import cos, pi, radians, sin, tau
import random

import numpy as np

from lib import ModelBuilder
from mr_lib import aldeoes
from mr_lib.cavalo import Kit
from mr_lib.pinta2 import ruido
from mr_lib.tesouro_rei import Malha, cor as cor_tesouro
from mr_lib.credor2 import folha

aldeoes.PALETA.update(pedra="8b8371", pedrae="6d6659", reboco="c6b189", telhar="8a4a34", telhae="653524", colmo="b08f4e", colmoe="8a6c38", lona="cdbb93", la="d6cbb4", lae="b7a98d", focin="3b2f2a", pelov="8a5a38", pelob="d8ccb8", terra="4c3826",
                      verde="4f7a34", verdec="7a9c46", couve="5f8f5c", abobora="c8762a", luzq="ffb45a", agua="2e4a52", panoe="7c2b2a", feno="c9a552", fenoe="a38338")
ALVEN = ('pedra', 'pedrae'); TELHA = ('telhar', 'telhae'); PALHA = ('colmo', 'colmoe', 'feno', 'fenoe')


def em_y(m, a, p=(0, 0, 0)):
    s, c = sin(a), cos(a); return m.em(lambda q: (p[0] + q[0] * c + q[2] * s, p[1] + q[1], p[2] - q[0] * s + q[2] * c))


def anel_ameias(m, R, y, n, h=9, esp=5):
    for i in range(n): em_y(m, tau * i / n).caixa('pedra', (0, y + h / 2, R - esp / 2), (tau * R / n * .56, h, esp), .5); em_y(m, tau * i / n).caixa('pedrae', (0, y + h + .8, R - esp / 2), (tau * R / n * .62, 1.8, esp + 1.4), .3)


def janela(m, a, R, y, w=7, h=12, acesa=True):
    q = em_y(m, a); q.caixa('luzq' if acesa else 'breu', (0, y, R), (w, h, 1.6), .1)
    for x in (-1, 1): q.caixa('tabuae', (x * (w / 2 + .8), y, R + .3), (1.6, h + 3, 2.4), .2)
    for yy in (-1, 1): q.caixa('tabuae', (0, y + yy * (h / 2 + .8), R + .4), (w + 4.4, 1.6, 3.0), .2)
    q.caixa('tabuae', (0, y, R + .6), (.9, h, 1.2), .1); q.caixa('tabuae', (0, y, R + .6), (w, .9, 1.2), .1)


def telhado(m, R, y, alt, n=14, beiral=4, mats=TELHA):
    """Cone em fiadas de telha, cada uma um degrau, com ponta de ferro."""
    k = 7
    for i in range(k): r0, r1 = (R + beiral) * (1 - i / k) + .8, (R + beiral) * (1 - (i + 1.05) / k) + .4; m.cheio(mats[i % 2], [(r0, y + alt * i / k - 1), (r0, y + alt * i / k + .6), (max(.5, r1), y + alt * (i + 1) / k + .2)], n)
    m.cheio('ferro', [(1.4, y + alt - 1), (.9, y + alt + 5), (.15, y + alt + 13)], 6); m.bola('ouro', (0, y + alt + 4, 0), 1.9, 7)


def moinho(k):
    b = Malha(k, k.joint('Corpo', 'root', (0, 0, 0))); b.cheio('pedra', [(42, 0), (40, 10), (38, 38), (36, 44)], 14); b.cheio('reboco', [(35, 43), (29, 100), (27, 128)], 14); b.cheio('tabuae', [(37.5, 42), (37.5, 46), (35, 47)], 14); b.cheio('tabuae', [(29, 125), (31, 128), (31, 131), (28, 132)], 14)
    for i in range(7): em_y(b, tau * (i + .5) / 7).varre('tabua', [(0, 46, 35.6), (0, 86, 31.4), (0, 127, 28.2)], (1.5,) * 3, (1.3,) * 3, 4, (1, 0, 0))
    for a, y in ((.9, 72), (-1.2, 96), (2.6, 80)): janela(b, a, 32.4 - (y - 72) * .09, y)
    b.caixa('tabuae', (0, 17, 40), (24, 36, 4), .4)
    for i in range(4): b.caixa(('tabua', 'tabuac')[i % 2], (-7.5 + 5 * i, 16, 42), (4.7, 31, 1.6), .2)
    for y in (8, 25): b.caixa('ferro', (0, y, 43), (20, 2, 1), .2)
    telhado(b, 28, 131, 40, 14, 5, ('colmo', 'colmoe')); b.varre('tabuae', [(0, 134, 10), (0, 134, 44)], (4, 3.4), (4, 3.4), 8, (0, 1, 0))
    v = Malha(k, k.joint('Velas', 'root', (0, 134, 44))); v.em(lambda p: (p[0], 134 + p[2], 44 + p[1])).cheio('ferro', [(5, -3), (5.6, 2), (3, 5)], 10)
    for i in range(4):
        a = pi / 2 * i + .35; s, c = sin(a), cos(a); q = v.em(lambda p, s=s, c=c: (p[0] * c - p[1] * s, 134 + p[0] * s + p[1] * c, 45 + p[2])); q.varre('tabuae', [(0, 2, 0), (0, 50, 0), (0, 98, 0)], (2.0, 1.6, 1.1), (2.0, 1.6, 1.1), 4)
        for j in range(8): q.caixa('tabua', (7.5, 22 + 10.4 * j, .8), (17, 1.3, 1.2), .2)
        q.caixa('tabua', (15.5, 58, .8), (1.3, 76, 1.2), .2); folha(q, 'lona', [[(1.5 + 13.5 * u, 22 + 73 * t, 2.2 - 3.2 * sin(pi * u) * sin(pi * t)) for u in np.linspace(0, 1, 4)] for t in np.linspace(0, 1, 7)], .5)


def celeiro(k):
    b = Malha(k, k.joint('Corpo', 'root', (0, 0, 0))); W, D, H = 104, 136, 58; w, d = W / 2, D / 2; b.caixa('pedra', (0, 6, 0), (W + 6, 16, D + 6), 1); r = random.Random(4); T = ('panoe', 'panoe', 'tabuae', 'panoe')
    cumeeira = 112; perfil = [(-w, 8), (w, 8), (w, H), (w * .62, 90), (0, cumeeira), (-w * .62, 90), (-w, H)]; b.aneis('tabuae', [[(x, y, z) for x, y in perfil] for z in (-d, d)])
    for z in (-1, 1):
        for i in range(20): x = -w + 2.6 + 5.2 * i; t = np.interp(abs(x), [0, w * .62, w], [cumeeira, 90, H]) - 3; b.caixa(T[i % 4], (x, (t + 10) / 2, z * (d + 1)), (4.9, t - 10, 2.2 + r.uniform(0, .8)), .3)
    for x in (-1, 1):
        for i in range(26): b.caixa(T[(i + 1) % 4], (x * (w + 1), 34, -d + 2.6 + 5.24 * i), (2.2 + r.uniform(0, .8), 48, 4.9), .3)
        for (x0, y0), (x1, y1) in (((w + 9, H - 8), (w * .62 - 1, 92)), ((w * .62 + 3, 89.5), (-1, cumeeira + 3))):       # duas águas de cada lado, em fiadas de telha
            for f in range(5): u, v = f / 5, (f + 1.18) / 5; q = [(x * (x0 + (x1 - x0) * t), y0 + (y1 - y0) * t + e) for t, e in ((u, 4.6), (v, 2.2), (v, -.4), (u, .6))]; b.aneis(TELHA[f % 2], [[(xx, yy, z) for xx, yy in q] for z in (-d - 9, d + 9)])
    for x in (-1, 1):
        b.caixa('tabuac', (x * 13, 32, d + 3.4), (24, 48, 2.4), .4)
        for y in (13, 32, 51): b.caixa('lona', (x * 13, y, d + 5), (23, 3, 1.6), .2)
        b.varre('lona', [(x * 3, 14, d + 5.4), (x * 23, 31, d + 5.4)], (1.5,) * 2, (.8,) * 2, 4); b.varre('lona', [(x * 23, 33, d + 5.4), (x * 3, 50, d + 5.4)], (1.5,) * 2, (.8,) * 2, 4)
    b.caixa('breu', (0, 82, d + 3), (20, 20, 2), .2); b.caixa('lona', (0, 93, d + 4), (26, 3, 3), .3); b.varre('tabuae', [(0, 106, d - 4), (0, 106, d + 26)], (2.4, 2), (2.4, 2), 4, (0, 1, 0)); b.varre('colmoe', [(0, 105, d + 23), (0, 78, d + 23)], (.7, .7), (.7, .7), 5, (0, 0, 1))
    for x, z in ((38, d + 14), (50, d + 12), (43, d + 26)): b.em(lambda p, x=x, z=z: (x + p[0], p[1], z + p[2])).cheio('feno', [(8, 0), (9, 2), (9, 13), (8, 15)], 12)


def poco(k):
    b = Malha(k, k.joint('Corpo', 'root', (0, 0, 0)))
    for y in range(3):
        for i in range(12): em_y(b, tau * (i + .5 * (y % 2)) / 12).caixa(ALVEN[(i * 5 + y) % 2], (0, 2.6 + 5.0 * y, 13), (7.2, 4.7, 5.4), .7)
    b.torno('pedrae', [(16.6, 15), (16.6, 18), (10.4, 18), (10.4, 15)], 16); b.cheio('agua', [(10.6, 7), (10.6, 8.4)], 14)
    for x in (-1, 1): b.caixa('tabuae', (x * 14, 25, 0), (3, 34, 3), .3); b.varre('tabuae', [(x * 14, 34, 0), (x * 5, 44, 0)], (1.1,) * 2, (1.1,) * 2, 4)
    b.varre('tabua', [(-17, 32, 0), (17, 32, 0)], (2.2,) * 2, (2.2,) * 2, 8); b.varre('ferro', [(17, 32, 0), (20, 32, 0), (20, 26, 0), (23, 26, 0)], (.8,) * 4, (.8,) * 4, 5, (0, 0, 1)); b.varre('colmoe', [(2, 32, 2), (2, 23, 2)], (.5,) * 2, (.5,) * 2, 5); b.em(lambda p: (p[0] + 2, p[1] + 17, p[2] + 2)).cheio('tabuac', [(2.6, 0), (3.4, 5.6)], 9)
    for s in (-1, 1):
        for f in range(4): z, y = 19 - 4.8 * f, 40.5 + 3.7 * f; b.aneis(TELHA[f % 2], [[(x, yy, s * zz) for zz, yy in ((z, y), (z - 5.8, y + 4.4), (z - 5.8, y + 2.8), (z, y - 1.4))] for x in (-20, 20)])


def cerca(k):
    b = Malha(k, k.joint('Corpo', 'root', (0, 0, 0))); r = random.Random(9)
    for x in (-23, 0, 23): b.varre('tabuae', [(x, -4, 0), (x + r.uniform(-.6, .6), 9, 0), (x + r.uniform(-1, 1), 19, r.uniform(-.6, .6))], (1.7, 1.6, 1.3), (1.7, 1.6, 1.3), 6)
    for y in (7.5, 14.5): b.varre('tabuac' if y > 9 else 'tabua', [(-26, y + r.uniform(-.6, .6), 1.6), (-8, y + r.uniform(-.8, .4), 1.9), (9, y + r.uniform(-.8, .8), 1.7), (26, y + r.uniform(-.6, .6), 1.6)], (1.0, 1.3, 1.2, .9), (.8, .9, .9, .7), 5)


def horta(k):
    b = Malha(k, k.joint('Corpo', 'root', (0, 0, 0))); r = random.Random(2)
    for i in range(4):
        x = -27 + 18 * i; b.varre('terra', [(x, .4, z) for z in (-39, -36, -12, 12, 36, 39)], (3, 6.6, 7, 6.8, 6.6, 3), (1.2, 3.0, 3.4, 3.2, 3.0, 1.2), 8, (0, 1, 0))
        for j in range(8):
            z = -33 + 9.4 * j + r.uniform(-.8, .8); q = b.em(lambda p, x=x, z=z: (x + p[0], 3 + p[1], z + p[2]))
            if i == 2: q.cheio('abobora', [(1.8, 0), (3.6, 1.4), (3.4, 3.4), (1.2, 4.6)], 8, lambda a, y: 1 + .08 * cos(8 * a)); q.varre('verde', [(0, 4.2, 0), (.8, 6, .3)], (.6, .3), (.6, .3), 4); continue
            for f in range(6):
                a = tau * f / 6 + r.random(); L = (4.6, 3.2, 0, 5.6)[i]; h = (3.4, 7.5, 0, 4.6)[i]; q.varre(('couve', 'verdec', '', 'verde')[i], [(0, 0, 0), (cos(a) * L * .6, h * .8, sin(a) * L * .6), (cos(a) * L, h, sin(a) * L)], (.7, 1.9, .2), (.4, .6, .2), 4)


def meda(k):
    b = Malha(k, k.joint('Corpo', 'root', (0, 0, 0))); b.cheio('feno', [(17, 0), (20, 6), (19, 16), (14, 27), (7, 36), (1.5, 41)], 14, lambda a, y: 1 + .05 * sin(5 * a + y * .3)); b.varre('tabuae', [(0, 34, 0), (.8, 50, 0)], (1.1, .8), (1.1, .8), 5); r = random.Random(1)
    for i in range(34): a, t = tau * r.random(), r.random(); R = 20 - 13 * t; em_y(b, a).varre('fenoe', [(0, 6 + 27 * t, R - 1), (r.uniform(-1, 1), 2 + 27 * t, R + 2.6)], (.9, .2), (.5, .2), 4)
    b.varre('tabuac', [(20, 0, 16), (10, 30, 9)], (.8, .7), (.8, .7), 5)


def ovelha(k):
    b = Malha(k, k.joint('Corpo', 'root', (0, 0, 0))); r = random.Random(3); b.varre('la', [(0, 10, -9), (0, 11, -7), (0, 11.4, 0), (0, 11.4, 6), (0, 11, 8.6)], (2, 5.4, 6.2, 5.6, 2), (2, 5.0, 5.6, 5.2, 2), 10, (0, 1, 0))
    for i in range(34): a, z = r.uniform(-2.3, 2.3), r.uniform(-7.4, 7); b.bola('la' if i % 3 else 'lae', (5.4 * sin(a), 11.4 + 5.0 * cos(a), z), r.uniform(1.6, 2.3), 6)
    for x in (-3, 3):
        for z in (-5.4, 5): b.varre('focin', [(x, 8, z), (x, 4, z + .3), (x, 0, z)], (1.3, .9, 1.0), (1.3, .9, 1.0), 6)
    c = Malha(k, k.joint('Cabeca', 'Corpo', (0, 13, 8))); c.varre('focin', [(0, 14.4, 8), (0, 14.4, 11), (0, 12.4, 14.4), (0, 11.4, 15.8)], (2.4, 2.6, 1.9, 1.2), (2.6, 2.6, 1.8, 1.1), 8, (1, 0, 0)); c.bola('la', (0, 16.6, 9.6), 2.6, 7)
    for s in (-1, 1): c.varre('focin', [(s * 2, 15, 9.6), (s * 5.4, 14, 9.2)], (1.2, .3), (.6, .2), 5)


def vaca(k):
    b = Malha(k, k.joint('Corpo', 'root', (0, 0, 0))); b.varre('pelov', [(0, 20, -17), (0, 20.4, -15), (0, 20, -6), (0, 19, 4), (0, 20, 12), (0, 21, 15)], (3, 6.6, 7.6, 7.8, 6.4, 3), (3, 7.0, 7.6, 7.8, 7.2, 3.4), 12, (0, 1, 0)); b.bola('focin', (0, 12.2, -9), 2.8, 8, .6)
    for x, z, e in ((6.4, -4, 3.8), (-6.6, 3, 3.4), (5, 9, 2.6), (-5, -11, 3.2), (0, -8, 0)):
        if e: b.bola('pelob', (x * .86, 21, z), e, 8)
    for x in (-4.4, 4.4):
        for z in (-13, 10): b.varre('pelov', [(x, 17, z), (x, 9, z + .4), (x, 2, z)], (3.0, 1.8, 1.5), (3.4, 1.9, 1.5), 7); b.em(lambda p, x=x, z=z: (x + p[0], p[1], z + p[2])).cheio('focin', [(1.9, 0), (1.6, 2.4)], 7)
    b.varre('pelov', [(0, 24, -17), (0, 20, -19), (0, 11, -19)], (1, .8, .6), (1, .8, .6), 5, (1, 0, 0)); b.bola('focin', (0, 9.6, -19), 1.5, 6)
    c = Malha(k, k.joint('Cabeca', 'Corpo', (0, 23, 13))); c.varre('pelov', [(0, 22, 11), (0, 25.6, 16), (0, 26, 20), (0, 23, 24), (0, 21.6, 26)], (4.6, 4.0, 4.0, 2.9, 2.4), (5.4, 4.6, 3.8, 2.8, 2.0), 9, (1, 0, 0)); c.bola('pelob', (0, 21.6, 26), 2.5, 8, .8); c.bola('pelob', (0, 28, 20.4), 1.9, 7)
    for s in (-1, 1): c.varre('lona', [(s * 2.4, 28.6, 18.6), (s * 5.4, 29.4, 19), (s * 6.4, 32, 19.6)], (1, .8, .15), (1, .8, .15), 6, (0, 0, 1)); c.varre('pelov', [(s * 3.4, 26.8, 18), (s * 7.4, 25.6, 17.6)], (1.6, .4), (.7, .3), 5); c.bola('breu', (s * 3.2, 25.6, 21.6), .6, 5)


def torre_alta(k):
    b = Malha(k, k.joint('Corpo', 'root', (0, 0, 0))); b.cheio('pedra', [(38, -30), (37, 0), (34, 14), (32, 120), (31.4, 134)], 14); b.cheio('pedrae', [(32, 131), (38, 142), (38, 146)], 14); b.torno('pedrae', [(34.6, 60), (34.6, 64), (30, 64), (30, 60)], 14); anel_ameias(b, 38, 145, 9)
    for a, y in ((0, 88), (2.2, 104), (-2.0, 74), (.4, 38)): janela(b, a, 32.2, y)
    b.cheio('reboco', [(25, 144), (24.4, 172)], 12); janela(b, .2, 24, 160, 6, 10); janela(b, 3.3, 24, 160, 6, 10); telhado(b, 24.4, 171, 58, 12)


def torre_baixa(k):
    b = Malha(k, k.joint('Corpo', 'root', (0, 0, 0))); b.cheio('pedra', [(50, -30), (48, 0), (44, 16), (42, 84)], 16); b.cheio('pedrae', [(42, 82), (46, 90), (46, 94)], 16); b.cheio('reboco', [(43, 93), (43, 118)], 16)
    for i in range(16): em_y(b, tau * i / 16).caixa('tabuae', (0, 105.5, 43.2), (2.6, 26, 2.4), .3)
    for a, y in ((0, 106), (1.18, 106), (-1.96, 106), (2.75, 106)): janela(b, a, 42.8, y, 8, 11)
    for a, y in ((.5, 52), (-1.4, 40)): janela(b, a, 43, y, 5, 13)
    telhado(b, 43, 117, 46, 16, 7); em_y(b, -.5).caixa('reboco', (0, 142, 27), (13, 17, 13), .5); em_y(b, -.5).caixa('telhae', (0, 151.4, 27), (16, 3, 16), .6)


PECAS = dict(prop_reino_moinho_01=moinho, prop_reino_celeiro_01=celeiro, prop_reino_poco_01=poco, prop_reino_cerca_01=cerca, prop_reino_horta_01=horta, prop_reino_meda_01=meda, char_reino_ovelha_01=ovelha, char_reino_vaca_01=vaca,
             prop_castelinho_torre_alta_01=torre_alta, prop_castelinho_torre_baixa_01=torre_baixa)


def build(asset: str):
    k = Kit(asset); k.b = ModelBuilder(asset, modeling_mode='free', require_integer_dimensions=False, check_coplanar=False); k.b.add_group('root'); PECAS[asset](k); return k.b


def cor(rows, nome):
    mat, num = nome.split('_')[0], int(nome.split('_')[1][:4]); base = np.array(list(bytes.fromhex(aldeoes.PALETA[mat])), float); p = np.asarray(rows.model_position, float); n = np.asarray(rows.element_normal, float)
    if mat == 'luzq': return np.column_stack([np.tile(base, (len(p), 1)), np.full(len(p), 255)])
    if mat not in ALVEN + TELHA + PALHA + ('reboco',): return cor_tesouro(rows, nome)
    v = .6 * ruido(p * .35, 1) + .4 * ruido(p * 1.1 + 9, 2); tom = np.select([v < .34, v < .5, v < .68], [-.16, -.05, .03], .12); R = np.hypot(p[:, 0], p[:, 2]); a = np.where(np.abs(n[:, 0]) > np.abs(n[:, 2]), p[:, 2], p[:, 0]); red = R > 20
    u = np.where(red, np.arctan2(p[:, 0], p[:, 2]) * 34, a)
    if mat in ALVEN:         # fiadas de pedra desencontradas, junta funda, musgo perto do chão
        f = np.floor(p[:, 1] / 6.4); w = 11 + 3 * np.mod(f * 7, 3); x = u / w + .5 * np.mod(f, 2); j = np.floor(x); tom += (ruido(np.stack([j * 3.1, f * 5.7, j * 0], 1), 4) - .5) * .34; junta = (np.mod(p[:, 1], 6.4) < .9) | (np.mod(x, 1) * w < .9); tom = np.where(junta, -.36, tom)
        c = np.clip((1 + tom[:, None]) * base, 0, 255); m = (ruido(p * .2, 7) + np.clip(p[:, 1], 0, 60) * .006 < .5) & ~junta; c[m] = c[m] * .62 + np.array([74, 88, 44]) * .38; return np.column_stack([c, np.full(len(p), 255)])
    if mat in TELHA: x = u / 5 + .5 * (num % 2); tom += np.where(np.mod(x, 1) < .16, -.3, 0) + (ruido(np.stack([np.floor(x) * 3.7, u * 0 + num, u * 0], 1), 3) - .5) * .4
    elif mat in PALHA: tom += np.where(ruido(np.stack([u * 1.3, p[:, 1] * .22, u * 0 + num], 1), 3) < .42, -.24, .06)
    else: tom = tom * .6 - .24 * (np.abs(ruido(p * .14, 5) - .5) < .02)
    return np.column_stack([np.clip((1 + tom[:, None]) * base, 0, 255), np.full(len(p), 255)])


def paint(modelo, textura):
    from Tools.TexturePainter import TexturePainter
    t = TexturePainter.from_bbmodel(modelo)
    for e in t.all_elements(): e.paint_surface_arrays(lambda rows, nome=e.name: cor(rows, nome))
    t.save(textura, edge_dilation=1)
