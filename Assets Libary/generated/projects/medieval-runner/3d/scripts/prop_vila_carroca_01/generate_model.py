"""Carroça de carga. Lança no eixo +Z."""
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
            v = (v[0], v[1] + 0.012, v[2] - .695)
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
    b=ModelBuilder("prop_vila_carroca_01", modeling_mode="free", require_integer_dimensions=False)
    b.add_group("root")
    h=House(b)
    box=h.aabb
    h.part="Estrado"
    for j in range(5):
        box('oak',-.55+j*.22,-.34+j*.22,.64,.71,-.97,.99)
    box('iron',-.86,.86,.47,.58,-.18,-.06)
    for sign in (-1,1):
        h.part="Caixa"
        x=.54*sign
        for k in range(3):
            y=.72+k*.18
            box("oak",x-.038,x+.038,y,y+.157,-.98,1)
            z=.946*sign
            box("oak",-.495,.495,y,y+.157,z-.04,z+.04)
        for z in (-.84,.86):
            x1=sign*.60
            box('oak',x1-.043,x1+.043,.61,1.32,z-.056,z+.056)
            box('iron',x1-.051,x1+.051,1.19,1.28,z-.064,z+.064)
        x=.414*sign
        box('oak',x-.053,x+.053,.56,.65,-.96,2.37)

        box('oak',x-.042,x+.042,0,.575,.82,.91)
        h.part="Roda"
        x=.748*sign
        def pt(i,r):
            return (x,.525+r*math.cos(i*math.pi/6),-.12+r*math.sin(i*math.pi/6))
        for i in range(12):
            h.beam3('oak',pt(i-.048,.478),pt(i+1.048,.478),(1,0,0),.092,.134)
        for i in (0,1.5,3,4.5):
            h.beam3('oak',pt(i,.45),pt(i+6,.45),(1,0,0),.055,.068)
        box('iron',x-.104,x+.104,.425,.625,-.22,-.02)
        box('gold',x-.112,x+.112,.48,.57,-.165,-.075)
    b.export_bbmodel(recipe_paths(__file__).model)

if __name__=="__main__":
    main()
