"""Banco de Stonepass. Frente em +Z."""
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
        self.b.add_mesh(f'{mat}_{self.n:03d}_{self.part}', 'root', d, allow_triangles=True)

    def obox(self, mat, c, axes, half):
        """Caixa orientada: centro, três eixos unitários e meias medidas.

        Cada peça cresce de 0,8 a 4 mm conforme a ordem, para que faces de peças
        vizinhas nunca fiquem coplanares (sem z-fighting).
        """
        eps = 0.0008 + 0.000019 * ((self.n * 7919) % 157)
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




def main():
    b=ModelBuilder("prop_vila_banco_01", modeling_mode="free", require_integer_dimensions=False)
    b.add_group("root")
    h=House(b)
    def box(mat, size, center):
        h.obox(mat,center,((1,0,0),(0,1,0),(0,0,1)),mul(size,.5))
    # Assento e estrutura de wooden_bench do Cleaners, encosto virado para +Z.
    h.part="Assento"
    for z in (-.145,-.048,.048,.145):
        box('oak',(1.50,.0625,.090),(0,.46875,z))
    for side in (-1,1):
        x=.590*side
        for end in (-1,1):
            box('oak',(.086,.375,.085),(x,.1875,.126*end))
        box('oak',(.12,.0625,.350),(x,.40625,0))
        box('oak',(.082,.0625,.167),(x,.215,0))
    box('oak',(1.098,.0625,.078),(0,.215,0))
    h.part="Encosto"
    for x in (-.59,.59):
        h.beam3('oak',(x,.325,-.162),(x,.984,-.258),(1,0,0),.078,.088)
        box('iron',(.10,.059,.092),(x,.949,-.254))
        for y in (.692,.865):
            box('iron',(.036,.036,.017),(x,y,-.119-(y-.692)*.15))
    for y in (.692,.865):
        box('oak',(1.50,.148,.065),(0,y,-.155-(y-.692)*.15))
    b.export_bbmodel(recipe_paths(__file__).model)
if __name__=="__main__":
    main()
