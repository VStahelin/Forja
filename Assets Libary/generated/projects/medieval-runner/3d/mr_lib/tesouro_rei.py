"""Coroa do rei e baús do tesouro da cena 1 da abertura (27/12/2026), pedidos com mais detalhe que a primeira versão.

Malhas próprias em vez de caixas: aro torneado, flores varridas ao longo de curvas, pedras lapidadas e tampa em arco.
16 unidades = 1 m, antes da escala da cena. Frente em +Z, chão em Y = 0.
"""
from __future__ import annotations

from math import cos, pi, radians, sin, tau
import random

import numpy as np

from lib import MeshDraft, ModelBuilder
from mr_lib import aldeoes
from mr_lib.cavalo import Kit
from mr_lib.pinta2 import ruido

aldeoes.PALETA.update(ourov="c08a2c", ouroc="e6bb58", ouroe="7f5418", grava="b88430", veludo="7e1f24", pelo="d9cdb4", ponta="2b2320", perola="e4dac6",
                      granada="a81f2c", safira="27589c", esmer="2b7d52", tabua="6b4628", tabuac="80552f", tabuae="4a2f1c", ferro="4b4d50", ferroc="6a6c6e", breu="17120f", laca="7a2420", lacac="8f3128", lacae="541a18", moeda="c8922e", moedac="e8bd55", moedae="8f5f1c")
aldeoes.PALETA.setdefault('fire', 'ff9a3a')
GEMAS = ('granada', 'safira', 'esmer')


class Malha:
    """Grava sólidos fechados em uma junta. `leva` transforma cada ponto antes de gravar."""

    def __init__(self, k, junta, leva=None):
        self.k, self.j, self.leva = k, junta, leva or (lambda p: p)
        self.parte = 'Tampa' if junta == 'Tampa' else 'Corpo'          # a run separa a tampa pelo nome da malha

    def em(self, leva): return Malha(self.k, self.j, lambda p: self.leva(leva(p)))

    def solido(self, mat, pontos, faces):
        self.k.n += 1; d = MeshDraft(closed=True); P = np.array([self.leva(tuple(p)) for p in pontos], float); c = P.mean(0)
        for i, p in enumerate(P - c): d.vertex(str(i), tuple(round(float(v), 5) for v in p))
        for i, f in enumerate(faces): d.face(f'f{i}', tuple(str(q) for q in f))
        self.k.b.add_mesh(f"{getattr(self.k, 'troca', {}).get(mat, mat)}_{self.k.n:03d}_{self.parte}", self.j, d, origin=tuple(float(v) for v in c), allow_triangles=True)

    def aneis(self, mat, aneis, fecha=False, tri=False):
        """Liga anéis de pontos iguais. Sem `fecha`, tampa as pontas."""
        n = len(aneis[0]); m = len(aneis); P = [p for a in aneis for p in a]; F = []
        for i in range(m if fecha else m - 1):
            a, b = i * n, (i + 1) % m * n
            for q in range(n):
                f = (a + q, a + (q + 1) % n, b + (q + 1) % n, b + q); F += [f[:3], (f[0], f[2], f[3])] if tri else [f]
        if not fecha:
            for base in (0, (m - 1) * n):
                if n == 4: F.append(tuple(base + q for q in range(4))); continue
                P.append(tuple(np.mean([P[base + q] for q in range(n)], 0))); o = len(P) - 1
                F += [(o, base + q, base + (q + 1) % n) for q in range(n)]
        self.solido(mat, P, F)

    def torno(self, mat, perfil, n, onda=None):
        """Perfil fechado [(raio, y)] girado em volta de Y."""
        self.aneis(mat, [[((r + (onda(a, r, y) if onda else 0)) * sin(a), y, (r + (onda(a, r, y) if onda else 0)) * cos(a)) for r, y in perfil] for a in (tau * i / n for i in range(n))], True)

    def cheio(self, mat, perfil, n, onda=None):
        """Sólido de revolução maciço: perfil aberto [(raio, y)], de baixo para cima."""
        self.aneis(mat, [[((r * (onda(a, y) if onda else 1)) * sin(a), y, (r * (onda(a, y) if onda else 1)) * cos(a)) for a in (tau * i / n for i in range(n))] for r, y in perfil])

    def varre(self, mat, eixo, larg, prof, lados=4, normal=(0, 0, 1), fecha=False):
        """Seção em losango (ou de `lados`) ao longo de uma curva. `larg` no plano da curva, `prof` na direção da normal."""
        E = np.array(eixo, float); T = np.roll(E, -1, 0) - np.roll(E, 1, 0) if fecha else np.gradient(E, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.array(normal, float); A = []
        for p, t, l, q in zip(E, T, larg, prof):
            u = np.cross(N, t); u /= np.linalg.norm(u); w = np.cross(t, u); g = 0 if lados == 4 else pi / lados
            A.append([tuple(p + u * l * cos(g + tau * i / lados) + w * q * sin(g + tau * i / lados)) for i in range(lados)])
        self.aneis(mat, A, fecha)

    def bola(self, mat, c, r, n=6, achata=1.0): self.em(lambda p: tuple(np.add(p, c))).cheio(mat, [(r * .55, -r * .8 * achata), (r, -r * .25 * achata), (r * .95, r * .3 * achata), (r * .5, r * .84 * achata)], n)

    def caixa(self, mat, c, t, ch=.18):
        """Tábua ou chapa com quina quebrada em volta da face de cima, da frente e de trás."""
        x, y, z = (q / 2 for q in t); ch = min(ch, x * .6, y * .6, z * .6); cx, cy, cz = c
        def anel(zz, e): return [(cx + sx * (x - e), cy + sy * (y - e), cz + zz) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.aneis(mat, [anel(-z, ch), anel(-z + ch, 0), anel(z - ch, 0), anel(z, ch)])

    def gema(self, mat, c, rx, ry, alto, n=8):
        """Pedra lapidada olhando para +Z: cinta, coroa facetada e mesa."""
        x, y, z = c; f = lambda e, zz, g=0: [(x + rx * e * cos(tau * (i + g) / n + pi / n), y + ry * e * sin(tau * (i + g) / n + pi / n), z + zz) for i in range(n)]
        self.aneis(mat, [f(.85, 0), f(1, alto * .3), f(.86, alto * .72, .5), f(.5, alto, .5)], tri=True)


def na_volta(a, R, y0=0.0, tomba=0.0):
    """Leva o plano local (x de lado, y para cima, z para fora) até o aro, no ângulo a; tomba abre para fora."""
    s, c = sin(a), cos(a); q, w = sin(radians(tomba)), cos(radians(tomba))
    def leva(p):
        x, y, z = p; t = x / R; d = R * (cos(t) - 1) + z * w + y * q; h = y * w - z * q; l = R * sin(t)      # x acompanha a curva do aro
        return ((R + d) * s + l * c, y0 + h, (R + d) * c - l * s)
    return leva


def coroa(k):
    b = Malha(k, k.joint('Coroa', 'root', (0, 0, 0))); N = 36
    # Rolo de arminho, com as caudas pretas em três fiadas desencontradas.
    r = random.Random(3); rolo = [(9.9 + 1.55 * cos(tau * i / 8), 1.6 + 1.6 * sin(tau * i / 8)) for i in range(8)]
    b.torno('pelo', rolo, 28, lambda a, rr, y: .16 * sin(a * 9 + y) + .1 * sin(a * 14))
    for i in range(24):
        a = tau * i / 24; y = (.95, 2.35)[i % 2]; m = b.em(na_volta(a, 11.35, y, 0))
        m.varre('ponta', [(0, .5, -.1), (.05, 0, .12), (-.05, -.75, .02)], (.12, .3, .05), (.1, .2, .05))
    # Aro que abre um pouco para cima, com duas molduras e fiada de contas.
    b.torno('grava', [(10.0, 3.0), (10.55, 7.6), (9.8, 7.6), (9.3, 3.0)], N)
    for R, y in ((10.15, 3.35), (10.62, 7.55)): b.torno('ouroc', [(R + .5 * cos(tau * i / 6), y + .42 * sin(tau * i / 6)) for i in range(6)], N)
    for i in range(48): b.bola('ourov', (11.0 * sin(tau * i / 48), 7.55, 11.0 * cos(tau * i / 48)), .3, 5)
    # Pedras em engaste: oval grande nas flores, losango entre elas, cada uma com aro e quatro garras.
    for i in range(16):
        a = tau * i / 16; g = i % 2 == 0; m = b.em(na_volta(a, 10.34, 5.35, 7)); rx, ry = (1.35, 1.15) if g else (.62, .62); mat = GEMAS[(i // 2) % 3 if g else (i // 2 + 1) % 3]
        m.aneis('ouroc', [[((rx + e) * cos(tau * q / 10), (ry + e) * sin(tau * q / 10), z) for q in range(10)] for e, z in ((.46, -.1), (.42, .3), (.12, .52))])
        m.gema(mat if g else 'perola', (0, 0, .34), rx, ry, .95 if g else .7, 8)
        if g:
            for u in range(4):
                t = tau * u / 4 + pi / 4; p, q = (rx + .18) * cos(t), (ry + .18) * sin(t); m.varre('ourov', [(p * 1.12, q * 1.12, .2), (p * 1.02, q * 1.02, .75), (p * .78, q * .78, 1.0)], (.2, .17, .08), (.2, .17, .08))
    # Oito pontas: quatro flores-de-lis altas e quatro folhas menores com pérola.
    for i in range(8):
        a = tau * i / 8; m = b.em(na_volta(a, 10.25, 7.5, 9))
        if i % 2 == 0:
            m.varre('ourov', [(0, 0, 0), (0, 1.2, .05), (0, 2.6, .12), (0, 4.2, .15), (0, 5.6, .1), (0, 6.9, 0)], (.75, .55, 1.0, 1.3, .8, .06), (.38, .34, .55, .62, .4, .05))
            for s in (-1, 1):
                m.varre('ourov', [(s * .25, .9, 0), (s * .9, 2.5, .05), (s * 1.85, 3.55, .15), (s * 2.75, 3.5, .25), (s * 3.0, 2.75, .3), (s * 2.55, 2.35, .32)], (.35, .52, .66, .56, .4, .16), (.3, .4, .48, .42, .3, .14))
                m.varre('ouroc', [(s * .3, 1.3, .1), (s * 1.05, .85, .2), (s * 1.6, .25, .2)], (.34, .3, .1), (.3, .26, .1))
            m.caixa('ouroc', (0, 1.55, .12), (2.3, .62, 1.1), .16); m.gema(GEMAS[i // 2 % 3], (0, 4.1, .55), .52, .7, .5, 6); m.bola('perola', (0, 7.2, 0), .46, 7)
        else:
            m.varre('ourov', [(0, 0, 0), (0, 1.1, .05), (0, 2.2, .12), (0, 3.6, 0)], (1.25, .6, .82, .06), (.36, .32, .46, .05))
            for s in (-1, 1): m.varre('ourov', [(s * .4, .5, 0), (s * 1.2, 1.35, .1), (s * 1.75, 1.35, .15), (s * 1.7, .8, .2)], (.36, .44, .34, .1), (.3, .34, .28, .1))
            m.bola('perola', (0, 3.9, 0), .52, 7)
        # Renda baixa ligando uma ponta à outra.
        m2 = b.em(na_volta(a + tau / 16, 10.35, 7.6, 7)); L = 2.5
        m2.varre('ouroc', [(-L, .1, 0), (-L * .6, .75, 0), (0, 1.15, 0), (L * .6, .75, 0), (L, .1, 0)], (.24,) * 5, (.26,) * 5)
    # Gorro de veludo em gomos, afundado sob os arcos.
    b.cheio('veludo', [(9.2, 6.6), (9.5, 8.6), (9.35, 10.8), (8.1, 12.9), (5.6, 14.2), (2.6, 14.6), (.6, 14.3)], 32, lambda a, y: 1 + .035 * cos(8 * a) * (y > 7))
    # Quatro meios arcos com pérolas, que sobem das flores e se encontram sob o globo.
    curva = [(9.55, 8.0), (10.0, 10.6), (9.7, 13.2), (8.2, 15.3), (5.8, 16.4), (3.0, 16.5), (.7, 15.9)]
    for i in range(4):
        a = tau * i / 4; s, c = sin(a), cos(a); m = b.em(lambda p, s=s, c=c: (p[0] * c + p[2] * s, p[1], p[2] * c - p[0] * s))
        m.varre('ourov', [(0, y, R) for R, y in curva], (.42,) * 7, (.8,) * 7, 6, (1, 0, 0))
        for j in range(9):
            t = .5 + j * .6; q = int(t); f = t - q; R, y = (curva[q][u] * (1 - f) + curva[q + 1][u] * f for u in (0, 1)); ax, ay = curva[q + 1][0] - curva[q][0], curva[q + 1][1] - curva[q][1]; h = (ax * ax + ay * ay) ** .5
            m.bola('perola', (0, y - ax / h * .5, R + ay / h * .5), .36, 6)
    b.cheio('ouroc', [(1.1, 15.6), (1.5, 16.3), (.9, 16.9)], 10); b.cheio('ourov', [(.5, 16.7), (1.35, 17.3), (1.6, 18.2), (1.35, 19.1), (.5, 19.7)], 12); b.torno('ouroc', [(1.55, 18.0), (1.78, 18.2), (1.55, 18.4)], 14)
    # Cruz pátea: quatro braços que alargam para a ponta.
    for x, y in ((0, 1), (0, -1), (1, 0), (-1, 0)): b.varre('ourov', [(x * .15, 21.2 + y * .15, 0), (x * .8, 21.2 + y * .8, 0), (x * 1.5, 21.2 + y * 1.5, 0)], (.26, .42, .78), (.3, .34, .38))
    b.em(lambda p: (p[0], p[1] + 21.2, p[2] + .25)).gema('granada', (0, 0, 0), .42, .42, .4, 6)


def cravo(m, c, r=.3, eixo='z'):
    """Rebite de cabeça redonda."""
    f = {'z': lambda p: (c[0] + p[0], c[1] + p[2], c[2] + p[1]), '-z': lambda p: (c[0] - p[0], c[1] + p[2], c[2] - p[1]), 'x': lambda p: (c[0] + p[1], c[1] + p[0], c[2] + p[2]), '-x': lambda p: (c[0] - p[1], c[1] + p[0], c[2] - p[2])}[eixo]
    m.em(f).cheio('ferroc', [(r, -.05), (r * .9, r * .4), (r * .4, r * .7)], 6)


def disco(b, r, c, inc, mat=None, raio=1.05):
    """Moeda de doze lados com orla e cunho; inc = (x, y, z) em graus."""
    A = [radians(v) for v in inc]; R = np.eye(3)
    for i, a in enumerate(A): s, q = sin(a), cos(a); R = np.array([[[1, 0, 0], [0, q, -s], [0, s, q]], [[q, 0, s], [0, 1, 0], [-s, 0, q]], [[q, -s, 0], [s, q, 0], [0, 0, 1]]][i]) @ R
    m = b.em(lambda p: tuple(R @ np.array(p) + c)); q = mat or r.choice(('moeda', 'moeda', 'moedac', 'moedae')); e = .13
    m.cheio(q, [(raio * .94, -e), (raio, -e * .5), (raio, e * .5), (raio * .94, e), (raio * .8, e), (raio * .74, e * .45)], 12); m.cheio('moedac', [(raio * .42, 0), (raio * .36, e * 1.05)], 5)


def bau(aberto, nobre=False, run=False):
    """Baú do tesouro: 0,96 x 0,60 x 0,74 m, dobradiça em (0; 0,44; -0,28), as medidas do baú da run. `nobre` é laca vermelha com ferragem dourada."""
    def faz(k):
        k.troca = dict(tabua='laca', tabuac='lacac', tabuae='lacae', ferro='ourov', ferroc='ouroc') if nobre else {}
        r = random.Random(8); W, D, H = 14.4, 8.96, 7.04; w, d = W / 2, D / 2; b = Malha(k, k.joint('Corpo', 'root', (0, 0, 0)))
        T = ('tabua', 'tabuac', 'tabua', 'tabuae')
        # Pés, rodapé e tábuas de alturas diferentes, cada uma com sua folga.
        for x in (-1, 1):
            for z in (-1, 1): b.em(lambda p, x=x, z=z: (p[0] + x * (w - .9), p[1], p[2] + z * (d - .9))).cheio('ferro', [(.75, 0), (1.05, .35), (.95, .8), (.7, 1.1)], 8)
        b.caixa('tabuae', (0, 1.35, 0), (W + .7, .8, D + .7), .25); y = 1.75
        for i, h in enumerate((1.45, 1.2, 1.5, 1.14)):
            for z in (-1, 1): b.caixa(T[(i + (z > 0)) % 4], (0, y + h / 2, z * (d - .35)), (W - .1, h - .07, .8 + r.uniform(-.08, .1)), .14)
            for x in (-1, 1): b.em(lambda p, x=x: (p[2] + x * (w - .35), p[1], -p[0])).caixa(T[(i + 2 + (x > 0)) % 4], (0, y + h / 2, 0), (D - .7, h - .07, .8 + r.uniform(-.08, .1)), .14)
            y += h
        H = y; b.caixa('breu', (0, 2.0, 0), (W - 1.2, .5, D - 1.2), .05)
        for z in (-1, 1): b.caixa('ferro', (0, H - .3, z * (d + .12)), (W + .5, .62, .32), .1)
        for x in (-1, 1): b.em(lambda p, x=x: (p[2] + x * (w + .12), p[1], -p[0])).caixa('ferro', (0, H - .3, 0), (D + .5, .62, .32), .1)
        # Cantoneiras em L, com ponta recortada, e cintas verticais.
        for x in (-1, 1):
            for z in (-1, 1):
                b.caixa('ferro', (x * (w - .55), H / 2 + .8, z * (d + .1)), (1.5, H - 1.7, .34), .1)
                b.em(lambda p, x=x: (p[2] + x * (w + .1), p[1], -p[0])).caixa('ferro', (-z * (d - .55), H / 2 + .8, 0), (1.5, H - 1.7, .34), .1)
                for yy in (2.3, 4.2, 6.1, H - .3): cravo(b, (x * (w - .55), yy, z * (d + .27)), .27, 'z' if z > 0 else '-z'); cravo(b, (x * (w + .27), yy, z * (d - .55)), .27, 'x' if x > 0 else '-x')
            for z in (-1, 1):
                b.caixa('ferro', (x * 3.7, H / 2 + .8, z * (d + .1)), (1.05, H - 1.7, .3), .1)
                for yy in (2.3, 3.8, 5.3, 6.8): cravo(b, (x * 3.7, yy, z * (d + .25)), .24, 'z' if z > 0 else '-z')
            # Alça de argola, caída no espelho.
            m = b.em(lambda p, x=x: (x * (w + .2 + p[2]), p[1], p[0])); m.gema('ferroc', (0, 5.6, 0), 1.9, .75, .3, 8)
            for q in (-1, 1): m.bola('ferro', (q * 1.25, 5.6, .45), .42, 6)
            m.varre('ferroc', [(1.35 * cos(t) * (1.1 if -1.2 < t < 0 else 1), 5.5 + 1.75 * sin(t), .55 - .15 * sin(t)) for t in (-pi * i / 8 for i in range(9))], (.26, .28, .3, .34, .38, .34, .3, .28, .26), (.26,) * 9, 6)
        # Espelho da fechadura em escudo, com moldura e buraco de chave.
        esc = [(-1.35, 7.0), (1.35, 7.0), (1.5, 5.4), (.95, 4.1), (0, 3.4), (-.95, 4.1), (-1.5, 5.4)]
        for e, z0, z1, mt in ((1, .1, .42, 'ourov'), (.76, .3, .58, 'grava')): b.aneis(mt, [[(x * e, 5.4 + (yy - 5.4) * e, d + z) for x, yy in esc] for z in (z0, z1)])
        b.aneis('breu', [[(.36 * cos(tau * i / 8), 5.45 + .36 * sin(tau * i / 8), d + z) for i in range(8)] for z in (.4, .64)]); b.aneis('breu', [[(x, yy, d + z) for x, yy in ((-.15, 5.3), (.15, 5.3), (.26, 4.45), (-.26, 4.45))] for z in (.4, .64)])
        for x, yy in ((-1.05, 6.6), (1.05, 6.6), (0, 3.95)): cravo(b, (x, yy, d + .42), .17)
        # ---- tampa em arco: aduelas em cunha, com três cintas, frisos e testeiras
        dob = (0, H, -d); tb = k.joint('Tampa', 'root', dob); g = radians(-104 if aberto else 0); s, c = sin(g), cos(g)
        t = Malha(k, tb, lambda p: (p[0], dob[1] + (p[1] - dob[1]) * c - (p[2] - dob[2]) * s, dob[2] + (p[1] - dob[1]) * s + (p[2] - dob[2]) * c)); A = 4.1; base = H + .55
        def arco(e, u): return (base + (A + e) * sin(pi * u), (d + .05 + e) * cos(pi * u))
        n = 8
        for i in range(n):
            u0, u1 = i / n + .006, (i + 1) / n - .006; f = r.uniform(-.05, .09); q = [arco(f, u0), arco(f + .05, (u0 + u1) / 2), arco(f, u1), arco(-.7, u1), arco(-.7, u0)]
            t.aneis(T[(i * 3) % 4], [[(x, yy, z) for yy, z in q] for x in (-w + .35, w - .35)])
        for x in (-1, 1):
            q = [arco(-.35, i / 10) for i in range(11)]; t.aneis('tabuae', [[(x * xx, yy, z) for yy, z in q] for xx in (w - .75, w - .05)])
        for x, l in ((-w + .35, .62), (-3.7, .52), (3.7, .52), (w - .35, .62)):
            ar = [[(x + p, *arco(e, i / 14)) for p, e in ((-l, .02), (-l, .24), (-l * .7, .34), (l * .7, .34), (l, .24), (l, .02))] for i in range(15)]; t.aneis('ferro', ar)
            for i in range(1, 8):
                yy, z = arco(.36, i / 8); a = pi * i / 8; t.em(lambda p, x=x, yy=yy, z=z, a=a: (x + p[0], yy + p[1] * sin(a) + p[2] * cos(a), z + p[1] * cos(a) - p[2] * sin(a))).cheio('ferroc', [(.26, -.05), (.23, .1), (.1, .19)], 6)
        for z in (-1, 1): t.caixa('ferro', (0, H + .3, z * (d + .05)), (W + .4, .58, .36), .1)
        for x in (-1, 1): t.em(lambda p, x=x: (p[2] + x * (w + .03), p[1], -p[0])).caixa('ferro', (0, H + .3, 0), (D + .3, .58, .36), .1)
        # Fecho que desce da tampa sobre a fechadura, dobradiças atrás.
        t.aneis('ourov', [[(x, yy, d + z) for x, yy in ((-.85, H + 1.3), (.85, H + 1.3), (.7, H - .4), (.35, H - 1.05), (-.35, H - 1.05), (-.7, H - .4))] for z in (.22, .62)]); t.em(lambda p: (p[0], p[1] + H + .4, p[2] + d + .6)).gema('granada', (0, 0, 0), .42, .42, .36, 6)
        for x in (-3.7, 3.7): b.em(lambda p, x=x: (x + p[1], H + p[0], -d - .35 + p[2])).cheio('ferroc', [(.42, -1.0), (.5, -.9), (.5, .9), (.42, 1.0)], 8)
        if not aberto and not run: return
        if run: b.caixa('fire', (0, H - 1.2, 0), (W - 2, .3, D - 2), .05)
        # ---- moedas até a boca, escorrendo por cima da borda da frente
        o = Malha(k, k.joint('Tesouro', 'root', (0, 0, 0))); alto = lambda x, z: H - .5 + 2.7 * max(0, 1 - (x / 7.6) ** 2) * max(0, 1 - ((z + .3) / 5.6) ** 2)
        o.aneis('moedae', [[(x * e, yy, z * e - .2) for x, z in ((-6.3, -3.9), (0, -4.0), (6.3, -3.9), (6.4, 0), (6.3, 3.9), (0, 4.1), (-6.3, 3.9), (-6.4, 0))] for e, yy in ((1, H - 2.5), (1, H - .7), (.72, H + .75), (.36, H + 1.6))])
        for ix in range(9):
            for iz in range(6):
                x, z = -5.7 + 1.43 * ix + r.uniform(-.4, .4), -3.4 + 1.38 * iz + r.uniform(-.35, .35); q = alto(x, z)
                disco(o, r, (x, q + .12, z), (18 * z / 3.5 + r.uniform(-15, 15), r.uniform(0, 360), -18 * x / 6 + r.uniform(-15, 15)))
        if run: return
        for x, yy, z, inc in ((-2.2, H + .15, 5.0, 35), (-1.9, H - 1.1, 5.75, 82), (2.1, H + .1, 5.05, 28), (2.5, H - .8, 5.7, 75), (5.2, H + .12, 4.9, 22)): disco(o, r, (x, yy, z), (inc, 0, r.uniform(-12, 12)))
        for x, z, e, m in ((-3.6, 2.2, .75, 'granada'), (1.4, 3.0, .62, 'safira'), (4.4, 1.4, .7, 'esmer')): o.em(lambda p, x=x, z=z: (x + p[0], alto(x, z) + .25 + p[2] * .8 + p[1] * .3, z - p[1] + p[2] * .5)).gema(m, (0, 0, 0), e, e, .7, 8)
        # Taça enfiada no monte e um colar de pérolas que cai pela frente.
        q, w2 = sin(radians(24)), cos(radians(24)); o.em(lambda p: (-3.9 + p[0] * w2 + p[1] * q, H + 1.3 + p[1] * w2 - p[0] * q, -.9 + p[2])).torno('ourov', [(.05, 0), (.42, .1), (.36, 1.3), (.95, 1.9), (1.45, 2.7), (1.55, 4.0), (1.75, 4.15), (1.35, 4.15), (1.25, 2.8), (.05, 2.1)], 12)
        for i in range(26):
            u = i / 25; x = 3.2 + 1.7 * sin(u * 3.0) + .5 * u; z = -1.0 + 7.0 * min(u / .62, 1) ** 1.05; yy = alto(x, min(z, 4.0)) + .5 if u < .55 else (H + .35 - (max(u - .62, 0)) * 11); z = min(z, 5.35); o.bola('perola', (x, yy, z), .33, 6)
    return faz


PECAS = dict(prop_abertura_coroa_02=coroa, prop_abertura_bau_aberto_01=bau(True, True), prop_abertura_bau_fechado_01=bau(False),
             prop_run_bau_madeira_02=bau(False, run=True), prop_run_bau_dourado_02=bau(False, True, True))


def build(asset: str):
    k = Kit(asset); k.b = ModelBuilder(asset, modeling_mode='free', require_integer_dimensions=False, check_coplanar=False); k.b.add_group('root')
    PECAS[asset](k); return k.b


def cor(rows, nome):
    """Pintura do lote: gravação no ouro, veio nas tábuas, ferrugem nos pregos e faces de tons diferentes nas pedras."""
    mat = nome.split('_')[0]; num = int(nome.split('_')[1][:3]); base = np.array(list(bytes.fromhex(aldeoes.PALETA[mat])), float)
    p = np.asarray(rows.model_position, float); e = np.asarray(rows.element_position, float); n = np.asarray(rows.element_normal, float); q = np.asarray(rows.normalized_position, float); tom = np.zeros(len(p))
    if mat == 'fire': return np.column_stack([np.tile(base, (len(p), 1)), np.full(len(p), 255)])
    if mat in GEMAS or mat == 'perola':
        f = ruido(np.round(n * 3) * 2.3 + num, 3); tom = (f - .45) * (1.3 if mat != 'perola' else .3)
        if mat != 'perola': tom += np.where(ruido(e * 2.2 + num, 6) > .72, .45, 0)
    elif mat.startswith(('tabua', 'laca')):
        g = np.stack([e[:, 0] * .22, e[:, 1] * 2.6 + num, e[:, 2] * 2.6], 1) if np.ptp(e[:, 0]) >= np.ptp(e[:, 2]) else np.stack([e[:, 0] * 2.6, e[:, 1] * 2.6 + num, e[:, 2] * .22], 1)
        v = ruido(g, 2); no = ruido(g * np.array([2.2, .5, .5]) + 31, 8); tom = np.select([v < .3, v < .46, v < .7], [-.3, -.1, .03], .16) - np.where(no > .84, .3, 0) - .1 * (ruido(p * .35, 4) > .6)
    elif mat.startswith('ferro'):
        v = ruido(p * .9, 5); tom = np.select([v < .34, v < .6], [-.16, 0.], .1); fer = ruido(p * .55 + 7, 9) > .68
        c = np.clip((1 + tom[:, None]) * base, 0, 255); c[fer] = c[fer] * .55 + np.array([112, 66, 38]) * .45; return np.column_stack([c, np.full(len(p), 255)])
    elif mat == 'veludo':
        a = np.arctan2(p[:, 0], p[:, 2]); tom = .16 * np.cos(8 * a) + .22 * (ruido(p * .7, 3) - .5)
    elif mat == 'pelo':
        tom = np.where(ruido(p * np.array([1.6, .8, 1.6]), 3) > .56, .07, -.05) - np.where(p[:, 1] < .9, .12, 0)
    elif mat in ('ponta', 'breu'): tom = .3 * (ruido(e * 2, 2) - .5)
    else:
        v = .6 * ruido(p * .8, 1) + .4 * ruido(p * 2.0 + 5, 2); tom = np.select([v < .34, v < .5, v < .68], [-.2, -.06, .03], .14)
        b = np.minimum(q, 1 - q); b = np.where(np.abs(n) < .5, b, 1).min(1); tom += np.where((b < .1) & (ruido(p * 1.1, 7) > .4), .16, 0)
        if mat == 'grava' and np.ptp(p[:, 0]) > 15:                 # ramo entrelaçado no aro, com folha em cada volta
            a = np.arctan2(p[:, 0], p[:, 2]); y = p[:, 1] - 5.35; o = np.cos(a * 16); fora = np.hypot(p[:, 0], p[:, 2]) > 9.75
            tom = np.where(fora & ((np.abs(y - 1.05 * o) < .26) | (np.abs(y + 1.05 * o) < .26)), -.42, tom); tom = np.where(fora & (np.abs(np.abs(y) - 1.72) < .14), -.36, tom)
        elif mat == 'grava': tom -= np.where(np.mod(np.floor(e[:, 0] * 1.6) + np.floor(e[:, 1] * 1.6), 2) < 1, .24, 0)
    tom += ((num * 7919) % 7 - 3) * .014
    return np.column_stack([np.clip((1 + tom[:, None]) * base, 0, 255), np.full(len(p), 255)])


def paint(modelo, textura):
    from Tools.TexturePainter import TexturePainter
    t = TexturePainter.from_bbmodel(modelo)
    for e in t.all_elements(): e.paint_surface_arrays(lambda rows, nome=e.name: cor(rows, nome))
    t.save(textura, edge_dilation=1)
