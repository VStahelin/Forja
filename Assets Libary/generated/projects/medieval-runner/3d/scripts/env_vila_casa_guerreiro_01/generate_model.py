"""Casa do Guerreiro, variante de env_vila_casa_enxaimel_01, dois andares da Vila do Portão (direção v3, 20/12/2026).

Medidas em metros no código e convertidas para unidades da Forja (16 = 1 m) ao gravar.
Frente em +Z (empena com a porta), chão em Y = 0, base centrada.

Pegada 5 × 6 m. Embasamento de pedra (0,55 m), térreo até 3,22 m, primeiro andar em
balanço de 0,45 m sobre barrotes aparentes, empena com outro balanço de 0,15 m e
cumeeira a 9 m. Telhado de ardósia em fiadas escalonadas, cada fiada quebrada em
trechos de comprimento e inclinação próprios.

Cada peça é um sólido de faces planas. O prefixo do nome escolhe o material na
pintura: oak, beam (viga de parede, face f4 escondida) e deck (tabuado, face f3 escondida)
são carvalho; plank (tábuas da porta), plaster (reboco), stone,
slate (ardósia), iron e glass.
"""
from __future__ import annotations

import math
import random
from pathlib import Path
import sys

for _root in Path(__file__).resolve().parents:
    if (_root / "Tools" / "__init__.py").is_file():
        sys.path.insert(0, str(_root))
        break

from lib import ModelBuilder, MeshDraft
from Tools.recipe_context import recipe_paths

ASSET_BUILD_GEOMETRY = "recipe"
U = 16.0  # unidades da Forja por metro

# Cotas principais (m)
HX, HZ = 2.5, 3.0          # meia largura e meia profundidade do térreo
PLINTH = 0.55              # topo do embasamento
G_SILL, G_TOP = 0.66, 3.10  # eixos da soleira e do frechal do térreo
JETTY = 0.45               # balanço do primeiro andar na frente
U_BASE = 3.42              # piso do primeiro andar (topo dos barrotes)
U_SILL, U_TOP = 3.53, 6.00  # eixos da soleira e do frechal do primeiro andar
GABLE_JETTY = 0.15
RIDGE = 9.0
SLOPE = (RIDGE - 6.1) / HX  # tangente do caimento (≈ 49°)
EAVE_X = 3.0               # beiral lateral
ROOF_FRONT, ROOF_BACK = HZ + JETTY + GABLE_JETTY + 0.40, -HZ - 0.40

Y = (0.0, 1.0, 0.0)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def mul(a, k):
    return tuple(x * k for x in a)


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(a):
    n = math.sqrt(sum(x * x for x in a))
    return tuple(x / n for x in a)


class House:
    def __init__(self, builder: ModelBuilder):
        self.b = builder
        self.n = 0
        self.rng = random.Random(1207)

    def solid(self, mat, verts, faces):
        self.n += 1
        d = MeshDraft(closed=True)
        for i, v in enumerate(verts):
            # Sobe 12 mm para compensar o crescimento anti z-fighting das pedras do chão.
            v = (v[0], v[1] + 0.012, v[2])
            d.vertex(str(i), tuple(round(c * U, 4) for c in v))
        for i, f in enumerate(faces):
            d.face('f%d' % i, tuple(map(str, f)))
        self.b.add_mesh(f'{mat}_{self.n:03d}', 'root', d, allow_triangles=True)

    def obox(self, mat, c, axes, half):
        """Caixa orientada: centro, três eixos unitários e meias medidas.

        Cada peça cresce de 0,8 a 22 mm conforme a ordem, para que faces de peças
        vizinhas nunca fiquem coplanares (sem z-fighting).
        """
        eps = 0.0008 + 0.000055 * ((self.n * 7919) % 157)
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
        self.obox(mat, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
                  ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
                  (abs(x1 - x0) / 2, abs(y1 - y0) / 2, abs(z1 - z0) / 2))

    def beam3(self, mat, a, b, n, w, d):
        """Viga de `a` a `b`; `n` é a direção da espessura `d`, `w` a largura no plano."""
        L = math.dist(a, b)
        ax = norm(sub(b, a))
        ay = norm(cross(n, ax))
        self.obox(mat, mul(add(a, b), 0.5), (ax, ay, n), (L / 2, w / 2, d / 2))


class Wall:
    """Parede plana: t corre ao longo de `u`, y sobe, `n` aponta para fora."""

    def __init__(self, h: House, origin, u, n):
        self.h, self.o, self.u, self.n = h, origin, u, n

    def P(self, t, y, d=0.0):
        return add(add(self.o, mul(self.u, t)), add((0, y, 0), mul(self.n, d)))

    def beam(self, t0, y0, t1, y1, w=0.20, depth=0.22, out=0.07, mat='beam'):
        a, b = self.P(t0, y0, out - depth / 2), self.P(t1, y1, out - depth / 2)
        self.h.beam3(mat, a, b, self.n, w, depth)

    def block(self, mat, t0, t1, y0, y1, d0, d1):
        c = self.P((t0 + t1) / 2, (y0 + y1) / 2, (d0 + d1) / 2)
        self.h.obox(mat, c, (self.u, Y, self.n), (abs(t1 - t0) / 2, abs(y1 - y0) / 2, abs(d1 - d0) / 2))

    def plaster(self, t0, t1, y0, y1, holes=()):
        """Reboco do quadro menos as aberturas, em faixas verticais."""
        cuts = sorted({t0, t1, *[x for o in holes for x in (o[0], o[1]) if t0 < x < t1]})
        for a, b in zip(cuts, cuts[1:]):
            mid = (a + b) / 2
            spans = [(y0, y1)]
            for (h0, h1, v0, v1) in holes:
                if h0 <= mid <= h1:
                    nxt = []
                    for s0, s1 in spans:
                        if v0 > s0:
                            nxt.append((s0, min(s1, v0)))
                        if v1 < s1:
                            nxt.append((max(s0, v1), s1))
                    spans = [s for s in nxt if s[1] - s[0] > 0.01]
            for s0, s1 in spans:
                self.block('plaster', a, b, s0, s1, -0.18, 0.0)

    def window(self, t0, t1, y0, y1):
        self.block('glass', t0, t1, y0, y1, -0.16, -0.12)
        mid_t, mid_y = (t0 + t1) / 2, (y0 + y1) / 2
        self.beam(mid_t, y0, mid_t, y1, w=0.06, depth=0.06, out=-0.06)
        self.beam(t0, mid_y, t1, mid_y, w=0.06, depth=0.06, out=-0.06)
        # Peitoril saliente.
        self.block('oak', t0 - 0.10, t1 + 0.10, y0 - 0.09, y0 + 0.01, -0.05, 0.16)

    def door(self, t0, t1, y0, y1):
        rng = self.h.rng
        count = 5
        width = (t1 - t0) / count
        for i in range(count):
            front = -0.05 - rng.uniform(0.0, 0.025)
            self.block('plank', t0 + i * width, t0 + (i + 1) * width, y0, y1 - rng.choice((0, 0, 0.02)),
                       -0.13, front)
        for y in (y0 + 0.42, y1 - 0.45):
            self.block('iron', t0 + 0.06, t1 - 0.12, y - 0.05, y + 0.05, -0.06, -0.025)
        self.block('iron', t1 - 0.28, t1 - 0.18, (y0 + y1) / 2 - 0.12, (y0 + y1) / 2 + 0.02, -0.06, 0.0)
        # Verga pesada, mais larga que o vão.
        self.beam(t0 - 0.32, y1 + 0.12, t1 + 0.32, y1 + 0.12, w=0.24, depth=0.26, out=0.11)


def floor_frame(wall: Wall, t_lo, t_hi, sill, top, openings, extra_posts=(), braces=None):
    """Quadro de um andar entre os pilares de canto (t_lo, t_hi são eixos dos cantos).

    openings: (tipo, t0, t1, y0, y1). Pilares ladeiam cada vão. Vãos livres recebem
    mão-francesa diagonal com o topo voltado ao canto mais próximo.
    """
    wall.beam(t_lo, sill, t_hi, sill, w=0.22, depth=0.235, out=0.075)
    wall.beam(t_lo, top, t_hi, top, w=0.22, depth=0.25, out=0.085)
    posts = {t_lo, t_hi, *extra_posts}
    holes = []
    for kind, t0, t1, y0, y1 in openings:
        posts |= {t0 - 0.10, t1 + 0.10}
        holes.append((t0, t1, y0, y1))
        if kind == 'window':
            wall.beam(t0 - 0.10, y0 - 0.08, t1 + 0.10, y0 - 0.08, w=0.16, depth=0.205, out=0.065)
            wall.beam(t0 - 0.10, y1 + 0.08, t1 + 0.10, y1 + 0.08, w=0.16, depth=0.205, out=0.065)
            mid = (t0 + t1) / 2
            wall.beam(mid, sill, mid, y0 - 0.08, w=0.16, depth=0.19, out=0.06)
            wall.beam(mid, y1 + 0.08, mid, top, w=0.16, depth=0.19, out=0.06)
            wall.window(t0, t1, y0, y1)
        else:
            wall.door(t0, t1, y0, y1)
    ps = sorted(posts)
    for t in ps:
        if t in (t_lo, t_hi):
            continue
        door_post = any(k == 'door' and abs(t - (o0 - 0.10)) < 1e-6 or k == 'door' and abs(t - (o1 + 0.10)) < 1e-6
                        for k, o0, o1, _, _ in openings)
        y_end = top
        if door_post:
            y_end = next(y1 for k, o0, o1, _, y1 in openings if k == 'door') + 0.02
        wall.beam(t, sill, t, y_end, w=0.20)
    centre = (t_lo + t_hi) / 2
    for a, b in zip(ps, ps[1:]):
        if b - a < 0.45:
            continue
        if any(o0 - 0.11 <= (a + b) / 2 <= o1 + 0.11 for _, o0, o1, _, _ in openings):
            continue
        if braces == 'none':
            continue
        if (a + b) / 2 < centre:
            wall.beam(a, top, b, sill, w=0.18, depth=0.21, out=0.055)
        else:
            wall.beam(a, sill, b, top, w=0.18, depth=0.21, out=0.055)
    wall.plaster(t_lo, t_hi, sill, top, holes)


def corner_posts(h: House, y0, y1, zf, zb, size=0.26, out=0.095):
    for sx in (-1, 1):
        for zc, sz in ((zf, 1), (zb, -1)):
            cx = sx * (HX + out - size / 2)
            cz = zc + sz * (out - size / 2)
            h.aabb('oak', cx - size / 2, cx + size / 2, y0, y1, cz - size / 2, cz + size / 2)


def plinth(h: House):
    """Duas fiadas de pedra com comprimentos variados e frentes desencontradas."""
    rng = h.rng
    courses = ((0.0, 0.30, 'fb'), (0.30, PLINTH, 'sides'))
    for y0, y1, corner_owner in courses:
        for side in ('front', 'back', 'left', 'right'):
            along_x = side in ('front', 'back')
            owns = (corner_owner == 'fb') == along_x
            half = (HX if along_x else HZ) + (0.10 if owns else -0.20)
            t = -half
            while t < half - 0.05:
                length = rng.choice((0.45, 0.55, 0.65, 0.80, 0.95))
                t1 = min(half, t + length)
                if half - t1 < 0.25:
                    t1 = half
                out = 0.09 + rng.uniform(-0.02, 0.025)
                top = y1 - rng.choice((0.0, 0.0, 0.02, 0.035))
                if side == 'front':
                    h.aabb('stone', t, t1, y0, top, HZ - 0.20, HZ + out)
                elif side == 'back':
                    h.aabb('stone', t, t1, y0, top, -HZ - out, -HZ + 0.20)
                elif side == 'right':
                    h.aabb('stone', HX - 0.20, HX + out, y0, top, t, t1)
                else:
                    h.aabb('stone', -HX - out, -HX + 0.20, y0, top, t, t1)
                t = t1


def gable(h: House, z_plane, n_z):
    """Empena triangular com pendural, linha alta, escoras em V e caibros."""
    wall = Wall(h, (0, 0, z_plane), (1, 0, 0), (0, 0, n_z))
    base = 6.30
    half = (RIDGE - base) / SLOPE - 0.02
    wall.beam(-HX - 0.05, 6.20, HX + 0.05, 6.20, w=0.22, depth=0.24, out=0.08)
    # Reboco: prisma triangular.
    tri = [(-half, base), (half, base), (0, RIDGE - 0.02)]
    verts = [wall.P(t, y, d) for d in (-0.18, 0.0) for t, y in tri]
    h.solid('plaster', verts, [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
    # Caibros na borda do triângulo.
    for s in (-1, 1):
        wall.beam(s * 2.30, 6.20, 0, RIDGE - 0.16, w=0.20)
    wall.beam(0, 6.20, 0, RIDGE - 0.2, w=0.20)
    collar_y = 7.45
    cx = (RIDGE - 0.16 - collar_y) / SLOPE
    wall.beam(-cx, collar_y, cx, collar_y, w=0.18)
    for s in (-1, 1):
        wall.beam(s * (cx - 0.08), collar_y, s * 0.06, 6.28, w=0.17)
        wall.beam(s * 0.06, 8.35, s * 0.62, collar_y, w=0.15)


def roof(h: House):
    rng = h.rng
    theta = math.atan(SLOPE)
    length = EAVE_X / math.cos(theta)
    ridge_pt = (0.0, RIDGE, 0.0)
    zc, zh = (ROOF_FRONT + ROOF_BACK) / 2, (ROOF_FRONT - ROOF_BACK) / 2
    for s in (-1, 1):
        down = (s * math.cos(theta), -math.sin(theta), 0.0)
        out = (s * math.sin(theta), math.cos(theta), 0.0)
        # Tabuado sob a ardósia.
        c = add(add(ridge_pt, mul(down, length / 2)), mul(out, 0.04))
        h.obox('deck', (c[0], c[1], zc), (down, out, (0, 0, 1)), (length / 2, 0.04, zh))
        # Fiadas de ardósia: de baixo para cima, cada uma levantada na borda inferior.
        step = 0.42
        i = 0
        lower = length + 0.06
        while lower > 0.25:
            upper = max(0.0, lower - 0.56)
            z = ROOF_BACK
            while z < ROOF_FRONT - 0.05:
                w = rng.choice((0.85, 1.05, 1.25, 1.5, 1.8))
                z1 = min(ROOF_FRONT, z + w)
                if ROOF_FRONT - z1 < 0.5:
                    z1 = ROOF_FRONT
                lift = 0.07 + rng.uniform(-0.015, 0.02)
                drop = rng.uniform(-0.04, 0.03)
                a = add(add(ridge_pt, mul(down, upper)), mul(out, 0.09))
                b = add(add(ridge_pt, mul(down, lower + drop)), mul(out, 0.09 + lift))
                axis = norm(sub(b, a))
                nrm = (-axis[1] * s, axis[0] * s, 0.0)
                if nrm[1] < 0:
                    nrm = mul(nrm, -1)
                L = math.dist(a, b)
                mid = add(mul(add(a, b), 0.5), mul(nrm, 0.03))
                h.obox('slate', (mid[0], mid[1], (z + z1) / 2), (axis, nrm, (0, 0, 1)), (L / 2, 0.03, (z1 - z) / 2))
                z = z1
            lower -= step
            i += 1
    # Cumeeira: barra quadrada girada 45°.
    r = math.sqrt(0.5)
    h.obox('slate', (0, RIDGE + 0.16, zc), ((r, r, 0), (-r, r, 0), (0, 0, 1)), (0.12, 0.12, zh + 0.04))
    # Guarda-pó (tábuas de beirada) nas duas empenas.
    for zf, dz in ((ROOF_FRONT - 0.07, 1), (ROOF_BACK + 0.07, -1)):
        for s in (-1, 1):
            down = (s * math.cos(theta), -math.sin(theta), 0.0)
            out = (s * math.sin(theta), math.cos(theta), 0.0)
            a = add(add(ridge_pt, mul(down, 0.05)), mul(out, -0.02))
            b = add(add(ridge_pt, mul(down, length + 0.04)), mul(out, -0.02))
            h.beam3('oak', (a[0], a[1], zf), (b[0], b[1], zf), (0, 0, 1), 0.30, 0.10)


def build_env_vila_casa_guerreiro_01_model() -> ModelBuilder:
    b = ModelBuilder("env_vila_casa_guerreiro_01", modeling_mode="free", require_integer_dimensions=False)
    b.add_group("root")
    h = House(b)

    plinth(h)
    # Degrau de pedra diante da porta.
    h.aabb('stone', -1.35, 0.15, 0.0, 0.21, HZ + 0.05, HZ + 0.94)

    zf_up = HZ + JETTY
    corner_posts(h, PLINTH, 3.22, HZ, -HZ)
    corner_posts(h, U_BASE, 6.12, zf_up, -HZ)

    # Térreo: limites dos quadros nos eixos dos pilares de canto.
    tx = HX - 0.06
    tz = HZ - 0.06
    front = Wall(h, (0, 0, HZ), (1, 0, 0), (0, 0, 1))
    floor_frame(front, -tx, tx, G_SILL, G_TOP,
                [('door', -1.20, -0.10, 0.77, 2.79), ('window', 0.95, 1.75, 1.45, 2.35)])
    back = Wall(h, (0, 0, -HZ), (-1, 0, 0), (0, 0, -1))
    floor_frame(back, -tx, tx, G_SILL, G_TOP, [('window', -0.40, 0.40, 1.45, 2.35)])
    right = Wall(h, (HX, 0, 0), (0, 0, -1), (1, 0, 0))
    floor_frame(right, -tz, tz, G_SILL, G_TOP, [('window', -0.20, 0.60, 1.45, 2.35)])
    left = Wall(h, (-HX, 0, 0), (0, 0, 1), (-1, 0, 0))
    floor_frame(left, -tz, tz, G_SILL, G_TOP, [('window', -0.20, 0.60, 1.45, 2.35)])

    # Barrotes do balanço e forro entre eles.
    for i in range(7):
        x = -2.40 + i * 0.80
        h.aabb('oak', x - 0.08, x + 0.08, 3.22, U_BASE, HZ - 0.30, zf_up + 0.16)
    h.aabb('oak', -HX, HX, U_BASE - 0.06, U_BASE, HZ - 0.05, zf_up)

    # Primeiro andar.
    front_up = Wall(h, (0, 0, zf_up), (1, 0, 0), (0, 0, 1))
    floor_frame(front_up, -tx, tx, U_SILL, U_TOP,
                [('window', -1.50, -0.70, 4.35, 5.25), ('window', 0.70, 1.50, 4.35, 5.25)],
                extra_posts=(0.0,))
    back_up = Wall(h, (0, 0, -HZ), (-1, 0, 0), (0, 0, -1))
    floor_frame(back_up, -tx, tx, U_SILL, U_TOP, [('window', -0.40, 0.40, 4.35, 5.25)])
    side_c = (zf_up - HZ) / 2
    side_h = (zf_up + HZ) / 2 - 0.06
    right_up = Wall(h, (HX, 0, side_c), (0, 0, -1), (1, 0, 0))
    floor_frame(right_up, -side_h, side_h, U_SILL, U_TOP, [('window', -0.55, 0.25, 4.35, 5.25)])
    left_up = Wall(h, (-HX, 0, side_c), (0, 0, 1), (-1, 0, 0))
    floor_frame(left_up, -side_h, side_h, U_SILL, U_TOP, [('window', -0.25, 0.55, 4.35, 5.25)])

    gable(h, zf_up + GABLE_JETTY, 1)
    gable(h, -HZ, -1)
    roof(h)
    # Três degraus e ombreiras, chaminé com coroa de pedra.
    for i in range(2):
        h.aabb('stone',-1.34+i*.03,.14-i*.03,.21+i*.19,.40+i*.19,3.05,3.66-i*.27)
    for i in range(8):
        x = 1.52 + .01*(i%2)
        h.aabb('stone', x-.36,x+.36,6.9+.30*i,7.19+.30*i,-1.92,-1.14)
    h.aabb('stone',1.08,1.96,9.29,9.45,-2,-1.06)
    h.aabb('iron',1.22,1.82,9.45,9.47,-1.87,-1.19)
    # Escudo de madeira com orla metálica e espada em relevo.
    def badge(mat,scale,z):
        points=[(-.43,.41),(0,.51),(.43,.41),(.39,-.13),(.24,-.36),(0,-.56),(-.24,-.36),(-.39,-.13)]
        verts=[(x*scale,6.91+y*scale,d) for d in (z,z+.052) for x,y in points]
        h.solid(mat,verts,[(0,i,i+1) for i in range(1,7)]+[(8,9+i,8+i) for i in range(1,7)]+[(i,i+8,(i+1)%8+8,(i+1)%8) for i in range(8)])
    badge('iron',1,3.69)
    badge('red',.83,3.744)
    h.aabb('silver',-.043,.043,6.78,7.23,3.798,3.83)
    h.aabb('brass',-.19,.19,6.76,6.82,3.80,3.85)
    h.aabb('brass',-.037,.037,6.62,6.78,3.80,3.84)
    # Ferragens e lanterna no esteio à esquerda da porta.
    for y in (1.19,2.34):
        for x in (-1.09,-.79,-.36):
            h.aabb('brass',x-.028,x+.028,y-.028,y+.028,2.97,3.002)
    h.aabb('iron',-1.37,-1.23,2.30,2.67,3.07,3.18)
    h.aabb('iron',-1.34,-1.26,2.58,2.65,3.12,3.59)
    h.aabb('iron',-1.33,-1.27,2.45,2.60,3.42,3.48)
    for y in (2.02,2.41):
        h.aabb('iron',-1.47,-1.13,y,y+.06,3.28,3.62)
    h.aabb('fire',-1.405,-1.195,2.08,2.41,3.345,3.555)
    for x in (-1.43,-1.17):
        for z in (3.32,3.58):
            h.aabb('iron',x-.019,x+.019,2.08,2.41,z-.019,z+.019)
    # Cinta do entrepiso fecha os vãos entre os dois quadros.
    for x in (-HX,HX):
        h.aabb('oak',x-.11,x+.11,3.195,3.445,-HZ-.09,zf_up+.06)
    for z in (-HZ,HZ):
        h.aabb('oak',-HX+.09,HX-.09,3.195,3.445,z-.09,z+.07)
    return b


def main():
    model_path = recipe_paths(__file__).model
    builder = build_env_vila_casa_guerreiro_01_model()
    builder.export_bbmodel(model_path)
    print(f"[model] Exported to {model_path}")


if __name__ == "__main__":
    main()
