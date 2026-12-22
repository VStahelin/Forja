"""Taverna da Vila do Portão (direção v3, 21/12/2026).

Peça nova, sem derivar geometria da Casa do Guerreiro nem do Ferreiro: só repete o
vocabulário (sólidos de faces planas, vigas com três faces e espessura real, pedras com
topo, frente e lateral, arco de cunhas).

Medidas em metros no código e convertidas para unidades da Forja (16 = 1 m) ao gravar.
Frente em +Z (fachada comprida voltada para a rua), chão em Y = 0, base centrada.

Planta 8 × 6 m. Térreo de alvenaria de pedra (paredes de 0,45 m, cunhais aparelhados,
porta dupla sob arco abatido de sete aduelas). Sobrado enxaimel em balanço de 0,45 m na
frente. Telhado de ardósia em duas águas com a cumeeira paralela à rua, água-furtada com
empena sobre a porta, chaminé de pedra encostada na empena direita e telheiro lateral à
esquerda com barris. Placa pendurada em mão de ferro, com caneca de latão em relevo
(sem letras na malha).

O nome de cada peça é <material>_<número>_<parte>. O material escolhe a pintura e o atlas:
oak, beam e deck (carvalho), plank, cask, crate e sign (madeira de perto), plaster,
wall (alvenaria), stone e quoin (cantaria), slate, iron, brass, foam, glass (vidro apagado)
e glow ou fire (luz, material emissivo à parte). A parte vira um grupo no Godot.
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
HX, HZ = 4.0, 3.0           # meia largura (rua) e meia profundidade do térreo
WALL = 0.45                 # espessura da alvenaria
PLINTH = 0.42               # topo do embasamento e nível da soleira
G_TOP = 3.25                # topo da alvenaria
BAND = 3.45                 # topo da cinta e piso do sobrado
JETTY = 0.45                # balanço do sobrado na frente
ZF = HZ + JETTY             # plano da fachada do sobrado
U_SILL, U_TOP = 3.56, 6.00  # eixos da soleira e do frechal do sobrado
EAVE = 6.25                 # altura do plano do telhado sobre as fachadas
ZC = (ZF - HZ) / 2          # eixo da cumeeira em Z
GH = (ZF + HZ) / 2          # meia profundidade do telhado entre fachadas
SLOPE = 1.05                # tangente do caimento (≈ 46°)
RIDGE = EAVE + GH * SLOPE   # ≈ 9,64 m
EAVE_OUT = 0.55             # beiral sobre a rua e os fundos
RX = HX + 0.45              # beiral nas empenas

# Água-furtada sobre a porta
DX = 1.05                   # meia largura externa
D_TOP = 7.40                # frechal da água-furtada
D_HALF = 1.0
D_SLOPE = 1.05
D_RIDGE = D_TOP + D_HALF * D_SLOPE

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


def roof_y(z):
    """Altura do plano do telhado principal em Z."""
    return RIDGE - SLOPE * abs(z - ZC)


class Tavern:
    def __init__(self, builder: ModelBuilder):
        self.b = builder
        self.n = 0
        self.rng = random.Random(2112)
        self.part = "Terreo"

    # -- sólidos ------------------------------------------------------------------
    def solid(self, mat, verts, faces):
        """Sólido convexo. A ordem de cada face é corrigida para a normal sair do centro."""
        self.n += 1
        verts = [(v[0], v[1] + 0.012, v[2]) for v in verts]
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
        """Caixa orientada. Cresce de 0,8 a 9 mm conforme a ordem, contra faces coplanares."""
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

    def prism(self, mat, base, e):
        """Prisma de um polígono convexo `base` extrudado pelo vetor `e`."""
        k = len(base)
        verts = list(base) + [add(p, e) for p in base]
        faces = [(0, i, i + 1) for i in range(1, k - 1)]
        faces += [(k, k + i + 1, k + i) for i in range(1, k - 1)]
        faces += [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
        self.solid(mat, verts, faces)

    def cask(self, x, z, r=0.30, h=0.86, y0=0.0):
        """Barril octogonal com bojo e dois aros de ferro."""
        rings = ((y0, r), (y0 + h / 2, r * 1.10), (y0 + h, r))
        verts = []
        for y, rr in rings:
            for i in range(8):
                a = (i + 0.5) * math.pi / 4
                verts.append((x + rr * math.cos(a), y, z + rr * math.sin(a)))
        faces = [(0, i, i + 1) for i in range(1, 7)]
        faces += [(16, 16 + i + 1, 16 + i) for i in range(1, 7)]
        for ring in (0, 8):
            faces += [(ring + i, ring + (i + 1) % 8, ring + 8 + (i + 1) % 8, ring + 8 + i) for i in range(8)]
        self.solid('cask', verts, faces)
        for t in (0.17, 0.83):
            yy = y0 + h * t
            rr = r * (1.0 + 0.10 * (1 - abs(t - 0.5) * 2)) + 0.018
            base = [(x + rr * math.cos((i + 0.5) * math.pi / 4), yy - 0.035, z + rr * math.sin((i + 0.5) * math.pi / 4))
                    for i in range(8)]
            self.prism('iron', base, (0, 0.07, 0))


class Wall:
    """Parede plana: t corre ao longo de `u`, y sobe, `n` aponta para fora."""

    def __init__(self, h: Tavern, origin, u, n):
        self.h, self.o, self.u, self.n = h, origin, u, n

    def P(self, t, y, d=0.0):
        return add(add(self.o, mul(self.u, t)), add((0, y, 0), mul(self.n, d)))

    def beam(self, t0, y0, t1, y1, w=0.20, depth=0.22, out=0.07, mat='beam'):
        a, b = self.P(t0, y0, out - depth / 2), self.P(t1, y1, out - depth / 2)
        self.h.beam3(mat, a, b, self.n, w, depth)

    def block(self, mat, t0, t1, y0, y1, d0, d1):
        c = self.P((t0 + t1) / 2, (y0 + y1) / 2, (d0 + d1) / 2)
        self.h.obox(mat, c, (self.u, Y, self.n), (abs(t1 - t0) / 2, abs(y1 - y0) / 2, abs(d1 - d0) / 2))

    def poly(self, mat, pts, d0, d1):
        """Prisma de um polígono (t, y) entre as profundidades d0 e d1."""
        base = [self.P(t, y, d0) for t, y in pts]
        self.h.prism(mat, base, mul(self.n, d1 - d0))

    def fill(self, t0, t1, y0, y1, holes=(), mat='plaster', d0=-0.18, d1=0.0):
        """Preenche o quadro menos as aberturas, em faixas verticais."""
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
                self.block(mat, a, b, s0, s1, d0, d1)

    def window(self, t0, t1, y0, y1, pane='glass', depth=-0.16, sill=True):
        self.block(pane, t0, t1, y0, y1, depth, depth + 0.04)
        mid_t, mid_y = (t0 + t1) / 2, (y0 + y1) / 2
        self.beam(mid_t, y0, mid_t, y1, w=0.06, depth=0.06, out=depth + 0.10)
        self.beam(t0, mid_y, t1, mid_y, w=0.06, depth=0.06, out=depth + 0.10)
        if sill:
            self.block('oak', t0 - 0.10, t1 + 0.10, y0 - 0.09, y0 + 0.01, -0.05, 0.16)

    def plank_door(self, t0, t1, y0, y1, count, rng, d_back=-0.30, d_front=-0.22):
        width = (t1 - t0) / count
        for i in range(count):
            front = d_front - rng.uniform(0.0, 0.025)
            self.block('plank', t0 + i * width, t0 + (i + 1) * width, y0, y1 - rng.choice((0, 0, 0.02)),
                       d_back, front)


def floor_frame(wall: Wall, t_lo, t_hi, sill, top, openings, extra_posts=()):
    """Quadro enxaimel de um andar entre os pilares de canto.

    openings: (t0, t1, y0, y1, pane). Pilares ladeiam cada vão. Vãos livres recebem
    mão-francesa diagonal com o topo voltado ao canto mais próximo.
    """
    wall.beam(t_lo, sill, t_hi, sill, w=0.22, depth=0.235, out=0.075)
    wall.beam(t_lo, top, t_hi, top, w=0.22, depth=0.25, out=0.085)
    posts = {t_lo, t_hi, *extra_posts}
    holes = []
    for t0, t1, y0, y1, pane in openings:
        posts |= {t0 - 0.10, t1 + 0.10}
        holes.append((t0, t1, y0, y1))
        wall.beam(t0 - 0.10, y0 - 0.08, t1 + 0.10, y0 - 0.08, w=0.16, depth=0.205, out=0.065)
        wall.beam(t0 - 0.10, y1 + 0.08, t1 + 0.10, y1 + 0.08, w=0.16, depth=0.205, out=0.065)
        mid = (t0 + t1) / 2
        wall.beam(mid, sill, mid, y0 - 0.08, w=0.16, depth=0.19, out=0.06)
        wall.beam(mid, y1 + 0.08, mid, top, w=0.16, depth=0.19, out=0.06)
        wall.window(t0, t1, y0, y1, pane)
    ps = sorted(posts)
    for t in ps:
        if t in (t_lo, t_hi):
            continue
        wall.beam(t, sill, t, top, w=0.20)
    centre = (t_lo + t_hi) / 2
    for a, b in zip(ps, ps[1:]):
        if b - a < 0.45:
            continue
        if any(o0 - 0.11 <= (a + b) / 2 <= o1 + 0.11 for o0, o1, _, _, _ in openings):
            continue
        if (a + b) / 2 < centre:
            wall.beam(a, top, b, sill, w=0.18, depth=0.21, out=0.055)
        else:
            wall.beam(a, sill, b, top, w=0.18, depth=0.21, out=0.055)
    wall.fill(t_lo, t_hi, sill, top, holes)


# -- térreo de pedra ---------------------------------------------------------------

def masonry_wall(h: Tavern, wall: Wall, t_lo, t_hi, holes):
    wall.fill(t_lo, t_hi, 0.30, G_TOP, holes, mat='wall', d0=-WALL, d1=0.0)


def stone_window(wall: Wall, t0, t1, y0, y1, pane, shutters=False):
    """Vão no muro: peitoril e verga de cantaria, caixilho recuado, portadas abertas."""
    wall.block('stone', t0 - 0.12, t1 + 0.12, y0 - 0.12, y0, -WALL, 0.10)
    wall.block('stone', t0 - 0.20, t1 + 0.20, y1, y1 + 0.27, -WALL, 0.05)
    wall.window(t0, t1, y0, y1, pane, depth=-0.30, sill=False)
    if shutters:
        w = (t1 - t0) / 2 - 0.03
        for a, b in ((t0 - w - 0.02, t0 - 0.02), (t1 + 0.02, t1 + w + 0.02)):
            half = (b - a) / 2
            wall.block('plank', a, a + half, y0 + 0.02, y1 - 0.02, 0.0, 0.045)
            wall.block('plank', a + half, b, y0 + 0.02, y1 - 0.04, 0.0, 0.040)
            for yy in (y0 + 0.22, y1 - 0.22):
                wall.block('iron', a + 0.04, b - 0.04, yy - 0.03, yy + 0.03, 0.04, 0.06)


def arch_door(h: Tavern, wall: Wall, hw=0.85, spring=2.35, rise=0.45, thick=0.32, count=7):
    """Porta dupla sob arco abatido de cunhas. Devolve o retângulo do vão no muro."""
    R = (hw * hw + rise * rise) / (2 * rise)
    yc = spring + rise - R
    a0, a1 = math.atan2(spring - yc, -hw), math.atan2(spring - yc, hw)
    angs = [a0 + (a1 - a0) * i / count for i in range(count + 1)]
    inner = [(R * math.cos(a), yc + R * math.sin(a)) for a in angs]
    outer = [((R + thick) * math.cos(a), yc + (R + thick) * math.sin(a)) for a in angs]
    y_top = yc + R + thick
    edge = abs(outer[0][0])
    # Aduelas salientes, a chave um pouco mais alta.
    for i in range(count):
        out = 0.07 if i == count // 2 else 0.04 + 0.01 * (i % 2)
        lift = 0.05 if i == count // 2 else 0.0
        oi, oj = outer[i], outer[i + 1]
        if lift:
            oi, oj = (oi[0], oi[1] + lift), (oj[0], oj[1] + lift)
        wall.poly('stone', [inner[i], inner[i + 1], oj, oi], -WALL, out)
    # Tímpano de tábuas recuado sob o arco.
    wall.poly('plank', [(-hw, spring)] + inner[1:-1] + [(hw, spring)], -0.32, -0.24)
    # Enchimento entre o extradorso e o topo do vão.
    for i in range(count):
        if i == count // 2:
            continue
        oi, oj = outer[i], outer[i + 1]
        wall.poly('wall', [oi, oj, (oj[0], y_top), (oi[0], y_top)], -WALL, -0.002)
    for s in (-1, 1):
        wall.poly('wall', [(s * hw, spring), (s * edge, spring), (outer[0 if s < 0 else -1][0], outer[0 if s < 0 else -1][1])],
                  -WALL, -0.003)
    # Ombreiras em três pedras alternadas.
    rows = ((PLINTH, 1.05), (1.05, 1.72), (1.72, spring))
    for s in (-1, 1):
        for i, (y0, y1) in enumerate(rows):
            wide = 0.10 if i % 2 == 0 else 0.0
            a, b = sorted((s * hw, s * (edge + wide)))
            wall.block('stone', a, b, y0, y1, -WALL, 0.045 + 0.01 * i)
    wall.block('stone', -hw, hw, 0.30, PLINTH, -WALL, 0.10)
    # Folhas da porta: quatro tábuas cada, com ferragens e argolas.
    wall.plank_door(-hw, 0.0, PLINTH, spring, 4, h.rng)
    wall.plank_door(0.0, hw, PLINTH, spring, 4, h.rng)
    for y in (PLINTH + 0.40, spring - 0.40):
        for a, b in ((-hw + 0.06, -0.10), (0.10, hw - 0.06)):
            wall.block('iron', a, b, y - 0.05, y + 0.05, -0.225, -0.19)
    for s in (-1, 1):
        wall.block('brass', s * 0.14 - 0.05, s * 0.14 + 0.05, 1.28, 1.40, -0.22, -0.17)
        wall.block('brass', s * 0.14 - 0.02, s * 0.14 + 0.02, 1.12, 1.28, -0.19, -0.16)
    return (-edge, edge, 0.30, y_top)


def plinth(h: Tavern, skip):
    """Uma fiada de pedra saliente com comprimentos variados, interrompida nos vãos."""
    rng = h.rng
    for side in ('front', 'back', 'left', 'right'):
        along_x = side in ('front', 'back')
        half = (HX + 0.10) if along_x else (HZ - 0.18)
        t = -half
        while t < half - 0.05:
            length = rng.choice((0.45, 0.55, 0.65, 0.80, 0.95))
            t1 = min(half, t + length)
            if half - t1 < 0.25:
                t1 = half
            out = 0.09 + rng.uniform(-0.02, 0.025)
            top = PLINTH - rng.choice((0.0, 0.0, 0.02, 0.035))
            blocked = any(s == side and a < (t + t1) / 2 < b for s, a, b in skip)
            if not blocked:
                if side == 'front':
                    h.aabb('stone', t, t1, 0.0, top, HZ - 0.20, HZ + out)
                elif side == 'back':
                    h.aabb('stone', t, t1, 0.0, top, -HZ - out, -HZ + 0.20)
                elif side == 'right':
                    h.aabb('stone', HX - 0.20, HX + out, 0.0, top, t, t1)
                else:
                    h.aabb('stone', -HX - out, -HX + 0.20, 0.0, top, t, t1)
            t = t1


def quoins(h: Tavern):
    """Cunhais aparelhados: fiadas alternadas, longas numa face e curtas na outra."""
    y = PLINTH
    i = 0
    while y < G_TOP - 0.05:
        y1 = min(G_TOP, y + 0.35)
        for sx in (-1, 1):
            for sz in (-1, 1):
                lx, lz = (0.55, 0.35) if (i + (sx > 0) + (sz > 0)) % 2 == 0 else (0.35, 0.55)
                x0, x1 = sorted((sx * (HX - lx), sx * (HX + 0.05)))
                z0, z1 = sorted((sz * (HZ - lz), sz * (HZ + 0.05)))
                h.aabb('quoin', x0, x1, y, y1 - 0.01, z0, z1)
        y = y1
        i += 1


# -- sobrado, empenas e telhado -----------------------------------------------------

def corner_posts(h: Tavern, y0, y1, zf, zb, size=0.26, out=0.095):
    for sx in (-1, 1):
        for zc, sz in ((zf, 1), (zb, -1)):
            cx = sx * (HX + out - size / 2)
            cz = zc + sz * (out - size / 2)
            h.aabb('oak', cx - size / 2, cx + size / 2, y0, y1, cz - size / 2, cz + size / 2)


def gable(h: Tavern, x_plane, n_x):
    """Empena triangular nas laterais, com linha, pendural, linha alta e escoras."""
    wall = Wall(h, (x_plane, 0, ZC), (0, 0, -n_x), (n_x, 0, 0))
    base = 6.30
    half = (RIDGE - base) / SLOPE - 0.02
    wall.beam(-GH - 0.05, 6.20, GH + 0.05, 6.20, w=0.22, depth=0.24, out=0.08)
    tri = [(-half, base), (half, base), (0, RIDGE - 0.02)]
    wall.poly('plaster', tri, -0.18, 0.0)
    for s in (-1, 1):
        wall.beam(s * (GH - 0.20), 6.20, 0, RIDGE - 0.16, w=0.20)
    wall.beam(0, 6.20, 0, RIDGE - 0.2, w=0.20)
    collar_y = 7.95
    cx = (RIDGE - 0.16 - collar_y) / SLOPE
    wall.beam(-cx, collar_y, cx, collar_y, w=0.18)
    for s in (-1, 1):
        wall.beam(s * (cx - 0.08), collar_y, s * 0.06, 6.28, w=0.17)
        wall.beam(s * 1.95, 6.28, s * 1.25, collar_y - 0.02, w=0.16)
        wall.beam(s * 0.06, RIDGE - 0.85, s * 0.55, collar_y, w=0.15)


def slate_side(h: Tavern, ridge_pt, down, out, along, lo, hi, length, step=0.42, span=None, skip=None):
    """Uma água: tabuado sob fiadas de ardósia escalonadas, peças de largura variável.

    `along` é o eixo horizontal da fiada; `lo`/`hi` são seus limites. `span(lower)` pode
    estreitar a fiada (rincões da água-furtada) e `skip(a, b, lower)` descartar trechos ocultos.
    """
    rng = h.rng
    mid = (lo + hi) / 2
    c = add(add(ridge_pt, mul(down, length / 2)), mul(out, 0.04))
    c = add(c, mul(along, mid - dot(ridge_pt, along)))
    h.obox('deck', c, (down, out, along), (length / 2, 0.04, (hi - lo) / 2))
    lower = length + 0.06
    while lower > 0.25:
        upper = max(0.0, lower - 0.56)
        a_lo, a_hi = span(lower) if span else (lo, hi)
        a = a_lo
        while a < a_hi - 0.05:
            w = rng.choice((0.85, 1.05, 1.25, 1.5, 1.8))
            b = min(a_hi, a + w)
            if a_hi - b < 0.5:
                b = a_hi
            if skip and skip(a, b, lower):
                a = b
                continue
            lift = 0.07 + rng.uniform(-0.015, 0.02)
            drop = rng.uniform(-0.04, 0.03)
            p = add(add(ridge_pt, mul(down, upper)), mul(out, 0.09))
            q = add(add(ridge_pt, mul(down, lower + drop)), mul(out, 0.09 + lift))
            axis = norm(sub(q, p))
            nrm = norm(cross(along, axis))
            if dot(nrm, out) < 0:
                nrm = mul(nrm, -1)
            L = math.dist(p, q)
            centre = add(mul(add(p, q), 0.5), mul(nrm, 0.03))
            centre = add(centre, mul(along, (a + b) / 2 - dot(centre, along)))
            h.obox('slate', centre, (axis, nrm, along), (L / 2, 0.03, (b - a) / 2))
            a = b
        lower -= step


def roof(h: Tavern):
    theta = math.atan(SLOPE)
    length = (GH + EAVE_OUT) / math.cos(theta)
    ridge_pt = (0.0, RIDGE, ZC)
    X = (1.0, 0.0, 0.0)
    valley_d = (RIDGE - D_TOP) / SLOPE

    def hidden(a, b, lower):
        # Trecho inteiro dentro da água-furtada (entre as bochechas e abaixo do frechal).
        upper_d = max(0.0, lower - 0.56) * math.cos(theta)
        return a > -DX + 0.12 and b < DX - 0.12 and upper_d > valley_d + 0.05

    for s in (-1, 1):
        down = (0.0, -math.sin(theta), s * math.cos(theta))
        out = (0.0, math.cos(theta), s * math.sin(theta))
        slate_side(h, ridge_pt, down, out, X, -RX, RX, length, skip=hidden if s > 0 else None)
    # Cumeeira: barra quadrada girada 45°.
    r = math.sqrt(0.5)
    h.obox('slate', (0, RIDGE + 0.16, ZC), ((0, 0, 1), (0, r, r), (1, 0, 0)), (0.12, 0.12, RX + 0.04))
    h.obox('slate', (0, RIDGE + 0.16, ZC), ((0, r, -r), (0, 0, 1), (1, 0, 0)), (0.06, 0.06, RX + 0.02))
    # Guarda-pó nas duas empenas.
    for xf in (RX - 0.07, -RX + 0.07):
        for s in (-1, 1):
            down = (0.0, -math.sin(theta), s * math.cos(theta))
            out = (0.0, math.cos(theta), s * math.sin(theta))
            a = add(add(ridge_pt, mul(down, 0.05)), mul(out, -0.02))
            b = add(add(ridge_pt, mul(down, length + 0.04)), mul(out, -0.02))
            h.beam3('oak', (xf, a[1], a[2]), (xf, b[1], b[2]), (1, 0, 0), 0.30, 0.10)
    # Frechais de apoio sobre as fachadas comprida.
    for z, sz in ((ZF, 1), (-HZ, -1)):
        h.aabb('oak', -HX - 0.05, HX + 0.05, U_TOP + 0.10, EAVE + 0.02, z - sz * 0.16, z + sz * 0.10)


def dormer(h: Tavern):
    """Água-furtada sobre a porta, fachada no plano do sobrado."""
    wall = Wall(h, (0, 0, ZF), (1, 0, 0), (0, 0, 1))
    w_in = DX - 0.10
    wall.beam(-DX + 0.02, 6.40, DX - 0.02, 6.40, w=0.20, depth=0.23, out=0.075)
    wall.beam(-DX + 0.02, D_TOP, DX - 0.02, D_TOP, w=0.22, depth=0.25, out=0.085)
    for t in (-w_in, w_in):
        wall.beam(t, 6.05, t, D_TOP, w=0.22)
    for t in (-0.55, 0.55):
        wall.beam(t, 6.40, t, D_TOP, w=0.16, depth=0.19, out=0.06)
    wall.beam(-0.55, 6.62, 0.55, 6.62, w=0.14, depth=0.19, out=0.06)
    wall.beam(-0.55, 7.22, 0.55, 7.22, w=0.14, depth=0.19, out=0.06)
    wall.window(-0.45, 0.45, 6.70, 7.14, 'glow')
    wall.fill(-w_in, w_in, 6.40, D_TOP, [(-0.45, 0.45, 6.70, 7.14)])
    # Empena da água-furtada.
    half = D_HALF - 0.04
    wall.poly('plaster', [(-half, D_TOP + 0.08), (half, D_TOP + 0.08), (0, D_RIDGE - 0.04)], -0.18, 0.0)
    for s in (-1, 1):
        wall.beam(s * (D_HALF - 0.02), D_TOP + 0.04, 0, D_RIDGE - 0.12, w=0.18)
    wall.beam(0, D_TOP + 0.04, 0, D_RIDGE - 0.16, w=0.16)
    # Bochechas: prismas triangulares de reboco até o telhado principal.
    z_back = ZC + (RIDGE - D_TOP) / SLOPE
    for s in (-1, 1):
        x0, x1 = s * (DX - 0.16), s * DX
        tri = [(x0, 5.95, ZF - 0.02), (x0, D_TOP + 0.02, ZF - 0.02), (x0, D_TOP + 0.02, z_back)]
        h.prism('plaster', tri, (x1 - x0, 0, 0))
        h.aabb('oak', min(x0, x1) - 0.03, max(x0, x1) + 0.03, D_TOP - 0.10, D_TOP + 0.08, z_back - 0.05, ZF + 0.05)
    # Telhado da água-furtada: duas águas com a cumeeira em Z, rincões escalonados.
    theta = math.atan(D_SLOPE)
    length = (D_HALF + 0.32) / math.cos(theta)
    ridge_pt = (0.0, D_RIDGE, 0.0)
    Z = (0.0, 0.0, 1.0)
    front = ZF + 0.32

    def span(lower):
        x = lower * math.cos(theta)
        y = D_RIDGE - D_SLOPE * x + 0.10
        return ZC + (RIDGE - y) / SLOPE - 0.08, front

    for s in (-1, 1):
        down = (s * math.cos(theta), -math.sin(theta), 0.0)
        out = (s * math.sin(theta), math.cos(theta), 0.0)
        slate_side(h, ridge_pt, down, out, Z, ZC + (RIDGE - D_RIDGE) / SLOPE - 0.1, front, length, step=0.40,
                   span=span)
    r = math.sqrt(0.5)
    zb = ZC + (RIDGE - D_RIDGE) / SLOPE - 0.15
    h.obox('slate', (0, D_RIDGE + 0.15, (zb + front + 0.02) / 2), ((r, r, 0), (-r, r, 0), (0, 0, 1)),
           (0.11, 0.11, (front + 0.02 - zb) / 2))
    for s in (-1, 1):
        down = (s * math.cos(theta), -math.sin(theta), 0.0)
        out = (s * math.sin(theta), math.cos(theta), 0.0)
        a = add(add(ridge_pt, mul(down, 0.05)), mul(out, -0.02))
        b = add(add(ridge_pt, mul(down, length + 0.03)), mul(out, -0.02))
        h.beam3('oak', (a[0], a[1], front - 0.06), (b[0], b[1], front - 0.06), (0, 0, 1), 0.26, 0.09)


def chimney(h: Tavern):
    """Chaminé de pedra encostada na empena direita: peito largo, ressalto e fuste."""
    x0 = HX - 0.10
    y = 0.0
    i = 0
    while y < 3.0 - 0.01:
        y1 = y + 0.30
        j = 0.012 * (i % 2)
        h.aabb('stone', x0, HX + 0.76 + j, y, y1, -0.76 - j, 0.76 + j)
        y, i = y1, i + 1
    h.aabb('stone', x0, HX + 0.80, 3.0, 3.16, -0.80, 0.80)
    h.aabb('stone', x0, HX + 0.68, 3.16, 3.40, -0.60, 0.60)
    y = 3.40
    while y < RIDGE + 0.80:
        y1 = y + 0.30
        j = 0.012 * (i % 2)
        h.aabb('stone', x0, HX + 0.60 + j, y, y1, -0.44 - j, 0.44 + j)
        y, i = y1, i + 1
    h.aabb('stone', x0 - 0.06, HX + 0.68, y, y + 0.16, -0.52, 0.52)
    for z in (-0.20, 0.20):
        h.aabb('stone', HX + 0.12, HX + 0.40, y + 0.16, y + 0.40, z - 0.13, z + 0.13)
    h.aabb('iron', HX + 0.15, HX + 0.37, y + 0.40, y + 0.42, -0.33, 0.33)


def lean_to(h: Tavern):
    """Telheiro aberto na lateral esquerda, com barris e caixotes."""
    xo = -HX - 2.05
    z0, z1 = -2.45, 1.85
    for z in (-2.25, 1.65):
        h.aabb('stone', xo - 0.18, xo + 0.18, 0.0, 0.14, z - 0.18, z + 0.18)
        h.aabb('oak', xo - 0.10, xo + 0.10, 0.14, 2.52, z - 0.10, z + 0.10)
        h.beam3('oak', (xo + 0.06, 1.95, z), (xo + 0.55, 2.48, z), (0, 0, 1), 0.12, 0.12)
    h.aabb('oak', xo - 0.12, xo + 0.12, 2.48, 2.70, z0, z1)
    h.aabb('oak', -HX - 0.02, -HX + 0.14 - 0.30, 2.98, 3.18, z0, z1)
    hi_pt, lo_pt = (-HX - 0.02, 3.24), (-HX - 2.45, 2.58)
    for z in (-2.30, -0.95, 0.40, 1.70):
        h.beam3('oak', (hi_pt[0], hi_pt[1] - 0.10, z), (lo_pt[0], lo_pt[1] - 0.10, z), (0, 0, 1), 0.14, 0.12)
    dx, dy = lo_pt[0] - hi_pt[0], lo_pt[1] - hi_pt[1]
    length = math.hypot(dx, dy)
    down = (dx / length, dy / length, 0.0)
    out = norm(cross((0, 0, 1), down))
    if out[1] < 0:
        out = mul(out, -1)
    slate_side(h, (hi_pt[0], hi_pt[1], 0.0), down, out, (0.0, 0.0, 1.0), z0 - 0.05, z1 + 0.05, length - 0.06,
               step=0.40)
    h.part = "Barris"
    for x, z in ((-HX - 0.55, -1.75), (-HX - 1.25, -1.90), (-HX - 0.60, -1.05)):
        h.cask(x, z)
    h.cask(-HX - 0.85, -1.45, r=0.26, h=0.74, y0=0.86)
    h.aabb('crate', -HX - 1.85, -HX - 1.15, 0.0, 0.66, 0.25, 0.95)
    h.aabb('crate', -HX - 1.72, -HX - 1.22, 0.66, 1.14, 0.38, 0.88)


def front_props(h: Tavern):
    h.part = "Escada"
    h.aabb('stone', -1.30, 1.30, 0.0, 0.17, HZ - 0.05, HZ + 0.78)
    h.aabb('stone', -1.08, 1.08, 0.17, 0.31, HZ - 0.05, HZ + 0.44)
    h.part = "Lanternas"
    for s in (-1, 1):
        x = s * 1.40
        h.aabb('iron', x - 0.05, x + 0.05, 2.55, 2.85, HZ - 0.02, HZ + 0.05)
        h.aabb('iron', x - 0.03, x + 0.03, 2.76, 2.82, HZ + 0.02, HZ + 0.40)
        h.aabb('iron', x - 0.02, x + 0.02, 2.62, 2.78, HZ + 0.32, HZ + 0.36)
        for y in (2.21, 2.58):
            h.aabb('iron', x - 0.15, x + 0.15, y, y + 0.05, HZ + 0.19, HZ + 0.49)
        h.aabb('iron', x - 0.08, x + 0.08, 2.63, 2.68, HZ + 0.26, HZ + 0.42)
        for dx in (-0.12, 0.12):
            for dz in (0.22, 0.46):
                h.aabb('iron', x + dx - 0.017, x + dx + 0.017, 2.26, 2.58, HZ + dz - 0.017, HZ + dz + 0.017)
        h.aabb('fire', x - 0.09, x + 0.09, 2.27, 2.55, HZ + 0.25, HZ + 0.43)
    h.part = "Banco"
    h.aabb('oak', 1.55, 2.95, 0.44, 0.52, HZ + 0.14, HZ + 0.50)
    for x in (1.70, 2.80):
        h.aabb('oak', x - 0.05, x + 0.05, 0.0, 0.44, HZ + 0.18, HZ + 0.46)
    h.part = "Barris"
    h.cask(-3.30, HZ + 0.55)
    h.cask(-2.62, HZ + 0.42, r=0.24, h=0.66)


def sign(h: Tavern):
    """Placa pendurada numa mão de ferro, perpendicular à fachada."""
    h.part = "Placa"
    x = 3.35
    h.aabb('iron', x - 0.08, x + 0.08, 3.86, 4.18, ZF - 0.02, ZF + 0.06)
    h.aabb('iron', x - 0.03, x + 0.03, 4.04, 4.10, ZF, ZF + 1.20)
    h.beam3('iron', (x, 3.70, ZF + 0.03), (x, 4.06, ZF + 0.72), (1, 0, 0), 0.05, 0.05)
    h.aabb('iron', x - 0.05, x + 0.05, 4.02, 4.12, ZF + 1.16, ZF + 1.24)
    for z in (ZF + 0.34, ZF + 1.02):
        h.aabb('iron', x - 0.012, x + 0.012, 3.70, 4.05, z - 0.012, z + 0.012)
        h.aabb('iron', x - 0.03, x + 0.03, 3.66, 3.72, z - 0.03, z + 0.03)
    h.aabb('sign', x - 0.035, x + 0.035, 3.04, 3.68, ZF + 0.22, ZF + 1.14)
    h.aabb('iron', x - 0.045, x + 0.045, 3.60, 3.68, ZF + 0.20, ZF + 1.16)
    # Caneca de latão em relevo nas duas faces.
    for s in (-1, 1):
        f0 = x + s * 0.035
        def rel(z0, z1, y0, y1, d, mat='brass'):
            a, b = sorted((f0, f0 + s * d))
            h.aabb(mat, a, b, y0, y1, z0, z1)
        zc = ZF + 0.66
        rel(zc - 0.14, zc + 0.10, 3.16, 3.46, 0.035)
        rel(zc + 0.10, zc + 0.19, 3.21, 3.27, 0.03)
        rel(zc + 0.10, zc + 0.19, 3.37, 3.42, 0.03)
        rel(zc + 0.16, zc + 0.21, 3.21, 3.42, 0.03)
        rel(zc - 0.15, zc + 0.11, 3.46, 3.54, 0.045, 'foam')
        rel(zc - 0.13, zc - 0.03, 3.54, 3.58, 0.04, 'foam')


def build_env_vila_taverna_01_model() -> ModelBuilder:
    b = ModelBuilder("env_vila_taverna_01", modeling_mode="free", require_integer_dimensions=False)
    b.add_group("root")
    h = Tavern(b)

    # -- térreo --------------------------------------------------------------------
    h.part = "Alicerce"
    plinth(h, skip=[('front', -1.35, 1.35), ('back', -2.95, -1.65)])
    quoins(h)

    h.part = "Terreo"
    front = Wall(h, (0, 0, HZ), (1, 0, 0), (0, 0, 1))
    h.part = "Porta"
    door_hole = arch_door(h, front)
    h.part = "Terreo"
    win_l, win_r = (-2.80, -1.70, 1.05, 2.25), (1.70, 2.80, 1.05, 2.25)
    stone_window(front, *win_l, 'glow', shutters=True)
    stone_window(front, *win_r, 'glow', shutters=True)
    masonry_wall(h, front, -HX, HX, [door_hole, win_l, win_r])

    back = Wall(h, (0, 0, -HZ), (-1, 0, 0), (0, 0, -1))
    bdoor = (-2.80, -1.80, PLINTH, 2.40)
    back.block('stone', -2.95, -1.65, 2.40, 2.68, -WALL, 0.05)
    back.block('stone', -2.80, -1.80, 0.30, PLINTH, -WALL, 0.08)
    back.plank_door(-2.80, -1.80, PLINTH, 2.40, 4, h.rng)
    for y in (0.85, 2.0):
        back.block('iron', -2.74, -1.92, y - 0.04, y + 0.04, -0.225, -0.19)
    bwin = (1.05, 1.95, 1.15, 2.10)
    stone_window(back, *bwin, 'glass')
    masonry_wall(h, back, -HX, HX, [(-2.80, -1.80, 0.30, 2.68), bwin])

    left = Wall(h, (-HX, 0, 0), (0, 0, 1), (-1, 0, 0))
    lwin = (-0.45, 0.45, 1.15, 2.10)
    stone_window(left, *lwin, 'glass')
    masonry_wall(h, left, -HZ + WALL, HZ - WALL, [lwin])

    right = Wall(h, (HX, 0, 0), (0, 0, -1), (1, 0, 0))
    rwin = (-2.20, -1.40, 1.15, 2.10)
    stone_window(right, *rwin, 'glow')
    masonry_wall(h, right, -HZ + WALL, HZ - WALL, [rwin])

    # Cinta sobre a alvenaria e barrotes do balanço.
    h.part = "Cinta"
    for x in (-HX, HX):
        h.aabb('oak', x - 0.11, x + 0.11, G_TOP - 0.03, BAND, -HZ - 0.09, ZF + 0.06)
    h.aabb('oak', -HX + 0.09, HX - 0.09, G_TOP - 0.03, BAND, -HZ - 0.09, -HZ + 0.07)
    h.aabb('oak', -HX + 0.09, HX - 0.09, G_TOP - 0.03, BAND - 0.20, HZ - 0.09, HZ + 0.07)
    for i in range(11):
        x = -3.75 + i * 0.75
        h.aabb('oak', x - 0.08, x + 0.08, G_TOP - 0.02, BAND - 0.02, HZ - 0.30, ZF + 0.16)
    h.aabb('oak', -HX, HX, BAND - 0.08, BAND, HZ - 0.05, ZF)

    # -- sobrado -------------------------------------------------------------------
    h.part = "Sobrado"
    corner_posts(h, BAND, U_TOP + 0.12, ZF, -HZ)
    tx = HX - 0.06
    front_up = Wall(h, (0, 0, ZF), (1, 0, 0), (0, 0, 1))
    floor_frame(front_up, -tx, tx, U_SILL, U_TOP,
                [(-2.95, -2.05, 4.30, 5.30, 'glow'), (-0.45, 0.45, 4.30, 5.30, 'glow'),
                 (2.05, 2.95, 4.30, 5.30, 'glass')])
    back_up = Wall(h, (0, 0, -HZ), (-1, 0, 0), (0, 0, -1))
    floor_frame(back_up, -tx, tx, U_SILL, U_TOP,
                [(-2.40, -1.50, 4.30, 5.30, 'glass'), (1.50, 2.40, 4.30, 5.30, 'glow')])
    side_c, side_h = ZC, GH - 0.06
    right_up = Wall(h, (HX, 0, side_c), (0, 0, -1), (1, 0, 0))
    floor_frame(right_up, -side_h, side_h, U_SILL, U_TOP, [(-2.20, -1.35, 4.30, 5.30, 'glass')])
    left_up = Wall(h, (-HX, 0, side_c), (0, 0, 1), (-1, 0, 0))
    floor_frame(left_up, -side_h, side_h, U_SILL, U_TOP,
                [(-2.15, -1.30, 4.30, 5.30, 'glass'), (1.15, 2.00, 4.30, 5.30, 'glow')])

    h.part = "Empenas"
    gable(h, HX, 1)
    gable(h, -HX, -1)
    h.part = "Cobertura"
    roof(h)
    h.part = "Mansarda"
    dormer(h)
    h.part = "Chamine"
    chimney(h)
    h.part = "Telheiro"
    lean_to(h)
    front_props(h)
    sign(h)
    return b


def main():
    model_path = recipe_paths(__file__).model
    builder = build_env_vila_taverna_01_model()
    builder.export_bbmodel(model_path)
    print(f"[model] Exported to {model_path}")


if __name__ == "__main__":
    main()
