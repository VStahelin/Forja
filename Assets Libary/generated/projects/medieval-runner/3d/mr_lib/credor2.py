"""O Credor, segunda versão (27/12/2026): cabeça, pescoço, pata, olho e corpo em malhas contínuas, com escamas por cima.

As juntas têm os mesmos nomes e pivôs de mr_lib/abertura.py, então os clipes da abertura servem nas duas versões.
Cabeça, pata e corpo: 16 unidades por metro, frente em +Z. Olho da parede: 100 unidades por metro.
"""
from __future__ import annotations

from math import atan2, cos, degrees, exp, pi, radians, sin, tau
import random

import numpy as np

from lib import ModelBuilder
from mr_lib import aldeoes
from mr_lib.cavalo import Kit
from mr_lib.pinta2 import ruido
from mr_lib.tesouro_rei import Malha

aldeoes.PALETA.update(couro="3a2a24", esca="4a352b", escb="37261f", escc="6b4c37", escd="241916", barriga="8a6a48", chifre="b59f7c", chifree="4a3a2e", dente="d8c8a2", garra="1d1816", gengiva="6e241c",
                      lingua="8f3a30", membrana="5a2a20", brasa="ff8a2a", irisf="f0a828", irise="b0521a", pupila="0c0806", palpa="5a4031")
ESC = ('esca', 'escb', 'esca', 'escc', 'escd', 'escb')
V = lambda *p: np.array(p, float)
un = lambda v: v / max(1e-9, np.linalg.norm(v))


def folha(m, mat, G, esp):
    """Lâmina fechada sobre uma grade de pontos G[i][j]: membrana, pálpebra, crista."""
    G = np.array(G, float); a, b = G.shape[:2]; N = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=2), 1e-9)[..., None]
    P = np.concatenate([(G + N * esp / 2).reshape(-1, 3), (G - N * esp / 2).reshape(-1, 3)]); o = a * b; i_ = lambda i, j, k=0: i * b + j + k * o; F = []
    def quad(p, q, r, s): F.extend([(p, q, r), (p, r, s)])
    for i in range(a - 1):
        for j in range(b - 1): quad(i_(i, j), i_(i + 1, j), i_(i + 1, j + 1), i_(i, j + 1)); quad(i_(i, j, 1), i_(i, j + 1, 1), i_(i + 1, j + 1, 1), i_(i + 1, j, 1))
        for j in (0, b - 1): quad(i_(i, j), i_(i + 1, j), i_(i + 1, j, 1), i_(i, j, 1))
    for j in range(b - 1):
        for i in (0, a - 1): quad(i_(i, j), i_(i, j + 1), i_(i, j + 1, 1), i_(i, j, 1))
    m.solido(mat, P, F)


def escama(m, mat, c, n, d, w, l, alto):
    """Escama em bico: quilha no meio, ponta erguida para trás. n = para fora, d = para onde a ponta aponta."""
    c, n = V(*c), un(V(*n)); d = V(*d); d = un(d - n * (d @ n)); s = np.cross(n, d)
    P = [c - d * l * .5 - s * w * .32, c - d * l * .5 + s * w * .32, c + s * w * .5 + d * l * .05, c + d * l * .62 + n * alto * .55, c - s * w * .5 + d * l * .05, c + n * alto + d * l * .02, c - n * alto * .7]
    m.solido(mat, P, [(i, (i + 1) % 5, 5) for i in range(5)] + [((i + 1) % 5, i, 6) for i in range(5)])


class Casco:
    """Volume contínuo por seções: (z, meia largura, centro y, altura para cima, altura para baixo)."""

    def __init__(self, secoes, e=2.5, leva=lambda p: p): self.S, self.e, self.leva = np.array(secoes, float), e, leva

    def ponto(self, z, a):
        k = np.argsort(self.S[:, 0]); w, y, h, b = (np.interp(z, self.S[k, 0], self.S[k, i]) for i in (1, 2, 3, 4)); s, c = sin(a), cos(a); f = lambda v: np.sign(v) * abs(v)**(2 / self.e)
        return V(*self.leva((w * f(s), y + (h if c > 0 else b) * f(c), z)))

    def normal(self, z, a):
        n = np.cross(self.ponto(z, a + .06) - self.ponto(z, a - .06), self.ponto(z + 1, a) - self.ponto(z - 1, a)); fora = self.ponto(z, a) - (self.ponto(z, a) + self.ponto(z, a + pi)) / 2
        return un(n if n @ fora > 0 else -n)

    def malha(self, m, mat, n=16, passos=1):
        zs = [z0 + (z1 - z0) * i / passos for z0, z1 in zip(self.S[:-1, 0], self.S[1:, 0]) for i in range(passos)] + [self.S[-1, 0]]
        m.aneis(mat, [[tuple(self.ponto(z, tau * i / n)) for i in range(n)] for z in zs])

    def cobre(self, m, r, z0, z1, passo, a0, a1, tam, alto=1.2, mats=ESC, tras=(0, 0, -1), fora=lambda z, a: False):
        """Fiadas de escamas de z0 até z1, maiores no alto e miúdas dos lados, desencontradas."""
        z, k = z0, 0
        while z > z1:
            n = max(2, round((a1 - a0) * np.linalg.norm(self.ponto(z, a0) - self.ponto(z, a0 + .3)) / .3 / tam)); g = (a1 - a0) / n
            for i in range(n + 1):
                a = a0 + g * (i + .5 * (k % 2)); e = r.uniform(.75, 1.2) * (1.25 - .45 * abs(sin(a)))
                if a <= a1 + 1e-6 and not fora(z, a): escama(m, r.choice(mats), self.ponto(z, a), self.normal(z, a), tras, tam * e * 1.12, passo * 1.75 * e, alto * e)
            z -= passo; k += 1


def espinho(m, mat, p, d, l, w, curva=(0, 0, 0), n=5, passos=5):
    """Dente, garra ou espinho: cone curvo que sai de p na direção d."""
    p, d, q = V(*p), un(V(*d)), V(*curva); E = [p + d * l * t + q * l * t * t for t in np.linspace(0, 1, passos)]; nor = np.cross(d, (.31, .2, .93)); g = [w * (1 - t)**.8 + .04 * w for t in np.linspace(0, 1, passos)]
    m.varre(mat, E, g, g, n, un(nor))


def globo(m, c, raio, d, up=(0, 1, 0)):
    """Globo com íris em anéis e fenda, olhando para d."""
    d = un(V(*d)); s = un(np.cross(up, d)); u = np.cross(d, s); c = V(*c); leva = lambda p: tuple(c + s * p[0] + u * p[1] + d * p[2]); g = m.em(leva)
    esf = lambda e, t0, t1, k=6: [(raio * e * sin(t0 + (t1 - t0) * i / k), raio * e * cos(t0 + (t1 - t0) * i / k)) for i in range(k + 1)]
    volta = g.em(lambda p: (p[0], p[2], p[1]))
    volta.cheio('irise', [(max(r, .05), y) for r, y in esf(1, pi * .98, .02, 9)], 14); volta.cheio('irisf', [(max(r, .05), y) for r, y in esf(1.03, .78, .02, 4)], 14); volta.cheio('brasa', [(max(r, .05), y) for r, y in esf(1.05, .36, .02, 3)], 12)
    A = [(raio * .13 * cos(t), raio * .7 * sin(t)) for t in (tau * i / 8 for i in range(8))]
    g.aneis('pupila', [[(x, y, (max(0, (raio * f)**2 - x * x - y * y))**.5) for x, y in A] for f in (1.0, 1.1)])


def cabeca(k):
    """Cabeça e pescoço. Mandibula abre em X positivo; Palpebra_E e _D giram em torno do globo e o cobrem."""
    r = random.Random(27); cima = k.joint('Focinho', 'root', (0, 10, -60)); b = Malha(k, cima)
    CR = Casco([(23.5, 5.5, 17.5, 3.5, 4), (21, 10, 17.5, 6.5, 6.5), (14, 13.5, 18, 9, 8), (4, 14.5, 18, 8.6, 9), (-10, 15.5, 19, 9.0, 10), (-26, 18, 21, 11, 12), (-44, 21.5, 24, 13.5, 15), (-60, 25, 27, 16, 17), (-76, 27, 29, 18, 18), (-94, 31, 31, 19, 19), (-114, 29, 31, 19, 19), (-138, 22, 28, 16, 17)])
    CR.malha(b, 'couro', 18)
    olho = lambda z, a: 14 > np.linalg.norm(CR.ponto(z, a) - V(np.sign(sin(a)) * 27.5, 36, -79)) or (z > 9 and .5 < abs(a) < 1.25)
    CR.cobre(b, r, 17, -132, 6.4, -1.95, 1.95, 7.4, 1.5, fora=olho)
    # Dorso do focinho: placas grandes em fila, que viram a crista.
    for i in range(17):
        z = 15 - 8.6 * i; e = .75 + .05 * i; p = CR.ponto(z, 0); escama(b, 'escc' if i % 2 else 'esca', p + V(0, .6, 0), (0, 1, .12), (0, .25, -1), 9.5 * e, 13 * e, 3.2 * e)
        if i > 1: espinho(b, 'chifree' if i % 2 else 'chifre', p + V(0, 1, 0), (0, 1, -.55), 5 + 1.05 * i, 1.5 + .09 * i, (0, -.1, -.5))
    for s in (-1, 1):
        # Bochecha com fiadas de espinhos, cada vez maiores.
        for i in range(7): p = CR.ponto(-66 - 10 * i, s * 1.62); espinho(b, 'chifre' if i % 2 else 'chifree', p, (s * 1, -.15 + .08 * i, -.9), 9 + 2.6 * i * (1 - .07 * i), 2.0, (s * .1, .25, -.25))
        # Narina: aba em voluta em torno do buraco, com brasa no fundo.
        c = V(s * 9.4, 22.8, 17.2); n = un(V(s * .72, .5, .5)); u = un(np.cross((0, 0, 1), n)); w = np.cross(n, u)
        b.varre('esca', [c + n * (1.2 - .9 * t / 9) + (u * cos(2.4 + s * .62 * t) * 3.9 + w * sin(2.4 + s * .62 * t) * 2.8) * (1 + .035 * t) for t in range(10)], [.7, 1.3, 1.7, 1.9, 1.9, 1.8, 1.6, 1.3, 1, .5], [.7, 1.2, 1.5, 1.7, 1.7, 1.6, 1.4, 1.1, .8, .4], 6, tuple(n))
        b.aneis('pupila', [[tuple(c + n * h + u * 3.0 * cos(tau * i / 8) + w * 2.1 * sin(tau * i / 8)) for i in range(8)] for h in (-1.2, .5)]); b.aneis('brasa', [[tuple(c + n * h + u * 1.2 * cos(tau * i / 6) + w * .8 * sin(tau * i / 6)) for i in range(6)] for h in (0, .75)])
        # Lábio e dentes de cima, curvos e desiguais; os caninos passam da mandíbula.
        L = [CR.ponto(z, s * 2.22) for z in np.linspace(20, -56, 14)]; b.varre('gengiva', L, [1.6] * 14, [1.9] * 14, 6, (0, 1, 0)); b.varre('escb', [p + V(s * 1.6, 1.6, 0) for p in L], [1.4] * 14, [1.7] * 14, 6, (0, 1, 0))
        for i in range(13): p = CR.ponto(18 - 5.7 * i, s * 2.22); t = (6, 11.5, 7, 5, 9, 6, 4.6, 7.4, 5, 6.2, 4.4, 5, 3.6)[i]; espinho(b, 'dente', p + V(0, .5, 0), (s * .12, -1, .1), t, 1.15 + t * .07, (s * -.05, 0, -.22))
        # Olho no fundo da órbita, com arcada ossuda por cima e bolsa embaixo.
        g = radians(58 * s); d = V(sin(g), .12, cos(g)); q = V(s * 24.2, 35.4, -80.6); la = V(cos(g), 0, -sin(g)); globo(b, q, 7.6, d)
        volta = [q + un(d) * 5.2 + la * 9.4 * cos(t) + V(0, 1, 0) * 7.4 * sin(t) for t in np.linspace(0, tau, 17)[:-1]]; b.varre('escd', volta, [2.4] * 16, [3.0] * 16, 6, tuple(un(d)), True)
        for t in np.linspace(.2, tau - .2, 15): p = q + un(d) * 5.4 + la * 12.2 * cos(t) + V(0, 1, 0) * 10 * sin(t); escama(b, r.choice(ESC), p, un(d) + .5 * (p - q) / 12, p - q, 5.4, 7.2, 1.7)
        arco = [q + un(d) * f + la * x + V(0, y, 0) for x, y, f in ((s * 13, 3.5, 2.5), (s * 8.5, 8.0, 7.0), (s * 2, 10.8, 8.6), (s * -5, 12.8, 7.2), (s * -12, 14.6, 3.0), (s * -19, 17, -4))]; b.varre('esca', arco, (1.8, 3.4, 4.2, 4.2, 3.6, 1.6), (2, 3.2, 3.9, 4.0, 3.6, 1.8), 8, tuple(un(d)))
        for i, p in enumerate(arco[1:]): espinho(b, 'chifre', p + V(0, 2.4, 0), (s * .35, 1, -.75), 6.5 + 2.2 * i, 1.9, (0, .1, -.5)); escama(b, 'escc', p + un(d) * 2.6, un(d) + V(0, .8, 0), (0, .5, -1), 6.6, 8.6, 1.9)
        # Pálpebra: calota que envolve o globo; aberta, fica recolhida por baixo da arcada.
        P = Malha(k, k.joint('Palpebra_' + ('E' if s > 0 else 'D'), cima, tuple(q))); casca = lambda R, f, l: tuple(q + R * (un(d) * cos(l) * cos(f) + la * sin(l) + V(0, 1, 0) * cos(l) * sin(f)))
        folha(P, 'palpa', [[casca(8.5, radians(f), radians(l)) for l in range(-80, 81, 20)] for f in np.linspace(38, 150, 7)], .9); P.varre('escd', [casca(8.7, radians(37), radians(l)) for l in range(-80, 81, 16)], [.8] * 11, [1.0] * 11, 5, tuple(un(d)))
        for f in (56, 78, 100):
            for l in (-44, -15, 15, 44): escama(P, r.choice(('palpa', 'esca')), casca(8.9, radians(f), radians(l)), V(*casca(1, radians(f), radians(l))) - q, V(0, 1, 0) - un(d), 4.6, 5.0, .8)
        # Chifre grande, com anéis de crescimento, e o segundo menor abaixo.
        def chifre(pts, w0, n):
            K = np.array(pts, float); t = np.linspace(0, len(K) - 1, n); E = np.stack([np.interp(t, range(len(K)), K[:, i]) for i in range(3)], 1)
            for _ in range(3): E[1:-1] = (E[:-2] + 2 * E[1:-1] + E[2:]) / 4
            lg = [max(.25, w0 * (1 - i / (n - 1))**.75 * (1.1 if i % 2 else .94)) for i in range(n)]; m_ = n // 3; b.varre('chifree', E[:m_ + 1], lg[:m_ + 1], lg[:m_ + 1], 8, (.9, .1, .3)); b.varre('chifre', E[m_:], lg[m_:], lg[m_:], 8, (.9, .1, .3))
        chifre([(s * 15, 44, -106), (s * 24, 58, -132), (s * 33, 66, -162), (s * 37, 75, -192), (s * 34, 92, -216), (s * 27, 113, -228)], 7.4, 22); chifre([(s * 24, 33, -112), (s * 37, 31, -134), (s * 46, 31, -154), (s * 50, 38, -172)], 4.4, 13); chifre([(s * 25, 20, -108), (s * 34, 13, -124), (s * 39, 11, -140)], 3.2, 9)
        for i in range(10): t = tau * i / 10; escama(b, 'escc', V(s * 16.5, 46.5, -109) + V(8.4 * cos(t), 8.4 * sin(t) * .6, 8.4 * sin(t) * -.75), (cos(t), .6 + sin(t), .3), (s * .4, .6, -1), 5.6, 8.0, 1.9)
    b.varre('gengiva', [(0, 11.6, 19), (0, 13.4, 0), (0, 13.0, -30), (0, 12.5, -56)], (8, 10.5, 13, 16), (1.2,) * 4, 6, (0, 1, 0))
    # ---- mandíbula, com língua, dentes e barbelas
    q = Malha(k, k.joint('Mandibula', cima, (0, 6, -58)))
    MD = Casco([(17, 4.5, 0, 3, 3), (13, 9.5, 0, 4.4, 4.6), (2, 11.5, 0, 4.6, 5.6), (-16, 14, .4, 5, 6.6), (-36, 17.5, 1.2, 5.6, 7.6), (-56, 21, 3, 7.6, 9), (-76, 22, 7, 9.6, 9), (-90, 15, 9, 8, 7)]); MD.malha(q, 'couro', 14)
    MD.cobre(q, r, 12, -84, 6.2, 1.75, tau - 1.75, 6.8, 1.2, mats=('barriga', 'barriga', 'escc', 'esca')); 
    q.varre('lingua', [(0, 6.0, 9), (0, 7.4, 2), (0, 6.8, -12), (0, 7.0, -32), (0, 7.2, -52)], (.5, 3.4, 4.6, 5.2, 5.4), (.4, 1.1, 1.5, 1.7, 1.8), 6, (0, 1, 0))
    for s in (-1, 1):
        q.varre('gengiva', [MD.ponto(z, s * .98) for z in np.linspace(14, -50, 12)], [1.3] * 12, [1.5] * 12, 6, (0, 1, 0))
        for i in range(12): p = MD.ponto(13.4 - 5.4 * i, s * .98); t = (5, 8.5, 5.4, 4.2, 7.2, 4.6, 5.8, 4, 5, 3.8, 4.4, 3.2)[i]; espinho(q, 'dente', p - V(0, .4, 0), (s * -.05, 1, .12), t, 1.0 + t * .07, (0, 0, -.25))
        for i in range(5): espinho(q, 'chifree' if i % 2 else 'chifre', MD.ponto(-24 - 13 * i, s * 2.1), (s * .9, -.55, -.9), 6 + 2.4 * i, 1.7, (0, .1, -.3))
    for i in range(5): espinho(q, 'chifre', (0, MD.ponto(8 - 12 * i, pi)[1] + .6, 8 - 12 * i), (0, -1, -.55), 7 - .7 * i, 1.6, (0, .1, -.4))
    # ---- pescoço: nove juntas, cada trecho entra no seguinte
    pai, p0 = cima, V(0, 28, -134)
    for i in range(9):
        e, L = radians(6 + 5.2 * i), 36; j = k.joint(f'Pescoco_{i + 1}', pai, tuple(p0)); w = 21.5 + 1.5 * i; f, up = V(0, sin(e), -cos(e)), V(0, cos(e), sin(e)); leva = lambda p, o=p0, f=f, up=up: tuple(V(p[0], 0, 0) + o + up * p[1] - f * p[2]); n = Malha(k, j)
        PC = Casco([(7, w * .8, 0, w * .84, w * .8), (0, w, 0, w * .98, w * .92), (-L * .5, w * 1.05, 0, w * 1.02, w * .97), (-L, w * 1.07, 0, w * 1.05, w * 1.0), (-L - 7, w * .88, 0, w * .9, w * .86)], 2.2, leva); PC.malha(n, 'couro', 16)
        PC.cobre(n, r, -2, -L, 9.2, -1.75, 1.75, 10.5, 2.0, tras=tuple(f))
        for t in range(4): z = -3 - 9.2 * t; n.varre('barriga', [PC.ponto(z, a) for a in np.linspace(2.1, tau - 2.1, 8)], [5.4] * 8, [1.7] * 8, 4, tuple(-un(PC.ponto(z, pi) - PC.ponto(z, 0))))
        for t in (0, 1): espinho(n, 'chifre' if (i + t) % 2 else 'chifree', PC.ponto(-8 - 18 * t, 0), up + f * .7, 15 - .5 * i + 3 * t, 3.4, tuple(f * .45))
        pai, p0 = j, p0 + f * L


def pata(k):
    """Pata dianteira pousada, com antebraço, quatro dedos em duas partes, esporão e garras em gancho."""
    r = random.Random(52); pulso = k.joint('Pulso', 'root', (0, 24, -14)); b = Malha(k, pulso)
    # A perna sobe pelo eixo: o casco é feito deitado em -Z e levado para o caminho.
    C = np.array([(0, 14, -4), (0, 24, -11), (0, 40, -17), (0, 62, -20), (0, 90, -24), (0, 124, -32), (0, 158, -44), (0, 190, -74), (0, 214, -112), (0, 238, -154)], float); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    def leva(p):
        t = -p[2]; o = V(*(np.interp(t, s_, C[:, i]) for i in range(3))); d = un(V(*(np.interp(min(t + 4, s_[-1]), s_, C[:, i]) - np.interp(max(t - 4, 0), s_, C[:, i]) for i in range(3)))); f = np.cross((1, 0, 0), d); return tuple(o + V(p[0], 0, 0) - f * p[1])
    PE = Casco([(0, 14, 0, 12, 13), (-12, 12, 0, 11, 12), (-28, 11, 0, 10.5, 12.5), (-52, 14, 0, 13, 17), (-80, 17.5, 0, 15.5, 20), (-114, 20, 0, 18, 21), (-150, 21, 0, 20, 21), (-195, 25, 0, 23, 24), (-240, 28, 0, 26, 27), (-288, 30, 0, 28, 29)], 2.2, leva); PE.malha(b, 'couro', 16)
    for z0, z1, p, t in ((-8, -60, 5.6, 6.4), (-60, -130, 7.6, 8.6), (-130, -280, 11, 12.5)): PE.cobre(b, r, z0, z1, p, -pi, pi - .05, t, 1.4 + p * .06, tras=(0, -1, .1))
    for i in range(6): p = PE.ponto(-46 - 17 * i, pi); espinho(b, 'chifre' if i % 2 else 'chifree', p, (0, .35, -1), 8 + 2.6 * i, 2.4 + .2 * i, (0, .45, 0))
    b.em(lambda p: (p[0] * 1.0, p[1] + 9, p[2] - 5)).cheio('couro', [(9, -8.4), (14, -5), (15.4, 1), (13.6, 7), (8, 10.5)], 14); b.em(lambda p: (p[0], p[1], p[2] - 4)).cheio('barriga', [(9, .1), (13.5, 1.6), (13, 4)], 12)
    for j in range(3):
        for i in range(5 - j % 2): x = -11 + 5.6 * i + 2.8 * (j % 2); escama(b, r.choice(ESC), (x, 20.6 - 1.3 * j - .035 * x * x, -1 + 5 * j), (x * .06, 1, .35), (0, -.3, 1), 7.4, 9.5, 1.8)
    for nome, x, g, L in (('Dedo_1', -13, -26, 17), ('Dedo_2', -4.5, -8, 21), ('Dedo_3', 4.5, 9, 21), ('Dedo_4', 13, 27, 17)):
        dx, dz = sin(radians(g)), cos(radians(g)); o = V(x, 0, 6); d = V(dx, 0, dz); j1 = k.joint(nome + '_1', pulso, (x, 13, 6)); j2 = k.joint(nome + '_2', j1, (x + dx * L, 12, 6 + dz * L)); em = lambda p, o=o, d=d: tuple(o + d * p[2] + V(d[2], 0, -d[0]) * p[0] + V(0, p[1], 0))
        A, C2 = Malha(k, j1), Malha(k, j2)
        D1 = Casco([(-8, 5.0, 9, 6, 6), (-2, 6.4, 9.5, 7.2, 7.4), (L * .4, 5.4, 9.8, 6.0, 7.6), (L * .8, 5.4, 9.6, 6.6, 7.6), (L + 3, 4.6, 9.4, 5.4, 6.4)], 2.3, em); D1.malha(A, 'couro', 12)
        D2 = Casco([(L - 4, 5.0, 9.4, 6, 7), (L + 2, 6.4, 9.6, 8.0, 8.6), (L + 8, 5.4, 8.4, 6.4, 7.6), (L + 14, 4.4, 7.2, 4.6, 6.4), (L + 17, 3.2, 6.8, 3.2, 4.0)], 2.3, em); D2.malha(C2, 'couro', 12)
        for m_, D, z0, z1 in ((A, D1, L, -4), (C2, D2, L + 13, L - 1)): D.cobre(m_, r, z0, z1, 4.0, -1.5, 1.5, 4.6, 1.1, tras=tuple(d))
        for q in range(3): escama(A, 'escc', em((0, 16.4 - .35 * q, 2 + q * L * .33)), (0, 1, .1), tuple(d), 7.2, 8.4, 2.0)
        espinho(C2, 'chifre', em((0, 16.4, L + 2)), V(0, 1, 0) - d * .7, 7, 1.7, tuple(-d * .4))
        for z in (3, L * .6): A.em(em).bola('barriga', (0, 2.9, z), 4.4, 8, .6)
        C2.em(em).bola('barriga', (0, 2.9, L + 8), 4.6, 8, .6)
        # Garra em gancho, com cutícula: nasce no alto do dedo e crava a ponta na pedra.
        G = np.array([em((0, y, z)) for y, z in ((8.6, L + 13), (9.8, L + 17), (9.8, L + 21), (8.6, L + 24.6), (6.4, L + 27.4), (3.6, L + 29.2), (.4, L + 29.8))]); C2.varre('garra', G, (2.9, 3.1, 2.8, 2.3, 1.7, 1.0, .15), (2.5, 2.7, 2.4, 2.0, 1.5, .9, .15), 6, (d[2], 0, -d[0])); C2.varre('escd', [G[0] - d * 2, G[0], G[1]], (3.2, 4.0, 3.3), (3.0, 3.6, 3.0), 8, (d[2], 0, -d[0]))
    e = Malha(k, k.joint('Esporao', pulso, (0, 14, -20))); e.varre('couro', [(0, 13, -15), (0, 11.5, -22), (0, 9.5, -29), (0, 8.6, -33)], (6.4, 5.6, 4.6, 3.2), (6.4, 5.6, 4.6, 3.2), 9, (1, 0, 0)); e.varre('garra', [(0, 8.8, -31), (0, 9, -36), (0, 7, -41), (0, 3.6, -44), (0, .4, -44.6)], (2.8, 2.7, 2.0, 1.2, .15), (2.6, 2.4, 1.8, 1.1, .15), 6, (1, 0, 0))
    for i in range(3): escama(e, 'esca', (0, 17.4 - 2.3 * i, -20 - 4.6 * i), (0, 1, -.3), (0, -.3, -1), 7, 7.6, 1.6)


def olho(k):
    """Lado da cabeça com o olho para +Z. O globo é da cena: raio 40, centro (0, 0, -30). As pálpebras são cascas inteiras que se fecham na linha do meio."""
    r = random.Random(12); f = Malha(k, k.joint('Face', 'root', (0, 0, 0)))
    zf = lambda x, y: 9 - .0034 * x * x - .0042 * y * y + 15 * exp(-((y - 48 + .004 * x * x) / 17)**2) * exp(-(x / 78)**2); nf = lambda x, y: un(V(zf(x - 2, y) - zf(x + 2, y), zf(x, y - 2) - zf(x, y + 2), 4))
    el = lambda R, a: (R * 1.12 * cos(a), R * .96 * sin(a)); n = 40; A = [[(*el(R, tau * i / n), dz + (zf(*el(R, tau * i / n)) if pele else -34)) for i in range(n)] for R, dz, pele in ((40.5, -26, 1), (43, -13, 1), (47, -5, 1), (54, -3, 1), (68, -3, 1), (88, -3, 1), (112, -3, 1), (150, -3, 1), (150, -30, 1), (44, -8, 0))]; f.aneis('couro', A, True)
    R, k_ = 50, 0
    while R < 148:
        t = 7.5 + (R - 50) * .105; q = round(tau * R / t / 1.02)
        for i in range(q):
            a = tau * (i + .5 * (k_ % 2)) / q; x, y = el(R, a); e = r.uniform(.8, 1.2) * (1.25 if y > 20 else 1); escama(f, r.choice(ESC), (x, y, zf(x, y) - 2.4), nf(x, y), (cos(a) - .5, sin(a) + .15, 0), t * 1.16 * e, t * 1.35 * e, 2.0 + t * .13)
        R += t * .82; k_ += 1
    # Arcada: rolo de osso sob a pele, com espinhos grandes e placas sobrepostas.
    arc = [V(x, 53 - .0034 * x * x + .09 * x, 0) for x in np.linspace(-74, 74, 13)]; arc = [V(p[0], p[1], zf(p[0], p[1]) + 1) for p in arc]; g = [8.5 * (1 - (i / 6 - 1)**2 * .7) for i in range(13)]; f.varre('esca', arc, g, [q * 1.2 for q in g], 10, (0, 0, 1))
    for i, p in enumerate(arc[1:-1]):
        escama(f, ('escc', 'esca', 'escb')[i % 3], p + V(0, -1.5, g[i + 1] * 1.05), (0, -.35, 1), (-.45, 1, 0), 15, 17, 4.4); espinho(f, 'chifre' if i % 2 else 'chifree', p + V(0, 6, 3), (-.35 + p[0] * .004, 1, .35), 15 + 9 * (1 - abs(i - 5) / 6), 4.2, (-.25, .1, -.55), 7, 6)
    for m_ in range(3): f.varre(('escb', 'esca', 'escd')[m_], [V(x, y, zf(x, y) - .5) for x, y in ((x, -46 - 7 * m_ + (.0062 - .0006 * m_) * x * x) for x in np.linspace(-54 - 5 * m_, 54 + 5 * m_, 11))], [1.2, 2.2, 3, 3.5, 3.8, 3.9, 3.8, 3.5, 3, 2.2, 1.2], [1.6, 3, 3.8, 4.4, 4.7, 4.8, 4.7, 4.4, 3.8, 3, 1.6], 7, (0, 0, 1))
    O, RA = V(0, 0, -30), 43.0
    for nome, s in (('Palpebra_C', 1), ('Palpebra_B', -1)):
        P = Malha(k, k.joint(nome, 'root', tuple(O))); casca = lambda R_, e, l, s=s: tuple(O + R_ * V(sin(l), s * cos(l) * sin(e), cos(l) * cos(e))); rad = np.radians
        folha(P, 'palpa', [[casca(RA, rad(e), rad(l)) for l in np.linspace(-84, 84, 17)] for e in np.linspace(-3, 104, 11)], 2.0); P.varre('gengiva', [casca(RA + .6, rad(-2), rad(l)) for l in np.linspace(-82, 82, 19)], [1.5] * 19, [2.3] * 19, 6, (0, 0, 1))
        for q, e in enumerate(np.arange(5, 100, 8.5)):
            for l in np.arange(-72 + 6 * (q % 2), 73, 12): c = V(*casca(RA + 1, rad(e), rad(l))); escama(P, r.choice(('palpa', 'esca', 'escb', 'palpa')), c, c - O, V(*casca(RA + 1, rad(e + 6), rad(l))) - c, 9.6 * cos(rad(l) * .8), 9.0, 1.5)


def corpo(k):
    """Corpo e asas para o fundo: dorso arqueado, cauda, patas e asas com dedos e membrana recortada."""
    r = random.Random(6); b = Malha(k, k.joint('Corpo', 'root', (0, 30, 0)))
    T = Casco([(26, 8, 42, 9, 9), (16, 12.5, 39, 13, 14), (4, 15, 37, 14.5, 17), (-10, 14, 35, 13.5, 15), (-24, 12.5, 31, 12, 12), (-38, 9, 26, 9, 9), (-54, 6, 20, 6.5, 6.5), (-74, 3.8, 13, 4, 4), (-98, 1.8, 7, 2, 2), (-116, .4, 6, .4, .4)], 2.2); T.malha(b, 'couro', 14); T.cobre(b, r, 22, -90, 5.4, -1.9, 1.9, 6.4, 1.2)
    for i in range(18): z = 22 - 7 * i; espinho(b, 'chifree', T.ponto(z, 0), (0, 1, -.6), 8.5 * (1 - i / 22), 1.4, (0, 0, -.4))
    for s in (-1, 1):
        b.varre('esca', [(s * 9, 34, -24), (s * 17, 24, -14), (s * 17.5, 14, -22), (s * 17, 5, -25), (s * 17, 1.5, -18)], (8, 7, 4.4, 3.2, 3.4), (9, 7.5, 4.6, 3.4, 3), 8, (1, 0, 0)); b.varre('esca', [(s * 10, 38, 12), (s * 16, 26, 10), (s * 16.5, 14, 16), (s * 16, 3, 14), (s * 16, 1.5, 20)], (7, 5.4, 4, 3.4, 3.2), (7.5, 5.8, 4.2, 3.4, 3), 8, (1, 0, 0))
        for z0 in (-16, 21):
            for g in (-1, 0, 1): espinho(b, 'garra', (s * 16.6 + 2.2 * g, 1.8, z0), (g * .3, .1, 1), 5, 1.1, (0, -.35, 0))
        a = Malha(k, k.joint('Asa_' + ('E' if s > 0 else 'D'), 'Corpo', (s * 12, 44, 4))); o, c, m = V(s * 12, 44, 4), V(s * 32, 68, -4), V(s * 46, 96, 2)
        a.varre('esca', [o, (o + c) / 2 + V(0, 1.5, 0), c], (4.6, 3.8, 3.4), (4.6, 3.8, 3.4), 8, (0, 0, 1)); a.varre('esca', [c, (c + m) / 2 + V(s * 1, 0, 0), m], (3.4, 2.5, 2.2), (3.4, 2.5, 2.2), 8, (0, 0, 1)); espinho(a, 'garra', m, (s * -.2, 1, .3), 9, 1.7, (s * .5, 0, 0))
        D = [V(s * 104, 112, -12), V(s * 103, 80, -16), V(s * 88, 50, -18), V(s * 62, 30, -16), V(s * 13, 30, -18)]; barriga = V(0, 0, -5)
        def dedo(d, t): return m + (d - m) * t + V(0, 7 * sin(pi * t), 0) * (abs(d[0]) > 50)
        for d in D[:4]: a.varre('escb', [dedo(d, t) for t in np.linspace(0, 1, 8)], np.linspace(1.7, .3, 8), np.linspace(1.7, .3, 8), 6, (0, 0, 1))
        for d, e in zip(D, D[1:]):         # a membrana faz barriga e a borda de trás entra em curva entre os dedos
            folha(a, 'membrana', [[(1 - u) * dedo(d, t * (1 - .2 * sin(pi * u))) + u * dedo(e, t * (1 - .2 * sin(pi * u))) + barriga * sin(pi * u) * t for u in np.linspace(0, 1, 7)] for t in np.linspace(.04, 1, 8)], .5)
        folha(a, 'membrana', [[o + (c - o) * u + (V(s * 13, 32, -18) - o + (m - c) * 0) * v * (1 - .5 * u) for u in np.linspace(0, 1, 5)] for v in np.linspace(0, 1, 5)], .5)


PECAS = dict(char_credor_focinho_02=cabeca, char_credor_pata_02=pata, char_credor_olho_02=olho, char_credor_corpo_02=corpo)


def build(asset: str):
    k = Kit(asset); k.b = ModelBuilder(asset, modeling_mode='free', require_integer_dimensions=False, check_coplanar=False); k.b.add_group('root'); PECAS[asset](k); return k.b


def cor(rows, nome):
    mat, num = nome.split('_')[0], int(nome.split('_')[1][:4]); base = np.array(list(bytes.fromhex(aldeoes.PALETA[mat])), float); p = np.asarray(rows.model_position, float); n = np.asarray(rows.element_normal, float); q = np.asarray(rows.normalized_position, float)
    if mat in ('brasa', 'pupila'): return np.column_stack([np.tile(base, (len(p), 1)), np.full(len(p), 255)])
    v = .6 * ruido(p * .5, 1) + .4 * ruido(p * 1.4 + 9, 2); tom = np.select([v < .34, v < .5, v < .68], [-.22, -.07, .04], .17); b = np.minimum(q, 1 - q); b = np.where(np.abs(n) < .5, b, 1).min(1)
    if mat in ESC or mat in ('palpa', 'barriga'): tom += np.where((b < .14) & (ruido(p * .9, 7) > .35), .3, 0) - .16 * (ruido(p * .12, 5) > .58) + .1 * np.clip(n[:, 1], 0, 1)      # beira gasta e manchas grandes que atravessam as escamas
    elif mat == 'couro': tom -= np.where(np.abs(ruido(p * .8, 3) - .5) < .05, .28, 0)
    elif mat in ('chifre', 'chifree', 'dente', 'garra'): tom = .6 * tom + np.where(ruido(p * np.array([1.4, .3, .3]), 4) < .38, -.2, .03)
    elif mat == 'membrana': tom -= np.where(np.abs(ruido(p * .16, 3) - .5) < .035, .34, 0)
    elif mat in ('irisf', 'irise'): tom = np.where(ruido(p * 2.2, 3) < .45, -.22, .1)
    tom += ((num * 7919) % 7 - 3) * .022
    return np.column_stack([np.clip((1 + tom[:, None]) * base, 0, 255), np.full(len(p), 255)])


def paint(modelo, textura):
    from Tools.TexturePainter import TexturePainter
    t = TexturePainter.from_bbmodel(modelo)
    for e in t.all_elements(): e.paint_surface_arrays(lambda rows, nome=e.name: cor(rows, nome))
    t.save(textura, edge_dilation=1)
