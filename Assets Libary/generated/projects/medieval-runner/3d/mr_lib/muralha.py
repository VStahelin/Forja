"""Kit da muralha da Vila do Portão (direção v3, 21/12/2026).

Referência: P06/V06 em docs/arte/prompts/vila-3d.md e a praça em Imagens geradas/Vila/Vila do Portão.jpg.
Medidas em metros, gravadas em unidades da Forja (16 = 1 m). Frente em +Z (lado da rua da vila),
chão em Y = 0. Cada asset chama build(<id>) com o nome da pasta do modelo.

Peças:
- env_vila_muralha_portao_01: portaria de 18 m, centrada em X = 0 (x de -9 a 9).
- env_vila_muralha_trecho_01/02/03: fatias de cortina com 4 m (x de -2 a 2). 01 lisa,
  02 com contraforte e seteira, 03 com balcão de mata-cães sobre mísulas.
- env_vila_muralha_torre_01: torre intermediária de 4 m de frente, no mesmo módulo.

Regra de encaixe: a cortina tem 2,4 m de espessura (faces em z = ±1,2), passadiço a 6,0 m e
ameias até 7,8 m. As fiadas têm 0,5 m. Nas fiadas pares os blocos vão de -2 a 2; nas ímpares
de -1,55 a 2,45, ou seja, cada fatia entra 0,45 m na vizinha da direita. Assim as juntas
verticais não se repetem na emenda. Toda peça que termina à direita (portão, torre) fecha esse
dente; à esquerda o dente da vizinha some dentro da peça. As ameias têm período de 2 m com uma
seteira centrada em cada emenda, e o portão ocupa 18 m, múltiplo do módulo de 2 m.

Cada pedra é um sólido próprio, separado das vizinhas por juntas de 2,4 cm sobre um núcleo
recuado (`core`). Nomes: <material>_<número>_<parte>. Materiais: block (pedra de parede),
base (granito do embasamento), trim (cantaria aparelhada: aduelas, ombreiras, mísulas,
capas), core (núcleo visto nas juntas), void (fundo de seteiras e portas), iron, oak e fire.
"""
from __future__ import annotations

import math
import random

from lib import ModelBuilder, MeshDraft

U = 16.0
COURSE = 0.5
SHIFT = 0.45
HALF = 2.0            # meia frente do módulo
T = 1.2               # meia espessura da cortina
WALK = 6.0            # passadiço da cortina
GAP = 0.012           # meia junta

Y = (0.0, 1.0, 0.0)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def mul(a, k):
    return tuple(x * k for x in a)


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(a):
    n = math.sqrt(sum(x * x for x in a))
    return tuple(x / n for x in a)


class Kit:
    def __init__(self, asset: str, seed: int):
        self.b = ModelBuilder(asset, modeling_mode="free", require_integer_dimensions=False)
        self.b.add_group("root")
        self.n = 0
        self.rng = random.Random(seed)
        self.part = "Muro"

    def solid(self, mat, verts, faces):
        self.n += 1
        verts = [(v[0], v[1] + 0.004, v[2]) for v in verts]
        c = tuple(sum(v[k] for v in verts) / len(verts) for k in range(3))
        d = MeshDraft(closed=True)
        for i, v in enumerate(verts):
            d.vertex(str(i), tuple(round(x * U, 4) for x in v))
        for i, f in enumerate(faces):
            pts = [verts[k] for k in f]
            nrm = [0.0, 0.0, 0.0]
            for j, p in enumerate(pts):
                q = pts[(j + 1) % len(pts)]
                nrm[0] += (p[1] - q[1]) * (p[2] + q[2])
                nrm[1] += (p[2] - q[2]) * (p[0] + q[0])
                nrm[2] += (p[0] - q[0]) * (p[1] + q[1])
            fc = tuple(sum(p[k] for p in pts) / len(pts) for k in range(3))
            if dot(nrm, sub(fc, c)) < 0:
                f = tuple(reversed(f))
            d.face('f%d' % i, tuple(map(str, f)))
        self.b.add_mesh(f'{mat}_{self.n:04d}_{self.part}', 'root', d, allow_triangles=True)

    def obox(self, mat, c, axes, half):
        eps = 0.0006 + 0.00004 * ((self.n * 7919) % 157)
        half = tuple(x + eps for x in half)
        verts = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    verts.append(tuple(c[k] + sx * half[0] * axes[0][k] + sy * half[1] * axes[1][k]
                                       + sz * half[2] * axes[2][k] for k in range(3)))
        faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        self.solid(mat, verts, faces)

    def aabb(self, mat, x0, x1, y0, y1, z0, z1):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        self.obox(mat, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
                  ((1, 0, 0), (0, 1, 0), (0, 0, 1)), ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2))

    def beam3(self, mat, a, b, n, w, d):
        L = math.dist(a, b)
        ax = norm(sub(b, a))
        ay = norm(cross(n, ax))
        self.obox(mat, mul(add(a, b), 0.5), (ax, ay, n), (L / 2, w / 2, d / 2))

    def prism(self, mat, base, e):
        k = len(base)
        verts = list(base) + [add(p, e) for p in base]
        faces = [(0, i, i + 1) for i in range(1, k - 1)]
        faces += [(k, k + i + 1, k + i) for i in range(1, k - 1)]
        faces += [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
        self.solid(mat, verts, faces)


class Face:
    """Plano de parede: t corre ao longo de `u`, y sobe, `n` aponta para fora."""

    def __init__(self, k: Kit, origin, u, n):
        self.k, self.o, self.u, self.n = k, origin, u, n

    def P(self, t, y, d=0.0):
        return add(add(self.o, mul(self.u, t)), add((0, y, 0), mul(self.n, d)))

    def block(self, mat, t0, t1, y0, y1, d0, d1):
        t0, t1 = sorted((t0, t1))
        c = self.P((t0 + t1) / 2, (y0 + y1) / 2, (d0 + d1) / 2)
        self.k.obox(mat, c, (self.u, Y, self.n), ((t1 - t0) / 2, abs(y1 - y0) / 2, abs(d1 - d0) / 2))

    def poly(self, mat, pts, d0, d1):
        base = [self.P(t, y, d0) for t, y in pts]
        self.k.prism(mat, base, mul(self.n, d1 - d0))

    def lay(self, spans, y0, y1, holes=(), mat='block', depth=0.40, out=0.0, clip=None,
            lengths=(0.6, 0.75, 0.9, 1.05, 1.25), course=COURSE, bulge=0.035):
        """Assenta fiadas de pedra. `spans(c)` devolve o trecho (a, b) da fiada de índice global c."""
        rng = self.k.rng
        c = int(math.floor(y0 / course + 1e-6))
        while c * course < y1 - 1e-6:
            ys, ye = max(y0, c * course), min(y1, (c + 1) * course)
            if ye - ys < 0.05:
                c += 1
                continue
            a, b = spans(c)
            cuts = [(a, b)]
            for h0, h1, v0, v1 in holes:
                if v0 < ye - 1e-6 and v1 > ys + 1e-6:
                    nxt = []
                    for s0, s1 in cuts:
                        if h0 > s0:
                            nxt.append((s0, min(s1, h0)))
                        if h1 < s1:
                            nxt.append((max(s0, h1), s1))
                    cuts = [s for s in nxt if s[1] - s[0] > 0.05]
            for s0, s1 in cuts:
                t = s0
                while t < s1 - 1e-6:
                    L = rng.choice(lengths)
                    t1 = min(s1, t + L)
                    if s1 - t1 < 0.35:
                        t1 = s1
                    lo, hi = t, t1
                    if clip:
                        lo, hi = max(lo, clip[0]), min(hi, clip[1])
                    if hi - lo > 0.03:
                        front = out + rng.uniform(0.0, bulge)
                        g0 = GAP if (not clip or lo > clip[0] + 1e-6) else 0.0
                        g1 = GAP if (not clip or hi < clip[1] - 1e-6) else 0.0
                        self.block(mat, lo + g0, hi - g1, ys + GAP, ye - GAP, out - depth, front)
                    t = t1
            c += 1

    def slit(self, t, yc, h=1.0, w=0.18):
        """Seteira: moldura de cantaria e fundo escuro recuado. Devolve o furo na fiada.

        A moldura completa as fiadas cortadas, para o furo não deixar vão acima ou abaixo.
        """
        yb = math.floor((yc - h / 2 - 0.10) / COURSE) * COURSE
        yt = math.ceil((yc + h / 2 + 0.10) / COURSE) * COURSE
        side = w / 2 + 0.13
        for s in (-1, 1):
            self.block('trim', t + s * w / 2, t + s * side, yc - h / 2, yc + h / 2, -0.40, 0.03)
        self.block('trim', t - side, t + side, yc + h / 2, yt - GAP, -0.40, 0.04)
        self.block('trim', t - side - 0.03, t + side + 0.03, yb + GAP, yc - h / 2, -0.40, 0.06)
        self.block('void', t - w / 2, t + w / 2, yc - h / 2, yc + h / 2, -0.46, -0.30)
        return (t - side - GAP, t + side + GAP, yb + 0.01, yt - 0.01)


def merlons(face: Face, t0, t1, y0, y1, count, width, depth=0.5, cap=True):
    """Ameias com espessura real: dois blocos por merlão e capa saliente."""
    k = face.k
    gap = (t1 - t0 - count * width) / max(1, count - 1) if count > 1 else 0
    for i in range(count):
        a = t0 + i * (width + gap)
        b = a + width
        mid = (y0 + y1) / 2 - 0.04
        face.block('block', a + GAP, b - GAP, y0 + GAP, mid - GAP, -depth, k.rng.uniform(0, 0.03))
        face.block('block', a + GAP, b - GAP, mid + GAP, y1 - 0.10, -depth, k.rng.uniform(0, 0.03))
        if cap:
            face.block('trim', a - 0.04, b + 0.04, y1 - 0.10, y1, -depth - 0.04, 0.05)


def module_spans(c):
    return (-HALF, HALF) if c % 2 == 0 else (-HALF + SHIFT, HALF + SHIFT)


def curtain(k: Kit, x_lo=-HALF, x_hi=HALF, spans=module_spans, clip=None, parapet=True, holes_front=()):
    """Cortina: núcleo, embasamento em degraus, paramentos, cordão, passadiço e parapeito."""
    front = Face(k, (0, 0, T), (1, 0, 0), (0, 0, 1))
    back = Face(k, (0, 0, -T), (-1, 0, 0), (0, 0, -1))
    if clip is None:
        k.aabb('core', x_lo, x_hi, 0.0, WALK, -T + 0.02, T - 0.02)
    back_spans = lambda c: tuple(sorted((-spans(c)[1], -spans(c)[0])))
    bclip = tuple(sorted((-clip[1], -clip[0]))) if clip else None
    k.part = "Base"
    front.lay(spans, 0.0, 0.5, mat='base', depth=0.70, out=0.30, clip=clip, lengths=(1.0, 1.25, 1.5, 1.8), bulge=0.04)
    front.lay(spans, 0.5, 1.0, mat='base', depth=0.55, out=0.15, clip=clip, lengths=(0.9, 1.1, 1.3, 1.6), bulge=0.03)
    back.lay(back_spans, 0.0, 0.5, mat='base', depth=0.55, out=0.15, clip=bclip, lengths=(1.0, 1.25, 1.5, 1.8))
    k.part = "Muro"
    front.lay(spans, 1.0, WALK - 0.25, holes=holes_front, clip=clip)
    back.lay(back_spans, 0.5, WALK, clip=bclip)
    if clip is not None or not parapet:
        return front, back
    # Cordão sob o parapeito, em duas peças desencontradas.
    k.part = "Coroamento"
    cut = k.rng.choice((-0.6, -0.2, 0.3, 0.7))
    for a, b in ((x_lo, cut), (cut, x_hi)):
        front.block('trim', a + GAP, b - GAP, WALK - 0.25, WALK, -0.40, 0.11)
    # Passadiço de lajes e meia-parede interna.
    z = -T + 0.25
    while z < T - 0.5:
        z1 = min(T - 0.45, z + k.rng.choice((0.55, 0.7, 0.85)))
        k.aabb('trim', x_lo + GAP, x_hi - GAP, WALK - 0.08, WALK + 0.03, z + GAP, z1 - GAP)
        z = z1
    for a, b in ((x_lo, -0.3), (-0.3, x_hi)):
        k.aabb('trim', a + GAP, b - GAP, WALK, WALK + 0.38, -T, -T + 0.28)
    # Parapeito de 0,9 m e ameias de 2 m de período (uma seteira centrada em cada emenda).
    para = Face(k, (0, 0, T + 0.04), (1, 0, 0), (0, 0, 1))
    para.lay(lambda c: (x_lo, x_hi), WALK, WALK + 0.9, depth=0.50, course=0.45, lengths=(0.8, 1.0, 1.2))
    period = 2.0
    first = math.ceil((x_lo - 0.01) / period)
    x = first * period + 1.0 - period
    while x < x_hi:
        a, b = x - 0.55, x + 0.55
        if a >= x_lo - 1e-6 and b <= x_hi + 1e-6:
            merlons(para, a, b, WALK + 0.9, WALK + 1.8, 1, 1.1)
        x += period
    # Capa do peitoril nas seteiras.
    x = first * period - period
    while x <= x_hi + 1e-6:
        a, b = max(x_lo, x - 0.45), min(x_hi, x + 0.45)
        if b - a > 0.1:
            para.block('trim', a + GAP, b - GAP, WALK + 0.82, WALK + 0.92, -0.56, 0.05)
        x += period
    return front, back


def corbel(k: Kit, face: Face, t, y_top, width=0.32, reach=0.40, tiers=3):
    """Mísula em degraus: cada degrau avança um pouco mais que o de baixo."""
    h = 0.17
    for i in range(tiers):
        y1 = y_top - (tiers - 1 - i) * h
        face.block('trim', t - width / 2, t + width / 2, y1 - h + GAP, y1, -0.30, reach * (i + 1) / tiers)


def torch(k: Kit, face: Face, t, y=2.3):
    k.part = "Archotes"
    face.block('iron', t - 0.07, t + 0.07, y - 0.10, y + 0.32, 0.0, 0.05)
    face.block('iron', t - 0.03, t + 0.03, y + 0.02, y + 0.08, 0.0, 0.34)
    face.block('iron', t - 0.03, t + 0.03, y - 0.02, y + 0.16, 0.28, 0.34)
    for s in (-1, 1):
        face.block('iron', t + s * 0.10 - 0.02, t + s * 0.10 + 0.02, y + 0.12, y + 0.42, 0.24, 0.44)
    face.block('iron', t - 0.12, t + 0.12, y + 0.10, y + 0.16, 0.22, 0.46)
    face.block('oak', t - 0.04, t + 0.04, y - 0.30, y + 0.30, 0.30, 0.38)
    face.block('fire', t - 0.09, t + 0.09, y + 0.16, y + 0.46, 0.25, 0.43)


# -- portão -----------------------------------------------------------------------------

def tower(k: Kit, cx, hw, zf, zb, shaft, inner_side=None, inner_from=None, slits=(), side_slits=()):
    """Torre de planta retangular com cunhais intertravados, mísulas e ameias.

    `inner_side` é o sinal do lado encostado ao corpo central; esse lado só recebe pedra
    acima de `inner_from` e nas faixas que sobram à frente e atrás do corpo.
    """
    x0, x1 = cx - hw, cx + hw
    k.aabb('core', x0 + 0.02, x1 - 0.02, 0.0, shaft, zb + 0.02, zf - 0.02)
    fr = Face(k, (0, 0, zf), (1, 0, 0), (0, 0, 1))
    bk = Face(k, (0, 0, zb), (-1, 0, 0), (0, 0, -1))
    rt = Face(k, (x1, 0, 0), (0, 0, -1), (1, 0, 0))
    lf = Face(k, (x0, 0, 0), (0, 0, 1), (-1, 0, 0))
    D = 0.40
    ev = lambda c: c % 2 == 0
    fr_sp = lambda c: (x0, x1) if ev(c) else (x0 + D, x1 - D)
    bk_sp = lambda c: (-x1, -x0) if ev(c) else (-x1 + D, -x0 - D)
    rt_sp = lambda c: (-zf + D, -zb - D) if ev(c) else (-zf, -zb)
    lf_sp = lambda c: (zb + D, zf - D) if ev(c) else (zb, zf)
    k.part = "Torres"
    for face, sp in ((fr, fr_sp), (bk, bk_sp), (rt, rt_sp), (lf, lf_sp)):
        side = 1 if face is rt else -1 if face is lf else 0
        hs = []
        for t, yc in (slits if face is fr else side_slits if side and side != inner_side else ()):
            hs.append(face.slit(t, yc))
        face.lay(sp, 0.0, 0.6, mat='base', depth=0.75, out=0.18, lengths=(1.0, 1.3, 1.6))
        face.lay(sp, 0.6, 1.0, mat='base', depth=0.55, out=0.08, lengths=(0.9, 1.2, 1.5))
        if side and side == inner_side:
            face.lay(sp, inner_from, shaft, depth=D)
            # Faixas à frente e atrás do corpo central.
            for a, b in inner_from_strips(face, zf, zb):
                face.lay(sp, 1.0, inner_from, depth=D, clip=(a, b))
        else:
            face.lay(sp, 1.0, shaft, holes=hs, depth=D)
    # Coroamento: mísulas, parapeito em balanço e ameias.
    k.part = "Coroamento"
    reach = 0.38
    for face, (a, b) in ((fr, (x0, x1)), (bk, (-x1, -x0)), (rt, (-zf, -zb)), (lf, (zb, zf))):
        n = int((b - a) / 0.72)
        for i in range(n + 1):
            corbel(k, face, a + 0.18 + i * (b - a - 0.36) / n, shaft + 0.5, reach=reach)
    top = shaft + 0.5
    k.aabb('core', x0 + 0.05, x1 - 0.05, shaft, top, zb + 0.05, zf - 0.05)
    k.aabb('trim', x0 + 0.3, x1 - 0.3, top - 0.05, top + 0.06, zb + 0.3, zf - 0.3)
    pf = Face(k, (0, 0, zf + reach), (1, 0, 0), (0, 0, 1))
    pb = Face(k, (0, 0, zb - reach), (-1, 0, 0), (0, 0, -1))
    pr = Face(k, (x1 + reach, 0, 0), (0, 0, -1), (1, 0, 0))
    pl = Face(k, (x0 - reach, 0, 0), (0, 0, 1), (-1, 0, 0))
    R = reach
    pars = ((pf, (x0 - R, x1 + R)), (pb, (-x1 - R, -x0 + R)), (pr, (-zf - R + 0.45, -zb + R - 0.45)),
            (pl, (zb - R + 0.45, zf + R - 0.45)))
    for face, (a, b) in pars:
        face.lay(lambda c, a=a, b=b: (a, b), top, top + 0.7, depth=0.45, course=0.35, lengths=(0.8, 1.0, 1.2))
    for face, (a, b) in pars[:2]:
        merlons(face, a, b, top + 0.7, top + 1.4, 4, 0.9, depth=0.45)
    for face, (a, b) in pars[2:]:
        span = b - a
        count = 3 if span < 5 else 4
        merlons(face, a + 1.2, b - 1.2, top + 0.7, top + 1.4, count - 1 if count > 3 else 2, 0.9, depth=0.45)
    return top + 1.4


def inner_from_strips(face, zf, zb):
    # O corpo central ocupa z de -2 a 2; as faixas expostas ficam entre ele e as frentes da torre.
    if face.u[2] < 0:   # lado direito, t = -z
        return [(-zf, -2.05), (2.05, -zb)]
    return [(zb, -2.05), (2.05, zf)]


def arch(k: Kit, face: Face, hw, spring, thick, count, depth, key_out=0.18, y_top=None, rear=False):
    """Arco pleno de cunhas trapezoidais, chave saliente e enchimento até `y_top`."""
    R = hw
    angs = [math.pi - math.pi * i / count for i in range(count + 1)]
    inner = [(R * math.cos(a), spring + R * math.sin(a)) for a in angs]
    outer = [((R + thick) * math.cos(a), spring + (R + thick) * math.sin(a)) for a in angs]
    for i in range(count):
        key = i == count // 2
        out = key_out if key else 0.06 + 0.025 * (i % 2)
        oi, oj = outer[i], outer[i + 1]
        if key:
            oi, oj = (oi[0], oi[1] + 0.16), (oj[0], oj[1] + 0.16)
        face.poly('trim', [inner[i], inner[i + 1], oj, oi], -depth, out)
    if y_top:
        for i in range(count):
            if i == count // 2:
                continue
            oi, oj = outer[i], outer[i + 1]
            face.poly('block', [oi, oj, (oj[0], y_top), (oi[0], y_top)], -0.40, -0.004)
    return inner, outer


def gate(k: Kit):
    """Portaria: duas torres de 4,5 × 5 m e 11,5 m, corpo de 9 m com arco de 5 m e túnel de 4 m."""
    rng = k.rng
    HW, SPRING, VT = 2.5, 3.4, 0.75
    BODY = 4.5
    ZB = 2.0
    TOP = 7.4
    # Corpo central: massas laterais, massa sobre a abóbada.
    k.part = "Corpo"
    for s in (-1, 1):
        k.aabb('core', s * (HW + 0.10), s * (BODY - 0.02), 0.0, TOP, -ZB + 0.02, ZB - 0.02)
    k.aabb('core', -HW, HW, SPRING + HW + 0.25, TOP, -ZB + 0.02, ZB - 0.02)
    y_top = 7.0
    for zsign in (1, -1):
        face = Face(k, (0, 0, zsign * ZB), (zsign, 0, 0), (0, 0, zsign))
        hole = (-HW - VT, HW + VT, 0.0, y_top)
        face.lay(lambda c: (-BODY, BODY), 0.0, 0.6, holes=[(-HW - VT - 0.14, HW + VT + 0.14, 0, 1)], mat='base', depth=0.75, out=0.18,
                 lengths=(1.0, 1.3, 1.6))
        face.lay(lambda c: (-BODY, BODY), 0.6, 1.0, holes=[(-HW - VT - 0.14, HW + VT + 0.14, 0, 1.1)], mat='base', depth=0.55,
                 out=0.08, lengths=(0.9, 1.2, 1.5))
        face.lay(lambda c: (-BODY, BODY), 1.0, TOP - (0.3 if zsign > 0 else 0.0), holes=[hole])
        k.part = "Arco"
        arch(k, face, HW, SPRING, VT, 11, 0.65, y_top=y_top)
        # Ombreiras maciças com rodapé ressaltado e imposta.
        for s in (-1, 1):
            a, b = s * HW, s * (HW + VT)
            face.block('trim', a, b + s * 0.12, 0.0, 0.70, -0.65, 0.16)
            face.poly('trim', [(a, 0.70), (b + s * 0.12, 0.70), (b + s * 0.04, 0.82), (a, 0.82)], -0.65, 0.10)
            y = 0.82
            i = 0
            while y < SPRING - 0.3:
                y1 = min(SPRING - 0.26, y + 0.52)
                w = VT if i % 2 else VT - 0.18
                face.block('trim', a, a + s * w, y + GAP, y1 - GAP, -0.65, 0.05 + 0.02 * (i % 2))
                if i % 2 == 0:
                    face.block('block', a + s * (w + 2 * GAP), b, y + GAP, y1 - GAP, -0.40, 0.02)
                y, i = y1, i + 1
            face.block('trim', a - s * 0.10, b + s * 0.16, SPRING - 0.26, SPRING, -0.70, 0.14)
        k.part = "Corpo"
    # Túnel: paredes internas, rasgo da grade e abóbada.
    k.part = "Tunel"
    for s in (-1, 1):
        wall = Face(k, (s * HW, 0, 0), (0, 0, -s), (-s, 0, 0))
        z_in = ZB - 0.65
        slot = (-s * 1.25 - 0.10, -s * 1.25 + 0.10, 0.0, SPRING)
        wall.lay(lambda c: (-z_in, z_in), 0.0, SPRING, holes=[tuple(sorted(slot[:2])) + slot[2:]], depth=0.35)
        a, b = sorted(slot[:2])
        wall.block('void', a, b, 0.0, SPRING + 0.4, -0.40, -0.12)
        wall.block('trim', -z_in - 0.02, z_in + 0.02, SPRING - 0.22, SPRING, -0.40, 0.08)
    # Abóbada em quatro fiadas desencontradas. Na frente fica o rasgo escuro por onde a grade sobe.
    rings = [(-1.35, -0.73, 11), (-0.73, -0.11, 12), (-0.11, 0.51, 11), (0.51, 1.13, 12)]
    for ring, (z0, z1, n) in enumerate(rings + [(1.12, 1.36, 12)]):
        rasgo = ring == len(rings)
        r0 = HW + (0.22 if rasgo else 0.0)
        folga = 0.0015 if rasgo else GAP / HW     # junta aberta entre pedras vizinhas
        for i in range(n):
            a0 = math.pi * i / n + folga
            a1 = math.pi * (i + 1) / n - folga
            ri = r0 + (0.0 if rasgo else 0.012 * ((i * 5 + ring * 3) % 4))
            # Começa pelo lado de fora: a face f4 é a escondida (muralha_uv.HIDDEN) e fica lisa. A de
            # dentro, que se vê ao passar pelo portão, precisa receber pedra.
            pts = [((HW + 0.3) * math.cos(a), SPRING + (HW + 0.3) * math.sin(a)) for a in (a1, a0)]
            pts += [(ri * math.cos(a), SPRING + ri * math.sin(a)) for a in (a0, a1)]
            g = 0.0 if rasgo else GAP
            base = [(x, y, z0 + g) for x, y in pts]
            k.prism('void' if rasgo else 'block', base, (0, 0, z1 - z0 - 2 * g))
    # Grade erguida no rasgo: só a fileira de pontas fica abaixo da chave.
    k.part = "Grade"
    zg = 1.25
    bottom = 4.25
    xs = [-2.24 + i * 0.448 for i in range(11)]
    for x in xs:
        k.aabb('iron', x - 0.045, x + 0.045, bottom, 6.3, zg - 0.045, zg + 0.045)
        tip = [(x - 0.045, bottom, zg - 0.045), (x + 0.045, bottom, zg - 0.045), (x + 0.045, bottom, zg + 0.045),
               (x - 0.045, bottom, zg + 0.045)]
        k.solid('iron', tip + [(x, bottom - 0.26, zg)], [(0, 1, 2, 3), (0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)])
    for y in (bottom + 0.15, bottom + 0.65, bottom + 1.15, bottom + 1.65):
        k.aabb('iron', -2.4, 2.4, y - 0.05, y + 0.05, zg - 0.06, zg + 0.06)
    # Correntes descendo em guias de ferro ao lado da grade.
    for s in (-1, 1):
        x = s * 2.12
        k.aabb('iron', x - 0.08, x + 0.08, 4.4, 6.2, zg + 0.10, zg + 0.16)
        y = 6.1
        i = 0
        while y > 4.55:
            if i % 2:
                k.aabb('iron', x - 0.025, x + 0.025, y - 0.17, y, zg + 0.22, zg + 0.34)
            else:
                k.aabb('iron', x - 0.06, x + 0.06, y - 0.17, y, zg + 0.255, zg + 0.305)
            y -= 0.14
            i += 1
    # Coroamento do corpo: mísulas, parapeito em balanço e ameias na frente; parapeito simples atrás.
    k.part = "Coroamento"
    front = Face(k, (0, 0, ZB), (1, 0, 0), (0, 0, 1))
    for i in range(13):
        corbel(k, front, -BODY + 0.35 + i * (2 * BODY - 0.7) / 12, TOP - 0.012, reach=0.30, tiers=2)
    pf = Face(k, (0, 0, ZB + 0.30), (1, 0, 0), (0, 0, 1))
    pf.lay(lambda c: (-BODY, BODY), TOP, TOP + 0.6, depth=0.45, course=0.3, lengths=(0.8, 1.0, 1.2))
    merlons(pf, -BODY + 0.05, BODY - 0.05, TOP + 0.6, TOP + 1.25, 6, 0.9, depth=0.45)
    back = Face(k, (0, 0, -ZB), (-1, 0, 0), (0, 0, -1))
    back.lay(lambda c: (-BODY, BODY), TOP, TOP + 0.6, depth=0.40, course=0.3, lengths=(0.8, 1.0, 1.2))
    merlons(back, -BODY + 0.05, BODY - 0.05, TOP + 0.6, TOP + 1.25, 6, 0.9, depth=0.40)
    k.aabb('trim', -BODY, BODY, TOP - 0.06, TOP + 0.04, -ZB + 0.3, ZB - 0.1)
    # Passadiço de carvalho por dentro, apoiado em vigas.
    k.part = "Passadico"
    for x in (-3.9, -1.3, 1.3, 3.9):
        k.aabb('oak', x - 0.10, x + 0.10, TOP + 0.04, TOP + 0.20, -ZB + 0.35, ZB - 0.15)
    for i in range(9):
        x0 = -BODY + 0.05 + i * 1.0
        k.aabb('oak', x0 + 0.015, x0 + 0.985, TOP + 0.20, TOP + 0.27, -ZB + 0.45, ZB - 0.25)
    # Torres.
    tops = []
    for s in (-1, 1):
        tops.append(tower(k, s * 6.75, 2.25, 2.5, -2.5, 9.6, inner_side=-s, inner_from=TOP + 0.6,
                          slits=((s * 6.75, 4.2), (s * 6.75, 7.3)), side_slits=((0.0, 5.6),)))
    # Archotes ao lado do arco.
    for s in (-1, 1):
        torch(k, Face(k, (0, 0, ZB), (1, 0, 0), (0, 0, 1)), s * 3.75)
    # Dente da cortina à direita (regra de encaixe dos trechos).
    k.part = "Encaixe"
    shifted = lambda c: (9.0 - 4.0 + SHIFT, 9.0 + SHIFT) if c % 2 else (9.0, 9.0)
    curtain(k, spans=shifted, clip=(9.04, 9.0 + SHIFT))


# -- trechos e torre ------------------------------------------------------------------

def trecho(k: Kit, variant: int):
    holes = []
    front = Face(k, (0, 0, T), (1, 0, 0), (0, 0, 1))
    if variant == 2:
        k.part = "Seteira"
        holes.append(front.slit(-1.25, 3.4, h=1.1))
    curtain(k, holes_front=holes)
    if variant == 2:
        # Contraforte em três degraus com capas inclinadas.
        k.part = "Contraforte"
        steps = ((0.0, 1.8, 0.95, 0.68), (1.8, 3.4, 0.70, 0.62), (3.4, 4.6, 0.45, 0.56))
        for y0, y1, reach, hw in steps:
            y = y0
            i = 0
            while y < y1 - 1e-6:
                ye = min(y1, y + COURSE)
                if i % 2:
                    front.block('block', -hw + GAP, hw - GAP, y + GAP, ye - GAP, -0.10, reach + k.rng.uniform(0, 0.03))
                else:
                    front.block('block', -hw + GAP, -0.02, y + GAP, ye - GAP, -0.10, reach + k.rng.uniform(0, 0.03))
                    front.block('block', 0.02, hw - GAP, y + GAP, ye - GAP, -0.10, reach + k.rng.uniform(0, 0.03))
                y, i = ye, i + 1
            nxt = reach - 0.25 if reach > 0.5 else 0.0
            x0 = -hw - 0.03
            prof = [(x0, y1, T - 0.10), (x0, y1, T + reach + 0.05), (x0, y1 + 0.32, T + nxt), (x0, y1 + 0.32, T - 0.10)]
            k.prism('trim', prof, (2 * hw + 0.06, 0, 0))
    if variant == 3:
        # Balcão de mata-cães sobre quatro mísulas, com ameias próprias.
        k.part = "Balcao"
        reach = 0.62
        for t in (-0.95, -0.32, 0.32, 0.95):
            corbel(k, front, t, WALK - 0.25, width=0.30, reach=reach, tiers=3)
        box = Face(k, (0, 0, T + reach), (1, 0, 0), (0, 0, 1))
        box.lay(lambda c: (-1.15, 1.15), WALK - 0.25, WALK + 0.9, depth=0.40, course=0.38, lengths=(0.7, 0.9, 1.1))
        for s in (-1, 1):
            side = Face(k, (s * 1.15, 0, T + reach / 2), (0, 0, -s), (s, 0, 0))
            side.lay(lambda c: (-reach / 2, reach / 2), WALK - 0.25, WALK + 0.9, depth=0.35, course=0.38,
                     lengths=(0.6, 0.8))
        k.aabb('void', -1.05, 1.05, WALK - 0.30, WALK - 0.20, T + 0.05, T + reach - 0.15)
        merlons(box, -1.15, 1.15, WALK + 0.9, WALK + 1.75, 2, 0.8, depth=0.40)
        k.part = "Seteira"
        # Gárgula de escoamento logo abaixo.
        front.block('trim', 1.55, 1.75, 4.6, 4.78, -0.4, 0.55)
        front.block('trim', 1.58, 1.72, 4.5, 4.6, 0.2, 0.5)
    if variant == 1:
        # Remendos: duas pedras mais salientes e um buraco de andaime.
        k.part = "Muro"
        front.block('void', -0.86, -0.70, 4.06, 4.20, -0.40, 0.01)
        front.block('void', 1.10, 1.26, 4.06, 4.20, -0.40, 0.01)


def torre_intermedia(k: Kit):
    hw = HALF
    zf, zb = T + 1.0, -T - 1.0
    shaft = 8.6
    top = tower(k, 0.0, hw, zf, zb, shaft, slits=((0.0, 3.6), (0.0, 6.8)))
    # Portas do passadiço nos dois flancos.
    k.part = "Portas"
    for s in (-1, 1):
        side = Face(k, (s * hw, 0, 0), (0, 0, -s), (s, 0, 0))
        side.block('void', -0.45, 0.45, WALK + 0.03, WALK + 1.9, -0.6, 0.02)
        for t in (-0.62, 0.62):
            side.block('trim', t - 0.16, t + 0.16, WALK, WALK + 1.9, -0.4, 0.06)
        side.block('trim', -0.80, 0.80, WALK + 1.9, WALK + 2.2, -0.4, 0.08)
        side.block('trim', -0.55, 0.55, WALK - 0.05, WALK + 0.05, -0.4, 0.10)
    k.part = "Encaixe"
    shifted = lambda c: (hw - 4.0 + SHIFT, hw + SHIFT) if c % 2 else (hw, hw)
    curtain(k, spans=shifted, clip=(hw + 0.04, hw + SHIFT))


def build(asset: str) -> ModelBuilder:
    seeds = {'portao_01': 9101, 'trecho_01': 9201, 'trecho_02': 9302, 'trecho_03': 9403, 'torre_01': 9501}
    key = asset.replace('env_vila_muralha_', '')
    k = Kit(asset, seeds.get(key, 9000))
    if key.startswith('portao'):
        gate(k)
    elif key.startswith('trecho'):
        trecho(k, int(key[-1]))
    else:
        torre_intermedia(k)
    return k.b
