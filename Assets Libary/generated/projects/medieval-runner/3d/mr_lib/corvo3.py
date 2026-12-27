"""Corvo da abertura (27/12/2026), simples: poucos blocos grandes, para ler de longe. Bico em +Z, a frente que o jogo usa.

As penas ficam na pintura e no recorte da ponta da asa e da cauda. A versão detalhada anterior está em corvo2.py.

64 unidades por metro (a cena usa escala 0,25 sobre o padrão da Forja). Pés em y=0. As asas são modeladas abertas; fechadas, cada
uma deita do seu lado do corpo, por fora, sem encostar na outra. Juntas: Corpo, Cabeca, Bico, Cauda, Asa_E/D, Ponta_E/D, Perna_E/D, Pe_E/D.
"""
from __future__ import annotations

import numpy as np

from mr_lib import aldeoes
from mr_lib.aldeoes import Kit
from mr_lib.credor3 import Eixo, V, rot
from mr_lib.pinta2 import ruido

aldeoes.PALETA.update(penap="1c1e26", penaz="272f42", penae="13151c", penar="34466a", bico="3b3a3f", bicoc="57555a", pataa="37322f", olhoc="d9a441", penug="2a2d37")


def asa(k, s):
    L = 'E' if s > 0 else 'D'; O, P = V(4.4, 15.5, 5.5), V(15.4, 15.5, 5.5)
    k.joint('Asa_' + L, 'Corpo', (s * O[0], O[1], O[2])); a = Eixo(k, 'Asa_' + L, O, None, s)
    a.box('penae', (5.4, .3, .4), (11.6, 2.4, 3.6)); a.box('penap', (5.6, -.2, -5.6), (11.4, 1.2, 9.6)); a.box('penaz', (5.6, .9, -2.4), (10.4, .9, 5.0), (5, 0, 0))
    k.joint('Ponta_' + L, 'Asa_' + L, (s * P[0], P[1], P[2])); b = Eixo(k, 'Ponta_' + L, P, None, s)
    b.box('penae', (3.4, .3, .1), (8.2, 2.0, 3.0), (0, 8, 0)); b.box('penap', (2.4, -.15, -5.0), (5.8, 1.1, 9.4), (0, -8, 0))
    for i, (g, l) in enumerate(((-24, 13.6), (-42, 14.6), (-60, 13.4))):      # recorte da ponta: três dedos de pena
        e = b.em((4.0 + 1.3 * i, .1 + .12 * i, .1 - .3 * i), rot(0, g)); e.box(('penap', 'penae', 'penap')[i], (0, 0, -l / 2), (2.7, .8, l))


def corvo(k):
    k.joint('Corpo', 'root', (0, 11.5, 0)); c = Eixo(k, 'Corpo', (0, 15, 0), rot(-24))
    c.box('penap', (0, 0, -.6), (8.6, 8.8, 14.0)); c.box('penae', (0, -.7, 4.8), (9.6, 9.0, 7.4)); c.box('penap', (0, .7, -8.8), (5.8, 5.4, 5.6)); c.box('penaz', (0, 4.6, -.4), (6.4, 1.2, 11.6))
    k.joint('Cauda', 'Corpo', tuple(c.ponto((0, 1, -9)))); t = c.em((0, 1, -9), rot(9)); t.g = 'Cauda'
    t.box('penae', (0, 0, -6.6), (3.0, .9, 14.2))
    for s in (-1, 1): t.box('penap', (s * 2.0, -.25, -5.6), (2.8, .8, 11.4), (0, s * -8, 0))
    H = V(0, 22.4, 7.4); k.joint('Cabeca', 'Corpo', tuple(H)); h = Eixo(k, 'Cabeca', H, None)
    h.box('penae', (0, -2.0, -.8), (6.8, 7.0, 6.4), (-24, 0, 0)); h.box('penap', (0, 2.8, 1.6), (6.6, 6.0, 7.2)); h.box('penaz', (0, 5.9, .9), (4.4, 1.0, 5.2), (6, 0, 0)); h.box('penug', (0, -1.6, 4.2), (4.0, 5.4, 1.8), (-22, 0, 0))
    for s in (-1, 1): h.box('olhoc', (s * 3.35, 3.4, 3.0), (.5, 1.7, 1.7)); h.box('pupila', (s * 3.55, 3.4, 3.2), (.4, .9, .9))
    h.box('bico', (0, 2.7, 7.6), (2.9, 2.6, 5.4), (4, 0, 0)); h.box('bico', (0, 1.8, 11.4), (1.8, 2.0, 3.6), (20, 0, 0))
    k.joint('Bico', 'Cabeca', (0, 23.6, 12)); Eixo(k, 'Bico', (0, 23.6, 12), rot(5)).box('bicoc', (0, -.3, 2.6), (2.0, 1.0, 6.0))
    for s in (1, -1):
        L = 'E' if s > 0 else 'D'; A, B = V(2.7, 11.0, -.6), V(2.9, 3.4, .6); k.joint('Perna_' + L, 'Corpo', (s * A[0], A[1], A[2])); p = Eixo(k, 'Perna_' + L, A, None, s)
        p.box('penap', (0, -1.6, .1), (3.6, 5.2, 4.2), (-8, 0, 0)); p.box('pataa', (.15, -6.2, .9), (1.3, 5.8, 1.3))
        k.joint('Pe_' + L, 'Perna_' + L, (s * B[0], B[1], B[2])); f = Eixo(k, 'Pe_' + L, V(B[0], 0, B[2]), None, s); f.box('pataa', (0, 1.2, 0), (1.9, 2.2, 1.9))
        for g, n in ((-24, 5.4), (24, 5.4), (180, 3.8)): f.em((0, .5, 0), rot(0, g)).box('pataa', (0, .02 * g / 24, n / 2 + .4), (1.1, .9, n))
        asa(k, s)


PECAS = ('prop_abertura_corvo_01',)


def build(asset: str):
    k = Kit(asset); k.b.check_coplanar = False; corvo(k); return k.b


def cor(rows, nome):
    mat, num = nome.split('_')[0], int(nome.split('_')[1]); base = np.array(list(bytes.fromhex(aldeoes.PALETA[mat])), float); p = np.asarray(rows.model_position, float); e = np.asarray(rows.element_position, float); n = np.asarray(rows.element_normal, float); q = np.asarray(rows.normalized_position, float)
    if mat in ('olhoc', 'pupila'): return np.column_stack([np.tile(base, (len(p), 1)), np.full(len(p), 255)])
    v = .6 * ruido(p * .6, 1) + .4 * ruido(p * 1.6 + 9, 2); tom = np.select([v < .34, v < .5, v < .68], [-.2, -.06, .05], .16); b = np.minimum(q, 1 - q); b = np.where(np.abs(n) < .5, b, 1).min(1); cores = np.tile(base, (len(p), 1))
    if mat[:4] == 'pena' or mat == 'penug':
        # Fileiras de pena inclinadas para a ponta, largas para ler de longe, beira clara e o brilho azul em manchas grandes, só no que olha para cima ou para fora.
        eixo = int(np.argmax(e.max(0) - e.min(0))); lado = (eixo + 1) % 3 if np.ptp(e[:, (eixo + 1) % 3]) > np.ptp(e[:, (eixo + 2) % 3]) else (eixo + 2) % 3
        tom += np.where(np.mod(e[:, eixo] * .42 + np.abs(e[:, lado]) * .5, 1) < .26, -.2, .03) + np.where(b < .1, .16, 0)
        azul = np.array([34, 46, 74.]); w = np.clip((ruido(p * .22, 7) - .42) * 2.4, 0, .4) * (.35 + .65 * np.clip(np.abs(n).max(1), 0, 1)); cores = cores * (1 - w[:, None]) + azul * w[:, None]
    else: tom = tom * .8 + np.where((b < .12) & (ruido(p, 5) > .4), .2, 0)
    tom += ((num * 7919) % 7 - 3) * .025
    return np.column_stack([np.clip((1 + tom[:, None]) * cores, 0, 255), np.full(len(p), 255)])


def paint(modelo, textura):
    from Tools.TexturePainter import TexturePainter
    t = TexturePainter.from_bbmodel(modelo)
    for e in t.all_elements(): e.paint_surface_arrays(lambda rows, nome=e.name: cor(rows, nome))
    t.save(textura, edge_dilation=1)
