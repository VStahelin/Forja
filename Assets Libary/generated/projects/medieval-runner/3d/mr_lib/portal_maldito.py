"""Portal maldito da run, refeito em 29/12/2026 a pedido do Vitor (o de run_mecanicas.py tinha as peças desconexas).

Metros, 64 px/m (128 no crânio), base no chão, frente +Z. A abertura segue o véu do gate_veil.gdshader: 2 m de largura, arco pleno
de raio 1 m que nasce a 1,65 m. Tudo se apoia ou se prende em algo: aduelas encostadas no véu, runas gravadas em painéis
rebaixados, cristais presos por garras de ferro, crânio cravado na pedra-chave e correntes que vão de argola a argola.
Partes: `corpo_*_Portal` e `magia_*_Brilho` (aceso no Godot).
"""
from __future__ import annotations

import math

import numpy as np

from mr_lib import estandarte_desafio as est
from mr_lib.estandarte_desafio import Junta
from mr_lib.run_props import X, Y, Z, gira

est.COR.update(laje="575364", lajec="6b6678", lajee="423f4e", fundo="1d1a26", osso2="cbbd9a", ossoe="9c8c6c", dente="ddd2b2", cavo="17121c", chifre="6a5a4c", chifrec="b9a986", ferrop="464a54", ferroc2="6d7480")
NASCE, R0, R1, F = 1.65, 1.0, 1.44, 0.25
QUAD = [(0, 1, 2, 3), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]


def aneis(k, mat, lista, **extra):
    """Sólido convexo por anéis de mesmo número de pontos, com tampas em leque."""
    n = len(lista[0])
    v = [tuple(p) for a in lista for p in a]
    m = len(lista)
    f = [(0, i, i + 1) for i in range(1, n - 1)] + [((m - 1) * n, (m - 1) * n + i, (m - 1) * n + i + 1) for i in range(1, n - 1)] if n != 4 else [(0, 1, 2, 3), tuple((m - 1) * n + i for i in range(4))]
    f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]
    k.solid(mat, v, f, **extra)


def bloco(k, mat, x0, x1, y0, y1, z0, z1, ch=0.022):
    x0, x1 = sorted((x0, x1))
    q = lambda d, y: [(x0 + d, y, z0 + d), (x1 - d, y, z0 + d), (x1 - d, y, z1 - d), (x0 + d, y, z1 - d)]
    aneis(k, mat, [q(ch, y0), q(0, y0 + ch), q(0, y1 - ch), q(ch, y1)])


def no_arco(r, a, z):
    return (r * math.cos(a), NASCE + r * math.sin(a), z)


def cunha(k, mat, r0, r1, a0, a1, z0, z1, ch=0.024):
    """Aduela com o contorno da frente e de trás chanfrado."""
    def q(d, z):
        e, g = d / r0, d / r1
        return [no_arco(r0 + d * 0.4, a0 + e, z), no_arco(r1 - d, a0 + g, z), no_arco(r1 - d, a1 - g, z), no_arco(r0 + d * 0.4, a1 - e, z)]
    aneis(k, mat, [q(ch, z0), q(0, z0 + ch), q(0, z1 - ch), q(ch, z1)])


# ---------------------------------------------------------------- ferro
def elo(k, a, b, lado, larg=0.030, t=0.017):
    d = np.array(b, float) - a
    d /= np.linalg.norm(d)
    lado = np.array(lado, float) - d * np.dot(lado, d)
    lado /= np.linalg.norm(lado)
    n = tuple(np.cross(d, lado))
    a, b = np.array(a, float), np.array(b, float)
    c = 0.018
    for e in (-1, 1):
        k.beam3('ferrop', tuple(a + d * c + e * lado * larg), tuple(b - d * c + e * lado * larg), n, t, t)
    for p, s in ((a, 1), (b, -1)):
        k.beam3('ferroc2', tuple(p - lado * larg * 0.72), tuple(p + lado * larg * 0.72), n, t, t * 1.05)
        for e in (-1, 1):
            k.beam3('ferrop', tuple(p + e * lado * larg * 0.62), tuple(p + d * s * c * 1.3 + e * lado * larg), n, t * 0.95, t * 0.95)


def corrente(k, pts, fora=Z, passo=0.100):
    """Elos alternados ao longo de uma linha; a ponta de cada elo entra no seguinte."""
    pts = [np.array(p, float) for p in pts]
    comp = [0.0]
    for a, b in zip(pts, pts[1:]):
        comp.append(comp[-1] + np.linalg.norm(b - a))
    n = max(2, round(comp[-1] / passo))
    def em(s):
        i = min(len(pts) - 2, max(0, int(np.searchsorted(comp, s) - 1)))
        return pts[i] + (pts[i + 1] - pts[i]) * (s - comp[i]) / (comp[i + 1] - comp[i])
    for i in range(n):
        a, b = em(comp[-1] * i / n), em(comp[-1] * (i + 1) / n)
        d = (b - a) / np.linalg.norm(b - a)
        f = np.array(fora(a) if callable(fora) else fora, float)
        lado = f if i % 2 else np.cross(d, f)
        elo(k, tuple(a - d * 0.014), tuple(b + d * 0.014), lado)


def cai(a, b, folga, n=12):
    return [np.array(a) + (np.array(b) - a) * i / n - np.array((0, 4 * folga * (i / n) * (1 - i / n), 0)) for i in range(n + 1)]


def argola(k, c, n=Z, r=0.055):
    """Chapa cravada na pedra com a argola que segura a corrente."""
    c = np.array(c, float); n = np.array(n, float)
    k.cone('ferrop', tuple(c - n * 0.03), tuple(c + n * 0.020), 0.070, 0.062, 8)
    k.cone('ferroc2', tuple(c + n * 0.018), tuple(c + n * 0.050), 0.026, 0.020, 6)
    u = np.cross(n, Y) if abs(n[1]) < 0.9 else np.array(X)
    for i in range(8):
        p, q = (c + n * 0.050 + r * (u * math.cos(g) + np.array(Y) * (math.sin(g) - 0.75)) for g in (2 * math.pi * i / 8, 2 * math.pi * (i + 1) / 8))
        k.beam3('ferroc2' if i % 2 else 'ferrop', tuple(p), tuple(q), tuple(n), 0.020, 0.020)


# ---------------------------------------------------------------- pedra
RUNAS = (
    ((-.5, -1, -.5, 1), (-.5, 1, .5, .35), (.5, .35, -.5, -.1), (-.1, -.1, .55, -1)),
    ((0, -1, 0, 1), (0, .9, .6, .3), (0, .3, -.6, -.3), (-.6, -.3, 0, -.75)),
    ((-.55, -1, 0, .1), (.55, -1, 0, .1), (0, .1, 0, 1), (-.5, .45, .5, .45)),
    ((-.5, 1, .5, .4), (.5, .4, -.5, -.2), (-.5, -.2, .5, -.8), (-.5, 1, -.5, .35)),
)


def runa(k, s, x, y, w, h, i, z):
    k.part = 'magia_001_Brilho'
    for a, b, c, d in RUNAS[i]:
        k.beam3('magia', (x + s * a * w, y + b * h, z), (x + s * c * w, y + d * h, z), Z, 0.030, 0.020)
    k.part = 'corpo_001_Portal'


def pilar(k, s):
    esc = lambda: k.rng.choice(('laje', 'laje', 'lajec', 'lajee'))
    # Embasamento em dois degraus, com pedras separadas.
    for a, b in ((0.99, 1.30), (1.31, 1.66)):
        bloco(k, esc(), s * a, s * b, -0.02, 0.17, -0.37, 0.37)
    bloco(k, 'lajec', s * 0.995, s * 1.60, 0.165, 0.30, -0.32, 0.32, 0.030)
    k.aabb('fundo', s * 1.02, s * 1.46, 0.25, 1.62, -0.20, 0.20)
    # Fiadas de pedra; as de painel têm moldura e fundo rebaixado com a runa dentro.
    y = 0.305
    for j, (h, painel) in enumerate(((0.47, False), (0.235, False), (0.47, True), (0.135, False))):
        dx = (0.0, 0.018, 0.004, 0.022)[j]
        x0, x1 = 1.0, 1.50 + dx
        if painel:
            bloco(k, esc(), s * x0, s * x1, y + 0.005, y + h - 0.005, -F, 0.185)
            for a, b in ((x0, x0 + 0.095), (x1 - 0.095, x1)):
                bloco(k, 'laje', s * a, s * b, y + 0.005, y + h - 0.005, 0.18, F + 0.012, 0.014)
            for c, d in ((y + 0.005, y + 0.070), (y + h - 0.070, y + h - 0.005)):
                bloco(k, 'lajec', s * (x0 + 0.097), s * (x1 - 0.097), c, d, 0.18, F + 0.004, 0.012)
            k.aabb('fundo', s * (x0 + 0.09), s * (x1 - 0.09), y + 0.06, y + h - 0.06, 0.17, 0.200)
            runa(k, s, s * (x0 + x1) / 2, y + h / 2, 0.105, 0.130, (j + (0 if s < 0 else 1)) % 4, 0.212)
        else:
            m = 1.22 if j == 1 else 1.31
            bloco(k, esc(), s * x0, s * (m - 0.005), y + 0.005, y + h - 0.005, -F, F)
            bloco(k, esc(), s * (m + 0.005), s * x1, y + 0.005, y + h - 0.005, -F, F + 0.012)
        y += h
    # Imposta de onde nasce o arco e cinta de ferro com cravos.
    bloco(k, 'lajec', s * 0.985, s * 1.62, 1.61, 1.76, -0.31, 0.31, 0.030)
    for z in (-1, 1):
        k.aabb('ferrop', s * 1.005, s * 1.545, 1.555, 1.605, z * 0.24, z * 0.285)
        for x in (1.07, 1.27, 1.47):
            k.cone('ferroc2', (s * x, 1.58, z * 0.28), (s * x, 1.58, z * 0.305), 0.020, 0.010, 6)
    # Corrente que abraça o pilar, presa em argolas, com cadeado.
    yc = 0.895
    volta = [(s * 1.16, yc, 0.300), (s * 1.50, yc, 0.300), (s * 1.565, yc, 0.24), (s * 1.565, yc, -0.24), (s * 1.50, yc, -0.300), (s * 1.09, yc, -0.300)]
    corrente(k, volta, lambda p: (s, 0, 0) if p[0] * s > 1.53 else (0, 0, 1 if p[2] > 0 else -1))
    argola(k, (s * 1.09, yc + 0.04, F))
    argola(k, (s * 1.09, yc + 0.04, -F), (0, 0, -1))
    cadeado(k, s * 1.30, yc - 0.075, 0.345)


def cadeado(k, x, y, z):
    bloco(k, 'ferrop', x - 0.072, x + 0.072, y - 0.095, y + 0.030, z - 0.034, z + 0.034, 0.012)
    k.aabb('ferroc2', x - 0.078, x + 0.078, y - 0.012, y + 0.010, z - 0.040, z + 0.040)
    for e in (-1, 1):
        k.beam3('ferroc2', (x + e * 0.045, y + 0.02, z), (x + e * 0.045, y + 0.075, z), Z, 0.020, 0.020)
        k.beam3('ferroc2', (x + e * 0.048, y + 0.072, z), (x, y + 0.108, z), Z, 0.020, 0.020)
    k.part = 'magia_001_Brilho'
    k.cone('magia', (x, y - 0.035, z + 0.028), (x, y - 0.035, z + 0.042), 0.018, 0.018, 6)
    k.aabb('magia', x - 0.007, x + 0.007, y - 0.075, y - 0.035, z + 0.028, z + 0.041)
    k.part = 'corpo_001_Portal'


def arco(k):
    n = 11
    f = 0.008
    for i in range(n):
        a0, a1 = math.pi * i / n + f, math.pi * (i + 1) / n - f
        d = k.rng.uniform(-0.014, 0.018)
        if i == n // 2:      # pedra-chave, mais alta e saliente: segura o crânio
            cunha(k, 'lajec', R0 - 0.02, R1 + 0.13, a0 - 0.01, a1 + 0.01, -F - 0.05, F + 0.05, 0.034)
            continue
        cunha(k, ('laje', 'lajec', 'laje', 'lajee')[(i * 3) % 4], R0, R1 + d, a0, a1, -F, F + d * 0.6)
    # Fundo escuro das juntas; em quatro delas a pedra rachou e a maldição aparece.
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        cunha(k, 'fundo', R0 + 0.03, R1 - 0.05, a0, a1, -F + 0.05, F - 0.05, 0.01)
    k.part = 'magia_001_Brilho'
    for i in (2, 4, 7, 9):
        a = math.pi * i / n
        rr = np.array((-math.sin(a), math.cos(a), 0))
        for r0, r1, e in ((R0 + 0.03, R0 + 0.22, 0.012), (R0 + 0.20, R1 - 0.03, 0.009)):
            k.beam3('magia', no_arco(r0, a, 0), no_arco(r1, a, 0), Z, 2 * e, 2 * F - 0.030)
    k.part = 'corpo_001_Portal'
    # Cinta de ferro no dorso do arco, com espinhos.
    m = 22
    for i in range(1, m - 1):
        if i in (10, 11):
            continue
        a0, a1 = math.pi * i / m, math.pi * (i + 1) / m
        for z in (-0.15, 0.15):
            k.beam3('ferrop', no_arco(R1 + 0.022, a0, z), no_arco(R1 + 0.022, a1, z), Z, 0.034, 0.060)
        if i % 2 == 0 and 3 < i < 18:
            for z in (-0.15, 0.15):
                k.cone('ferroc2', no_arco(R1 + 0.030, a0, z), no_arco(R1 + 0.056, a0, z), 0.034, 0.026, 6)
                k.ponta('ferroc2', no_arco(R1 + 0.052, a0, z), no_arco(R1 + 0.190, a0, z), 0.024, 6)


def pinaculo(k, s):
    """Pilarete sobre a imposta, com a garra de ferro que segura os cristais."""
    x, y = s * 1.43, 1.755
    for h, w, m in ((0.27, 0.165, 'laje'), (0.24, 0.150, 'lajee'), (0.22, 0.136, 'laje')):
        bloco(k, m, x - w, x + w, y + 0.004, y + h - 0.004, -w - 0.03, w + 0.03, 0.020)
        y += h
    bloco(k, 'lajec', x - 0.175, x + 0.175, y, y + 0.085, -0.195, 0.195, 0.026)
    y += 0.085
    k.cone('ferrop', (x, y - 0.01, 0), (x, y + 0.055, 0), 0.150, 0.125, 8)
    k.cone('ferroc2', (x, y + 0.050, 0), (x, y + 0.080, 0), 0.142, 0.142, 8)
    k.cone('fundo', (x, y + 0.078, 0), (x, y + 0.130, 0), 0.115, 0.070, 8)
    for i in range(4):
        a = math.pi * (i + 0.5) / 2
        P = lambda r, h: (x + r * math.cos(a), y + h, r * math.sin(a))
        k.cone('ferrop', P(0.125, 0.06), P(0.185, 0.175), 0.026, 0.023, 6)
        k.cone('ferrop', P(0.184, 0.165), P(0.150, 0.300), 0.023, 0.018, 6)
        k.ponta('ferroc2', P(0.152, 0.292), P(0.080, 0.390), 0.017, 6)
    k.part = 'magia_001_Brilho'
    for a, inc, h, r in ((0, 0.0, 0.62, 0.078), (40, 0.30, 0.40, 0.054), (160, 0.34, 0.36, 0.050), (265, 0.30, 0.44, 0.054), (330, 0.42, 0.27, 0.040)):
        d = np.array((inc * math.cos(math.radians(a)), 1.0, inc * math.sin(math.radians(a))))
        d /= np.linalg.norm(d)
        p = np.array((x, y + 0.095, 0)) + 0.055 * np.array((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))) * (inc > 0)
        k.cone('magia', tuple(p), tuple(p + d * h * 0.62), r * 0.72, r, 6, base=y, alto=0.7)
        k.ponta('magia', tuple(p + d * h * 0.62), tuple(p + d * h), r, 6, 30)
        S = est.SOLIDOS[k.n]; S['base'], S['alto'] = y, 0.7
    k.part = 'corpo_001_Portal'
    argola(k, (x - s * 0.02, 2.36, 0.165))


# ---------------------------------------------------------------- crânio
def oval(c, rx, rz, y, n=12, frente=1.0):
    return [(c[0] + rx * math.sin(2 * math.pi * i / n), c[1] + y, c[2] + rz * math.cos(2 * math.pi * i / n) * (frente if math.cos(2 * math.pi * i / n) > 0 else 1)) for i in range(n)]


def cranio(k, c, t, aceso, chifres=False):
    """Crânio de frente para +Z; t é a meia largura."""
    c = np.array(c, float)
    P = lambda x, y, z: tuple(c + t * np.array((x, y, z)))
    # Calota arredondada.
    aneis(k, 'osso2', [oval(c, t * a, t * b, t * y) for y, a, b in ((-0.10, .78, .80), (0.22, .96, .98), (0.62, 1.0, 1.04), (0.98, .86, .92), (1.24, .56, .62), (1.34, .22, .26))])
    # Fundo das órbitas e do nariz, que os ossos em volta deixam rebaixado.
    k.solid('cavo', [P(*p) for p in ((-.74, -.12, .60), (.74, -.12, .60), (.78, .56, .60), (-.78, .56, .60), (-.70, -.12, 1.00), (.70, -.12, 1.00), (.74, .56, .98), (-.74, .56, .98))], QUAD)
    for s in (-1, 1):
        # Arcada da sobrancelha, inclinada para o meio: olhar bravo.
        k.solid('osso2', [P(s * x, y, z) for x, y, z in ((.06, .40, .80), (.98, .66, .50), (.98, .88, .46), (.06, .72, .80), (.06, .36, 1.22), (.92, .62, .92), (.90, .90, .84), (.06, .74, 1.12))], QUAD)
        # Maçã do rosto e osso de fora da órbita.
        k.solid('osso2', [P(s * x, y, z) for x, y, z in ((.30, -.42, .60), (.92, -.22, .36), (.96, .02, .36), (.30, -.10, .60), (.30, -.42, 1.14), (.84, -.24, .86), (.88, .02, .84), (.32, -.08, 1.10))], QUAD)
        k.solid('ossoe', [P(s * x, y, z) for x, y, z in ((.78, -.10, .30), (.99, -.10, .30), (1.0, .70, .30), (.80, .70, .30), (.78, -.10, .86), (.94, -.10, .74), (.96, .70, .74), (.80, .70, .88))], QUAD)
        # Osso do nariz, dos dois lados do buraco.
        k.solid('osso2', [P(s * x, y, z) for x, y, z in ((.16, -.20, .80), (.32, -.20, .80), (.22, .46, .80), (.02, .46, .80), (.15, -.20, 1.16), (.30, -.18, 1.08), (.16, .44, 1.12), (.02, .44, 1.20))], QUAD)
        if aceso:
            k.part = 'magia_001_Brilho'
            k.cone('magia', P(s * .52, .20, .96), P(s * .52, .20, 1.045), t * .17, t * .10, 8)
            k.part = 'corpo_001_Portal'
    # Maxilar de cima e dentes.
    aneis(k, 'osso2', [[P(x * a, y, z * b) for x, z in ((-1, .3), (1, .3), (1, .72), (.55, 1.0), (-.55, 1.0), (-1, .72))] for y, a, b in ((-.66, .52, 1.06), (-.40, .60, 1.12), (-.20, .52, 1.08))])
    for x in (-.44, -.27, -.09, .09, .27, .44):
        z = 1.10 - abs(x) ** 2 * .9
        h = .27 if abs(abs(x) - .27) < .02 else .19
        k.solid('dente', [P(x + a, y, z + b) for y, e in ((-.64, 1), (-.64 - h, .55)) for a, b in ((-.075 * e, -.10), (.075 * e, -.10), (.075 * e, .05 * e), (-.075 * e, .05 * e))], QUAD)
    if not chifres:
        return
    # Queixo aberto, com os dentes de baixo.
    for s in (-1, 1):
        k.solid('ossoe', [P(s * x, y, z) for x, y, z in ((.70, -.98, .20), (.88, -.98, .20), (.94, -.10, .10), (.76, -.10, .10), (.68, -1.04, .56), (.86, -1.00, .52), (.94, -.10, .44), (.76, -.10, .46))], QUAD)
        k.solid('osso2', [P(s * x, y, z) for x, y, z in ((.02, -1.44, .72), (.74, -1.22, .20), (.86, -.92, .20), (.02, -1.14, .72), (.02, -1.44, 1.12), (.76, -1.20, .60), (.84, -.92, .58), (.02, -1.14, 1.06))], QUAD)
    # Mento, que fecha o encontro das duas metades.
    k.solid('osso2', [P(x, y, z) for x, y, z in ((-.24, -1.46, .70), (.24, -1.46, .70), (.24, -1.10, .70), (-.24, -1.10, .70), (-.17, -1.50, 1.13), (.17, -1.50, 1.13), (.20, -1.12, 1.13), (-.20, -1.12, 1.13))], QUAD)
    for x in (-.36, -.12, .12, .36):
        y, z = -1.10 + abs(x) * .26, .98 - abs(x) * .62
        k.solid('dente', [P(x + a, y + b, z + d) for b, e in ((-.06, 1), (.16, .6)) for a, d in ((-.07 * e, -.09), (.07 * e, -.09), (.07 * e, .05 * e), (-.07 * e, .05 * e))], QUAD)


def chifre(k, s, base):
    """Chifre em anéis de crescimento, encaixado numa luva de ferro na têmpora."""
    pts = [(0.0, 0.0, 0.0), (0.16, 0.035, 0.02), (0.31, 0.11, 0.05), (0.43, 0.23, 0.08), (0.50, 0.38, 0.10), (0.51, 0.54, 0.09), (0.465, 0.69, 0.06), (0.38, 0.82, 0.02)]
    raios = [0.108, 0.106, 0.098, 0.087, 0.073, 0.057, 0.040, 0.0]
    P = lambda i: tuple(np.array(base) + np.array((s * pts[i][0], pts[i][1], pts[i][2])))
    for i in range(6):
        a, b = np.array(P(i)), np.array(P(i + 1))
        d = (b - a) / np.linalg.norm(b - a)
        k.cone('chifre' if i < 4 else 'chifrec', tuple(a - d * 0.022), tuple(b), raios[i] * 1.05, raios[i + 1] * 0.95, 9)
    k.ponta('chifrec', tuple(np.array(P(6)) - 0.02 * np.array((s * -0.5, 0.8, 0))), P(7), raios[6], 9)
    a, b = np.array(P(0)), np.array(P(1))
    d = (b - a) / np.linalg.norm(b - a)
    for u, v, r, m in ((-0.03, 0.055, 0.126, 'ferrop'), (0.050, 0.075, 0.136, 'ferroc2')):
        k.cone(m, tuple(a + d * u), tuple(a + d * v), r, r, 9)


def build(asset: str):
    k = Junta(asset, 1329)
    k.part = 'corpo_001_Portal'
    for s in (-1, 1):
        pilar(k, s)
        pinaculo(k, s)
    arco(k)
    c, t = (0.0, 2.93, 0.33), 0.285
    # Berço de ferro que prende o crânio na pedra-chave.
    k.cone('ferrop', (0, 2.98, 0.24), (0, 2.98, 0.36), 0.33, 0.30, 10)
    for i in range(10):
        a = 2 * math.pi * (i + 0.5) / 10
        k.cone('ferroc2', (0.315 * math.cos(a), 2.98 + 0.315 * math.sin(a), 0.30), (0.335 * math.cos(a), 2.98 + 0.335 * math.sin(a), 0.36), 0.026, 0.014, 6)
    cranio(k, c, t, True, True)
    for s in (-1, 1):
        chifre(k, s, (s * 0.235, 3.13, 0.35))
        argola(k, (s * 0.46, 2.925, F + 0.004))
        corrente(k, cai((s * 0.485, 2.89, 0.315), (s * 1.375, 2.33, 0.235), 0.13))
        # Oferendas ao pé do pilar: crânio, ossos e velas.
        cranio(k, (s * 1.36, 0.415, 0.40), 0.092, False)
        k.cone('ossoe', (s * 1.10, 0.195, 0.395), (s * 1.27, 0.200, 0.36), 0.020, 0.020, 6)
        for x, h in ((1.13, 0.16), (1.20, 0.10), (1.53, 0.13)):
            z = 0.335 if x != 1.20 else 0.345
            k.cone('dente', (s * x, 0.165, z), (s * x, 0.30 + h, z), 0.034, 0.029, 7)
            k.part = 'magia_001_Brilho'
            k.ponta('magia', (s * x, 0.305 + h, z), (s * x, 0.41 + h, z), 0.020, 6)
            k.part = 'corpo_001_Portal'
    return k.fecha()


# ---------------------------------------------------------------- pintura
def tinta(rows):
    num, idx = (int(x.lstrip('s')) for x in rows.face_name.split('_')[:2])
    s = est.SOLIDOS[num]
    p = np.asarray(rows.model_position, float) / est.U
    nor = np.asarray(rows.model_normal, float)[0]
    mat, poli = s['mat'], s['faces'][idx]
    borda = np.min([np.linalg.norm(p - (a + np.clip((p - a) @ (b - a) / max(1e-9, (b - a) @ (b - a)), 0, 1)[:, None] * (b - a)), axis=1) for a, b in zip(poli, np.roll(poli, -1, 0))], axis=0)
    r = est.ruido
    v = 0.66 * r(p * 9.5 + num * 0.7, 1) + 0.34 * r(p * 20 + 9, 2)
    cor = np.tile(est._rgb(mat), (len(p), 1))
    tom = est._manchas(v)
    if mat == 'magia':
        if 'base' in s:      # cristal: roxo fundo no pé e claro na ponta
            h = np.clip((p[:, 1] - s['base']) / s['alto'], 0, 1) + (r(p * 18, 4) - 0.5) * 0.30
            cor = np.where((h < 0.30)[:, None], np.array((92, 48, 168.)), np.where((h < 0.62)[:, None], np.array((142, 92, 222.)), np.array((198, 160, 255.))))
        else:
            cor = np.where((r(p * 16, 4) > 0.55)[:, None], np.array((186, 144, 250.)), np.array((150, 102, 232.)))
        tom = np.where(borda < 0.006, 0.10, 0.0)
    elif mat.startswith('laje'):
        tom = tom * 1.15 + np.where((borda < 0.018) & (r(p * 12, 6) > 0.42), 0.15, 0)
        tom = np.where(np.abs(r(p * 6 + num, 8) - 0.5) < 0.016, -0.34, tom)
        # Umidade escura que sobe do chão e a maldição que mancha a pedra.
        tom = tom - 0.26 * np.clip(0.55 - p[:, 1], 0, 0.55) / 0.55 * (0.4 + r(p * 7, 3))
        roxo = r(p * 5 + 3, 9) > 0.70
        cor[roxo] = 0.72 * cor[roxo] + 0.28 * np.array((104, 62, 160.))
    elif mat in ('osso2', 'ossoe', 'dente'):
        tom = tom * 0.70 + np.where((borda < 0.010) & (r(p * 16, 6) > 0.4), 0.10, 0)
        tom = np.where(np.abs(r(p * 15 + 2, 8) - 0.5) < 0.020, -0.26, tom)
        suja = r(p * 10 + 7, 5) > 0.68
        cor[suja] = 0.75 * cor[suja] + 0.25 * np.array((96, 74, 60.))
    elif mat.startswith('chifre'):
        ao = (p @ s['eixo'])[:, None] * s['eixo']
        q = (p - ao) * 40 + ao * 5
        tom = est._manchas(0.7 * r(q, 1) + 0.3 * v) * 1.3 + np.where(borda < 0.010, -0.16, 0)
    elif mat.startswith('ferro'):
        tom = tom * 0.8 + np.where((borda < 0.008) & (r(p * 14, 5) > 0.36), 0.22, 0)
        fer = r(p * 13 + 5, 7) > 0.76
        cor[fer] = 0.55 * cor[fer] + 0.45 * est._rgb('ferrugem')
    else:
        tom = tom * 0.4
    tom = tom + ((num * 7919) % 7 - 3) * 0.013
    return np.column_stack([np.clip((1 + tom[:, None]) * cor, 0, 255), np.full(len(p), 255)])


def faces_finas():
    build('uv')
    return [f's{n}_*' for n, d in est.SOLIDOS.items() if d['mat'] in ('osso2', 'ossoe', 'dente', 'cavo')]


def pinta(modelo, saida):
    from Tools.TexturePainter import TexturePainter
    build('pintura')
    t = TexturePainter.from_bbmodel(modelo)
    for e in t.all_elements():
        e.paint_surface_arrays(tinta)
    t.save(saida, edge_dilation=1)
