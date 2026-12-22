"""Armeiro de Stonepass. Frente em +Z."""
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
    b=ModelBuilder("prop_vila_armeiro_01", modeling_mode="free", require_integer_dimensions=False)
    b.add_group("root")
    h=House(b)
    def box(mat, size, center):
        h.obox(mat,center,((1,0,0),(0,1,0),(0,0,1)),mul(size,.5))
    def blade(x,y,z,length):
        box('steel',(.127,length-.18,.042),(x,y-length/2+.09,z))
        h.beam3('iron',(x,y,z+.024),(x,y-length+.18,z+.024),(0,0,1),.026,.012)
        h.solid('steel',[(x+u,y-length+v,z+d) for d in (.021,-.021) for u,v in [(-.064,.183),(0,0),(.064,.183)]],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)])
    # Travessas e dentes do rack de cleaners_lib.gallery_props, ajustados ao cavalete inclinado.
    h.part="Madeira"
    for x in (-.693,.693):
        box('oak',(.114,1.60,.106),(x,.80,.053))
        box('oak',(.14,.086,.82),(x,.048,0))
        h.beam3('oak',(x,.08,-.365),(x,1.27,.05),(1,0,0),.098,.092)
        for y in (.18,1.47):
            box('iron',(.138,.135,.135),(x,y,.053))
            box('gold',(.046,.046,.023),(x,y,.126))
    for y in (.17,.98,1.49):
        box('oak',(1.49,.106,.101),(0,y,.06))
    for i in range(5):
        box('iron',(.064,.102,.169),((i-2)*.284,1.49,.157))
    h.part="Espada"
    x=-.426
    blade(x,1.52,.168,1.19)
    box('gold',(.394,.067,.077),(x,1.58,.169))
    box('oak',(.065,.27,.065),(x,1.736,.168))
    box('gold',(.096,.085,.095),(x,1.89,.168))
    h.part="Machado"
    box('oak',(.073,1.29,.07),(.14,1,.18))
    box('steel',(.39,.148,.092),(.14,1.62,.18))
    box('iron',(.104,.216,.116),(.14,1.62,.18))
    for s in (-1,1):
        box('steel',(.078,.253,.07),(.14+s*.216,1.62,.18))
    h.part="Adaga"
    blade(-.145,1.51,.164,.76)
    box('iron',(.313,.055,.063),(-.145,1.575,.165))
    box('oak',(.054,.193,.054),(-.145,1.694,.165))
    box('gold',(.074,.055,.074),(-.145,1.797,.165))
    b.export_bbmodel(recipe_paths(__file__).model)
if __name__=="__main__":
    main()
