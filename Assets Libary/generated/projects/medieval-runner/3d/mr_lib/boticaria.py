"""Casa da boticária da Vila de Corvalto (env_vila_boticaria_01). Frente +Z, cotas em metros.

Térreo de pedra, sobrado de enxaimel avançado e torto, torrinha de canto com chapéu em cone e
estufa de vidro na lateral direita. As plantas de Aldramar só crescem com luz artificial, por isso
a estufa tem lanternas de cultivo sobre as bancadas. Usa os sólidos de casas_base.py.

As plantas são peças soltas (mr_lib/botanica_vasos.py), colocadas na cena da praça. As ervas simples de antes
continuam sendo sorteadas, mas não viram malha: `lugares` guarda onde cada uma ficava, e o resto da casa não muda.
"""
from __future__ import annotations

import math

from lib import ModelBuilder
from mr_lib import casas_base as B
from mr_lib.casas_base import Wall, add, mul, norm
from mr_lib.igreja import Obra, cunhais, fiadas

X0, X1 = -3.0, 2.1          # térreo
Z0, Z1 = -3.9, 3.0
CX, CZ = (X0 + X1) / 2, (Z0 + Z1) / 2
ZF, ZB = 3.55, -4.2         # sobrado
HU, HD = 2.85, (ZF - ZB) / 2
ZU = (ZF + ZB) / 2
BAND, TOPO, EAVE = 3.45, 5.8, 5.95
SLOPE = 1.4
RIDGE = EAVE + HU * SLOPE   # 9,94
TX, TZ, AP = -3.08, 3.3, 1.05  # torrinha: centro e apótema
T_TOP, CONE = 7.4, 11.2
E0, E1 = 2.12, 4.2         # estufa em x
G0, G1 = -3.1, 1.9          # estufa em z
EC = (E0 + E1) / 2
TAN = math.tan(math.pi / 8)


class Casa(Obra):
    """`torto` é uma deformação afim por trecho; as faces continuam planas."""
    torto = None
    oculto = False      # conta e sorteia, sem criar a malha

    def solid(self, mat, verts, faces):
        if self.oculto:
            self.n += 1
            return
        if self.torto:
            verts = [self.torto(v) for v in verts]
        super().solid(mat, verts, faces)


def giro(v, dx, dz=0.0, a=math.radians(1.6)):
    x, z = v[0] - CX, v[2] - ZU
    return (CX + x * math.cos(a) + z * math.sin(a) + dx, v[1], ZU + z * math.cos(a) - x * math.sin(a) + dz)


def sobrado(v):
    return giro(v, 0.085 * (v[1] - BAND))


def cobertura(v):
    return giro(v, 0.085 * (EAVE - BAND) - 0.075 * (v[1] - EAVE), 0.02 * (v[1] - EAVE))


def torre(v):
    return (v[0] - 0.03 * (v[1] - BAND), v[1], v[2])


def folha(h, p, d, comp, larg, mat):
    """Folha de quatro triângulos, dobrada no meio."""
    d = norm(d)
    lado = norm(B.cross(d, (0.13, 1.0, 0.07)))
    m = add(p, mul(d, comp * 0.5))
    h.solid(mat, [p, add(m, mul(lado, larg)), add(m, mul(lado, -larg)), add(add(p, mul(d, comp)), (0, -0.16 * comp, 0))],
            [(0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3)])


def solta(f):
    """Peça que hoje é um modelo à parte: anota o lugar e não desenha."""
    def g(h, x, y, z, *a, **k):
        h.lugares.append((h.part, f.__name__, tuple(round(c, 3) for c in (h.torto or (lambda v: v))((x, y, z)))))
        h.oculto = True
        f(h, x, y, z, *a, **k)
        h.oculto = False
    return g


@solta
def erva(h, x, y, z, alt, mat, n=6, flor=None):
    f0 = h.rng.uniform(0, 6.28)
    for i in range(n):
        a = f0 + i * 2.4
        s = 0.35 + 0.5 * (i / n)
        folha(h, (x, y, z), (s * math.cos(a), 1.0, s * math.sin(a)), alt * h.rng.uniform(0.75, 1.05), alt * 0.17, mat)
    if flor:
        for i in range(3):
            a = f0 + i * 2.1
            q = (x + 0.09 * math.cos(a), y + alt * (0.82 + 0.1 * i), z + 0.09 * math.sin(a))
            h.obox(flor, q, (norm((1, 1, 0)), norm((-1, 1, 0)), (0, 0, 1)), (0.045, 0.045, 0.045))


@solta
def vaso(h, x, y, z, r=0.13, a=0.2):
    v = [(x + q * s * math.cos((i + .5) * math.pi / 3), yy, z + q * s * math.sin((i + .5) * math.pi / 3))
         for yy, q, s in ((y, r, 0.72), (y + a, r, 1.0)) for i in range(6)]
    f = [(0, i, i + 1) for i in range(1, 5)] + [(6, 6 + i, 7 + i) for i in range(1, 5)]
    h.solid('barro', v, f + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)])


@solta
def maco(h, x, y, z, i):
    h.aabb('sign', x - 0.035, x + 0.035, y - 0.15, y, z - 0.035, z + 0.035)
    for k in range(5):
        a = k * 1.26 + i
        folha(h, (x, y - 0.1, z), (0.3 * math.cos(a), -1, 0.3 * math.sin(a)), 0.36, 0.06, ('folha', 'seca', 'folhb')[(i + k // 3) % 3])


def lanterna(h, x, y, z):
    """Lanterna quadrada; y é o topo da alça."""
    h.aabb('iron', x - 0.012, x + 0.012, y - 0.14, y, z - 0.012, z + 0.012)
    h.aabb('iron', x - 0.13, x + 0.13, y - 0.2, y - 0.14, z - 0.13, z + 0.13)
    h.aabb('iron', x - 0.12, x + 0.12, y - 0.52, y - 0.47, z - 0.12, z + 0.12)
    for a in (-1, 1):
        for c in (-1, 1):
            h.aabb('iron', x + a * 0.1 - 0.016, x + a * 0.1 + 0.016, y - 0.47, y - 0.2, z + c * 0.1 - 0.016, z + c * 0.1 + 0.016)
    h.aabb('glow', x - 0.08, x + 0.08, y - 0.47, y - 0.22, z - 0.08, z + 0.08)


def terreo(h):
    frente = Wall(h, (0, 0, Z1), (1, 0, 0), (0, 0, 1))
    porta = Wall(h, (0.5, 0, Z1), (1, 0, 0), (0, 0, 1))
    fundo = Wall(h, (CX, 0, Z0), (-1, 0, 0), (0, 0, -1))
    leste = Wall(h, (X1, 0, CZ), (0, 0, -1), (1, 0, 0))
    oeste = Wall(h, (X0, 0, CZ), (0, 0, 1), (-1, 0, 0))
    hz, hx = (Z1 - Z0) / 2, (X1 - X0) / 2
    h.part = 'Porta'
    a, b, y0, y1 = B.arch_door(h, porta, hw=0.7, spring=2.2, rise=0.42, thick=0.28, count=7)
    h.part = 'Terreo'
    W = B.WALL
    frente.fill(X0, X1, 0.3, B.G_TOP, [(-2.15, -0.85, 1.1, 2.4), (a + 0.5, b + 0.5, y0, y1)], mat='wall', d0=-W)
    B.stone_window(frente, -2.15, -0.85, 1.1, 2.4, 'glow')
    # Fundos: porta de serviço e janela com portadas.
    fundo.fill(-hx, hx, 0.3, B.G_TOP, [(-1.75, -0.75, 0.42, 2.4), (0.65, 1.55, 1.2, 2.25)], mat='wall', d0=-W)
    fundo.plank_door(-1.75, -0.75, 0.42, 2.4, 5, h.rng)
    for y in (0.85, 1.95):
        fundo.block('iron', -1.7, -0.95, y - 0.045, y + 0.045, -0.225, -0.18)
    fundo.block('brass', -0.95, -0.86, 1.3, 1.44, -0.23, -0.17)
    fundo.block('stone', -2.0, -0.5, 2.4, 2.68, -W, 0.06)
    for s in (-1.75, -0.75):
        for i, (p, q) in enumerate(((0.42, 1.1), (1.1, 1.75), (1.75, 2.4))):
            e = 0.2 + 0.09 * (i % 2)
            t0, t1 = (s - e, s) if s < -1 else (s, s + e)
            fundo.block('stone', t0, t1, p, q - 0.01, -W, 0.05 + 0.01 * i)
    fundo.block('stone', -1.95, -0.55, 0.0, 0.2, -0.05, 0.75)
    fundo.block('stone', -1.8, -0.7, 0.2, 0.42, -W, 0.4)
    B.stone_window(fundo, 0.65, 1.55, 1.2, 2.25, 'glow', shutters=True)
    oeste.fill(-hz, hz, 0.3, B.G_TOP, [(0.5, 1.5, 1.2, 2.3)], mat='wall', d0=-W)
    B.stone_window(oeste, 0.5, 1.5, 1.2, 2.3, 'glow', shutters=True)
    leste.fill(-hz, hz, 0.3, B.G_TOP, [], mat='wall', d0=-W)
    h.part = 'Embasamento'
    fiadas(h, frente, X0 - 0.1, X1 + 0.1, 0, 0.42, 0.09, skip=((-0.55, 1.55),))
    fiadas(h, fundo, -hx - 0.1, hx + 0.1, 0, 0.42, 0.09, skip=((-2.05, -0.45),))
    fiadas(h, oeste, -hz, hz, 0, 0.42, 0.09)
    fiadas(h, leste, -hz, hz, 0, 0.42, 0.07)
    cunhais(h, X0, X1, Z0, Z1, 0.42, B.G_TOP, ((-1, -1), (1, -1), (-1, 1), (1, 1)))
    h.part = 'Escada'
    h.aabb('stone', -0.7, 1.7, 0, 0.2, Z1 - 0.05, Z1 + 0.95)
    h.aabb('stone', -0.5, 1.5, 0.2, 0.36, Z1 - 0.05, Z1 + 0.52)
    # Barrotes que carregam o balanço, com mãos-francesas na frente e no fundo.
    h.part = 'Barrotes'
    h.aabb('oak', X0 - 0.12, X1 + 0.12, B.G_TOP - 0.02, BAND, Z0 - 0.12, Z1 + 0.12)
    for i in range(7):
        x = -1.75 + i * 0.64
        h.aabb('oak', x - 0.08, x + 0.08, 3.22, 3.46, Z1 - 0.1, ZF + 0.02 + 0.03 * (i % 2))
    for i in range(8):
        x = X0 + 0.1 + i * 0.7
        h.aabb('oak', x - 0.08, x + 0.08, 3.22, 3.46, ZB - 0.02, Z0 + 0.1)
    for i in range(9):
        z = Z0 + 0.3 + i * 0.68
        h.aabb('oak', X0 - 0.3, X0 + 0.1, 3.22, 3.46, z - 0.08, z + 0.08)
        h.aabb('oak', X1 - 0.1, X1 + 0.3, 3.22, 3.46, z - 0.08, z + 0.08)
    for x in (-0.42, 1.95):
        h.beam3('oak', (x, 2.62, Z1 + 0.04), (x, 3.24, ZF - 0.08), (1, 0, 0), 0.15, 0.15)


def empena(h, w, janela):
    """Triângulo de reboco com linha, pendural, linha alta e escoras."""
    base, tie = EAVE + 0.02, EAVE - 0.06
    half = (RIDGE - base) / SLOPE - 0.02
    w.poly('plaster', [(-half, base), (half, base), (0, RIDGE - 0.02)], -0.18, 0.0)
    w.beam(-HU - 0.05, tie, HU + 0.05, tie, w=0.24, depth=0.26, out=0.1)
    for s in (-1, 1):
        w.beam(s * (HU - 0.12), tie, 0, RIDGE - 0.2, w=0.2)
    col = 8.05
    c = (RIDGE - 0.2 - col) / SLOPE
    w.beam(-c, col, c, col, w=0.18, out=0.075)
    w.beam(0, col, 0, RIDGE - 0.25, w=0.18)
    for s in (-1, 1):
        w.beam(s * 0.62, tie, s * 0.62, col, w=0.18, depth=0.2, out=0.06)
        w.beam(s * 1.95, tie, s * 0.66, col - 0.75, w=0.16, depth=0.19, out=0.05)
    y0, y1 = 6.45, 7.65
    w.beam(-0.6, y0 - 0.08, 0.6, y0 - 0.08, w=0.15, depth=0.2, out=0.065)
    w.beam(-0.6, y1 + 0.08, 0.6, y1 + 0.08, w=0.15, depth=0.2, out=0.065)
    w.window(-0.5, 0.5, y0, y1, janela, depth=0.004, sill=False)


def andar(h):
    h.torto = sobrado
    frente = Wall(h, (CX, 0, ZF), (1, 0, 0), (0, 0, 1))
    fundo = Wall(h, (CX, 0, ZB), (-1, 0, 0), (0, 0, -1))
    leste = Wall(h, (CX + HU, 0, ZU), (0, 0, -1), (1, 0, 0))
    oeste = Wall(h, (CX - HU, 0, ZU), (0, 0, 1), (-1, 0, 0))
    h.part = 'Sobrado'
    a, b = BAND + 0.11, TOPO
    B.floor_frame(frente, -HU, HU, a, b, [(-1.0, -0.15, 4.25, 5.35, 'glow'), (0.95, 1.8, 4.25, 5.35, 'glow')])
    B.floor_frame(fundo, -HU, HU, a, b, [(-1.9, -1.1, 4.25, 5.3, 'glass'), (0.35, 1.2, 4.25, 5.3, 'glow')])
    B.floor_frame(leste, -HD, HD, a, b, [(-2.2, -1.35, 4.35, 5.35, 'glow'), (0.9, 1.75, 4.35, 5.35, 'glass')], (-0.35,))
    B.floor_frame(oeste, -HD, HD, a, b, [(0.35, 1.2, 4.25, 5.3, 'glow'), (-3.2, -2.45, 4.25, 5.3, 'glass')], (-0.7,))
    for sx in (-1, 1):
        for z, sz in ((ZF, 1), (ZB, -1)):
            x = CX + sx * (HU - 0.03)
            h.aabb('oak', x - 0.14, x + 0.14, BAND - 0.02, EAVE + 0.02, z - sz * 0.03 - 0.14, z - sz * 0.03 + 0.14)
    # Floreira com ervas sob uma janela da frente.
    h.part = 'Floreiras'
    for w, t0, t1 in ((frente, 0.9, 1.85), (fundo, 0.3, 1.25)):
        w.block('crate', t0, t1, 3.93, 4.15, 0.08, 0.36)
        for i in range(4):
            x, y, z = w.P(t0 + 0.14 + (t1 - t0 - 0.28) * i / 3, 4.13, 0.23)
            erva(h, x, y, z, 0.34, 'folhb' if i % 2 else 'folha', 5, 'flor' if i % 2 else None)
    h.torto = cobertura
    h.part = 'Empenas'
    empena(h, frente, 'glow')
    empena(h, fundo, 'glow')


def telhado(h):
    h.torto = cobertura
    h.part = 'Cobertura'
    th = math.atan(SLOPE)
    comp = (HU + 0.45) / math.cos(th)
    lo, hi = ZB - 0.4, ZF + 0.38
    for s in (-1, 1):
        down = (s * math.cos(th), -math.sin(th), 0.0)
        out = (s * math.sin(th), math.cos(th), 0.0)
        B.slate_side(h, (CX, RIDGE, 0.0), down, out, (0.0, 0.0, 1.0), lo, hi, comp)
        for z in (hi - 0.07, lo + 0.07):
            a = add((CX, RIDGE, z), add(mul(down, 0.05), mul(out, -0.02)))
            b = add((CX, RIDGE, z), add(mul(down, comp + 0.04), mul(out, -0.02)))
            h.beam3('oak', a, b, (0, 0, 1), 0.3, 0.1)
    h.obox('slate', (CX, RIDGE + 0.16, (lo + hi) / 2), (norm((1, 1, 0)), norm((-1, 1, 0)), (0, 0, 1)), (0.13, 0.13, (hi - lo) / 2 + 0.03))


def anel(h, mat, r0, r1, y0, y1, cx=TX, cz=TZ):
    k = 1 / math.cos(math.pi / 8)
    v = [(cx + r * k * math.sin((i + .5) * math.pi / 4), y, cz + r * k * math.cos((i + .5) * math.pi / 4))
         for r, y in ((r0, y0), (r1, y1)) for i in range(8)]
    f = [(0, i, i + 1) for i in range(1, 7)] + [(8, 8 + i, 9 + i) for i in range(1, 7)]
    h.solid(mat, v, f + [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)])


def torrinha(h):
    h.torto = None
    h.part = 'Misula'
    raios = (0.3, 0.46, 0.64, 0.84, 1.06)
    for i, r in enumerate(raios):
        y = 2.0 + 0.29 * i
        anel(h, 'stone', r - 0.1, r, y, y + 0.17)
        anel(h, 'quoin', r, r + 0.02, y + 0.17, y + 0.295)
    h.torto = torre
    h.part = 'Torrinha'
    e = AP * TAN
    for k in range(8):
        a = k * math.pi / 4
        n, u = (math.sin(a), 0.0, math.cos(a)), (math.cos(a), 0.0, -math.sin(a))
        w = Wall(h, add((TX, 0, TZ), mul(n, AP)), u, n)
        fora = k in (0, 1, 5, 6, 7)      # faces que olham para fora da casa
        y0 = BAND if fora else 5.6
        jan = (4.75, 6.35) if k in (0, 6, 7) else ((5.0, 6.1) if k == 5 else None)
        w.fill(-e, e, y0, T_TOP, [(-0.24, 0.24, *jan)] if jan else [], d0=-0.16)
        w.beam(-e - 0.03, T_TOP - 0.1, e + 0.03, T_TOP - 0.1, w=0.22, depth=0.2, out=0.09)
        if fora:
            w.beam(-e - 0.03, BAND + 0.1, e + 0.03, BAND + 0.1, w=0.22, depth=0.2, out=0.09)
            w.beam(-e, 4.55, e, 4.55, w=0.14, depth=0.17, out=0.06)
            w.beam(-e, BAND + 0.2, e, 4.5, w=0.13, depth=0.15, out=0.04) if k % 2 else w.beam(-e, 4.5, e, BAND + 0.2, w=0.13, depth=0.15, out=0.04)
        w.beam(-e, 6.55, e, 6.55, w=0.14, depth=0.17, out=0.06)
        if jan:
            w.window(-0.24, 0.24, *jan, 'glow', depth=-0.1, sill=False)
            for s in (-1, 1):
                w.beam(s * 0.28, jan[0] - 0.05, s * 0.28, jan[1] + 0.05, w=0.08, depth=0.14, out=0.045)
        q = add(w.P(e, 0, -0.045), (0, (y0 + T_TOP) / 2, 0))
        m = norm(add(n, (math.sin(a + math.pi / 4), 0, math.cos(a + math.pi / 4))))
        h.obox('oak', q, ((m[2], 0, -m[0]), (0, 1, 0), m), (0.085, (T_TOP - y0) / 2, 0.085))
    # Chapéu em cone, aberto na base e com a ponta caída.
    h.torto = None
    h.part = 'Chapeu'
    base, nf = T_TOP - 0.12, 9
    raio = lambda t: 1.35 * (1 - t) ** 1.3 + 0.035
    def eixo(t):
        return (TX - 0.03 * (T_TOP - BAND) - 0.95 * max(0, t - 0.45) ** 1.5, base + (CONE - base) * t, TZ + 1.25 * max(0, t - 0.45) ** 1.5)
    for i in range(nf):
        c0, c1 = eixo(i / nf), eixo((i + 1) / nf)
        r0, r1 = raio(i / nf) + 0.05, raio((i + 1) / nf)
        for k in range(8):
            a = k * math.pi / 4 + (0.0)
            f, u = (math.sin(a), 0.0, math.cos(a)), (math.cos(a), 0.0, -math.sin(a))
            j = h.rng.uniform(-0.02, 0.02) if i < 6 else 0.0
            def p(s, r, c, d, dy=0.0):
                return add(add(add(c, (0, dy, 0)), mul(u, s * r * TAN)), mul(f, r + d))
            bx = 0.012 + 0.0017 * ((h.n * 13) % 29)
            tp = 0.05 + 0.0003 * (h.n % 97)
            v = [p(-1, r1, c1, -0.03 - r1 * .4, tp), p(1, r1, c1, -0.03 - r1 * .4, tp), p(-1, r1, c1, 0, tp), p(1, r1, c1, 0, tp),
                 p(-1, r0, c0, -0.03 - r0 * .4, bx), p(1, r0, c0, -0.03 - r0 * .4, bx), p(-1, r0, c0, 0.05, j), p(1, r0, c0, 0.05, j)]
            h.solid('slate', v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    anel(h, 'oak', 1.25, 1.27, base - 0.05, base + 0.03, cx=eixo(0)[0])
    x, y, z = eixo(1)
    h.part = 'Remate'
    h.obox('brass', (x, y + 0.08, z), (norm((1, 1, 0)), norm((-1, 1, 0)), (0, 0, 1)), (0.075, 0.075, 0.075))
    h.aabb('iron', x - 0.02, x + 0.02, y + 0.1, y + 0.32, z - 0.02, z + 0.02)
    w = Wall(h, (x, y + 0.5, z), (1, 0, 0), (0, 0, 1))
    for i in range(6):      # lua crescente
        def L(t, r, c):
            g = math.radians(-140 + 280 * t) + math.pi
            return (c + r * math.cos(g), r * math.sin(g))
        a, b = i / 6, (i + 1) / 6
        m = lambda t: 0.1 * math.sin(math.pi * t) + 0.012
        w.poly('brass', [L(a, 0.2, 0), L(b, 0.2, 0), L(b, 0.2 - m(b), 0), L(a, 0.2 - m(a), 0)], -0.025, 0.025)


def chamine(h):
    """Peito encostado na parede oeste e fuste que entorta duas vezes."""
    h.torto = None
    h.part = 'Chamine'
    z, y, i = -2.35, 0.0, 0
    while y < 2.95:
        j = 0.014 * (i % 2)
        h.aabb('stone', X0 - 0.85 - j, X0 + 0.1, y, y + 0.3, z - 0.7 - j, z + 0.7 + j)
        y, i = y + 0.3, i + 1
    h.aabb('stone', X0 - 0.9, X0 + 0.1, y, y + 0.14, z - 0.76, z + 0.76)
    h.aabb('stone', X0 - 0.84, X0 + 0.1, y + 0.14, y + 0.36, z - 0.56, z + 0.56)
    y += 0.36
    def dx(yy):
        return -0.05 * (yy - 3.4) if yy < 6.6 else -0.16 + 0.13 * (yy - 6.6)
    while y < 9.5:
        j = 0.014 * (i % 2)
        o = dx(y)
        h.aabb('stone', X0 - 0.8 - j + o, X0 - 0.12 + j + o, y, y + 0.3, z - 0.4 - j, z + 0.4 + j)
        y, i = y + 0.3, i + 1
    o = dx(y)
    h.aabb('stone', X0 - 0.89 + o, X0 - 0.03 + o, y, y + 0.16, z - 0.49, z + 0.49)
    for s in (-0.2, 0.2):
        anel(h, 'barro', 0.14, 0.11, y + 0.16, y + 0.48, cx=X0 - 0.46 + o, cz=z + s)


def painel(h, w, pts, d=0.0):
    parte, h.part = h.part, 'Vidros'
    k = 0.001 * (h.n % 19)      # vidros vizinhos não dividem o mesmo plano na quina
    w.poly('vidro', [(t, y + k) for t, y in pts], d - 0.012, d + 0.012)
    h.part = parte


def estufa(h):
    h.torto = None
    h.part = 'Estufa'
    yb, ye, yr = 0.72, 2.28, 3.3
    L = (G1 - G0) / 2
    zc = (G0 + G1) / 2
    m = (E1 - E0) / 2
    lado = Wall(h, (E1, 0, zc), (0, 0, -1), (1, 0, 0))
    fr = Wall(h, (EC, 0, G1), (1, 0, 0), (0, 0, 1))
    fu = Wall(h, (EC, 0, G0), (-1, 0, 0), (0, 0, -1))
    fiadas(h, lado, -L, L, 0, yb - 0.09, 0.02)
    lado.block('stone', -L - 0.06, L + 0.06, yb - 0.09, yb, -0.25, 0.08)
    for w in (fr, fu):
        sk = ((-0.42, 0.42),) if w is fr else ()
        fiadas(h, w, -m, m, 0, yb - 0.09, 0.02) if not sk else [fiadas(h, w, a, b, 0, yb - 0.09, 0.02) for a, b in ((-m, -0.42), (0.42, m))]
        for a, b in (((-m, -0.42), (0.42, m + 0.06)) if sk else ((-m, m + 0.06),)):
            w.block('stone', a, b, yb - 0.09, yb, -0.25, 0.08)
    h.aabb('deck', E0, E1 - 0.2, 0.05, 0.12, G0 + 0.2, G1 - 0.15)
    # Esteios de carvalho e pinázios de ferro.
    for x in (E0 + 0.05, E1 - 0.06):
        for z in (G0 + 0.06, G1 - 0.06):
            h.aabb('oak', x - 0.07, x + 0.07, yb - 0.02, ye + 0.05, z - 0.07, z + 0.07)
    h.aabb('oak', E1 - 0.14, E1 + 0.04, ye, ye + 0.13, G0 - 0.05, G1 + 0.05)
    h.aabb('oak', E0 - 0.02, E0 + 0.12, ye, ye + 0.13, G0 - 0.05, G1 + 0.05)
    n = 6
    for i in range(n + 1):
        t = -L + 2 * L * i / n
        if 0 < i < n:
            lado.block('iron', t - 0.03, t + 0.03, yb, ye, -0.1, 0.0)
        if i < n:
            painel(h, lado, [(t, yb), (t + 2 * L / n, yb), (t + 2 * L / n, ye), (t, ye)], -0.06)
    lado.block('iron', -L, L, 1.72, 1.77, -0.09, -0.01)
    for w in (fr, fu):
        w.block('oak', -m, m, ye, ye + 0.12, -0.12, 0.03)
        cortes = [-m, -0.4, 0.4, m]
        for a, b in zip(cortes, cortes[1:]):
            base = 0.95 if w is fr and a == -0.4 else yb
            painel(h, w, [(a, base), (b, base), (b, ye), (a, ye)], -0.06)
        for t in (-0.4, 0.4):
            w.block('oak' if w is fr else 'iron', t - 0.045, t + 0.045, 0.12 if w is fr else yb, ye, -0.12, 0.02)
        w.block('iron', -m, m, 1.72, 1.77, -0.09, -0.01)
        painel(h, w, [(-m, ye + 0.1), (m, ye + 0.1), (0, yr)], -0.06)
        w.block('iron', -0.025, 0.025, ye + 0.1, yr - 0.03, -0.09, -0.01)
        for s in (-1, 1):
            w.beam(s * (m + 0.02), ye + 0.1, 0, yr + 0.02, w=0.1, depth=0.12, out=0.03, mat='oak')
    fr.block('plank', -0.36, 0.36, 0.14, 0.95, -0.1, -0.03)
    fr.block('brass', 0.24, 0.31, 1.18, 1.32, -0.05, 0.03)
    h.aabb('stone', EC - 0.55, EC + 0.55, 0, 0.13, G1 - 0.1, G1 + 0.55)
    # Duas águas de vidro com pinázios e cumeeira de ferro rendada.
    for s in (-1, 1):
        a, b = (EC, yr), (EC + s * (m + 0.08), ye + 0.06)
        c = norm((b[0] - a[0], b[1] - a[1], 0))
        nn = norm((s * -c[1] * s, abs(c[0]), 0)) if s > 0 else norm((c[1], abs(c[0]), 0))
        comp = math.dist(a, b)
        for i in range(n + 1):
            z = G0 + (G1 - G0) * i / n
            h.beam3('iron', (a[0], a[1], z), (b[0], b[1], z), nn, 0.05, 0.06)
            if i < n:
                parte, h.part = h.part, 'Vidros'
                h.obox('vidro', ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z + (G1 - G0) / n / 2), (c, nn, (0, 0, 1)), (comp / 2, 0.012, (G1 - G0) / n / 2))
                h.part = parte
        q = (a[0] + (b[0] - a[0]) * 0.5, a[1] + (b[1] - a[1]) * 0.5)
        h.obox('iron', (q[0], q[1], zc), (c, nn, (0, 0, 1)), (0.022, 0.03, L))
    h.aabb('iron', EC - 0.06, EC + 0.06, yr - 0.03, yr + 0.06, G0 - 0.06, G1 + 0.06)
    for i in range(9):
        z = G0 + 0.15 + (G1 - G0 - 0.3) * i / 8
        h.obox('iron', (EC, yr + 0.12, z), ((1, 0, 0), norm((0, 1, 1)), norm((0, -1, 1))), (0.015, 0.06, 0.06))
    for z in (G0 - 0.02, G1 + 0.02):
        h.aabb('iron', EC - 0.03, EC + 0.03, yr, yr + 0.26, z - 0.03, z + 0.03)
        h.obox('brass', (EC, yr + 0.32, z), (norm((1, 1, 0)), norm((-1, 1, 0)), (0, 0, 1)), (0.06, 0.06, 0.06))
    # Bancadas, vasos e ervas.
    h.part = 'Bancadas'
    for x0, x1 in ((E1 - 0.78, E1 - 0.2), (E0 + 0.1, E0 + 0.6)):
        h.aabb('oak', x0, x1, 0.78, 0.86, G0 + 0.25, G1 - 0.35)
        for z in (G0 + 0.4, zc, G1 - 0.5):
            h.aabb('oak', x0 + 0.05, x1 - 0.05, 0.1, 0.78, z - 0.05, z + 0.05)
    h.aabb('oak', E0 + 0.05, E0 + 0.36, 1.62, 1.68, G0 + 0.25, G1 - 0.35)
    h.part = 'Ervas'
    for i in range(8):
        z = G0 + 0.5 + i * 0.52
        mat, fl = (('folha', None), ('folhb', 'flor'), ('folha', 'florb'), ('folhb', None))[i % 4]
        vaso(h, E1 - 0.48, 0.86, z)
        erva(h, E1 - 0.48, 1.04, z, h.rng.uniform(0.5, 0.78), mat, 7, fl)
        if i % 2 == 0:
            vaso(h, E0 + 0.36, 0.86, z + 0.2)
            erva(h, E0 + 0.36, 1.04, z + 0.2, 0.5, 'folhb' if mat == 'folha' else 'folha', 6, 'flor')
        else:
            vaso(h, E0 + 0.22, 1.68, z, 0.1, 0.16)
            erva(h, E0 + 0.22, 1.82, z, 0.4, mat, 6)
    h.part = 'Lanternas'
    for z in (G0 + 0.9, zc, G1 - 0.9):      # luz de cultivo: calha de ferro com brasa clara
        h.aabb('iron', EC - 0.012, EC + 0.012, 2.72, yr, z - 0.012, z + 0.012)
        h.prism('iron', [(EC - 0.24, 2.58, z - 0.32), (EC + 0.24, 2.58, z - 0.32), (EC + 0.08, 2.74, z - 0.32), (EC - 0.08, 2.74, z - 0.32)], (0, 0, 0.64))
        h.aabb('glow', EC - 0.17, EC + 0.17, 2.5, 2.58, z - 0.27, z + 0.27)


def placa(h):
    """Placa pendurada: frasco de latão com um ramo, em relevo nas duas faces."""
    h.torto = None
    h.part = 'Placa'
    x = 1.98
    z0 = ZF
    h.aabb('iron', x - 0.07, x + 0.07, 3.62, 4.0, z0 - 0.1, z0 + 0.15)
    h.aabb('iron', x - 0.03, x + 0.03, 3.84, 3.9, z0, z0 + 1.12)
    h.beam3('iron', (x, 3.62, z0 + 0.1), (x, 3.86, z0 + 0.62), (1, 0, 0), 0.045, 0.045)
    h.obox('brass', (x, 3.87, z0 + 1.15), ((1, 0, 0), norm((0, 1, 1)), norm((0, -1, 1))), (0.045, 0.05, 0.05))
    for z in (z0 + 0.34, z0 + 0.92):
        h.aabb('iron', x - 0.012, x + 0.012, 3.5, 3.86, z - 0.012, z + 0.012)
    c = z0 + 0.63
    w = Wall(h, (x, 0, c), (0, 0, -1), (1, 0, 0))
    w.poly('sign', [(-0.42, 2.88), (-0.24, 2.72), (0.24, 2.72), (0.42, 2.88), (0.42, 3.5), (-0.42, 3.5)], -0.04, 0.04)
    w.block('iron', -0.44, 0.44, 3.44, 3.52, -0.055, 0.055)
    for s in (-1, 1):
        d = lambda q: tuple(sorted((s * 0.035, s * q)))
        w.poly('brass', [(-0.2, 2.9), (0.2, 2.9), (0.2, 3.0), (0.07, 3.16), (-0.07, 3.16), (-0.2, 3.0)], *d(0.075))
        w.block('brass', -0.05, 0.05, 3.15, 3.27, *d(0.07))
        w.block('brass', -0.085, 0.085, 3.26, 3.3, *d(0.085))
        w.poly('folhb', [(-0.12, 2.93), (0.12, 2.93), (0.12, 3.0), (-0.12, 3.0)], *d(0.09))
        for k in (-1, 1):
            w.poly('folhb', [(0, 3.29), (k * 0.17, 3.34), (k * 0.2, 3.42), (k * 0.06, 3.4)], *d(0.07))


def aderecos(h):
    h.torto = None
    h.part = 'Lanternas'
    for x in (-0.55, 1.62):
        h.aabb('iron', x - 0.05, x + 0.05, 2.5, 2.76, Z1 - 0.02, Z1 + 0.06)
        h.aabb('iron', x - 0.025, x + 0.025, 2.66, 2.72, Z1, Z1 + 0.36)
        lanterna(h, x, 2.68, Z1 + 0.3)
    w = Wall(h, (CX, 0, Z0), (-1, 0, 0), (0, 0, -1))
    x, _, z = w.P(-0.1, 0, 0.3)
    h.aabb('iron', x - 0.025, x + 0.025, 2.6, 2.66, z - 0.05, Z0)
    lanterna(h, x, 2.62, z)
    # Maços de ervas secando sob o balanço.
    h.part = 'Macos'
    h.aabb('oak', -2.05, -0.62, 2.93, 2.98, Z1 + 0.3, Z1 + 0.35)
    for x in (-2.0, -0.67):
        h.aabb('iron', x - 0.012, x + 0.012, 2.96, 3.24, Z1 + 0.31, Z1 + 0.335)
    for i in range(5):
        maco(h, -1.88 + i * 0.27, 2.93, Z1 + 0.325, i)
    h.part = 'Barris'
    h.cask(-2.75, Z1 + 0.62, r=0.27, h=0.7)
    erva(h, -2.75, 0.7, Z1 + 0.62, 0.62, 'folha', 8, 'florb')
    h.aabb('crate', -2.15, -1.55, 0, 0.42, Z1 + 0.3, Z1 + 0.78)
    for i in range(3):
        erva(h, -2.02 + 0.17 * i, 0.4, Z1 + 0.54, 0.36, 'folhb', 5, 'flor' if i == 1 else None)
    vaso(h, -1.25, 0, Z1 + 0.5, 0.2, 0.34)
    erva(h, -1.25, 0.32, Z1 + 0.5, 0.5, 'folha', 7)
    # Fundos: barril de chuva, lenha e caixotes.
    h.cask(1.75, Z0 - 0.5, r=0.32, h=0.95)
    for l in range(3):
        for i in range(4 - l):
            z = Z0 - 0.3 - 0.0 * i
            x = -2.75 + 0.27 * i + 0.135 * l
            h.obox('cask', (x, 0.13 + 0.23 * l, Z0 - 0.42), (norm((1, 1, 0)), norm((-1, 1, 0)), (0, 0, 1)), (0.092, 0.092, 0.34 - 0.03 * (i % 2)))
    h.aabb('crate', X0 - 0.85, X0 - 0.2, 0, 0.55, 0.9, 1.5)
    erva(h, X0 - 0.52, 0.53, 1.2, 0.5, 'folhb', 7, 'florb')
    # Trepadeira na quina dos fundos e na mísula da torrinha.
    h.part = 'Trepadeira'
    for i in range(95):
        t = i / 95
        y = 0.25 + 3.2 * t
        lado = i % 2
        s = h.rng.uniform(0.0, 0.75 * (1 - 0.55 * t))
        p, d = ((X1 + 0.07 - s, y, Z0 - 0.07), (0, 0, -1)) if lado else ((X1 + 0.07, y, Z0 - 0.02 + s * 0.8), (1, 0, 0))
        g = h.rng.uniform(-0.8, 0.8)
        folha(h, p, (d[0] * 0.5 + g * (d[2] != 0), 0.45, d[2] * 0.5 + g * (d[0] != 0)), 0.4, 0.15, ('folha', 'folhb')[i % 3 == 0])


def build(name):
    b = ModelBuilder(name, modeling_mode='free', require_integer_dimensions=False)
    b.add_group('root')
    h = Casa(b)
    h.rng.seed(2312)
    h.lugares = []
    terreo(h)
    andar(h)
    telhado(h)
    torrinha(h)
    chamine(h)
    estufa(h)
    placa(h)
    aderecos(h)
    b.lugares = h.lugares
    return b
