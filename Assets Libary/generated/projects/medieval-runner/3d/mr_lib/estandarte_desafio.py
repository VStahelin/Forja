"""Estandarte do desafio, refeito em 26/12/2026 a pedido do Vitor (o de run_mecanicas.py era simples demais).

Metros, 64 px/m (256 no pano e no escudo, que têm desenho fino), base no chão, frente +Z, 3,8 m de altura. Base de cantaria com espadas cravadas e um escudo
encostado, mastro oitavado, travessa com correntes e dois fogaréus, pano com dobras de verdade e duas flâmulas.
Poucas malhas: `corpo_*_Mastro`, `pano_*_Bandeira` (balança, pivô na travessa) e `fire_*_Chama`. O material de cada
sólido fica em `SOLIDOS`, que a pintura consulta pelo nome da face.
"""
from __future__ import annotations

import math

import numpy as np

from lib import MeshDraft, ModelBuilder
from mr_lib.aldeoes import PALETA
from mr_lib.muralha import U, Kit
from mr_lib.pinta2 import ruido
from mr_lib.run_props import X, Y, Z, gira

COR = dict(PALETA, pedra="6f6c66", pedrac="858076", pedrae="57564f", corda="a98f63", brasa="3a2018")
TOPO, BASE_Z = 2.90, 0.190          # alto do pano e distância dele ao mastro
LARG = 1.18
SOLIDOS = {}


def _s(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


class Junta(Kit):
    """Kit da muralha que guarda os sólidos e no fim grava uma malha por parte."""

    def __init__(self, asset, seed):
        self.b = ModelBuilder(asset, modeling_mode='free', require_integer_dimensions=False, check_coplanar=False)
        self.b.add_group('root')
        self.n, self.lotes = 0, {}
        import random
        self.rng = random.Random(seed)
        self.part = 'corpo_001_Mastro'
        self.limpo = False
        SOLIDOS.clear()

    def solid(self, mat, verts, faces, livre=False, **extra):
        self.n += 1
        c = np.mean(verts, 0)
        certas = []
        for f in faces:
            p = np.array([verts[i] for i in f], float)
            nrm = sum(np.cross(p[i], p[(i + 1) % len(p)]) for i in range(len(p)))
            certas.append(tuple(f) if livre or np.dot(nrm, p.mean(0) - c) > 0 else tuple(reversed(f)))
        self.lotes.setdefault(self.part, []).append((self.n, verts, certas))
        a = np.array(verts, float)
        q = a - a.mean(0)
        SOLIDOS[self.n] = dict(mat=mat, faces=[a[list(f)] for f in certas], eixo=np.linalg.svd(q, full_matrices=False)[2][0], c=a.mean(0), limpo=self.limpo, **extra)

    def cone(self, mat, a, b, r0, r1, n=8, giro=None, **extra):
        """Tronco de cone de n lados entre dois pontos quaisquer."""
        d = np.array(b, float) - a
        d /= np.linalg.norm(d)
        u = np.cross(d, Z if abs(d[2]) < 0.9 else X)
        u /= np.linalg.norm(u)
        w = np.cross(d, u)
        g = math.pi / n if giro is None else math.radians(giro)
        v = [tuple(np.array(p) + r * (u * math.cos(g + 2 * math.pi * i / n) + w * math.sin(g + 2 * math.pi * i / n))) for p, r in ((a, r0), (b, r1)) for i in range(n)]
        tampa = [(0, i, i + 1, i + 2) for i in range(1, n - 2, 2)]
        self.solid(mat, v, tampa + [tuple(n + i for i in f) for f in tampa] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], **extra)

    def ponta(self, mat, a, b, r, n=4, giro=0):
        d = np.array(b, float) - a
        d /= np.linalg.norm(d)
        u = np.cross(d, Z if abs(d[2]) < 0.9 else X)
        u /= np.linalg.norm(u)
        w = np.cross(d, u)
        v = [tuple(np.array(a) + r * (u * math.cos(math.radians(giro) + 2 * math.pi * i / n) + w * math.sin(math.radians(giro) + 2 * math.pi * i / n))) for i in range(n)]
        base = [(0, 1, 2, 3)] if n == 4 else [(0, i, i + 1) for i in range(1, n - 1)]
        self.solid(mat, v + [tuple(b)], base + [(i, (i + 1) % n, n) for i in range(n)])

    def fecha(self):
        # A Forja recusa sólidos que se cruzam na mesma malha: cada um vai para a primeira malha onde a caixa dele cabe.
        for parte, solidos in self.lotes.items():
            malhas = []
            for num, verts, faces in solidos:
                lo, hi = np.min(verts, 0) - 0.0005, np.max(verts, 0) + 0.0005
                for caixas, d in malhas:
                    if not any((lo < h).all() and (hi > l).all() for l, h in caixas):
                        break
                else:
                    caixas, d = [], MeshDraft(closed=False)
                    malhas.append((caixas, d))
                caixas.append((lo, hi))
                for i, v in enumerate(verts):
                    d.vertex(f'{num}_{i}', tuple(round(x * U, 4) for x in v))
                for i, f in enumerate(faces):
                    d.face(f's{num}_{i}', tuple(f'{num}_{j}' for j in f))
            classe, _, junta = parte.split('_')
            for i, (_, d) in enumerate(malhas):
                self.b.add_mesh(f'{classe}_{i + 1:03d}_{junta}', 'root', d, allow_triangles=True)
        return self.b


# ---------------------------------------------------------------- base
def pedra_do_anel(k, a0, a1, r0, r1, y0, y1, ch=0.028):
    """Pedra em cunha de um anel, com o canto de cima chanfrado."""
    def P(a, r, y):
        return (r * math.sin(a), y, r * math.cos(a))
    f = 0.011 / r1
    a0, a1 = a0 + f, a1 - f
    m = ch / r1
    v = [P(a0, r0, y0), P(a1, r0, y0), P(a1, r1, y0), P(a0, r1, y0),
         P(a0, r1, y1 - ch), P(a1, r1, y1 - ch), P(a0 + m, r1 - ch, y1), P(a1 - m, r1 - ch, y1), P(a0, r0, y1), P(a1, r0, y1)]
    k.solid(k.rng.choice(('pedra', 'pedra', 'pedrac', 'pedrae')), v, [(0, 1, 2, 3), (3, 2, 5, 4), (4, 5, 7, 6), (6, 7, 9, 8), (0, 1, 9, 8), (0, 3, 4), (0, 4, 6), (0, 6, 8), (1, 2, 5), (1, 5, 7), (1, 7, 9)])


def base(k):
    for n, r0, r1, y0, y1, giro in ((9, 0.24, 0.53, -0.03, 0.155, 8), (7, 0.10, 0.375, 0.13, 0.315, 25), (5, 0.03, 0.225, 0.29, 0.43, 0)):
        cortes = [giro + 360 * (i + k.rng.uniform(-0.13, 0.13)) / n for i in range(n)]
        for i, a in enumerate(cortes):
            b = cortes[(i + 1) % n] + (360 if i == n - 1 else 0)
            pedra_do_anel(k, math.radians(a), math.radians(b), r0, r1 + k.rng.uniform(-0.018, 0.022), y0, y1 + k.rng.uniform(-0.014, 0.014))
    k.cone('terra', (0, -0.03, 0), (0, 0.29, 0), 0.40, 0.16, 8)
    # Lascas soltas e tufos no pé da base.
    for a, r, t in ((38, 0.60, 0.060), (64, 0.55, 0.040), (205, 0.60, 0.055), (292, 0.58, 0.065), (318, 0.63, 0.036)):
        x, z = r * math.sin(math.radians(a)), r * math.cos(math.radians(a))
        k.obox('pedrae', (x, t * 0.55, z), gira('y', a * 1.7), (t, t * 0.62, t * 0.8))
    for a, r in ((20, 0.56), (52, 0.58), (110, 0.55), (168, 0.56), (238, 0.57), (300, 0.55), (335, 0.57)):
        x, z = r * math.sin(math.radians(a)), r * math.cos(math.radians(a))
        for j in range(4):
            g = math.radians(a + 90 * j + 20)
            k.ponta('moss' if j % 2 else 'green', (x + 0.02 * math.sin(g), 0, z + 0.02 * math.cos(g)), (x + 0.075 * math.sin(g), 0.11 + 0.03 * j, z + 0.075 * math.cos(g)), 0.017, 3)


def espada(k, pe, topo, n):
    """Espada cravada na pedra, com o punho para cima. `n`: para onde olha o fio largo."""
    k.limpo = True
    L = math.dist(pe, topo)
    P = lambda h, lado=0, frente=0: tuple(np.array(_s(pe, topo, h / L)) + lado * w + frente * np.array(n))
    d = (np.array(topo) - pe) / L
    w = np.cross(n, d)
    g = L - 0.27
    v = [P(h, l * m, f * m) for h, m in ((0, 0.75), (g, 1.0)) for l, f in ((0.042, 0), (0, 0.013), (-0.042, 0), (0, -0.013))]
    k.solid('steel', v, [(0, 1, 2, 3), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)])
    k.obox('brass', P(g), (w, d, n), (0.055, 0.026, 0.026))
    for s in (-1, 1):
        k.beam3('brass', P(g, s * 0.05), P(g - 0.03, s * 0.135), n, 0.036, 0.034)
        k.obox('ouro', P(g - 0.034, s * 0.142), (w, d, n), (0.020, 0.024, 0.021))
    k.cone('leather', P(g + 0.02), P(g + 0.19), 0.021, 0.017, 6)
    for h in (0.05, 0.10, 0.15):
        k.cone('dark', P(g + h), P(g + h + 0.013), 0.024, 0.024, 6)
    k.cone('brass', P(g + 0.185), P(g + 0.215), 0.022, 0.036, 6)
    k.cone('ouro', P(g + 0.215), P(g + 0.255), 0.036, 0.016, 6)
    k.limpo = False


def escudo(k):
    """Escudo redondo encostado na base, com aro de aço, umbo de latão e um talho."""
    c, r = np.array((0.15, 0.445, 0.325)), 0.315
    t = math.radians(32)
    u, v, n = np.array((1.0, 0, 0)), np.array((0, math.cos(t), -math.sin(t))), np.array((0, math.sin(t), math.cos(t)))
    P = lambda x, y, z: tuple(c + x * u + y * v + z * n)
    k.cone('escudo', P(0, 0, -0.022), P(0, 0, 0.018), r, r, 12, centro=c, u=u, v=v)
    k.cone('escudo', P(0, 0, 0.018), P(0, 0, 0.040), r - 0.03, r * 0.45, 12, centro=c, u=u, v=v)
    for i in range(12):
        a, b = (2 * math.pi * (i + j) / 12 + math.pi / 12 for j in (0, 1))
        k.beam3('steel', P(r * math.cos(a), r * math.sin(a), 0), P(r * math.cos(b), r * math.sin(b), 0), tuple(n), 0.036, 0.062)
        m = (a + b) / 2
        q = r * 0.955
        k.cone('ouro' if i % 3 == 0 else 'iron', P(q * math.cos(m), q * math.sin(m), 0.028), P(q * math.cos(m), q * math.sin(m), 0.043), 0.015, 0.009, 6)
    for r0, r1, h0, h1, m in ((0.110, 0.104, 0.030, 0.052, 'iron'), (0.082, 0.070, 0.050, 0.086, 'brass'), (0.070, 0.036, 0.086, 0.112, 'ouro')):
        k.cone(m, P(0, 0, h0), P(0, 0, h1), r0, r1, 8)
    k.ponta('steel', P(0, 0, 0.110), P(0, 0, 0.165), 0.020)


# ---------------------------------------------------------------- mastro
def elo(k, a, b, lado, t=0.0105, larg=0.021):
    """Elo de corrente vazado, de quatro barras. `lado`: direção da largura."""
    d = np.array(b, float) - a
    d /= np.linalg.norm(d)
    n = tuple(np.cross(d, lado))
    s = np.array(lado) * larg
    a, b = np.array(a), np.array(b)
    for e in (-1, 1):
        k.beam3('iron', tuple(a + e * s), tuple(b + e * s), n, t * 1.6, t * 1.6)
    for p in (a, b):
        k.beam3('steel', tuple(p - s), tuple(p + s), n, t * 1.5, t * 1.5)


def corrente(k, a, b, n, folga):
    p = [np.array(_s(a, b, i / n)) - np.array((0, folga * 4 * (i / n) * (1 - i / n), 0)) for i in range(n + 1)]
    for i in range(n):
        d = p[i + 1] - p[i]
        fora = d / np.linalg.norm(d) * 0.008
        lado = np.cross(d, Z) if i % 2 else np.array(Z, float)
        elo(k, tuple(p[i] - fora), tuple(p[i + 1] + fora), tuple(lado / np.linalg.norm(lado)))


def anel(k, mat, y, h, r, cravos=0):
    k.cone(mat, (0, y, 0), (0, y + h, 0), r, r, 8)
    for i in range(cravos):
        a = 2 * math.pi * (i + 0.5) / cravos
        q = r * 0.93
        k.cone('ouro', (q * math.sin(a), y + h / 2, q * math.cos(a)), ((q + 0.018) * math.sin(a), y + h / 2, (q + 0.018) * math.cos(a)), 0.014, 0.008, 6)


def mastro(k):
    for y0, y1, r0, r1 in ((0.38, 1.32, 0.074, 0.068), (1.32, 2.36, 0.067, 0.061), (2.36, 3.34, 0.060, 0.054)):
        k.cone('oak', (0, y0, 0), (0, y1, 0), r0, r1, 8)
    anel(k, 'iron', 0.42, 0.085, 0.094, 8)
    k.cone('iron', (0, 0.505, 0), (0, 0.545, 0), 0.094, 0.076, 8)
    for y in (1.285, 2.325):
        anel(k, 'iron', y, 0.075, 0.080, 4)
        for d in (-0.012, 0.070):
            anel(k, 'brass', y + d, 0.017, 0.085)
    # Pegada de couro presa por cordas.
    k.cone('leather', (0, 1.50, 0), (0, 1.86, 0), 0.076, 0.073, 8)
    for i in range(7):
        y = 1.50 + 0.055 * i
        k.cone('corda', (0, y, 0), (0.0, y + 0.020, 0), 0.081, 0.081, 8)
    # Ponta de lança com nervura, colar e duas asas.
    anel(k, 'brass', 3.32, 0.035, 0.073)
    k.cone('iron', (0, 3.355, 0), (0, 3.45, 0), 0.060, 0.036, 8)
    anel(k, 'ouro', 3.445, 0.030, 0.048)
    for a, b, c in (((0.030, 3.46), (0.105, 3.555), (0.0, 3.86)),):
        v = [(a[0], a[1], 0), (0, a[1], 0.022), (-a[0], a[1], 0), (0, a[1], -0.022), (b[0], b[1], 0), (0, b[1], 0.026), (-b[0], b[1], 0), (0, b[1], -0.026), (0, c[1], 0)]
        k.solid('steel', v, [(0, 1, 2, 3)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)])
    for s in (-1, 1):
        k.beam3('ouro', (s * 0.04, 3.42, 0), (s * 0.145, 3.45, 0), Z, 0.034, 0.030)
        k.beam3('ouro', (s * 0.138, 3.44, 0), (s * 0.185, 3.53, 0), Z, 0.030, 0.027)
        k.ponta('ouro', (s * 0.182, 3.52, 0), (s * 0.170, 3.62, 0), 0.019, 4, 45)


def travessa(k):
    y, z = 2.99, 0.112
    for s in (-1, 1):
        k.cone('oak', (0, y, z), (s * 0.71, y, z), 0.047, 0.040, 8)
        k.cone('iron', (s * 0.40, y, z), (s * 0.435, y, z), 0.052, 0.052, 8)
        k.cone('iron', (s * 0.60, y, z), (s * 0.72, y, z), 0.050, 0.050, 8)
        k.cone('ouro', (s * 0.72, y, z), (s * 0.745, y, z), 0.062, 0.062, 8)
        k.cone('brass', (s * 0.745, y, z), (s * 0.79, y, z), 0.050, 0.030, 8)
        k.ponta('ouro', (s * 0.79, y, z), (s * 0.86, y, z), 0.030, 4, 45)
        # Mão-francesa de ferro com voluta.
        k.beam3('iron', (s * 0.045, 2.56, 0.02), (s * 0.30, 2.80, 0.045), Z, 0.036, 0.030)
        k.beam3('iron', (s * 0.29, 2.79, 0.045), (s * 0.42, 2.96, 0.090), Z, 0.036, 0.030)
        corrente(k, (s * 0.050, 3.29, 0.05), (s * 0.50, 3.05, z), 9, 0.055)
        k.cone('iron', (s * 0.50, 3.00, z), (s * 0.50, 3.06, z), 0.055, 0.020, 6)
        fogareu(k, s * 0.66, y + 0.035, z)
    # Amarração em X e nó.
    for g in (-1, 1):
        for d in (-0.026, 0.0, 0.026):
            k.beam3('corda', (-0.082 - d * 0.6, y - g * 0.075 + d, z + 0.050), (0.082 - d * 0.6, y + g * 0.075 + d, z + 0.050 + 0.006 * g), Z, 0.022, 0.022)
    k.obox('corda', (0, y, z + 0.066), gira('z', 45), (0.026, 0.026, 0.016))


def fogareu(k, x, y, z):
    """Cesto de ferro com brasas e chama, preso na ponta da travessa."""
    k.cone('iron', (x, y, z), (x, y + 0.045, z), 0.026, 0.030, 6)
    k.cone('iron', (x, y + 0.040, z), (x, y + 0.105, z), 0.040, 0.082, 8)
    k.cone('steel', (x, y + 0.100, z), (x, y + 0.122, z), 0.092, 0.092, 8)
    for i in range(6):
        a = math.pi * (i + 0.5) / 3
        c, s = math.cos(a), math.sin(a)
        k.ponta('iron', (x + 0.084 * c, y + 0.118, z + 0.084 * s), (x + 0.112 * c, y + 0.200, z + 0.112 * s), 0.013)
    for i in range(5):
        a = 2 * math.pi * i / 5
        k.obox('brasa', (x + 0.040 * math.cos(a), y + 0.125, z + 0.040 * math.sin(a)), gira('y', 50 * i), (0.024, 0.020, 0.024))
    corpo, k.part = k.part, 'fire_001_Chama'
    for dx, dz, h, r, t in ((0, 0, 0.31, 0.048, 0.02), (0.036, 0.018, 0.20, 0.032, 0.05), (-0.038, 0.010, 0.23, 0.032, -0.045), (0.006, -0.040, 0.18, 0.030, 0.0), (0.004, 0.042, 0.15, 0.028, 0.02)):
        p = (x + dx, y + 0.125, z + dz)
        q = (x + dx * 1.35, y + 0.125 + h * 0.36, z + dz * 1.35)
        k.cone('chama', p, q, r * 0.7, r, 6)
        k.ponta('chama', q, (x + dx + t, y + 0.125 + h, z + dz * 0.8), r, 6, 30)
    k.part = corpo


# ---------------------------------------------------------------- panos
def tecido(k, mat, colunas, linhas, onda, esp=0.014, **extra):
    """Pano com espessura. `colunas`: [(x, comprimento)], `linhas`: frações 0..1, `onda(x, v)`: posição (x, y, z)."""
    n, m = len(colunas), len(linhas)
    fr = [onda(x, v, L) for v in linhas for x, L in colunas]
    tr = [(x, y, z - esp) for x, y, z in fr]
    I = lambda i, j: j * n + i
    f = []
    for j in range(m - 1):
        for i in range(n - 1):
            a, b, c, d = I(i, j), I(i, j + 1), I(i + 1, j + 1), I(i + 1, j)
            f += [(a, b, c, d), tuple(n * m + q for q in (d, c, b, a))]
    borda = [I(0, j) for j in range(m)] + [I(i, m - 1) for i in range(1, n)] + [I(n - 1, j) for j in range(m - 2, -1, -1)] + [I(i, 0) for i in range(n - 2, 0, -1)]
    for a, b in zip(borda, borda[1:] + borda[:1]):
        f.append((b, a, n * m + a, n * m + b))
    k.solid(mat, fr + tr, f, livre=True, **extra)


def comprimento(x):
    """Barra em três pontas, a do meio mais comprida."""
    t = abs(x) / (LARG / 2)
    pico = 0.30 if t < 1 / 3 else 0.20
    return 1.20 + pico * (1 - abs(t * 3 - (0 if t < 1 / 3 else 2)))


def panos(k):
    k.part = 'pano_001_Bandeira'
    laco = [-0.50, -0.27, 0.27, 0.50]

    def onda(x, v, L):
        t = min(v * 1.44, 1.44)
        y = TOPO - (v / 0.78 * 1.10 if v <= 0.78 else 1.10 + (v - 0.78) / 0.22 * (L - 1.10))
        cai = min(abs(x - p) for p in laco)
        y -= 0.10 * cai * max(0.0, 1 - v * 3)
        a = 0.016 + 0.056 * v
        z = BASE_Z + a * (math.sin(9.5 * x + 0.5 + 0.7 * v) + 0.55 * math.sin(19.0 * x + 1.9 - 1.1 * v)) + 0.07 * math.sin(math.pi * min(1.0, v * 0.92)) + 0.02 * v
        return (x * (1 - 0.035 * v), y, z)

    cols = [(-LARG / 2 + LARG * i / 18, comprimento(-LARG / 2 + LARG * i / 18)) for i in range(19)]
    tecido(k, 'bandeira', cols, [0, 0.08, 0.17, 0.27, 0.38, 0.49, 0.60, 0.70, 0.78, 0.86, 0.94, 1.0], onda)
    # Laços de couro na travessa, com botão de latão.
    y, z = 2.99, 0.112
    for x in laco:
        k.aabb('leather', x - 0.032, x + 0.032, TOPO - 0.055, y + 0.030, z + 0.050, z + 0.066)
        k.aabb('leather', x - 0.032, x + 0.032, y + 0.044, y + 0.060, z - 0.050, z + 0.060)
        k.aabb('leather', x - 0.032, x + 0.032, TOPO - 0.020, y + 0.050, z - 0.064, z - 0.049)
        k.cone('ouro', (x, TOPO - 0.024, z + 0.064), (x, TOPO - 0.024, z + 0.084), 0.019, 0.011, 6)
    # Borlas nas três pontas.
    for x in (-LARG / 3, 0, LARG / 3):
        p = onda(x, 1.0, comprimento(x))
        p = (p[0], p[1] + 0.012, p[2] - 0.007)
        k.cone('ouro', p, (p[0], p[1] - 0.034, p[2]), 0.017, 0.027, 6)
        k.cone('ochre', (p[0], p[1] - 0.034, p[2]), (p[0], p[1] - 0.125, p[2]), 0.022, 0.038, 6)
    # Flâmulas nas pontas da travessa.
    for s in (-1, 1):
        def fita(x, v, L, s=s):
            y = 2.945 - v * L
            return (s * 0.655 + x * (1 - 0.15 * v) + s * 0.05 * v + 0.022 * math.sin(5 * v + s), y, 0.112 + 0.050 * math.sin(6.3 * v + 0.8 + s * 0.6) * (0.25 + v) + 1.2 * x * 0.35 * math.sin(4 * v))
        tecido(k, 'fita', [(-0.062, 1.16), (0, 0.99), (0.062, 1.10)], [i / 9 for i in range(10)], fita, 0.011, xc=s)


def build(asset: str):
    k = Junta(asset, 2612)
    base(k)
    espada(k, (0.13, 0.30, -0.20), (0.70, 1.36, -0.15), (0, 0, 1))
    espada(k, (-0.13, 0.30, -0.15), (-0.70, 1.36, -0.20), (0, 0, 1))
    escudo(k)
    mastro(k)
    travessa(k)
    panos(k)
    return k.fecha()


# ---------------------------------------------------------------- pintura
VEIO = ('oak',)
METAL = ('steel', 'iron', 'brass', 'ouro')


def _rgb(nome):
    return np.array(list(bytes.fromhex(COR[nome])), float)


def _seg(p, a, b):
    """Distância ao segmento a-b e a fração percorrida."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    t = np.clip(((p - a) @ d) / (d @ d), 0, 1)
    return np.hypot(*(p - a - t[:, None] * d).T), t


def _manchas(v, forca=1.0):
    return np.select([v < 0.36, v < 0.52, v < 0.68], [-0.15, -0.05, 0.03], 0.12) * forca


def _bandeira(p, frente):
    """Campo creme, barra vermelha com galão dourado e o brasão: espadas cruzadas sob uma coroa."""
    x, y = p[:, 0], TOPO - p[:, 1]
    fim = np.array([comprimento(v) for v in x])
    lado = LARG / 2 * (1 - 0.035 * np.clip(y / 1.4, 0, 1)) - np.abs(x)
    d = np.minimum(np.minimum(lado, y), (fim - y) * 0.72)
    nome = np.full(len(p), 'white', dtype=object)
    # Barra de baixo vermelha, a partir do campo creme.
    cunha = 1.06 + 0.10 * (1 - np.abs(x) / 0.45)
    nome[(d < 0.115) | (y > cunha)] = 'red'
    galao = (np.abs(d - 0.115) < 0.013) & (y < cunha) | (np.abs(y - cunha) < 0.014) & (d > 0.10)
    nome[galao] = 'ouro'
    nome[(d < 0.030)] = 'ouro'
    nome[(d < 0.012)] = 'brass'
    # Losangos bordados na barra lateral e na ponta do meio.
    passo = np.abs(np.mod(y, 0.14) - 0.07)
    nome[(np.abs(d - 0.073) + passo < 0.026) & (lado < 0.12) & (y > 0.13) & (y < 1.02)] = 'ouro'
    nome[(np.abs(np.mod(x + 0.07, 0.14) - 0.07) + np.abs(y - 0.073) < 0.026) & (lado > 0.12)] = 'ouro'
    for cx in (-LARG / 3, 0, LARG / 3):
        q = np.abs(x - cx) + np.abs(y - (1.27 if cx == 0 else 1.215)) * 0.8
        nome[q < 0.052] = 'ouro'
        nome[q < 0.024] = 'red'
    if frente:
        P = np.column_stack([x, y])
        c = np.array((0, 0.68))
        for s in (-1, 1):
            a, b = (s * 0.255, 0.405), (-s * 0.20, 0.885)
            dist, t = _seg(P, a, b)
            larg = np.where(t < 0.07, 0.034 * t / 0.07 + 0.006, 0.034)
            m = dist < larg
            nome[dist < larg + 0.017] = 'navy'
            nome[m] = 'plate'
            nome[m & (dist < 0.009) & (t > 0.10)] = 'blue'
            u = np.array((-s * 0.455, 0.48)) / math.hypot(0.455, 0.48)
            w = np.array((-u[1], u[0]))
            g = np.array(b)
            for q0, q1, r, mat in ((g + 0.025 * u, g + 0.125 * u, 0.018, 'leather'), (g - 0.082 * w, g + 0.082 * w, 0.021, 'ouro'), (g + 0.140 * u, g + 0.141 * u, 0.028, 'ouro')):
                dd, _ = _seg(P, q0, q1)
                nome[dd < r + 0.015] = 'navy'
                nome[dd < r] = mat
        # Coroa de três pontas.
        cy = y - 0.335
        topo = -0.052 - 0.058 * (1 - np.abs(np.mod(np.abs(x) / 0.10 + 0.5, 1) - 0.5) * 2)
        for folga, mat in ((0.016, 'navy'), (0.0, 'ouro')):
            nome[(np.abs(x) < 0.150 + folga) & (cy < 0.030 + folga) & (cy > topo - folga)] = mat
        nome[(np.abs(x) < 0.150) & (np.abs(cy) < 0.009)] = 'brass'
        for gx in (-0.10, 0, 0.10):
            nome[np.abs(x - gx) + np.abs(cy + 0.034) < 0.020] = 'red'
        # Losango no cruzamento.
        q = np.abs(x) + np.abs(y - 0.672)
        nome[q < 0.072] = 'navy'
        nome[q < 0.054] = 'red'
        nome[q < 0.022] = 'ouro'
    cor = np.array([_rgb(n) for n in nome])
    # Trama em faixas largas, sujeira que sobe da barra e remendos gastos.
    trama = np.where(np.mod(np.round(p[:, 1] * 64), 4) < 1, -0.018, 0.0)
    suja = -0.30 * np.clip((y - 0.75) / 0.75, 0, 1) * (0.45 + ruido(p * 9, 11))
    fio = np.where((ruido(p * np.array((22, 7, 7)), 3) > 0.74) & (nome != 'ouro'), -0.09, 0)
    return cor, trama + suja + fio


def tinta(rows):
    """Pinta uma face. Desenho fino (panos e escudo) é a média de 16 pontos por pixel, para o contorno sair sem degraus."""
    num = int(rows.face_name.split('_')[0][1:])
    idx = int(rows.face_name.split('_')[1])
    p = np.asarray(rows.model_position, float) / U
    nor = np.asarray(rows.model_normal, float)[0]
    if SOLIDOS[num]['mat'] not in ('bandeira', 'fita', 'escudo'):
        return _cor_da_face(num, idx, p, nor)
    a = np.cross(nor, (0, 1, 0) if abs(nor[1]) < 0.9 else (1, 0, 0))
    a = a / np.linalg.norm(a)
    b = np.cross(nor, a)
    # Janela um pouco maior que o pixel (1/256 m): amacia sem borrar.
    passos = (np.arange(4) - 1.5) / 4 * 1.3 / 256
    return np.mean([_cor_da_face(num, idx, p + i * a + j * b, nor) for i in passos for j in passos], axis=0)


def _cor_da_face(num, idx, p, nor):
    s = SOLIDOS[num]
    mat, poli = s['mat'], s['faces'][idx]
    borda = np.min([np.linalg.norm(p - (a + np.clip((p - a) @ (b - a) / max(1e-9, (b - a) @ (b - a)), 0, 1)[:, None] * (b - a)), axis=1) for a, b in zip(poli, np.roll(poli, -1, 0))], axis=0)
    q = p * 9.5
    if mat in VEIO:
        e = s['eixo']
        ao = (p @ e)[:, None] * e
        q = (p - ao) * 34 + ao * 3.0 + num * 3.7
    v = 0.66 * ruido(q, 1) + 0.34 * ruido(q * 2.1 + 9, 2)
    tom = _manchas(v)
    if s['limpo']:
        # Espadas: cor limpa, com o volume dado pelas faces. Mancha em peça fina e inclinada vira serrilhado.
        cor = np.tile(_rgb('plate' if mat == 'steel' else mat), (len(p), 1))
        tom = (ruido(p * 5, 1) - 0.5) * 0.10
    elif mat == 'bandeira':
        cor, t = _bandeira(p, nor[2] > 0)
        tom = tom * 0.42 + t
    elif mat == 'fita':
        x = np.abs(p[:, 0] - s['c'][0])
        cor = np.tile(_rgb('navy'), (len(p), 1))
        y = 2.945 - p[:, 1]
        cor[np.abs(np.mod(y, 0.24) - 0.12) + np.abs(p[:, 0] - s['xc'] * (0.655 + 0.05 * y)) * 1.2 < 0.038] = _rgb('ouro')
        cor[y > 0.90] = _rgb('red')
        tom = tom * 0.6 - 0.16 * np.clip(y - 0.4, 0, 1)
    elif mat == 'chama':
        h = np.clip((p[:, 1] - 3.15) / 0.30, 0, 1) + (ruido(p * 26, 4) - 0.5) * 0.35
        cor = np.where((h < 0.35)[:, None], np.array((255, 226, 140.)), np.where((h < 0.7)[:, None], np.array((255, 179, 71.)), np.array((255, 138, 42.))))
        tom = np.zeros(len(p))
    elif mat == 'escudo':
        d = p - s['centro']
        a, b = d @ s['u'], d @ s['v']
        cor = np.where(((a * b) > 0)[:, None], _rgb('red'), _rgb('white'))
        tabua = np.mod(a + 0.31, 0.105)
        tom = _manchas(0.6 * ruido(np.column_stack([a * 34, b * 4, a * 0]), 1) + 0.4 * v)
        tom = np.where(tabua < 0.012, -0.42, tom)
        r = np.hypot(a, b)
        cor[np.abs(r - 0.215) < 0.011] = _rgb('ouro')
        # Talhos que mostram a madeira.
        for g, h in (((-0.23, 0.10), (-0.08, 0.20)), ((0.10, -0.19), (0.20, -0.06))):
            dist, _ = _seg(np.column_stack([a, b]), g, h)
            cor[dist < 0.013] = _rgb('oak')
    else:
        cor = np.tile(_rgb(mat), (len(p), 1))
        if mat in METAL:
            tom = tom * 0.8 + np.where((borda < 0.012) & (ruido(p * 14, 5) > 0.36), 0.20, 0)
            if mat in ('iron', 'steel'):
                ferr = ruido(p * 13 + 5, 7) > (0.70 if mat == 'iron' else 0.80)
                cor[ferr] = 0.45 * cor[ferr] + 0.55 * _rgb('ferrugem')
        elif mat in ('pedra', 'pedrac', 'pedrae'):
            tom = tom * 1.15 + np.where((borda < 0.016) & (ruido(p * 12, 6) > 0.45), 0.13, 0)
            tom = np.where(np.abs(ruido(p * 7 + num, 8) - 0.5) < 0.018, -0.30, tom)
            musgo = ruido(p * 8 + 3, 9) + 0.22 * max(0.0, nor[1]) - np.clip(p[:, 1], 0, 0.5) * 0.35 > 0.70
            cor[musgo] = _rgb('moss')
        elif mat == 'oak':
            tom = tom * 1.35
            tom = np.where((borda < 0.010) & (ruido(p * 10, 6) > 0.5), tom + 0.15, tom)
        elif mat == 'corda':
            tom = tom * 0.5 + np.where(np.mod((p[:, 0] + p[:, 1] + p[:, 2]) * 64, 4) < 1.6, -0.24, 0.06)
        elif mat == 'leather':
            tom = tom + np.where((borda < 0.010) & (ruido(p * 13, 6) > 0.5), 0.14, 0)
        elif mat in ('ochre', 'moss', 'green'):
            tom = tom + np.where(np.mod(np.round(p[:, 0] * 64), 3) < 1, -0.16, 0)
    tom = tom + ((num * 7919) % 7 - 3) * 0.013
    return np.column_stack([np.clip((1 + tom[:, None]) * cor, 0, 255), np.full(len(p), 255)])


def faces_finas():
    """Faces do escudo, que tem desenho pintado e pede densidade maior."""
    build('uv')
    return [f's{n}_*' for n, d in SOLIDOS.items() if d['mat'] == 'escudo']


def pinta(modelo, saida):
    from Tools.TexturePainter import TexturePainter
    build('pintura')                     # enche SOLIDOS com a mesma numeração do modelo
    t = TexturePainter.from_bbmodel(modelo)
    for e in t.all_elements():
        e.paint_surface_arrays(tinta)
    t.save(saida, edge_dilation=1)
