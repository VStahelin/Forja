"""Salão das Guildas de Stonepass. Planta de 7 x 11 m, frente +Z, em metros.
Primitivas de malha compartilhadas com a receita do Ferreiro.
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
    b=ModelBuilder("env_vila_salao_guildas_01", modeling_mode="free", require_integer_dimensions=False)
    b.add_group("root")
    h=House(b)
    # Referencial da fachada: tangente horizontal, altura e profundidade.
    def point(x,y,z):
        return (nx*(dist+z)+nz*x,y,nz*(dist+z)-nx*x)
    def box(m,x,X,y,Y,z,Z):
        h.obox(m,point((x+X)/2,(y+Y)/2,(z+Z)/2),((nz,0,-nx),(0,1,0),(nx,0,nz)),((X-x)/2,(Y-y)/2,(Z-z)/2))
    def prism(m,poly,z,Z):
        n=len(poly)
        faces=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
        faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        h.solid(m,[point(x,y,d) for d in (z,Z) for x,y in poly],faces)
    def bar(m,x,y,X,Y,d,w):
        h.beam3(m,point(x,y,d),point(X,Y,d),(nx,0,nz),w,w)
    def lancet(cx,base,spring,r,rise,door=False):
        group=h.part
        h.part="Portas" if door else "Vitrais"
        # Perfil de arco apontado, com dois segmentos curvos que se encontram no cume.
        def curve(t,dr=0):
            return (cx+(r+dr)*math.sin(t*1.08)/math.sin(1.08),spring+(rise+dr*1.22)*math.sin((1-abs(t))*1.14)/math.sin(1.14))
        mat="oak" if door else "glass"
        steps=12 if door else 6
        for i in range(steps):
            a=curve(2*i/steps-1)
            c=curve(2*(i+1)/steps-1)
            prism(mat,[(a[0],base),(c[0],base),c,a],-.024,.047)
        if door:
            for side in (-1,1):
                for y in (1,2.38):
                    box("iron",cx+side*.52-.36,cx+side*.52+.36,y-.054,y+.054,.046,.102)
                    for j in (.24,.52,.81):
                        x=cx+side*j
                        box("gold",x-.034,x+.034,y-.032,y+.032,.102,.14)
                x=cx+side*.145
                box("iron",x-.084,x+.084,1.29,1.64,.046,.101)
                box("gold",x-.036,x+.036,1.36,1.56,.10,.17)
            box("iron",-.034,.034,base,3.56,.048,.09)
        else:
            box("lead",cx-.034,cx+.034,base,spring+rise-.025,.048,.096)
            for y in [base+(spring-base)*i/3 for i in (1,2,3)]:
                box("lead",cx-r,cx+r,y-.027,y+.027,.05,.093)
            for side in (-1,1):
                bar("lead",cx,spring+.45*rise,cx+side*.76*r,spring,.074,.05)
        h.part=group
        rings=[(0,.24,.265),(.24,.46,.455)] if door else [(0,.155,.19)]
        for inner,outer,depth in rings:
            count=12 if door else 6
            for j in range(count):
                a=-1+2*j/count
                c=a+2/count
                prism("trim",[curve(a,inner),curve(c,inner),curve(c,outer),curve(a,outer)],-.04,depth+.012*(j%3))
            for side in (-1,1):
                x=cx+side*(r+(outer+inner)/2)
                half=(outer-inner)/2
                for j in range(4):
                    y=base+j*(spring-base)/4
                    box("trim",x-half,x+half,y,y+(spring-base)/4,-.06,depth+.014*(j%2))
                box("light",x-half-.04,x+half+.04,spring-.095,spring+.045,-.065,depth+.06)
        if not door:
            box("light",cx-r-.23,cx+r+.23,base-.15,base,-.035,.275)
    for nx,nz,dist,span,name in [(0,1,5.5,3.5,'Fachada'),(0,-1,5.5,3.5,'Fundos'),(1,0,3.5,5.5,'Leste'),(-1,0,3.5,5.5,'Oeste')]:
        h.part=name
        box("wall",-span,span,0,6.11,-.32,0)
        box("base",-span-.04,span+.04,0,.54,-.17,.13)
        box("trim",-span-.045,span+.045,.54,.68,-.1,.185)
        box("trim",-span-.04,span+.04,5.81,6.15,-.07,.17)
        if nz:
            prism('wall',[(-3.5,6.1),(3.5,6.1),(0,9.64)],-.3,.008)
            for side in (-1,1):
                bar("trim",0,9.67,side*3.72,5.985,.082,.31)
                bar("light",0,9.85,side*3.76,6.124,.105,.14)
            lancet(0,6.18,7.31,.36,.61)
            if nz==1:
                lancet(0,.54,2.41,.95,1.23,True)
                for sign in (-1,1):
                    lancet(2.32*sign,1.34,3.57,.422,.78)
                h.part='Escadas'
                for i in range(3):
                    half=1.85-i*.15
                    box('trim',-half,half,.18*i,.18*i+.18,.13,1.54-i*.44)
                h.part='Insignia'
                # Losango de bronze e dois chevrons entrelaçados da guilda.
                for d,m,z in [(.73,'trim',.18),(.57,'gold',.212),(.48,'lead',.25)]:
                    prism(m,[(0,5.02-d),(d,5.02),(0,5.02+d),(-d,5.02)],z-.19,z)
                for y in [4.84,5.04]:
                    for side in [-1,1]:
                        bar('gold',0,y+.19,side*.25,y,.29,.075)
            else:
                lancet(0,1.52,4.0,.68,1.02)
            pillars=[-3.24,3.24]
        else:
            for x in [-3.93,-1.31,1.31,3.93]:
                lancet(x,1.48,3.83,.525,.88)
            pillars=[-5.18,-2.62,0,2.62,5.18]
        h.part="Contrafortes"
        for x in pillars:
            box('base',x-.38,x+.38,0,.72,-.09,.74)
            for j in range(3):
                y=.72+1.55*j
                width=.314-.035*j
                depth=.65-.13*j
                box('pier',x-width,x+width,y,y+1.32,-.06,depth)
                box('light',x-width-.036,x+width+.036,y+1.32,y+1.44,-.068,depth+.046)
                h.obox('trim',point(x,y+1.497,depth/2),((nz,0,-nx),norm((nx*.26,1,nz*.26)),norm((nx,-.26,nz))),(width,.067,depth*.53))
    h.part='Cobertura'
    for side in (-1,1):
        axis=norm((side,-1,0))
        n=norm((side,1,0))
        for j in range(13):
            d=.406*j+.21
            c=add((0,9.55,0),mul(axis,d))
            h.obox('slate',c,(norm((side,-.88,0)),norm((side*.88,1,0)),(0,0,1)),(.256,.081,5.43))
        h.aabb('oak',side*3.56-.115,side*3.56+.115,5.73,5.94,-5.41,5.41)
    h.aabb("trim",-.135,.135,9.48,9.726,-5.55,5.55)
    b.export_bbmodel(recipe_paths(__file__).model)

if __name__=="__main__":
    main()
