"""Ferreiro aberto de Stonepass. Frente +Z, cumeeira X, vãos livres, medidas em m.
Primitivas orientadas da Casa do Guerreiro, mesma escala da madeira.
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

        Cada peça cresce de 0,8 a 22 mm conforme a ordem, para que faces de peças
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
    b=ModelBuilder("env_vila_ferreiro_01", modeling_mode="free", require_integer_dimensions=False)
    b.add_group("root")
    h=House(b)
    box=h.aabb
    rng=h.rng
    def prism(mat,poly,z0,z1):
        vertices=[(x,y,z) for z in (z0,z1) for x,y in poly]
        h.solid(mat,vertices,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
    def course(x0,x1,y,z,depth,mat='stone',ht=.32):
        while x0<x1-.01:
            end=min(x1,x0+rng.choice([.46,.63,.78,.87]))
            if x1-end<.27: end=x1
            box(mat,x0,end,y,y+ht-rng.uniform(.002,.009),z-depth,z+rng.uniform(-.012,.017))
            x0=end
    h.part='Fundo'
    for i in range(10):
        course(-2.86,2.86,i*.32,-2.18,.31)
    h.part='Mureta'
    for i in range(2):
        for j in range(6):
            z=-2.12+j*.72
            box('stone',-3.01,-2.68+rng.uniform(-.02,.02),.32*i,.32*i+.318,z,z+.72)
    h.part='Pilares'
    for z in [-2.3,2.3]:
        for x in [-2.82,0,2.82]:
            box('stone',x-.235,x+.235,0,.44,z-.235,z+.235)
            box('stone',x-.258,x+.258,.44,.54,z-.258,z+.258)
            box('oak',x-.14,x+.14,.54,3.31,z-.14,z+.14)
            for y in [.55,2.91]:
                box('iron',x-.153,x+.153,y,y+.081,z-.153,z+.153)
            for sign in [-1,1]:
                if abs(x+sign*.7)<3:
                    h.beam3('oak',(x,2.32,z),(x+sign*.79,3.12,z),(0,0,1),.185,.19)
            if x!=0:
                h.beam3('oak',(x,2.3,z),(x,3.12,z-math.copysign(.89,z)),(1,0,0),.18,.2)
        box('oak',-3.21,3.21,3.02,3.29,z-.16,z+.16)
    h.part='Tesouras'
    for x in [-2.82,0,2.82]:
        box('oak',x-.115,x+.115,3.07,3.3,-2.68,2.68)
        box('oak',x-.096,x+.096,3.25,4.6,-.105,.105)
        for sign in [-1,1]:
            h.beam3('oak',(x,3.24,sign*1.1),(x,4.32,0),(1,0,0),.155,.16)
    box('oak',-3.35,3.35,4.38,4.6,-.12,.12)
    h.part='Telhado'
    for sign in [-1,1]:
        for i in range(9):
            x=-3.27+i*.8175
            h.beam3('oak',(x,4.55,0),(x,2.963,sign*2.94),(1,0,0),.19,.14)
        for i in range(8):
            start=i*.36
            end=start+.432
            if i==7: end=2.98
            z=(start+end)*.5
            v=norm((0,-.54,sign))
            n=norm((0,1,.54*sign))
            h.obox('deck',(0,4.7-.54*z,z*sign),((1,0,0),v,n),(3.39,.235,.044))
            x=-3.45
            while x<3.44:
                t=min(3.45,x+rng.choice([.84,1.25,1.72,2.08]))
                if 3.45-t<.4: t=3.45
                k=.45+rng.uniform(-.02,.02)
                h.obox('slate',((x+t)/2,4.814-.54*z,z*sign),((1,0,0),norm((0,-k,sign)),norm((0,1,k*sign))),((t-x)/2,(end-start)*.571,.047))
                x=t
        box('oak',-3.41,3.41,2.994,3.168,min(sign*2.85,sign*2.99),max(sign*2.85,sign*2.99))
    box('slate',-3.49,3.49,4.78,4.92,-.13,.13)
    h.part='Fornalha'
    cx=-.83
    for y in [0,.31]:
        for d in [-1,1]:
            x=cx+d*.847
            box('brick',x-.302,x+.302,y,y+.307,-2.21,-.76)
    box('brick',cx-.55,cx+.55,0,.62,-2.2,-1.54)
    box('stone',cx-1.26,cx+1.26,.62,.86,-2.24,-.57)
    for i in range(2):
        for d in [-1,1]:
            x=cx+d*.91
            box('brick',x-.265,x+.265,.86+i*.295,1.151+i*.295,-2.19,-.85)
    box('coal',cx-.68,cx+.68,.86,2.13,-2.21,-1.72)
    for i in range(11):
        def arch(r,index):
            a=math.pi*index/11
            return (cx+r*math.cos(a),1.45+r*math.sin(a))
        prism('brick',[arch(.65,i),arch(1.13,i),arch(1.13,i+1),arch(.65,i+1)],-2.2,-.81 if i!=5 else -.735)
    for sign in [-1,1]:
        for i in range(3):
            y=1.45+i*.378
            x=math.sqrt(max(0,1.13**2-(y-1.45)**2))
            top=math.sqrt(max(0,1.13**2-(y+.378-1.45)**2))
            prism('brick',[(cx+sign*x,y),(cx+sign*1.185,y),(cx+sign*1.185,y+.378),(cx+sign*top,y+.378)],-2.19,-.91)
    h.part='Chamine'
    for i in range(4):
        half=1.2-.205*i
        box('brick',cx-half,cx+half,2.58+i*.25,2.83+i*.25,-2.2,-.87-.1*i)
    for i in range(9):
        course(cx-.51,cx+.51,3.58+i*.282,-1.22,.99,'stone',.282)
    box('stone',cx-.61,cx+.61,6.1,6.31,-2.32,-1.11)
    box('coal',cx-.39,cx+.39,6.305,6.325,-2.10,-1.33)
    h.part='Braseiro'
    for i in range(15):
        x=cx+rng.uniform(-.51,.51)
        z=rng.uniform(-1.59,-.97)
        box('coal',x-.1,x+.1,.86,rng.uniform(.99,1.10),z-.1,z+.1)
    h.part='Bigorna'
    x,z=-1.76,1.74
    box('stump',x-.29,x+.29,0,.59,z-.263,z+.263)
    for y in [.085,.455]:
        box('iron',x-.305,x+.305,y,y+.06,z-.28,z+.28)
    box('iron',x-.25,x+.25,.59,.68,z-.17,z+.17)
    prism('iron',[(x-.19,.68),(x+.18,.68),(x+.103,.845),(x-.11,.845)],z-.133,z+.133)
    box('iron',x-.32,x+.26,.837,1.023,z-.153,z+.153)
    prism('iron',[(x+.24,.845),(x+.58,.978),(x+.58,1.018),(x+.24,1.018)],z-.094,z+.094)
    h.part='Bancada'
    for x in [1,2.42]:
        for z in [-1.8,-1.24]:
            box('oak',x-.085,x+.085,0,.88,z-.085,z+.085)
    for i in range(3):
        box('stump',.8,2.62,.87,1,-1.97+i*.3,-1.676+i*.3)
    box('oak',.83,2.61,1.94,2.06,-2.18,-2)
    for x in [1.07,1.42,1.8,2.18]:
        box('iron',x-.03,x+.03,1.4+rng.random()*.18,2.1,-2.02,-1.94)
        box('iron',x-.123,x+.123,1.94,2.06,-2.03,-1.918)
    b.export_bbmodel(recipe_paths(__file__).model)

if __name__=='__main__':
    main()
