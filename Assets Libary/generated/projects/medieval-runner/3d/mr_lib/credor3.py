"""O Credor, terceira versão (27/12/2026): um dragão só, inteiro, em blocos, na linguagem do Guerreiro.

Volume em caixas grandes e, por cima, placas e escamas em blocos de vários tamanhos. Cada parte do corpo é uma função
(cabeca, pescoco, tronco, pata_da_frente, pata_de_tras, asa, cauda, divida). DETALHE em 0 tira a camada miúda e serve de
base para uma versão leve. 16 unidades por metro, frente em +Z, chão em y=0. Lado E é o de x positivo.
"""
from __future__ import annotations

from math import asin, atan2, cos, degrees, hypot, pi, radians, sin
import random

import numpy as np

from lib import MeshDraft
from mr_lib import aldeoes
from mr_lib.aldeoes import Kit
from mr_lib.pinta2 import ruido

DETALHE = 1
aldeoes.PALETA.update(couro="35271f", esca="54392b", escb="412c23", escc="74503a", escd="2b1e19", barriga="9a7852", barrigae="7c5c3e", chifre="b59f7c", chifree="66523c", dente="ddceaa", garra="211a17",
                      gengiva="6e241c", lingua="93392f", membrana="6a3024", membranae="4f241d", brasa="ff8a2a", irisf="f0a828", irise="b0521a", pupila="0c0806", palpa="634230", cicatriz="a0684e", lacre="8e1f1a", cobre="8a5a34")
DORSO, FLANCO, BAIXO = ('escd', 'escb', 'escd', 'escb', 'esca'), ('esca', 'escb', 'esca', 'escc', 'esca', 'escb'), ('escc', 'esca', 'escc', 'esca')
V = lambda *p: np.array(p, float)


def rot(x=0, y=0, z=0):
    a, b, c = radians(x), radians(y), radians(z)
    X = np.array([[1, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)]]); Y = np.array([[cos(b), 0, sin(b)], [0, 1, 0], [-sin(b), 0, cos(b)]]); Z = np.array([[cos(c), -sin(c), 0], [sin(c), cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X


def graus(m):
    b = asin(max(-1, min(1, -m[2, 0])))
    if abs(m[2, 0]) > .99999: return (0.0, degrees(b), degrees(atan2(-m[0, 1], m[1, 1])))
    return (degrees(atan2(m[2, 1], m[2, 2])), degrees(b), degrees(atan2(m[1, 0], m[0, 0])))


class Eixo:
    """Eixos de um pedaço do corpo: x para o lado, y para fora do dorso, z para a cabeça. s=-1 desenha o lado direito espelhado."""
    def __init__(self, k, g, o, R=None, s=1): self.k, self.g, self.o, self.R, self.s = k, g, V(*o), np.eye(3) if R is None else R, s
    def em(self, p, R=None, g=None): return Eixo(self.k, g or self.g, self.o + self.R @ V(*p), self.R @ (np.eye(3) if R is None else R), self.s)
    def ponto(self, p):
        q = self.o + self.R @ V(*p); return (self.s * q[0], q[1], q[2])
    def box(self, mat, p, tam, r=(0, 0, 0)):
        m = self.R @ rot(*r)
        if self.s < 0: E = np.diag([-1, 1, 1]); m = E @ m @ E
        # Milésimos de desvio, únicos por bloco: nenhuma face fica no mesmo plano da vizinha (a conferência geral, par a par, não dá conta de milhares de blocos).
        i = self.k.n; f = [((i * a) % 997) * .00006 for a in (37, 101, 211)]
        self.k.box(mat, self.g, tuple(a + b for a, b in zip(self.ponto(p), f)), tuple(a + b * .7 for a, b in zip(tam, f[::-1])), graus(m))
    def junta(self, nome, pai, p=(0, 0, 0)): self.k.joint(nome, pai, self.ponto(p)); return self.em(p, g=nome)


def entre(k, g, a, b, s=1, cima=(0, 1, 0)):
    """Eixo no meio de a e b, com z de a para b. Devolve o eixo e o comprimento."""
    a, b = V(*a), V(*b); d = b - a; L = np.linalg.norm(d); z = d / L; x = np.cross(V(*cima), z); x /= np.linalg.norm(x); y = np.cross(z, x)
    return Eixo(k, g, (a + b) / 2, np.column_stack([x, y, z]), s), L


def fileiras(e, r, larg, comp, sw, sl, mats, esp=1.3, solta=9, pula=0.0):
    """Escamas em blocos sobre um plano (normal y), como telhas: a beira de trás levanta e cobre a fileira seguinte."""
    if not DETALHE: return
    nz, nx = max(1, round(comp / (sl * .72))), max(1, round(larg / sw)); pz, px = comp / nz, larg / nx
    for j in range(nz):
        for i in range(nx + j % 2):
            x = (i + .5 - (j % 2) * .5) * px - larg / 2; w = px * r.uniform(.84, 1.02)
            if j % 2 and i in (0, nx): x += (px * .25 if i == 0 else -px * .25); w *= .55
            if r.random() < pula: continue
            t, L = esp * r.uniform(.8, 1.35), pz * r.uniform(1.18, 1.5); m = r.choice(mats)
            e.box(m, (x, t * .25 + r.uniform(0, .25), comp / 2 - (j + .5) * pz), (w, t, L), (solta + r.uniform(-2, 3), r.uniform(-3, 3), r.uniform(-3, 3)))
            if w > 3.4 and r.random() < .4: e.box(r.choice(mats), (x + r.uniform(-.5, .5), t * .8, comp / 2 - (j + .5) * pz - L * .16), (w * .5, t * .7, L * .5), (solta + 3, r.uniform(-4, 4), 0))


def gomo(e, r, W, H, L, ventre=True, sw=5.0, sl=5.5, esp=1.5, nucleo='couro'):
    """Um pedaço do corpo em seção de oito lados: três caixas por dentro e placas nas oito faces."""
    e.box(nucleo, (0, 0, 0), (W, H * .56, L)); e.box(nucleo, (0, 0, 0), (W * .6, H, L * .98)); e.box(nucleo, (0, 0, 0), (W * .82, H * .8, L * .96))
    fileiras(e.em((0, H * .5, 0)), r, W * .56, L, sw, sl, DORSO, esp)
    for s in (-1, 1):
        q = V(s * W * .4, H * .39, 0); a = -s * degrees(atan2(W * .2, H * .22) - 0) * .5 - s * 22
        fileiras(e.em(q, rot(0, 0, a)), r, hypot(W * .2, H * .22) * 1.15, L, sw * .85, sl * .95, DORSO + FLANCO, esp)
        fileiras(e.em((s * W * .5, 0, 0), rot(0, 0, -s * 90)), r, H * .56, L, sw * .9, sl, FLANCO, esp)
        fileiras(e.em((s * W * .4, -H * .39, 0), rot(0, 0, -s * 180 - a)), r, hypot(W * .2, H * .22) * 1.1, L, sw * .7, sl * .8, BAIXO, esp * .8)
    if ventre:      # tiras largas da barriga, uma por cima da outra
        n = max(2, round(L / 4.4))
        for i in range(n):
            z = L / 2 - (i + .5) * L / n; w = W * .6 * r.uniform(.96, 1.04)
            e.box('barriga' if i % 2 else 'barrigae', (0, -H * .5 - .35, z), (w, 1.9, L / n * 1.28), (-7, 0, 0)); e.box('barrigae', (0, -H * .5 - 1.2, z + .3), (w * .5, 1.0, L / n * .7), (-7, 0, 0))
            for s in (-1, 1): e.box('barriga', (s * w * .47, -H * .5 + .3, z), (w * .2, 1.6, L / n * 1.1), (-7, 0, s * 24))


def espinho(e, mat, p, base, L, r=(0, 0, 0), curva=0, n=4, ponta=.22, fino=.8):
    """Chifre, garra ou espinho em segmentos que afinam. Cresce em +z do eixo; curva em graus por segmento, em torno de x."""
    a = e.em(p, rot(*r)); l = L / n
    for i in range(n):
        t = base * (1 - (1 - ponta) * i / (n - .6)); m = mat[min(i * len(mat) // n, len(mat) - 1)] if isinstance(mat, tuple) else mat
        a.box(m, (0, 0, l * .5), (t, t * fino, l * 1.16), (0, 0, 0))
        if DETALHE and t > 1.6: a.box('chifree' if m == 'chifre' else m, (0, 0, l * .08), (t * 1.12, t * fino * 1.12, l * .26))
        a = a.em((0, 0, l), rot(curva, 0, 0))


# ---------------------------------------------------------------- cabeça
OLHO, MIRA = V(10.6, 3.6, 5.6), 58          # centro do olho no eixo da cabeça e para que lado ele olha


def cabeca(k, pai, o, incl):
    r = random.Random(27); k.joint('Cabeca', pai, o); c = Eixo(k, 'Cabeca', o, rot(incl))
    # Crânio quadrado, focinho largo e nariz em bloco.
    c.box('couro', (0, 1.5, 2.5), (20, 14, 17)); c.box('couro', (0, 2.5, 0), (24, 9.5, 11)); c.box('couro', (0, 6.8, 2), (15, 7, 15))
    c.box('couro', (0, -.2, 17), (17, 9.5, 17)); c.box('couro', (0, 3.6, 15), (11, 6, 17)); c.box('esca', (0, .8, 27), (16.4, 8.8, 6.4)); c.box('escb', (0, 4.9, 26), (12.6, 3, 7.4), (6, 0, 0))
    # Testa em três lombadas e placas que descem pelo focinho.
    for i, (y, z, w, h, l, a) in enumerate(((11.0, -2.5, 12.5, 3.0, 8, -6), (10.6, 3.6, 10.5, 2.8, 7, 9), (9.0, 9.2, 9.2, 2.6, 6.4, 20), (7.3, 14.4, 8.6, 2.3, 6, 12), (6.6, 19.2, 7.8, 2.1, 5.6, 6), (6.6, 23.6, 6.8, 2.0, 5, 3))):
        c.box(DORSO[i % 2], (0, y, z), (w, h, l), (a, 0, 0)); c.box('escb' if i % 2 else 'esca', (0, y + h * .5, z - .4), (w * .5, 1.3, l * .62), (a, 0, 0))
        for s in (-1, 1): c.box(FLANCO[i], (s * w * .58, y - 1.5, z + .3), (w * .34, h * .9, l * .9), (a, s * 5, -s * 30))
    espinho(c, 'chifree', (0, 8, 26.2), 3.0, 5.2, (-62, 0, 0), -10, 3)
    for s in (1, -1):
        e = Eixo(k, 'Cabeca', V(*o) * V(s, 1, 1), rot(incl), s); L = 'E' if s > 0 else 'D'
        # Lado do focinho, em placas encostadas; lábio de cima em blocos.
        fileiras(e.em((8.6, 1.4, 17.5), rot(0, 0, -90)), r, 6.6, 15, 3.0, 3.8, FLANCO, 1.1); fileiras(e.em((6.6, 5.2, 17), rot(0, 0, -46)), r, 4.6, 15, 2.6, 3.4, DORSO + FLANCO, 1.0)
        for i in range(8): e.box('escb' if i % 2 else 'esca', (8.7 - .05 * i, -3.6 + .35 * (i % 3 == 1), 9.4 + 2.75 * i), (1.9, 2.5 + .5 * (i % 2), 2.9), (0, 0, 6))
        e.box('gengiva', (7.7, -4.9, 18), (1.3, 1.5, 20))
        # Dentes de cima, de tamanhos diferentes; a presa sai para fora.
        for i, (z, l, t) in enumerate(((29.2, 3.4, 1.5), (26.6, 6.6, 2.4), (23.8, 2.6, 1.3), (21.4, 4.0, 1.7), (18.8, 2.4, 1.3), (16.4, 3.5, 1.6), (13.9, 2.2, 1.2), (11.6, 2.9, 1.4))):
            espinho(e, 'dente', (8.0 + (.5 if i == 1 else 0), -4.6, z), t, l, (90, 0, 0), 5, 3 if l > 3 else 2, .3, .9); e.box('gengiva', (8.1, -4.7, z), (t * 1.2, 1.3, t * 1.3))
        espinho(e, 'dente', (3.0, -4.2, 30.4), 1.5, 3.4, (90, 0, 0), 4, 3, .3); espinho(e, 'dente', (.9, -4.2, 30.6), 1.1, 2.0, (90, 0, 0), 4, 2, .4)
        for x in (1.8, 5.2): e.box('escb', (x, -3.0, 30.4), (3.2, 2.2, 1.4), (-8, 6, 0))
        e.box('gengiva', (3.4, -4.3, 29.6), (7, 1.0, 1.4))
        # Narina funda com aba, e respiro atrás.
        e.box('pupila', (5.0, 2.7, 30.0), (3.1, 2.2, 1.0), (0, 18, 0)); e.box('escb', (5.0, 4.3, 30.0), (4.6, 1.5, 2.4), (14, 18, -8)); e.box('esca', (7.5, 2.4, 29.4), (1.5, 3.8, 2.6), (0, 18, 0)); e.box('esca', (2.7, 2.6, 30.2), (1.3, 3.4, 2.0)); e.box('escc', (5.0, .9, 30.2), (4.4, 1.2, 1.8), (-8, 14, 0))
        # Órbita quadrada: arcada pesada, malar, cantos. O olho é um prisma de oito lados e as pálpebras giram em volta dele.
        o_ = e.em(OLHO, rot(0, MIRA, 0))
        o_.box('pupila', (0, 0, -3.4), (8.4, 8.4, 2.4)); o_.box('escd', (0, 7.0, .8), (12.4, 3.6, 5.6), (13, 0, -9)); o_.box('escb', (.4, 9.2, -.6), (10.4, 2.4, 5.0), (15, 0, -10)); o_.box('esca', (-1.4, 5.3, 2.9), (9.4, 1.7, 2.6), (10, 0, -11))
        o_.box('esca', (0, -6.4, .3), (11, 2.8, 4.6), (-10, 0, 4)); o_.box('escc', (.6, -8.4, -.4), (9, 2.4, 4.4), (-14, 0, 6)); o_.box('escb', (5.9, -.4, -.8), (2.6, 11.4, 4.6), (0, 10, 0)); o_.box('escb', (-5.9, .2, -.6), (2.6, 10.6, 4.4), (0, -10, 0))
        for i in range(4): espinho(o_, 'chifree', (-4.2 + 3 * i, 9.2 - .5 * i, 0), 1.9, 4.6 - .5 * i, (-58, 0, 0), -9, 3)
        for a, h in ((0, 5.4), (45, 4.1)): o_.box('irisf', (0, 0, 0), (6.9 - .004 * a, h, h), (a, 0, 0))     # o girado fica atrás da pupila, sem partir ela ao meio
        o_.box('irise', (0, 0, 2.6), (4.2, 4.6, .9)); o_.box('brasa', (0, 0, 2.85), (2.6, 4.3, .8)); o_.box('pupila', (0, 0, 3.15), (.95, 4.7, .7))
        for nome, lado, angs in (('Palpebra_' + L, 1, (56, 86, 116)), ('PalpebraB_' + L, -1, (62, 92))):
            p = o_.junta(nome, 'Cabeca')
            for i, a in enumerate(angs):
                q = p.em((0, 0, 0), rot(-lado * a)); q.box('palpa' if i else 'escc', (0, 0, 4.05), (8.0 - .25 * i, 2.7, 1.1))
                if i < 2:
                    for x in (-2.7, 0, 2.7): q.box('escb' if i else 'esca', (x, lado * .25, 4.65), (2.3, 1.7, .7), (0, 0, 4 * x))
        # Bochecha, osso do maxilar e leque de espinhos atrás dele.
        e.box('esca', (11.6, -2.8, 2.0), (4.4, 7.6, 9.6), (0, -5, 6)); e.box('escb', (13.2, -2.0, .4), (2.2, 5.4, 6.4), (0, -7, 6)); fileiras(e.em((12.9, 2.6, -3.6), rot(0, 0, -80)), r, 9, 6, 2.8, 3.2, FLANCO, 1.1)
        for i, (y, l, t) in enumerate(((6.0, 9, 3.0), (1.6, 11.5, 3.4), (-2.8, 9.5, 3.0), (-6.6, 6.5, 2.4))): espinho(e, ('chifree', 'chifree', 'chifre'), (11.2, y, -4.4), t, l, (6 - 9 * i + 14, 180 - 34, 0), -6, 4)
        # Chifres grandes: sobem, vão para trás e a ponta volta para cima.
        a = e.em((6.8, 10.0, -3.6), rot(-34, 180 - 20, 0)); a.box('escd', (0, 0, .4), (7.0, 6.8, 3.4)); a.box('escb', (0, 0, 2.2), (6.2, 6.0, 2.2))
        for i in range(9):
            t = 5.4 * (1 - .088 * i); a.box('chifree' if i < 3 or i == 5 else 'chifre', (0, 0, 2.0), (t, t * .92, 4.6)); a.box('chifree', (0, 0, .5), (t * 1.16, t * 1.06, 1.3)); a.box('chifre', (0, t * .45, 2.4), (t * .4, .8, 2.6)); a = a.em((0, 0, 3.7), rot(9 if i < 4 else -11, 2.5, 0))
        espinho(e, ('chifree', 'chifre'), (9.6, 9.0, -1.8), 2.8, 9, (-26, 180 - 48, 0), -7, 4)
    c.box('gengiva', (0, -4.2, 17), (14, 1.4, 22)); c.box('couro', (0, 1, -6.4), (18, 13, 5))
    # Cicatriz sobre o focinho, do lado esquerdo.
    for i in range(4): c.box('cicatriz', (2.2 + 1.5 * i, 7.9 - 1.0 * i, 17.6 - 1.7 * i), (2.4, .9, 1.0), (0, 48, -26))
    # Mandíbula forte, mais larga atrás, com barbela em placas.
    m = c.em((0, -4.4, 0)); k.joint('Mandibula', 'Cabeca', m.ponto((0, 0, 0))); m.g = 'Mandibula'; m = m.em((0, 0, 0), rot(15))
    m.box('couro', (0, -3.4, 5), (19, 5.6, 14)); m.box('couro', (0, -3.2, 17), (12.6, 4.8, 17)); m.box('esca', (0, -3.0, 25.6), (11.4, 5.0, 5.0)); m.box('escb', (0, -1.6, 27.8), (8.4, 2.6, 2.0), (-14, 0, 0)); m.box('escb', (0, -5.8, 24.6), (9, 3.4, 5.4), (-12, 0, 0)); m.box('gengiva', (0, -.7, 15), (11.0, 1.1, 21))
    for i, (z, w, y) in enumerate(((5, 5.2, .5), (10, 5.0, .9), (15, 4.6, 1.0), (19.6, 3.8, .8), (23, 2.6, 1.2))): m.box('lingua', (0, y, z), (w, 1.7, 5.6), (-5 + 3 * i, 0, 0)); m.box('gengiva', (0, y + .75, z), (.7, .6, 5.0), (-5 + 3 * i, 0, 0))
    for i in range(6): m.box('barriga' if i % 2 else 'barrigae', (0, -6.3 + .22 * i, 1.5 + 4.1 * i), (12.5 - .8 * i, 1.7, 5.2), (-8, 0, 0))
    for i, l in enumerate((4.5, 6.0, 4.0)): espinho(m, 'chifree', (0, -7.2, 24 - 5.2 * i), 2.2, l, (118, 0, 0), 9, 3)
    for s in (-1, 1):
        for i in range(8): m.box('esca' if i % 2 else 'escb', (s * (8.9 - .44 * i if i < 6 else 6.3), -2.6 + .3 * (i % 2), 1 + 3.3 * i), (2.3, 4.4 - .15 * i, 3.6), (0, s * -4, s * -5))
        for i in range(5): m.box('escc', (s * (8.0 - .6 * i), -5.2, 2.4 + 4.6 * i), (2.6, 2.6, 4.2), (0, 0, s * 32))
        m.box('gengiva', (s * 5.4, -.4, 17), (1.3, 1.4, 19))
        for i, (z, l, t) in enumerate(((26.8, 3.2, 1.5), (24.2, 5.4, 2.1), (21.6, 2.4, 1.2), (19.2, 3.4, 1.5), (16.8, 2.2, 1.2), (14.4, 3.0, 1.4), (12.0, 2.0, 1.1))): espinho(m, 'dente', (s * 5.5, -.4, z), t, l, (-90, 0, 0), -5, 3 if l > 3 else 2, .3, .9)
        espinho(m, 'dente', (s * 2.4, -.2, 27.0), 1.4, 3.0, (-90, 0, 0), 0, 2, .3); espinho(m, ('chifree', 'chifre'), (s * 10, -4.6, -.6), 3.0, 8.5, (18, 180 - s * 24, 0), -8, 4)


# ---------------------------------------------------------------- corpo
def crista(e, r, L, alt, n):
    """Placas do dorso: lâminas largas em três blocos, inclinadas para a cauda."""
    for i in range(n):
        z = L / 2 - (i + .5) * L / n; a = alt * (1 - .1 * (i % 2)); q = e.em((0, 0, z), rot(-28))
        q.box('escd', (0, .6, 0), (4.4, 2.6, L / n * .86)); q.box('chifree', (0, a * .34, 0), (2.7, a * .6, L / n * .66)); q.box('chifree', (0, a * .68, -.7), (1.9, a * .4, L / n * .44)); q.box('chifre', (0, a * .94, -1.3), (1.2, a * .3, L / n * .24))


def pescoco(k):
    """Curto e grosso: sai do peito quase da largura dele e chega à cabeça da largura do crânio."""
    r = random.Random(3); P = [V(0, 47, 25), V(0, 55, 34.5), V(0, 62.5, 42.5)]; pai = 'Peito'
    for i, (W, H) in enumerate(((29, 29), (24.5, 24.5))):
        pai_, nome = pai, f'Pescoco_{i + 1}'; k.joint(nome, pai_, tuple(P[i])); e, L = entre(k, nome, P[i], P[i + 1]); gomo(e, r, W, H, L + 5.5, sw=4.6, sl=4.8); crista(e.em((0, H * .5, 0)), r, L + 1, 8.5 - i, 2); pai = nome
        for s in (-1, 1):
            for j in range(2): espinho(e, ('chifree', 'chifre'), (s * W * .45, H * .3, 3.4 - 5.6 * j), 2.6, 7 - j, (-12, 180 - s * 38, 0), -7, 3)
    return P[2]


def tronco(k):
    r = random.Random(6); k.joint('Corpo', 'root', (0, 38, -6)); k.joint('Peito', 'Corpo', (0, 40, 6))
    e, L = entre(k, 'Peito', (0, 40, 4), (0, 44.5, 27)); gomo(e, r, 42, 38, L + 3, sw=6.2, sl=6.4, esp=1.9); crista(e.em((0, 19, 0)), r, L, 11, 3)
    # Quilha do peito em placas largas, com a costela marcada dos lados.
    for i, (y, z, w, h) in enumerate(((50, 28.5, 22, 7), (43.5, 30.6, 25, 8), (36.6, 30.0, 24, 8), (30, 27.4, 21, 7.4), (24.4, 23.0, 17, 6))):
        a = Eixo(k, 'Peito', (0, y, z), rot(-34 + 19 * i)); a.box('barriga' if i % 2 else 'barrigae', (0, 0, 0), (w, h * 1.12, 3.4)); a.box('barrigae' if i % 2 else 'barriga', (0, .4, 1.6), (w * .46, h * .7, 1.8))
        for s in (-1, 1): a.box('barriga', (s * w * .52, 0, -1.2), (w * .24, h, 3.0), (0, s * 32, 0)); a.box('escc', (s * w * .7, .5, -3.2), (w * .22, h * .95, 3.4), (0, s * 50, 0))
    e, L = entre(k, 'Corpo', (0, 38.5, -20), (0, 40, 5)); gomo(e, r, 35, 32, L + 2, sw=5.8, sl=6.0, esp=1.7); crista(e.em((0, 16, 0)), r, L, 10, 3)
    for s in (-1, 1):
        for i in range(4): e.box(('escb', 'escd')[i % 2], (s * 17.9, 1.5 - .5 * i, 9 - 6 * i), (2.6, 17 - i, 3.0), (10, 0, s * 6))
    e, L = entre(k, 'Corpo', (0, 34, -40), (0, 37.5, -20)); gomo(e, r, 37, 32, L + 3, sw=5.6, sl=5.8, esp=1.7); crista(e.em((0, 16, 0)), r, L, 9, 2)
    for x, y, z in ((14, 52, 12), (15.5, 49.5, 14.5), (17, 47, 17)): Eixo(k, 'Peito', (x, y + 3.4, z)).box('cicatriz', (0, 0, 0), (3.4, 1.2, 1.2), (0, 40, -44))


def garras(e, pai, nome, r, dedos, w):
    for i, (x, z, g, l) in enumerate(dedos):
        a = Eixo(e.k, pai, e.o + V(x, 0, z), rot(0, g), e.s); j = a.junta(f'{nome}_{i + 1}_1', pai); j.box('couro', (0, 0, l * .45), (w, w * .92, l), (6, 0, 0)); j.box('escb', (0, w * .5, l * .3), (w * .95, 1.5, l * .56), (10, 0, 0)); j.box('esca', (0, w * .45, l * .74), (w * .84, 1.4, l * .5), (13, 0, 0)); j.box('barrigae', (0, -w * .46, l * .5), (w * .8, 1.0, l * .8))
        for s in (-1, 1): j.box('esca', (s * w * .5, .3, l * .45), (1.0, w * .6, l * .7))
        q = j.em((0, -.7, l)).junta(f'{nome}_{i + 1}_2', f'{nome}_{i + 1}_1'); q.box('escd', (0, .5, 0), (w * 1.12, w, w * .9)); q.box('couro', (0, -.4, l * .3), (w * .86, w * .74, l * .7), (10, 0, 0)); q.box('escb', (0, w * .36, l * .34), (w * .8, 1.3, l * .5), (16, 0, 0))
        espinho(q, 'garra', (0, -.2, l * .52), w * .82, 9.5 * w / 5, (8, 0, 0), 11, 5, .2, .95); q.box('escd', (0, .7, l * .56), (w * .98, w * .7, 1.8), (10, 0, 0))


def pata_da_frente(k, s):
    r = random.Random(41); L = 'E' if s > 0 else 'D'; O, C, P = V(20, 41, 18), V(27.5, 24.5, 9), V(25.5, 8.5, 19); n = lambda j: f'{j}_{L}'
    k.joint(n('Ombro'), 'Peito', (s * O[0], O[1], O[2])); e, l = entre(k, n('Ombro'), O, C, s, (0, 0, 1)); gomo(e, r, 14.5, 17.5, l + 7, False, 4.4, 4.8, 1.5)
    a = Eixo(k, n('Ombro'), O, rot(0, 0, -16), s)      # ombreira em lâminas, como a do Guerreiro
    for i in range(3): a.box(('escd', 'escb', 'esca')[i], (4.0 + 1.5 * i, 7.5 - 4.6 * i, 0), (13 - i, 4.4, 20 - 2.2 * i), (0, 0, -14 - 16 * i)); a.box('chifree', (9.4 + 1.2 * i, 5.0 - 5.0 * i, 0), (1.5, 1.6, 18 - 2 * i), (0, 0, -14 - 16 * i)); espinho(a, ('chifree', 'chifre'), (7.5 + 1.4 * i, 9.2 - 4.4 * i, -4), 2.6, 7, (-40, 180 - 40, 0), -7, 3)
    k.joint(n('Cotovelo'), n('Ombro'), (s * C[0], C[1], C[2])); e, l = entre(k, n('Cotovelo'), C, P, s, (0, 0, 1)); gomo(e, r, 11.5, 12.5, l + 5, False, 3.8, 4.4, 1.3); q = Eixo(k, n('Cotovelo'), C, None, s); q.box('escd', (.4, 0, -4), (9, 9, 5), (20, 0, 0)); espinho(q, ('chifree', 'chifre'), (.5, .5, -5.6), 4.2, 9, (-24, 180, 0), -8, 4)
    for i in range(3): e.box('escb', (0, 5.8 - .2 * i, 6 - 6 * i), (8.4, 2.4, 6.2), (9, 0, 0))
    k.joint(n('Pulso'), n('Cotovelo'), (s * P[0], P[1], P[2])); q = Eixo(k, n('Pulso'), P, None, s); q.box('couro', (0, -2.4, 2.5), (16.5, 9, 13)); q.box('couro', (0, .8, 0), (12.5, 9, 10)); q.box('barrigae', (0, -7.2, 3), (14.6, 1.8, 12)); fileiras(q.em((0, 3.4, 3.5), rot(20)), r, 14.5, 12, 3.9, 4.2, DORSO + FLANCO, 1.4)
    for t in (-1, 1): fileiras(q.em((t * 8.2, -2.6, 2.6), rot(0, 0, -t * 90)), r, 7.5, 12, 3.4, 4, FLANCO, 1.1)
    garras(q.em((0, -4.0, 0)), n('Pulso'), n('Dedo'), r, ((-6.3, 8.6, -20, 7.4), (-.2, 10, -1, 8.6), (6.0, 8.8, 19, 7.6)), 5.0)
    b = q.em((-5.5, -3.8, -4.5), rot(0, 180 + 26)).junta(n('Esporao'), n('Pulso')); b.box('couro', (0, 0, 2), (4.6, 4.6, 6)); b.box('escb', (0, 2.2, 2), (4.2, 1.3, 5), (8, 0, 0)); espinho(b, 'garra', (0, -.2, 4.4), 3.8, 7, (8, 0, 0), 11, 4)


def pata_de_tras(k, s):
    r = random.Random(43); L = 'E' if s > 0 else 'D'; n = lambda j: f'{j}_{L}'; A, B, C, D = V(16, 35, -31), V(25, 21, -20), V(24, 11, -35), V(24, 6, -29)
    k.joint(n('Quadril'), 'Corpo', (s * A[0], A[1], A[2])); e, l = entre(k, n('Quadril'), A, B, s, (0, 0, 1)); gomo(e, r, 16, 22, l + 9, False, 4.6, 5, 1.6); q = Eixo(k, n('Quadril'), A, None, s)
    for i in range(3): q.box(('escd', 'escb', 'esca')[i], (5.5 + 1.6 * i, 5 - 6 * i, 1 + 2 * i), (6, 7.4, 20 - 3 * i), (8, 0, -18 - 8 * i))
    k.joint(n('Joelho'), n('Quadril'), (s * B[0], B[1], B[2])); e, l = entre(k, n('Joelho'), B, C, s, (0, 0, 1)); gomo(e, r, 11, 12, l + 5, False, 3.8, 4.2, 1.3); q = Eixo(k, n('Joelho'), B, None, s); q.box('escd', (.3, .5, 4), (10, 9, 5), (-14, 0, 0)); q.box('chifree', (.3, 1.4, 6.6), (5.4, 5, 2), (-14, 0, 0))
    k.joint(n('Tornozelo'), n('Joelho'), (s * C[0], C[1], C[2])); e, l = entre(k, n('Tornozelo'), C, D + V(0, 0, 3), s); e.box('couro', (0, 0, 0), (9, 8, l + 6)); q = Eixo(k, n('Tornozelo'), D, None, s); q.box('couro', (0, -2, 2), (14.5, 7, 12)); q.box('barrigae', (0, -5.3, 2), (13, 1.4, 11)); fileiras(q.em((0, 2, 2), rot(12)), r, 13, 12, 3.8, 4.2, DORSO + FLANCO, 1.3); espinho(Eixo(k, n('Tornozelo'), C, None, s), 'garra', (0, -1, -3), 3.6, 7, (14, 180, 0), 10, 4)
    garras(q.em((0, -2.6, 0)), n('Tornozelo'), n('DedoT'), r, ((-5.3, 7, -16, 5.8), (0, 8, 0, 6.6), (5.3, 7, 16, 5.8)), 4.4)


def laje(k, mat, g, q, esp, s):
    """Pedaço da membrana: quatro cantos no espaço, com espessura."""
    q = [V(*p) for p in q]; nrm = np.cross(q[2] - q[0], q[3] - q[1]); nrm = nrm / np.linalg.norm(nrm) * esp; o = sum(q) / 4; E = V(s, 1, 1); d = MeshDraft(closed=True); k.n += 1
    for i, p in enumerate(q): d.vertex(f'a{i}', tuple((p - o + nrm / 2) * E)); d.vertex(f'b{i}', tuple((p - o - nrm / 2) * E))
    for f, t in (('t1', 'a0 a1 a2'), ('t2', 'a0 a2 a3'), ('b1', 'b0 b2 b1'), ('b2', 'b0 b3 b2')): d.face(f, tuple(t.split()))
    for i in range(4): j = (i + 1) % 4; d.face(f's{i}', (f'a{i}', f'b{i}', f'b{j}', f'a{j}'))
    k.b.add_mesh(f'{mat}_{k.n:03d}', g, d, origin=tuple(o * E), allow_triangles=True)


def asa(k, s):
    """Meio aberta. Braço em blocos, dedos em segmentos e membrana em panos retos, com degrau, rasgo e remendo."""
    r = random.Random(17); L = 'E' if s > 0 else 'D'; n = lambda j: f'{j}_{L}'; O, C, M = V(13, 56, 9), V(35, 77, -3), V(55, 103, 5)
    k.joint(n('Asa'), 'Peito', (s * O[0], O[1], O[2])); e, l = entre(k, n('Asa'), O, C, s); gomo(e, r, 9.5, 11, l + 5, False, 3.6, 4.4, 1.2); q = Eixo(k, n('Asa'), O, None, s); q.box('escd', (1, 0, 0), (13, 11, 14), (0, 0, 40)); q.box('escb', (3, 4, 0), (10, 5, 11), (0, 0, 40))
    k.joint(n('Antebraco'), n('Asa'), (s * C[0], C[1], C[2])); e, l = entre(k, n('Antebraco'), C, M, s); gomo(e, r, 7, 8, l + 4, False, 3.2, 4.2, 1.0); q = Eixo(k, n('Antebraco'), C, None, s); q.box('escd', (0, 0, 0), (9.6, 9.6, 9.6), (20, 30, 0)); espinho(q, ('chifree', 'chifre'), (1, 0, -3), 3.8, 10, (-10, 160, 0), -7, 4)
    k.joint(n('MaoDaAsa'), n('Antebraco'), (s * M[0], M[1], M[2])); q = Eixo(k, n('MaoDaAsa'), M, None, s); q.box('escd', (0, 0, 0), (8.4, 8.4, 8.4), (30, 20, 20)); q.box('escb', (0, 3, 1), (5.6, 4, 6), (10, 0, 0)); espinho(q, 'garra', (0, 3, 1), 4.0, 14, (-66, 0, 0), 13, 5)
    PT = [V(111, 122, -16), V(117, 88, -25), V(103, 55, -30), V(77, 32, -30)]; g = n('MaoDaAsa')
    def dedo(i, t): return M + (PT[i] - M) * t + V(0, 11 * sin(pi * t), 5 * sin(pi * t)) * (1 - .2 * i)
    N = 7
    for i in range(4):
        for j in range(N):
            a, b = dedo(i, j / N), dedo(i, (j + 1) / N); e, l = entre(k, g, a, b, s); t = 3.9 * (1 - .74 * j / N); e.box('escb' if j % 2 else 'esca', (0, 0, 0), (t, t * 1.1, l * 1.1)); e.box('escd', (0, 0, -l * .5), (t * 1.35, t * 1.45, 1.7 + t * .3))
            if j % 2 == 0 and DETALHE: e.box('escc', (0, t * .55, .4), (t * .7, .9, l * .6), (7, 0, 0))
        e, l = entre(k, g, dedo(i, .96), dedo(i, 1), s); espinho(e, 'garra', (0, 0, l * .4), 1.8, 6, (0, 0, 0), 8, 3)
    # Panos entre os dedos: cinco faixas da mão para a beira, quatro de largura. A beira termina em degraus.
    furo = {(0, 3, 2), (2, 4, 1), (1, 4, 3), (3, 3, 2)}
    def panos(f, h, grupo, id_, nt, nu, t0=.03):
        for a in range(nt):
            for b in range(nu):
                if (id_, a, b) in furo: continue
                ta, tb = t0 + (1 - t0) * a / nt, t0 + (1 - t0) * (a + 1) / nt + .02; ua, ub = b / nu, (b + 1) / nu
                if a == nt - 1: tb -= .07 + .13 * sin(pi * (b + .5) / nu) + r.uniform(0, .05)
                p = lambda t, u: f(t) * (1 - u) + h(t) * u + V(0, 0, -7) * sin(pi * u) * t; m = 'membranae' if (a + b) % 3 == 0 or r.random() < .2 else 'membrana'; laje(k, m, grupo, (p(ta, ua), p(ta, ub), p(tb, ub), p(tb, ua)), .75 + .5 * ((a + b) % 2), s)
                if DETALHE and r.random() < .34: c0, c1 = p(ta + .02, (ua + ub) / 2), p(tb - .03, (ua + ub) / 2 + .03); e, l = entre(k, grupo, c0, c1, s, (.3, .2, 1)); e.box('membranae', (0, 0, 0), (.9, 1.9, l))
    for i in range(3): panos(lambda t, i=i: dedo(i, t), lambda t, i=i: dedo(i + 1, t), g, i, 6, 4)
    Q = [V(46, 24, -27), V(17, 38, -27)]; panos(lambda t: dedo(3, t), lambda t: C + (M - C) * (1 - t) * .9 + (Q[0] - C) * t, n('Antebraco'), 3, 5, 4); panos(lambda t: C + (Q[0] - C) * t, lambda t: O + (Q[1] - O) * t, n('Asa'), 4, 5, 3)
    for x, y, z in ((74, 82, -13), (79, 73, -16)): Eixo(k, g, (x, y, z), rot(0, -14, 20), s).box('cobre', (0, 0, 0), (7, 6, 2.6)); Eixo(k, g, (x, y, z), rot(0, -14, 20), s).box('membranae', (0, 0, 0), (5.4, 4.4, 3.2))


def cauda(k):
    r = random.Random(8); P = [V(0, 34, -39), V(1, 29.5, -51), V(3, 23, -62), V(6.5, 16, -72), V(11.5, 11.5, -81), V(18.5, 9, -88), V(27, 9.5, -93), V(36, 12.5, -94.5)]; pai = 'Corpo'
    for i in range(7):
        W = 25 * (1 - .115 * i); nome = f'Cauda_{i + 1}'; k.joint(nome, pai, tuple(P[i])); e, l = entre(k, nome, P[i], P[i + 1]); gomo(e, r, W, W * .92, l + 3.5, True, max(2.6, 4.8 - .32 * i), max(3, 5 - .3 * i), 1.5 - .1 * i); crista(e.em((0, W * .46, 0), rot(0, 180)), r, l, 8.6 - .8 * i, 2); pai = nome
        if i > 1:
            for s in (-1, 1): espinho(e, ('chifree', 'chifre'), (s * W * .46, 0, 0), 2.8 - .2 * i, 7.5 - .5 * i, (0, s * 58, 0), -5, 3)
    # Ponta em maça: bloco pesado com lâminas.
    nome = 'Cauda_8'; k.joint(nome, pai, tuple(P[7])); e, l = entre(k, nome, P[7], P[7] + V(10, 2, 0)); e.box('escd', (0, 0, 2), (8.6, 8, 11)); e.box('chifree', (0, 0, 3), (11, 5, 6)); e.box('chifree', (0, 0, 3), (5, 11, 6)); espinho(e, ('chifree', 'chifre'), (0, 0, 7), 5, 12, (0, 0, 0), 0, 4)
    for y, x in ((90, 0), (-90, 0), (0, 1), (0, -1)): espinho(e, ('chifree', 'chifre'), (x * 4.6, (y < 0) * 4 - (y > 0) * 4, 2), 4, 10, (y * .8, x * 65, 0), 0, 4)


# ---------------------------------------------------------------- a dívida
def divida(k):
    """Corrente de ferro no pescoço e no peito, com selos de cera, moedas e contratos pendurados."""
    N = 22; c, a, b = V(0, 48, 24.5), 19.4, 20.5; nrm = rot(-44)
    for i in range(N):
        t = 2 * pi * i / N; e = Eixo(k, 'Peito', c + nrm @ V(a * sin(t), 0, b * cos(t)), nrm @ rot(0, degrees(t) + 90) @ rot(0, 0, 0)); f = i % 2
        for u in (-1, 1): e.box('iron', (0, u * 1.7 * (1 - f), u * 0 + (0 if not f else 0)) if not f else (u * 1.7, 0, 0), (1.3, 1.2, 6.4)); e.box('ferrugem' if i % 3 == 0 else 'iron', (0, 0, u * 2.8), (1.3, 4.2, 1.2) if not f else (4.2, 1.3, 1.2))
    for i, (x, y, z, h) in enumerate(((0, 32.5, 34.5, 13), (-9.5, 36, 33.4, 10), (9.8, 35.5, 33.2, 11), (-17.5, 42, 27.5, 8), (17.8, 42, 27.2, 8.5))):
        k.joint(f'Selo_{i + 1}', 'Peito', (x, y + h * .5, z)); e = Eixo(k, f'Selo_{i + 1}', (x, y, z), rot(-4, x * 1.8, x * .3))
        if i in (0, 3):      # disco de ouro com a coroa do rei
            t = 9 if i == 0 else 6
            for g in (0, 45): e.box('ouro', (0, 0, 0), (t, t, 1.3 + .01 * g), (0, 0, g))
            for g in (0, 45): e.box('cobre', (0, 0, .4), (t * .76, t * .76, 1.4 + .01 * g), (0, 0, g))
            e.box('ouro', (0, -t * .12, 1.0), (t * .46, t * .14, 1.2))
            for x_ in (-1, 0, 1): e.box('ouro', (x_ * t * .17, t * .08, 1.0), (t * .1, t * (.3 if x_ == 0 else .22), 1.2))
        else:                # contrato com lacre de cera
            e.box('perg', (0, 0, 0), (6.4, h, .6), (3, 0, 0)); e.box('pergs', (0, h * .5, 0), (7.2, 1.7, 1.7)); e.box('pergs', (0, -h * .5, .3), (6.8, 1.4, 1.4))
            for j in range(4): e.box('dark', (-.3 * (j % 2), h * .28 - 1.5 * j, .42), (4.4 - .8 * (j % 2), .4, .3), (3, 0, 0))
            for g in (0, 45): e.box('lacre', (.8, -h * .34, .7), (2.8, 2.8, 1.0 + .01 * g), (0, 0, g))
            e.box('ouro', (.8, -h * .34, 1.2), (1.1, 1.1, .5), (0, 0, 45))
        e.box('iron', (0, h * .5 + 1.6, 0), (1.0, 4.0, 1.0))
    # Argola velha presa no chifre direito e grilhão rompido na pata esquerda.
    for g in (0, 45): Eixo(k, 'Cotovelo_E', (26.1, 13.2, 16.2), rot(32)).box('iron', (0, 0, 0), (15 - .01 * g, 3.4, 15), (0, g, 0))
    for i in range(4): Eixo(k, 'Cotovelo_E', (34.6 + .3 * i, 11 - 3.3 * i, 16)).box('ferrugem' if i % 2 else 'iron', (0, 0, 0), (1.3 if i % 2 else 3.4, 4.4, 3.4 if i % 2 else 1.3), (6 * i, 0, 8))


PECAS = ('char_credor_dragao_01',)


def build(asset: str):
    k = Kit(asset); k.b.check_coplanar = False; tronco(k); alto = pescoco(k); cabeca(k, 'Pescoco_2', tuple(alto + V(0, 1.5, 3)), 14)
    for s in (1, -1): pata_da_frente(k, s); pata_de_tras(k, s); asa(k, s)
    cauda(k); divida(k); return k.b


def cor(rows, nome):
    mat, num = nome.split('_')[0], int(nome.split('_')[1]); base = np.array(list(bytes.fromhex(aldeoes.PALETA[mat])), float); p = np.asarray(rows.model_position, float); n = np.asarray(rows.element_normal, float); q = np.asarray(rows.normalized_position, float)
    if mat in ('brasa', 'pupila'): return np.column_stack([np.tile(base, (len(p), 1)), np.full(len(p), 255)])
    v = .6 * ruido(p * .5, 1) + .4 * ruido(p * 1.4 + 9, 2); tom = np.select([v < .34, v < .5, v < .68], [-.22, -.07, .04], .16); b = np.minimum(q, 1 - q); b = np.where(np.abs(n) < .5, b, 1).min(1)
    if mat[:3] == 'esc' or mat in ('palpa', 'barriga', 'barrigae', 'cicatriz'): tom += np.where((b < .12) & (ruido(p * .9, 7) > .36), .26, 0) - .15 * (ruido(p * .11, 5) > .58) - np.where(np.abs(ruido(p * .7, 3) - .5) < .025, .2, 0)
    elif mat in ('couro', 'gengiva', 'lingua'): tom -= np.where(np.abs(ruido(p * .8, 3) - .5) < .05, .25, 0)
    elif mat in ('chifre', 'chifree', 'dente', 'garra'): tom = .6 * tom + np.where(ruido(p * np.array([1.4, .5, .5]), 4) < .38, -.18, .03) + np.where((b < .1) & (ruido(p, 6) > .45), .14, 0)
    elif mat[:8] == 'membrana': tom = tom * .8 - np.where(np.abs(ruido(p * .16, 3) - .5) < .03, .3, 0) - .12 * (ruido(p * .06, 8) > .55)
    elif mat in ('iron', 'ouro', 'cobre', 'ferrugem', 'lacre'): tom = tom * .8 + np.where((b < .12) & (ruido(p * .9, 5) > .4), .2, 0)
    elif mat in ('irisf', 'irise'): tom = np.where(ruido(p * 2.2, 3) < .45, -.2, .08)
    tom += ((num * 7919) % 7 - 3) * .02
    return np.column_stack([np.clip((1 + tom[:, None]) * base, 0, 255), np.full(len(p), 255)])


def paint(modelo, textura):
    from Tools.TexturePainter import TexturePainter
    t = TexturePainter.from_bbmodel(modelo)
    for e in t.all_elements(): e.paint_surface_arrays(lambda rows, nome=e.name: cor(rows, nome))
    t.save(textura, edge_dilation=1)
