"""Igreja da Vila de Corvalto (env_vila_igreja_01). Frente +Z, cotas em metros.

Nave caiada com contrafortes de pedra e torre sineira na frente. Usa os sólidos das casas da vila
(casas_base.py), para manter o mesmo vocabulário. O reboco claro separa a igreja do Salão das
Guildas e da muralha, que são de pedra. A altura total fica perto de 13,7 m para a torre inteira
caber na câmera da tela de seleção.
"""
from __future__ import annotations

import math

from lib import ModelBuilder
from mr_lib import casas_base as B
from mr_lib.casas_base import Tavern, Wall, add, mul, norm

NX = 3.6                    # meia largura da nave
Z0, Z1 = -5.4, 3.2          # fundos e frente da nave
EAVE = 4.5
SLOPE = 0.96
RIDGE = EAVE + NX * SLOPE   # 7,96, na altura do peitoril da sineira
TX = 1.95                   # meia largura da torre
TB, TF = 1.7, 5.6           # costas e frente da torre
TC = (TB + TF) / 2
BEL0, BEL1 = 7.45, 9.55     # sineira
SPIRE = 12.75
CORES = ('vita', 'vitb', 'vitc')   # âmbar, azul, vermelho


class Obra(Tavern):
    """Cada prisma cresce alguns milímetros no sentido da extrusão, contra faces coplanares."""

    def prism(self, mat, base, e):
        k = 0.001 + 0.00006 * ((self.n * 7919) % 157)
        d = mul(norm(e), k)
        super().prism(mat, [add(p, mul(d, -1)) for p in base], add(e, mul(d, 2)))


def fiadas(h, w, t0, t1, y0, y1, out, mat='stone', skip=()):
    """Uma fiada de pedras de comprimento variado."""
    t = t0
    while t < t1 - 0.05:
        b = min(t1, t + h.rng.choice((0.5, 0.65, 0.8, 0.95)))
        if t1 - b < 0.3:
            b = t1
        if not any(a < (t + b) / 2 < c for a, c in skip):
            w.block(mat, t, b, y0, y1 - h.rng.choice((0, 0, 0.02, 0.035)), -0.2, out + h.rng.uniform(-0.02, 0.02))
        t = b


def cunhais(h, x0, x1, z0, z1, y0, y1, cantos):
    y, i = y0, 0
    while y < y1 - 0.05:
        yy = min(y1, y + 0.38)
        for sx, sz in cantos:
            lx, lz = (0.58, 0.36) if (i + (sx > 0) + (sz > 0)) % 2 else (0.36, 0.58)
            cx, cz = (x1 if sx > 0 else x0), (z1 if sz > 0 else z0)
            a, b = sorted((cx - sx * lx, cx + sx * 0.055))
            c, d = sorted((cz - sz * lz, cz + sz * 0.055))
            h.aabb('quoin', a, b, y, yy - 0.012, c, d)
        y, i = yy, i + 1


def ogiva(cx, spring, r, rise):
    def curva(t, dr=0.0):
        return (cx + (r + dr) * math.sin(t * 1.08) / math.sin(1.08),
                spring + (rise + dr * 1.2) * math.sin((1 - abs(t)) * 1.14) / math.sin(1.14))
    return curva


def moldura(w, cx, base, spring, r, rise, larg, prof, n):
    """Aduelas do arco e ombreiras de cantaria."""
    curva = ogiva(cx, spring, r, rise)
    for j in range(n):
        a, c = -1 + 2 * j / n, -1 + 2 * (j + 1) / n
        w.poly('stone', [curva(a), curva(c), curva(c, larg), curva(a, larg)], -0.1, prof + 0.014 * (j % 2))
    k = max(2, round((spring - base) / 0.5))
    for s in (-1, 1):
        for j in range(k):
            y0, y1 = base + (spring - base) * j / k, base + (spring - base) * (j + 1) / k
            a, b = sorted((cx + s * r, cx + s * (r + larg + 0.07 * (j % 2))))
            w.block('stone', a, b, y0, y1 - 0.008, -0.1, prof + 0.012 * (j % 2))


def vitral(h, w, cx, base, spring, r, rise, giro=0):
    """Janela ogival com vidros coloridos acesos, chumbo e moldura."""
    parte, h.part = h.part, 'Vitrais'
    curva = ogiva(cx, spring, r, rise)
    linhas = max(2, round((spring - base) / 0.42))
    for i in range(linhas):
        y0, y1 = base + (spring - base) * i / linhas, base + (spring - base) * (i + 1) / linhas
        for c in (0, 1):
            w.block(CORES[(i + c + giro) % 3], cx - r + r * c, cx + r * c, y0, y1, -0.05, 0.03)
    n = 6
    for i in range(n):
        a, c = curva(-1 + 2 * i / n), curva(-1 + 2 * (i + 1) / n)
        pts = [(a[0], spring), (c[0], spring), c, a]
        pts = [p for k, p in enumerate(pts) if p not in pts[:k]]
        w.poly(CORES[(i + giro) % 3], pts, -0.05, 0.03)
    w.block('iron', cx - 0.03, cx + 0.03, base, spring + rise - 0.03, 0.03, 0.075)
    for i in range(1, linhas + 1):
        y = base + (spring - base) * i / linhas
        w.block('iron', cx - r, cx + r, y - 0.024, y + 0.024, 0.03, 0.07)
    h.part = parte
    moldura(w, cx, base, spring, r, rise, 0.17, 0.17, 6)
    w.block('stone', cx - r - 0.27, cx + r + 0.27, base - 0.16, base, -0.1, 0.25)


def rosacea(h, w, y, r):
    parte, h.part = h.part, 'Vitrais'
    n = 12
    P = lambda k, q: (q * math.sin(2 * math.pi * k / n), y + q * math.cos(2 * math.pi * k / n))
    w.poly('vita', [P(k, r * 0.27) for k in range(n)], -0.05, 0.05)
    for k in range(n):
        w.poly(CORES[1 + k % 2], [P(k, r * 0.27), P(k + 1, r * 0.27), P(k + 1, r * 0.68), P(k, r * 0.68)], -0.05, 0.03)
        w.poly('vita' if k % 2 else 'vitb', [P(k, r * 0.68), P(k + 1, r * 0.68), P(k + 1, r), P(k, r)], -0.05, 0.03)
        for q in (0.68,):
            a, b = P(k, r * q), P(k + 1, r * q)
            w.beam(a[0], a[1], b[0], b[1], w=0.05, depth=0.05, out=0.08, mat='iron')
        if k % 2 == 0:
            a, b = P(k, r * 0.3), P(k, r)
            w.beam(a[0], a[1], b[0], b[1], w=0.05, depth=0.05, out=0.085, mat='iron')
    h.part = parte
    for k in range(n):
        w.poly('stone', [P(k, r), P(k + 1, r), P(k + 1, r + 0.24), P(k, r + 0.24)], -0.1, 0.18 + 0.02 * (k % 2))


def contraforte(h, w, t, larg, y_top, fundo=0.62):
    """Três corpos que recuam, cada um com pingadeira inclinada."""
    w.block('stone', t - larg - 0.07, t + larg + 0.07, 0, 0.72, -0.1, fundo + 0.12)
    alt = (y_top - 0.72) / 3
    for j in range(3):
        y, d, l = 0.72 + alt * j, fundo - 0.17 * j, larg - 0.03 * j
        w.block('quoin', t - l, t + l, y, y + alt - 0.2, -0.1, d)
        prox = d - 0.17 if j < 2 else 0.02
        base = [w.P(t - l - 0.04, y + alt - 0.21, -0.1), w.P(t - l - 0.04, y + alt - 0.21, d + 0.06),
                w.P(t - l - 0.04, y + alt - 0.12, d + 0.06), w.P(t - l - 0.04, y + alt + 0.06, prox),
                w.P(t - l - 0.04, y + alt + 0.06, -0.1)]
        h.prism('stone', base, mul(w.u, 2 * l + 0.08))


def porta(h, w):
    r, base, spring, rise = 0.92, 0.54, 2.15, 1.05
    curva = ogiva(0, spring, r, rise)
    h.part = 'Porta'
    n = 8
    for i in range(n):
        a, c = curva(-1 + 2 * i / n), curva(-1 + 2 * (i + 1) / n)
        w.poly('plank', [(a[0], base), (c[0], base), c, a], -0.06, 0.03 + 0.012 * (i % 2))
    w.block('iron', -0.025, 0.025, base, spring + rise - 0.05, 0.03, 0.075)
    for y in (0.98, 1.95):
        for s in (-1, 1):
            a, b = sorted((s * 0.12, s * (r - 0.03)))
            w.block('iron', a, b, y - 0.045, y + 0.045, 0.03, 0.085)
            for q in (0.3, 0.55, 0.78):
                w.block('brass', s * q - 0.028, s * q + 0.028, y - 0.028, y + 0.028, 0.08, 0.11)
    for s in (-1, 1):
        w.block('brass', s * 0.16 - 0.045, s * 0.16 + 0.045, 1.38, 1.58, 0.03, 0.12)
    h.part = 'Portal'
    moldura(w, 0, base, spring, r, rise, 0.2, 0.24, 8)
    moldura(w, 0, base, spring, r + 0.2, rise + 0.24, 0.2, 0.38, 8)
    for s in (-1, 1):
        a, b = sorted((s * (r - 0.03), s * (r + 0.5)))
        w.block('stone', a, b, spring - 0.09, spring + 0.07, -0.1, 0.44)
    h.part = 'Escada'
    for i in range(3):
        m = 1.75 - 0.17 * i
        w.block('stone', -m, m, 0.18 * i, 0.18 * (i + 1), -0.05, 1.45 - 0.42 * i)


def agulha(h):
    """Telhado da torre: quatro águas em fiadas, com a primeira mais aberta."""
    h.part = 'Agulha'
    def meia(y):
        base = BEL1 + 0.22
        t = (y - base) / (SPIRE - base)
        return (TX + 0.42) * (1 - t) - 0.42 * min(1, t * 5) * (1 - t) + 0.03
    n = 9
    base = BEL1 + 0.22
    ys = [base + (SPIRE - base) * i / n for i in range(n + 1)]
    for u, f in (((1, 0, 0), (0, 0, 1)), ((-1, 0, 0), (0, 0, -1)), ((0, 0, -1), (1, 0, 0)), ((0, 0, 1), (-1, 0, 0))):
        for i in range(n):
            yb, yt = ys[i], ys[i + 1] + 0.05
            ab, at = meia(ys[i]) + 0.05, meia(ys[i + 1]) + 0.0
            cortes = [-1, 1] if ab < 0.6 else ([-1, h.rng.uniform(-0.2, 0.2), 1] if ab < 1.35 else
                      [-1, h.rng.uniform(-0.45, -0.25), h.rng.uniform(0.2, 0.42), 1])
            for a, b in zip(cortes, cortes[1:]):
                q = h.rng.uniform(-0.012, 0.012)
                topo = yt + 0.0003 * (h.n % 97)
                def p(k, half, y, d):
                    return add(add((0, y, TC), mul(u, k * half)), mul(f, half + d))
                v = [p(a, at, topo, -0.1), p(b, at, topo, -0.1), p(a, at, topo, 0.0), p(b, at, topo, 0.0),
                     p(a, ab, yb, -0.1), p(b, ab, yb, -0.1), p(a, ab, yb + q, 0.06), p(b, ab, yb + q, 0.06)]
                h.solid('slate', v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    h.aabb('oak', -TX - 0.3, TX + 0.3, base - 0.06, base + 0.03, TB - 0.3, TF + 0.3)
    h.part = 'Cruz'
    h.aabb('brass', -0.13, 0.13, SPIRE - 0.12, SPIRE + 0.1, TC - 0.13, TC + 0.13)
    h.aabb('iron', -0.045, 0.045, SPIRE, SPIRE + 1.0, TC - 0.04, TC + 0.04)
    h.aabb('iron', -0.33, 0.33, SPIRE + 0.6, SPIRE + 0.69, TC - 0.035, TC + 0.035)
    w = Wall(h, (0, 0, TC), (1, 0, 0), (0, 0, 1))
    R = lambda k, q: (q * math.sin(math.pi * k / 4), SPIRE + 0.645 + q * math.cos(math.pi * k / 4))
    for k in range(8):   # o anel do sol em volta da cruz
        w.poly('brass', [R(k, 0.17), R(k + 1, 0.17), R(k + 1, 0.24), R(k, 0.24)], -0.03, 0.03)


def sineira(h):
    h.part = 'Sineira'
    h.aabb('stone', -TX - 0.13, TX + 0.13, BEL0 - 0.22, BEL0, TB - 0.13, TF + 0.13)
    e = 0.62
    for sx in (-1, 1):
        for cz, sz in ((TB, -1), (TF, 1)):
            a, b = sorted((sx * TX, sx * (TX - e)))
            c, d = sorted((cz, cz - sz * e))
            y, i = BEL0, 0
            while y < BEL1 - 0.05:
                yy = min(BEL1, y + 0.42)
                k = 0.03 * (i % 2)
                h.aabb('quoin', a - (k if sx < 0 else 0), b + (k if sx > 0 else 0), y, yy - 0.01, c - (k if sz < 0 else 0), d + (k if sz > 0 else 0))
                y, i = yy, i + 1
    m = TX - e
    for u, n, o in (((1, 0, 0), (0, 0, 1), (0, 0, TF)), ((-1, 0, 0), (0, 0, -1), (0, 0, TB)),
                    ((0, 0, -1), (1, 0, 0), (TX, 0, TC)), ((0, 0, 1), (-1, 0, 0), (-TX, 0, TC))):
        w = Wall(h, o, u, n)
        w.block('stone', -m, m, BEL0, BEL0 + 0.4, -0.3, -0.04)
        w.block('stone', -m - 0.03, m + 0.03, BEL0 + 0.4, BEL0 + 0.49, -0.36, 0.04)
        curva = ogiva(0, 8.45, m, 0.82)
        for j in range(8):
            a, c = curva(-1 + j / 4), curva(-1 + (j + 1) / 4)
            w.poly('stone', [a, c, (c[0], BEL1), (a[0], BEL1)], -0.4, -0.03 + 0.012 * (j % 2))
    h.aabb('stone', -TX - 0.1, TX + 0.1, BEL1, BEL1 + 0.17, TB - 0.1, TF + 0.1)
    h.part = 'Sino'
    h.aabb('oak', -m - 0.25, m + 0.25, 9.12, 9.32, TC - 0.11, TC + 0.11)
    h.aabb('iron', -0.09, 0.09, 8.98, 9.36, TC - 0.14, TC + 0.14)
    perfil = [(8.14, 0.64), (8.25, 0.58), (8.5, 0.43), (8.88, 0.34), (9.02, 0.19)]
    for (y0, r0), (y1, r1) in zip(perfil, perfil[1:]):
        v = [(r * math.cos((i + .5) * math.pi / 4), y, TC + r * math.sin((i + .5) * math.pi / 4)) for y, r in ((y0, r0), (y1, r1)) for i in range(8)]
        f = [tuple(range(8)), tuple(range(8, 16))] + [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)]
        f = [(0, i, i + 1) for i in range(1, 7)] + [(8, 8 + i, 9 + i) for i in range(1, 7)] + f[2:]
        h.solid('brass', v, f)
    h.aabb('iron', -0.09, 0.09, 7.98, 8.2, TC - 0.09, TC + 0.09)


def telhado(h):
    h.part = 'Cobertura'
    th = math.atan(SLOPE)
    comp = (NX + 0.42) / math.cos(th)
    lo, hi = Z0 + 0.12, Z1 - 0.12
    for s in (-1, 1):
        down = (s * math.cos(th), -math.sin(th), 0.0)
        out = (s * math.sin(th), math.cos(th), 0.0)
        B.slate_side(h, (0.0, RIDGE, 0.0), down, out, (0.0, 0.0, 1.0), lo, TB + 0.05, comp)
        # Ao lado da torre a água começa na parede dela.
        x0 = TX - 0.06
        B.slate_side(h, (s * x0, RIDGE - SLOPE * x0, 0.0), down, out, (0.0, 0.0, 1.0), TB + 0.05, hi, comp - x0 / math.cos(th))
    h.obox('slate', (0, RIDGE + 0.15, (lo + TB) / 2 + 0.02), (norm((1, 1, 0)), norm((-1, 1, 0)), (0, 0, 1)), (0.13, 0.13, (TB - lo) / 2))
    # Cimalha de pedra nas duas empenas, com pináculo nos pés e remate no fundo.
    for z, sz in ((Z1, 1), (Z0, -1)):
        for s in (-1, 1):
            y = lambda x: RIDGE + 0.17 - SLOPE * abs(x)
            x0 = TX - 0.1 if sz > 0 else 0.0
            n = 4 if sz > 0 else 7
            for i in range(n):
                a, b = x0 + (NX + 0.2 - x0) * i / n, x0 + (NX + 0.2 - x0) * (i + 1) / n
                k = 0.02 * (i % 2)
                pts = [(s * a, y(a) - 0.3), (s * b, y(b) - 0.3), (s * b, y(b) + 0.12 + k), (s * a, y(a) + 0.12 + k)]
                h.prism('stone', [(px, py, z - sz * 0.3) for px, py in pts], (0, 0, sz * (0.42 + k)))
            h.aabb('stone', *sorted((s * (NX - 0.1), s * (NX + 0.34))), EAVE - 0.42, EAVE + 0.16, *sorted((z - sz * 0.34, z + sz * 0.16)))
    h.aabb('stone', -0.2, 0.2, RIDGE + 0.1, RIDGE + 0.62, Z0 - 0.14, Z0 + 0.26)


def build(name):
    b = ModelBuilder(name, modeling_mode='free', require_integer_dimensions=False)
    b.add_group('root')
    h = Obra(b)
    h.rng.seed(1107)
    L = (Z1 - Z0) / 2
    zc = (Z1 + Z0) / 2
    frente = Wall(h, (0, 0, Z1), (1, 0, 0), (0, 0, 1))
    fundo = Wall(h, (0, 0, Z0), (-1, 0, 0), (0, 0, -1))
    leste = Wall(h, (NX, 0, zc), (0, 0, -1), (1, 0, 0))
    oeste = Wall(h, (-NX, 0, zc), (0, 0, 1), (-1, 0, 0))

    h.part = 'Nave'
    for w in (leste, oeste):
        w.block('plaster', -L, L, 0.3, EAVE, -0.35, 0)
        fiadas(h, w, -L, L, 0, 0.62, 0.12)
        w.block('stone', -L, L, EAVE - 0.2, EAVE - 0.02, -0.2, 0.15)
        # w.u muda de sentido entre os lados, mas o desenho é simétrico
        for t in (-2.87, 0.0, 2.87):
            vitral(h, w, t, 1.55, 3.05, 0.42, 0.72, giro=int(t > 0) + int(t >= 0))
    for w in (frente, fundo):
        w.block('plaster', -NX + 0.02, NX - 0.02, 0.3, EAVE, -0.35, 0)
        fiadas(h, w, -NX - 0.1, NX + 0.1, 0, 0.62, 0.12, skip=((-TX, TX),) if w is frente else ())
        if w is fundo:
            w.poly('plaster', [(-NX, EAVE - 0.02), (NX, EAVE - 0.02), (0, RIDGE)], -0.3, -0.004)
            continue
        x0 = TX - 0.14
        for s in (-1, 1):
            w.poly('plaster', [(s * x0, EAVE - 0.02), (s * NX, EAVE - 0.02), (s * x0, RIDGE - SLOPE * x0)], -0.3, -0.004)
    for s in (-1, 1):
        vitral(h, frente, s * 2.72, 1.75, 2.95, 0.3, 0.55, giro=1)
    vitral(h, fundo, 0, 1.7, 3.6, 0.72, 1.1)
    rosacea(h, fundo, 6.05, 0.5)
    h.part = 'Cunhais'
    cunhais(h, -NX, NX, Z0, Z1, 0.62, EAVE - 0.4, ((-1, -1), (1, -1), (-1, 1), (1, 1)))
    h.part = 'Contrafortes'
    for w in (leste, oeste):
        for t in (-L + 0.42, -1.43, 1.43, L - 0.42):
            contraforte(h, w, t, 0.27, 4.0)

    h.part = 'Torre'
    tf = Wall(h, (0, 0, TF), (1, 0, 0), (0, 0, 1))
    tb = Wall(h, (0, 0, TB), (-1, 0, 0), (0, 0, -1))
    tl = Wall(h, (TX, 0, TC), (0, 0, -1), (1, 0, 0))
    to = Wall(h, (-TX, 0, TC), (0, 0, 1), (-1, 0, 0))
    H = (TF - TB) / 2
    for w, m in ((tf, TX - 0.02), (tl, H), (to, H)):
        w.block('wall', -m, m, 0.2, 3.95, -0.4, 0)
        fiadas(h, w, -m, m, 0, 0.62, 0.13, skip=((-1.3, 1.3),) if w is tf else ())
    for w, m in ((tf, TX - 0.02), (tl, H), (to, H), (tb, TX - 0.02)):
        y0 = 3.95 if w is not tb else 5.4
        w.block('plaster', -m, m, y0, BEL0 - 0.15, -0.4, 0)
        w.block('stone', -m - 0.1, m + 0.1, 3.86, 4.06, -0.2, 0.13) if w is not tb else None
    porta(h, tf)
    h.part = 'Torre'
    rosacea(h, tf, 5.55, 0.8)
    for w in (tl, to):
        vitral(h, w, 0, 5.0, 6.05, 0.27, 0.5, giro=2)
    h.part = 'Cunhais'
    cunhais(h, -TX, TX, TB, TF, 0.62, 3.86, ((-1, 1), (1, 1)))
    cunhais(h, -TX, TX, TB, TF, 4.06, BEL0 - 0.22, ((-1, 1), (1, 1)))
    cunhais(h, -TX, TX, TB, TF, 7.0, BEL0 - 0.22, ((-1, -1), (1, -1)))
    sineira(h)
    agulha(h)
    telhado(h)
    h.part = 'Lanternas'
    for s in (-1, 1):
        x, y, z = s * 1.62, 2.75, TF + 0.42
        h.aabb('iron', x - 0.03, x + 0.03, y + 0.36, y + 0.42, TF - 0.05, z + 0.05)
        h.aabb('iron', x - 0.012, x + 0.012, y + 0.24, y + 0.38, z - 0.012, z + 0.012)
        h.aabb('iron', x - 0.13, x + 0.13, y + 0.19, y + 0.25, z - 0.13, z + 0.13)
        h.aabb('iron', x - 0.12, x + 0.12, y - 0.13, y - 0.08, z - 0.12, z + 0.12)
        for a in (-1, 1):
            for c in (-1, 1):
                h.aabb('iron', x + a * 0.1 - 0.016, x + a * 0.1 + 0.016, y - 0.08, y + 0.19, z + c * 0.1 - 0.016, z + c * 0.1 + 0.016)
        h.aabb('glow', x - 0.08, x + 0.08, y - 0.08, y + 0.17, z - 0.08, z + 0.08)
    return b
