"""Corvo da abertura (27/12/2026), em blocos, no nível de detalhe dos personagens. Bico em +Z, a frente que o jogo usa.

64 unidades por metro (a cena usa escala 0,25 sobre o padrão da Forja). Pés em y=0. As asas são modeladas abertas; fechadas, cada
uma deita do seu lado do corpo, por fora, sem encostar na outra. Juntas: Corpo, Cabeca, Bico, Cauda, Asa_E/D, Ponta_E/D, Perna_E/D, Pe_E/D.
"""
from __future__ import annotations

import random

import numpy as np

from mr_lib import aldeoes
from mr_lib.aldeoes import Kit
from mr_lib.credor3 import Eixo, V, entre, rot
from mr_lib.pinta2 import ruido

aldeoes.PALETA.update(penap="20242f", penaz="2b3a57", penae="161922", penar="34466a", bico="3b3a3f", bicoc="57555a", pataa="37322f", olhoc="d9a441", penug="2a2d37")
MIX = ('penap', 'penae', 'penap', 'penaz', 'penae')


def pena(e, mat, p, larg, comp, r=(0, 0, 0), esp=.5):
    """Uma pena: lâmina, raque e ponta mais estreita. Cresce em -z do eixo."""
    a = e.em(p, rot(*r)); a.box(mat, (0, 0, -comp * .42), (larg, esp, comp * .84)); a.box(mat, (0, -.04, -comp * .9), (larg * .62, esp * .85, comp * .24)); a.box('penar' if mat != 'penar' else 'penaz', (0, esp * .45, -comp * .42), (larg * .16, esp * .4, comp * .8))


def asa(k, s):
    r = random.Random(5); L = 'E' if s > 0 else 'D'; O, P = V(4.4, 15.5, 5.5), V(15.4, 15.5, 5.5)
    k.joint('Asa_' + L, 'Corpo', (s * O[0], O[1], O[2])); a = Eixo(k, 'Asa_' + L, O, None, s)
    a.box('penap', (1, 0, 0), (4.6, 3.0, 5.6)); a.box('penae', (5.6, .1, .6), (11.4, 2.3, 3.2)); a.box('penaz', (5.8, 1.0, 1.0), (9.6, 1.1, 2.2), (6, 0, 0)); a.box('penar', (5.4, .4, 2.3), (9.8, 1.2, .8))
    for i in range(7): pena(a, MIX[i % 5], (.3 + 1.75 * i, -.5 + .07 * (i % 3), .4), 1.95, 10.6 + .25 * i, (2, 0, 0), .42)          # secundárias
    for i in range(6): pena(a, MIX[(i + 2) % 5], (.8 + 2.0 * i, .35 + .07 * (i % 2), .7), 2.15, 6.4, (4, 0, 0), .42)
    for i in range(6): pena(a, ('penaz', 'penap')[i % 2], (.9 + 1.95 * i, .95, 1.2), 2.0, 3.6, (8, 0, 0), .42)
    k.joint('Ponta_' + L, 'Asa_' + L, (s * P[0], P[1], P[2])); b = Eixo(k, 'Ponta_' + L, P, None, s)
    b.box('penae', (3.6, .1, .5), (8.0, 1.9, 2.7), (0, 8, 0)); b.box('penaz', (3.6, .9, .7), (6.6, .9, 1.8), (6, 8, 0)); b.box('penar', (3.5, .4, 1.8), (6.6, 1.0, .7), (0, 8, 0)); b.box('penap', (-.1, 0, .4), (2.7, 2.6, 3.4)); b.box('penae', (1.4, .4, 2.6), (2.6, .9, 1.4), (0, -28, 0))
    for i in range(8): pena(b, MIX[i % 5], (.6 + 1.0 * i, -.45 + .06 * i, .2 - .18 * i), 1.75, 11.6 + 1.05 * i - .18 * i * i * .5, (1.5, -4 - 9.6 * i, 0), .4)      # primárias em leque
    for i in range(6): pena(b, MIX[(i + 1) % 5], (.5 + 1.25 * i, .42, .5 - .15 * i), 1.9, 5.6, (4, -3 - 8 * i, 0), .4)
    for i in range(5): pena(b, ('penaz', 'penap')[i % 2], (.7 + 1.3 * i, .9, .9 - .1 * i), 1.75, 3.0, (8, -2 - 7 * i, 0), .4)


def corvo(k):
    r = random.Random(9); k.joint('Corpo', 'root', (0, 11.5, 0)); c = Eixo(k, 'Corpo', (0, 15, 0), rot(-24))
    # Corpo em ovo de blocos, peito cheio.
    c.box('penap', (0, 0, 0), (8.4, 8.4, 15)); c.box('penae', (0, 0, 0), (6.2, 10.2, 13)); c.box('penap', (0, -.6, 3.6), (9.4, 8.4, 8)); c.box('penae', (0, -.6, 6.8), (6.8, 7.2, 5)); c.box('penap', (0, .4, -7.4), (5.8, 5.6, 5.4)); c.box('penae', (0, .8, -10), (4, 3.6, 3.6))
    # Penas do corpo, em telhas: dorso, lados e peito.
    for j in range(7):
        w = (5.6, 7.0, 7.8, 7.8, 7.0, 5.6, 4.2)[j]; n = max(2, round(w / 2))
        for i in range(n): c.box(MIX[(i * 2 + j) % 5], (((i + .5) / n - .5) * w, 5.0 - .16 * (j - 2) ** 2 - .5 * abs((i + .5) / n - .5) + .05 * (i % 2), 6.6 - 2.5 * j), (w / n * .98, .7, 3.7), (11, 0, r.uniform(-4, 4)))
        for s in (-1, 1):
            for i in range(3): c.box(MIX[(i + j + (s > 0)) % 5], (s * (4.75 - .14 * (j - 2) ** 2 - .35 * i * (i > 1)), 2.6 - 2.5 * i, 6.0 - 2.5 * j), (.7, 2.6, 3.6), (0, -s * 9, s * (6 - 9 * i)))
        if j < 6:
            for i in range(3): c.box(('penug', 'penap', 'penae')[(i + j) % 3], ((i - 1) * 2.2, -4.9 + .18 * (j - 2) ** 2, 7.4 - 2.4 * j), (2.2, .8, 3.4), (-10, 0, (i - 1) * 14))
    # Cauda em leque, com cobertura por cima.
    k.joint('Cauda', 'Corpo', tuple(c.ponto((0, 1, -9)))); t = c.em((0, 1, -9), rot(9)); t.g = 'Cauda'
    for i in range(-3, 4): pena(t, MIX[(i + 3) % 5], (i * .75, .1 * abs(i) - .3 * (i % 2 == 0), 0), 1.95, 12.6 - .75 * abs(i), (0, i * -4.4, i * -2), .4)
    for i in (-1, 0, 1): pena(t, ('penaz', 'penap', 'penaz')[i + 1], (i * 1.3, .75, .8), 1.9, 6.2, (5, i * -5, 0), .5)
    # Cabeça, garganta eriçada, olho e bico curvo com vibrissas.
    H = V(0, 22.4, 7.4); k.joint('Cabeca', 'Corpo', tuple(H)); h = Eixo(k, 'Cabeca', H, None)
    h.box('penap', (0, -1.8, -1.0), (6.4, 6.4, 6.0), (-24, 0, 0)); h.box('penap', (0, 2.4, 1.6), (6.0, 5.6, 6.6)); h.box('penae', (0, 2.6, 1.4), (6.8, 3.8, 5.0)); h.box('penap', (0, 4.9, 1.4), (4.6, 1.4, 5.2)); h.box('penaz', (0, 5.5, .4), (3.0, .8, 3.8), (8, 0, 0)); h.box('penap', (0, 3.4, 4.8), (4.4, 3.0, 1.6), (18, 0, 0))
    for j in range(4):
        for i in (-1, 0, 1): h.box(('penug', 'penae', 'penap')[(i + j) % 3], (i * 1.7, .4 - 1.7 * j, 4.4 - .75 * j - .4 * abs(i)), (1.8, 2.6, .8), (-20 - 5 * (j % 2), i * 24, i * -8))
        for s in (-1, 1): h.box(MIX[(j + (s > 0)) % 5], (s * (3.25 - .1 * j), .8 - 1.5 * j, .4 - .8 * j), (.7, 2.4, 3.6), (-24, 0, s * -5))
    for j in range(4): h.box(MIX[j], (0, 4.6 - 1.9 * j, -1.7 - .55 * j), (5.0, 2.7, .8), (16, 0, 0))
    for s in (-1, 1):
        h.box('penae', (s * 3.15, 3.0, 3.0), (.7, 2.3, 2.4)); h.box('olhoc', (s * 3.45, 3.0, 3.1), (.35, 1.35, 1.35)); h.box('pupila', (s * 3.62, 3.0, 3.15), (.3, .8, .8)); h.box('penaz', (s * 3.35, 4.1, 3.1), (1.2, .7, 2.9), (10, 0, s * -10)); h.box('brasa' if False else 'penug', (s * 2.9, 1.5, 3.7), (.9, 1.1, 2.2), (0, s * -8, 0))
        for i in range(3): h.box('penug', (s * (1.35 + .1 * i), 3.4 - .7 * i, 6.3), (.35, .35, 2.6), (6 + 5 * i, s * 5, 0))
    h.box('bico', (0, 2.6, 6.6), (2.9, 2.5, 3.0)); h.box('bico', (0, 2.6, 8.8), (2.3, 2.2, 2.8), (5, 0, 0)); h.box('bico', (0, 2.2, 10.9), (1.7, 1.8, 2.4), (13, 0, 0)); h.box('bico', (0, 1.5, 12.6), (1.1, 1.4, 2.0), (28, 0, 0)); h.box('bicoc', (0, 3.75, 7.9), (.9, .5, 4.6), (5, 0, 0)); h.box('bicoc', (0, 3.0, 11.2), (.7, .5, 2.2), (16, 0, 0))
    k.joint('Bico', 'Cabeca', (0, 23.6, 12)); q = Eixo(k, 'Bico', (0, 23.6, 12), rot(5)); q.box('bico', (0, -.3, 1.6), (2.2, 1.0, 4.4)); q.box('bico', (0, -.1, 4.4), (1.4, .8, 2.4), (-6, 0, 0)); q.box('bicoc', (0, .25, 2.6), (1.0, .3, 4.0))
    # Pernas com calção de penas, canela em anéis, três dedos e o de trás, todos com unha.
    for s in (1, -1):
        L = 'E' if s > 0 else 'D'; A, B = V(2.7, 11.0, -.6), V(2.9, 3.4, .6); k.joint('Perna_' + L, 'Corpo', (s * A[0], A[1], A[2])); p = Eixo(k, 'Perna_' + L, A, None, s)
        p.box('penap', (0, -.6, 0), (3.6, 4.2, 4.4), (-8, 0, 0)); p.box('penae', (.1, -2.9, .2), (2.7, 2.6, 3.2), (-8, 0, 4))
        for i in range(4): p.box(('penug', 'penap')[i % 2], ((i - 1.5) * .8, -3.4 - .3 * (i % 2), 1.4 - .5 * (i % 2)), (.9, 2.4, .6), (-14, 0, (i - 1.5) * -5))
        e, l = entre(k, 'Perna_' + L, A + V(.1, -3.4, .2), B, s, (0, 0, 1)); e.box('pataa', (0, 0, 0), (1.05, 1.05, l + .6))
        for i in range(4): e.box('bicoc', (0, .15, -l * .36 + i * l * .24), (1.25, 1.2, .45))
        k.joint('Pe_' + L, 'Perna_' + L, (s * B[0], B[1], B[2])); f = Eixo(k, 'Pe_' + L, V(B[0], 0, B[2]), None, s); f.box('pataa', (0, 2.0, -.1), (1.15, 3.2, 1.2), (6, 0, 0)); f.box('pataa', (0, .75, .1), (2.0, 1.2, 2.0))
        for g, n in ((-24, 3), (2, 3), (28, 3), (180, 2)):
            d = f.em((0, .55, 0), rot(0, g))
            for i in range(n): d.box('pataa', (0, .02 * i, 1.4 + 1.5 * i), (.95 - .1 * i, .8, 1.35)); d.box('bicoc', (0, .42, 1.4 + 1.5 * i), (.7, .3, .9))
            d.box('bico', (0, -.02, 1.3 + 1.5 * n), (.55, .6, 1.3), (12, 0, 0)); d.box('bico', (0, -.28, 2.2 + 1.5 * n), (.35, .4, .9), (34, 0, 0))
        asa(k, s)


PECAS = ('prop_abertura_corvo_01',)


def build(asset: str):
    k = Kit(asset); k.b.check_coplanar = False; corvo(k); return k.b


def cor(rows, nome):
    mat, num = nome.split('_')[0], int(nome.split('_')[1]); base = np.array(list(bytes.fromhex(aldeoes.PALETA[mat])), float); p = np.asarray(rows.model_position, float); e = np.asarray(rows.element_position, float); n = np.asarray(rows.element_normal, float); q = np.asarray(rows.normalized_position, float)
    if mat in ('olhoc', 'pupila'): return np.column_stack([np.tile(base, (len(p), 1)), np.full(len(p), 255)])
    v = .6 * ruido(p * .6, 1) + .4 * ruido(p * 1.6 + 9, 2); tom = np.select([v < .34, v < .5, v < .68], [-.2, -.06, .05], .16); b = np.minimum(q, 1 - q); b = np.where(np.abs(n) < .5, b, 1).min(1); cores = np.tile(base, (len(p), 1))
    if mat[:4] == 'pena' or mat == 'penug':
        # Barbas inclinadas para a ponta, beira clara e o brilho azul em manchas grandes, só no que olha para cima ou para fora.
        eixo = int(np.argmax(e.max(0) - e.min(0))); lado = (eixo + 1) % 3 if np.ptp(e[:, (eixo + 1) % 3]) > np.ptp(e[:, (eixo + 2) % 3]) else (eixo + 2) % 3
        tom += np.where(np.mod(e[:, eixo] * 1.1 + np.abs(e[:, lado]) * 1.3, 1) < .28, -.17, .03) + np.where(b < .1, .16, 0)
        azul = np.array([44, 66, 112.]); w = np.clip((ruido(p * .22, 7) - .42) * 2.4, 0, .55) * (.35 + .65 * np.clip(np.abs(n).max(1), 0, 1)); cores = cores * (1 - w[:, None]) + azul * w[:, None]
    else: tom = tom * .8 + np.where((b < .12) & (ruido(p, 5) > .4), .2, 0)
    tom += ((num * 7919) % 7 - 3) * .025
    return np.column_stack([np.clip((1 + tom[:, None]) * cores, 0, 255), np.full(len(p), 255)])


def paint(modelo, textura):
    from Tools.TexturePainter import TexturePainter
    t = TexturePainter.from_bbmodel(modelo)
    for e in t.all_elements(): e.paint_surface_arrays(lambda rows, nome=e.name: cor(rows, nome))
    t.save(textura, edge_dilation=1)
