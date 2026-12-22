"""Toll Ogre • 16 units per metre. +Z faces the player."""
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
    def spike(m,x,y,z,r,dx,dy,dz):
        import numpy as np
        a=np.array([dx,dy,dz],float)
        u=np.cross(a,[0,0,1] if abs(dz)<abs(dx)+abs(dy) else [0,1,0])
        u*=r/np.linalg.norm(u)
        v=np.cross(a,u)/np.linalg.norm(a)
        c=np.array([x,y,z])
        mesh(m,[c+u+v,c-u+v,c-u-v,c+u-v,c+a],[(0,1,2,3),(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
    if aid.startswith('weapon'):
        shell('oak',[[(u*w,v*w,z) for u,v in [(-.68,1),(.68,1),(1,.68),(1,-.68),(.68,-1),(-.68,-1),(-1,-.68),(-1,.68)]]
            for z,w in [(-8.7,1.43),(6,1.14),(20,2.33),(26.4,2.36)]])
        box('steel',0,0,22,6.8,6.8,6)
        box('rim',0,0,19.1,7.08,7.08,.55)
        box('rim',0,0,24.87,7.08,7.08,.56)
        for s in (-1,1):
            spike('spike',s*3.36,0,22,1.53,3.1*s,0,0)
            spike('spike',0,s*3.36,22,1.53,0,3.1*s,0)
        return b

    pelvis=joint('Pelvis','root',0,26,0)
    torso=joint('Body',pelvis,0,32,0)
    group=torso
    ring('tunic',[(0,30.8,.3,17.6,13),(0,35.6,.83,21.3,15.4),(0,39.9,.4,19.5,13.8),
        (0,49.8,-.3,23.2,14.7),(0,53.9,-.46,14,10.8),(0,55.4,-.5,8.4,8)])
    ring('skin',[(0,46.9,4,6.3,6.4),(0,52,3,10.2,9.6),(0,56,2,9.8,9)])
    plate('neck',[(-3.8,49),(0,41.9),(3.8,49)],7.1,.66)
    strip('strap',-7.8,52.07,-5.38,45.2,6.55,1.86,1.7)
    strip('strap',-5.65,45.63,5.94,30.55,7.28,1.84,2.46)
    strip('strap',-7.9,52.3,-5.3,45.35,6.02,1.88,1.22)
    box('strap',-7.86,51.8,1.65,2,1.58,9.89,.32)
    group=pelvis
    ring('cloth',[(0,19.5,0,22,14.6),(0,29,0,19.7,13.4),(0,32,0,17.55,12.55)])
    for s in (-1,1):
        plate('flap',[(s*x,y) for x,y in [(8.55,20.21),(7.59,18.61),(2.28,17.56),(.42,31.5),(9,31),(11.9,19.8),(9.5,19.05)]],6.99,.91)
    ring('rope',[(0,31.03,0,19.33,15.1),(0,32.3,0,19.6,15.33)])
    for s in [-1,1]:
        strip('rope',0,31.4,s*2.54,25.43+s*.33,8.23+s*.034,1.14,.94)
    ring('rope',[(0,30.1,8,1.6,1.4),(0,31.56,8,3.26,2.2),(0,32.58,8,1.85,1.59)])
    group=joint('Purse',pelvis,7.94,32.6,7.8)
    ring('leather',[(8.76,24.3,7.9,6.24,3.2),(8.44,25.23,7.95,8.13,4.38),(8.15,32.24,7.85,6.86,4.15)])
    plate('pouch',[(4.57,32.16),(11.65,32.85),(12.09,29.36),(8.49,27.9),(5.25,28.67)],10.14,.75)
    box('gold',9.47,28.06,10.72,1.12,1.86,.48,.16)
    for x,y,z in [(7,32.53,8.76),(9.26,32.33,8.47),(8.15,32.86,7.71)]:
        plate('coin',[(x+1.33*cos(j*pi/4+.14),y+1.23*sin(j*pi/4+.14)) for j in range(8)],z,.49)
    for tag,s in [('L',1),('R',-1)]:
        group=joint('Hip_'+tag,pelvis,6.24*s,25,0)
        ring('skin',[(s*6.9,14,1,6.46,6.3),(6.1*s,24,0,7.8,7.36)])
        group=joint('Knee_'+tag,group,6.9*s,15,1)
        ring('skin',[(6.69*s,9,0,6.1,6),(6.95*s,14.35,1.2,6.64,6.7),(6.9*s,16.87,1,6.25,6.44)])
        group=joint('Ankle_'+tag,group,6.74*s,4,0)
        ring('boot',[(s*6.75,1.29,0,6.83,6.32),(s*6.75,10,0,7.1,7.3)],.77)
        ring('cuff',[(s*6.75,7.97,0,8.01,7.88),(s*6.75,11,0,8.36,8.21)],.68)
        ring('boot',[(s*7.66,0,2.36,8.07,12.02),(s*7.66,2.65,2.36,7.91,11.76),(s*6.79,5,.3,6.86,7.28)],.78)
        group=joint('Shoulder_'+tag,torso,s*11.29,49.57,-.22)
        ring('sleeve',[(s*15.36,37.39,.11,7.16,7.76),(s*12.5,48.93,-.24,8.91,10.76),(s*10.49,52.9,-.47,6.99,7.75)])
        if tag=='L':
            plate('rim',[(6.91,47.74),(8.17,56.94),(14.83,54.21),(18.7,47.18),(12.83,44.38)],.26,11.82)
            plate('steel',[(8.26,48.51),(9.23,56.14),(14.48,53.71),(17.85,47.94),(12.96,45.64)],.31,12.4)
            spike('spike',12.35,54.17,0,1.52,1.25,3.46,0)
            spike('spike',15.53,51.23,0,1.56,3.04,2.13,0)
            spike('spike',12.66,50.15,6.41,1.32,1,1.03,2.77)
            spike('spike',12.66,50.15,-5.8,1.3,1,1,-2.6)
        group=joint('Elbow_'+tag,group,s*15.38,38.24,.18)
        ring('sleeve',[(s*17.16,27.38,.85,7.3,7.88),(s*15.97,37.76,.23,7.76,8.21),(s*15.01,40.13,0,6.73,7.17)])
        group=joint('Wrist_'+tag,group,s*17.08,28.22,.88)
        ring('skin',[(s*17.21,22.45,1.51,6.15,6.49),(s*17,26.01,1.33,5.9,6.43),(s*17,29.36,.84,4.83,4.82)])
        plate('skin',[(s*x,y) for x,y in [(15.37,22.54),(16.91,24.5),(14.51,25.61),(13.04,23.11),(13.35,21.01),(14.69,20.58)]],3.92,2.75)
        plate('finger',[(s*x,y) for x,y in [(17.14,21.48),(17.42,24.38),(20.16,23.48),(19.52,20.1),(16.83,18.69),(15.55,19.76)]],1.83,5.09)
        joint('Grip_'+tag,group,s*16.44,21.97,1.77)
    group=joint('Head',torso,0,52.47,4.78)
    ring('skin',[(0,49,5.62,8.85,8.75),(0,55,5.55,9.93,9.52),(0,59.41,5.13,9.14,8.95)],.72)
    for s in (-1,1):
        plate('skin',[(4*s,55.62),(6.99*s,57.18),(5.58*s,53.61),(4.04*s,52.84)],5.92,2.1)
        plate('ear',[(4.75*s,55.38),(6.52*s,56.56),(5.3*s,54.17)],7.03,.24)
        plate('cheek',[(.98*s,54.16),(4.4*s,55.45),(4.77*s,54.04),(3.9*s,51.56),(2.13*s,52.54)],9.97,1.72)
        plate('socket',[(.41*s,55.57),(3.75*s,56.83),(4.04*s,55.46),(3.23*s,54.43),(1.04*s,54.28)],10.26,1.61)
        plate('brow',[(.08*s,55.54),(.31*s,57.86),(3.95*s,57.95),(4.04*s,56.86)],10.56,1.36)
    ring('nose',[(0,52.91,11.07,1.72,1.84),(0,53.56,11.25,3.07,2.82),(0,55.72,10.7,1.21,1.6)])
    box('mouth',0,50.55,10.41,7.71,1.02,1.21)
    for tag,s in [('L',1),('R',-1)]:
        group=joint('Eye_'+tag,'Head',s*2.12,55.24,11.11)
        box('eye',2.17*s,55.22,11.16,1.29,.63,.33,.14*s)
    group='Head'
    for s in (-1,1):
        box('mouth',s*.74,53.46,12.55,.67,.26,.21,s*.24)
    group=joint('Jaw','Head',0,50.8,6.17)
    ring('chin',[(0,46.96,7.71,5.26,6),(0,49.72,7.72,9.4,8.51),(0,50.57,7.67,8.37,7.72)])
    for s in (-1,1):
        spike('ivory',2.98*s,50.16,11.04,.7,.06*s,2.77,-.1)
        spike('ivory',1.95*s,50.32,11.15,.38,-.17*s,.86,0)
    group='Head'
    ring('pot',[(0,57.58,4.98,10.66,10.19),(-.21,62.91,4.86,9.17,8.95),(-.27,64,4.86,6.66,6.53)])
    ring('rim',[(0,57.29,4.98,11.62,11.42),(0,58.23,4.98,11.37,11.26)])
    for z in (3.12,6.94):
        box('steel',5.73,59.04,z,2,.77,.89)
    box('rim',6.95,59.06,5.03,.83,.91,4.86)
    plate('iron',[(2.52,60.71),(3.04,61.52),(3.71,60.42),(3.09,59.78)],9.64,.33)
    return b
if __name__=='__main__':
    build_model().export_bbmodel(recipe_paths(__file__).model)

