"""Warrior buckler. Grip at zero, steel face towards +Z."""
from math import sin,cos,atan2,hypot,pi
from Tools.recipe_context import recipe_paths
from lib import MeshDraft, ModelBuilder
ASSET_BUILD_GEOMETRY='recipe'

def build_model():
    aid=recipe_paths(__file__).model.parent.name
    b=ModelBuilder(aid,modeling_mode='free',require_integer_dimensions=False)
    b.add_group('root')
    group='root'
    serial=0
    def joint(n,p,x,y,z):
        b.add_transform_group(n,p,pivot=(x,y,z))
        return n
    def mesh(m,verts,faces):
        nonlocal serial
        serial+=1
        d=MeshDraft(closed=True)
        for i,v in enumerate(verts):
            d.vertex('v'+str(i),v)
        for i,f in enumerate(faces):
            d.face('f'+str(i),tuple('v'+str(j) for j in f))
        b.add_mesh(f'{m}_{serial}',group,d,allow_triangles=True)
    def shell(m,rings):
        n=len(rings[0])
        faces=[]
        for level in range(len(rings)-1):
            for i in range(n):
                a=level*n+i
                c=level*n+(i+1)%n
                import numpy as np
                p,q,r,t=np.array([rings[level][i],rings[level][(i+1)%n],rings[level+1][i],rings[level+1][(i+1)%n]])
                if abs(np.dot(np.cross(q-p,r-p),t-p))<1.e-6:
                    faces.append((a,c,c+n,a+n))
                else:
                    faces.extend([(a,c,a+n),(c,c+n,a+n)])
        for k in [0,(len(rings)-1)*n]:
            if n==4:
                faces.append((k,k+1,k+2,k+3))
                continue
            for i in range(1,n-1):
                faces.append((k,k+i,k+i+1))
        mesh(m,sum(rings,[]),faces)
    def ring(m,rows,cut=.62):
        coords=[(-cut,1),(cut,1),(1,cut),(1,-cut),(cut,-1),(-cut,-1),(-1,-cut),(-1,cut)]
        shell(m,[[(x+u*w/2,y,z+v*d/2) for u,v in coords] for x,y,z,w,d in rows])
    def plate(m,points,z,depth):
        shell(m,[[(x,y,z+t) for x,y in points] for t in (-depth*.5,depth*.5)])
    def box(m,x,y,z,w,h,d,a=0):
        plate(m,[(x+i*w*cos(a)-j*h*sin(a),y+i*w*sin(a)+j*h*cos(a))
                 for i,j in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]],z,d)
    def strip(m,x,y,u,v,z,w,d):
        box(m,(x+u)*.5,(y+v)*.5,z,w,hypot(u-x,v-y),d,atan2(x-u,v-y))

    def disk(name,sections,n=12):
        shell(name,[[(cos((i+.5)*2*pi/n)*r,sin((i+.5)*2*pi/n)*r,z) for i in range(n)] for r,z in sections])
    disk('rim',[(5.23,1.19),(5.65,1.45),(5.65,2.01),(5.34,2.28)])
    disk('iron',[(4.96,2.25),(4.89,2.45)])
    disk('steel',[(4.52,2.44),(4.27,2.56)])
    disk('iron',[(2.03,2.55),(1.89,2.83)],8)
    disk('rim',[(1.58,2.82),(1.37,3.32),(.8,3.59)],8)
    for i in range(8):
        a=i*pi/4
        box('rivet',3.62*cos(a),3.62*sin(a),2.63,.47,.47,.32,a)
    box('oak',0,0,1.09,3.8,5.6,.33)
    for s in [-1,1]:
        box('iron',0,1.83*s,.53,.92,.52,1.48)
    box('grip',0,0,0,.7,3.54,.7)
    return b
if __name__=='__main__':
    build_model().export_bbmodel(recipe_paths(__file__).model)
