from math import sin, cos, pi, hypot, atan2
from lib import ModelBuilder, MeshDraft
from Tools.recipe_context import recipe_paths

ASSET_BUILD_GEOMETRY = 'recipe'

def build_model():
    name = recipe_paths(__file__).model.parent.name
    kind = name.split('_')[-1]
    b = ModelBuilder(name, require_integer_dimensions=False)
    b.add_group('root')
    serial = 0

    def piece(mat, vertices, faces):
        nonlocal serial
        serial += 1
        d = MeshDraft(closed=True)
        for i, v in enumerate(vertices):
            d.vertex(str(i),v)
        for i, f in enumerate(faces):
            d.face('f'+str(i),tuple(map(str,f)))
        b.add_mesh(f'{mat}_{serial}', 'root', d, allow_triangles=True)

    def slab(mat, quad, depth, z=0):
        piece(mat,[(x,y,z+t*depth/2) for t in (-1,1) for x,y in quad],
              ['0123','4567','0154','1265','2376','3047'])

    def box(mat,x,y,w,h,d,z=0,a=0):
        slab(mat,[(x+u*w*cos(a)-v*h*sin(a),y+v*h*cos(a)+u*w*sin(a))
                 for u,v in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]],d,z)

    def beam(x,y,u,v,w,d,z=0):
        box('oak',(x+u)/2,(y+v)/2,hypot(u-x,v-y),w,d,z,atan2(v-y,u-x))

    def spike(x,y,z,dx,dy,dz,r):
        a = atan2(dy,dx)
        base = [(x-u*sin(a),y+u*cos(a),z+v) if not dz else (x+u,y+v,z)
                for u,v in [(-r,-r),(r,-r),(r,r),(-r,r)]]
        piece('steel',base+[(x+dx,y+dy,z+dz)],['0123','014','124','234','304'])

    def link(x,y,z,a):
        pts = [(x+u*w*cos(a)-v*h*sin(a),y+v*h*cos(a)+u*w*sin(a),z+t)
               for w,h,t in [(1.99,1.33,-.47),(1.22,.60,-.47),(1.68,1.04,.50)]
               for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        faces = []
        for i in range(4):
            j = (i+1)%4
            for k,l in [(0,4),(4,8),(8,0)]:
                faces.append((k+i,k+j,l+j,l+i))
        piece('link',pts,faces)

    if kind == 'red':
        for s in [-1,1]:
            x = s*18.4
            box('oak',x,21.7,5.8,43.0,6)
            for j in [-1,0,1]:
                box('oak',x+j*2,44,1.7,2+(.8 if j==s else 0),5.8)
            beam(0,43,24*s,36.1,5,5+.08*s)
            beam(17*s,29,8*s,40,3.0,4)
            for y,h in [(3,6),(24,4.2),(38,6.6)]:
                box('iron',x,y,6.35,h,6.65)
                spike(x,y,3.32,0,0,1.45,1.19)
            for y in (9,16):
                spike(x,y,3,0,0,1.4,1.03)
            for y in (3,10,17,24):
                spike(s*21,y,0,s*5.2,0,0,1.46)
            for j in [4,11]:
                y=43-j*.2875
                spike(j*s,y,2.5,0,0,1.36,1.08)
                beam((j-1.5)*s,y-5,(j+1.1)*s,y+4,2.8,2.9)
                spike((j+1.1)*s,y+3.9,0,1.4*s,4.6,0,1.45)
        return b

    for s in (-1,1):
        x = 19*s
        box('stone',x,2.6,10.5,5.2,10.4)
        box('stone',x,24.5,10.8,4,10)
        if kind == 'gold':
            box('oak',x,13.8,7.8,17.6,7.5)
            # Cortes horizontais embutidos no capitel e na chave (face inferior em Y=41,28).
            slab('oak', [(s*u,v) for u,v in [(14.25,24.5),(18.6,24.5),
                                             (5.8,42),(1.45,42)]], 4.5)
        else:
            for j in range(3):
                box('post'+str(j+(3 if s==1 else 0)),x,8.1+j*5.78,8.1,5.74,8)
        if kind == 'purple':
            for y,a in [(10,s*.35),(19,-s*.4)]:
                for i in [-1,1]:
                    link(x+i*2.54*cos(a),y+i*2.54*sin(a),4.79,a)
                box('link',x,y,1.01,3.55,1.98,4.91,a+pi/2)
    for j in range(9):
        a = (j+.5)*pi/9
        radius = 24.7 if j==4 else 23.2
        slab('arch'+str(j),[(r*cos(a+t),26.5+r*sin(a+t)) for r,t in
            [(15,-.173),(radius,-.173),(radius,.173),(15,.173)]],10 if j==4 else 8)
    if kind=='purple':
        for j in [2,3.5,5.5,7]:
            a=j*pi/9
            for t in [16.6,21.7]:
                link(t*cos(a),26.5+t*sin(a),4.83,a)
            box('link',19.15*cos(a),26.5+19.15*sin(a),3.55,1,1.98,4.91,a)
            box('link',23.8*cos(a),26.5+23.8*sin(a),1.35,1.12,9.85,0,a)
    return b

if __name__ == '__main__':
    build_model().export_bbmodel(recipe_paths(__file__).model)
