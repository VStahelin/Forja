"""Ogro do Pedágio v2 (22/12/2026): o corpo do boss_toll_ogre com a tralha de cobrador.
16 unidades por metro, +Z para o jogador. Mesmas juntas e nomes, então ciclos e clava não mudam."""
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
        group=joint('Brow_'+('L' if s>0 else 'R'),'Head',s*2.3,57.2,4)      # rosto animado (godot/dados/rosto/ogro.tres)
        plate('brow',[(.08*s,55.54),(.31*s,57.86),(3.95*s,57.95),(4.04*s,56.86)],10.56,1.36)
        group='Head'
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
    # ---- v2: o cobrador e o que ele já cobrou
    def caixa(m, x, y, z, w, h, d, a=0):
        box(m, x, y, z, w, h, d, a)
    def corrente(m, pts, t=.8):
        for i, (x, y, z) in enumerate(pts):
            if i % 2: caixa(m, x, y, z, t*1.35, t*.62, t*.5, .5)
            else: caixa(m, x, y, z, t*.62, t*1.35, t*.86, .2)
    # Barriga e peitorais aparecendo pelo gibão aberto, umbigo e botões estourados.
    group = torso
    ring('skin', [(0,32.6,5.4,10.2,7.2),(0,36.2,6.5,12.4,8.0),(0,40.6,5.6,10.6,7.0)], .7)
    ring('tunic', [(-7.4,32.4,4.4,5.6,8.6),(-8.0,37.4,5.0,5.8,9.0),(-6.4,43.4,4.2,5.4,7.6)], .66)
    ring('tunic', [(7.4,32.4,4.4,5.6,8.6),(8.0,37.4,5.0,5.8,9.0),(6.4,43.4,4.2,5.4,7.6)], .66)
    caixa('mouth', 0, 35.3, 10.55, 1.0, 1.0, .5)
    for s,y in ((1,33.6),(-1,36.6),(1,39.6)):
        caixa('gold', s*4.9, y, 9.1, 1.1, 1.1, .7, .4)
    for y in (34.6, 37.6):
        strip('rope', -4.7, y+.6, 4.7, y-.5, 10.35, .62, .6)
    # Corcunda com o cofre do pedágio amarrado: arca, cintas, moedas vazando e placa de cobrança.
    ring('tunic', [(0,42,-6.4,15,6),(0,49,-7.2,16.2,7),(0,54.6,-5,10.6,6)], .66)
    ring('oak', [(0,34.2,-12.2,14.6,8.4),(0,44.0,-12.6,15.2,8.8)], .96)
    ring('oak', [(0,44.0,-12.6,15.4,9.0),(0,46.6,-12.6,14.0,7.4),(0,47.8,-12.6,10.6,4.6)], .94)
    for x in (-5.0, 5.0):
        ring('steel', [(x,33.9,-12.3,1.9,9.4),(x,44.2,-12.6,1.9,9.8),(x,47.0,-12.6,1.7,8.0),(x,48.2,-12.6,1.5,5.0)], .9)
    caixa('steel', 0, 43.4, -17.2, 3.6, 3.8, .9)
    caixa('mouth', 0, 43.0, -17.75, .8, 1.5, .4)
    for x,y,z,a in ((-2.8,48.6,-11.6,.3),(1.6,48.9,-12.8,-.5),(3.8,48.2,-11.0,.9),(-1.0,49.4,-12.4,.1)):
        plate('coin', [(x+1.5*cos(j*pi/4+a), y+.9*sin(j*pi/4+a)) for j in range(8)], z, .7)
    for s in (-1,1):
        strip('strap', s*6.6, 34.6, s*8.4, 53.4, -8.0, 1.7, 1.2)
        strip('strap', s*8.4, 53.6, s*7.2, 40.4, 7.9, 1.7, 1.0)
    strip('oak', -8.8, 38.0, -12.4, 65.4, -11.4, 1.7, 1.7)
    for i,(w,h) in enumerate(((12.6,2.9),(13.4,3.0),(12.2,2.9))):
        caixa('oak', -12.4+.3*i, 63.6-3.1*i, -10.4, w, h, 1.1, .12+.02*i)
    plate('coin', [(-12.2+2.5*cos(j*pi/4+.2), 60.6+2.5*sin(j*pi/4+.2)) for j in range(8)], -9.6, .8)
    caixa('gold', -12.2, 60.6, -9.1, .9, 2.9, .5, .12)
    # Trapézios e pelo de urso nos ombros, com tufos caídos.
    for i in range(7):
        a = (i-3)/3
        ring('cuff', [(a*10.6, 49.2-1.2*abs(a)-(i%2), 6.1-3.4*abs(a), 3.5, 2.0),(a*10.0, 53.6-1.4*abs(a), 4.9-3.0*abs(a), 4.2, 3.6),(a*8.6, 55.8-1.6*abs(a), 2.8-2.0*abs(a), 3.0, 3.2)], .7)
    # Colar de moedas furadas e dentes.
    for i in range(9):
        a = (i-4)/4
        x, y, z = a*6.6, 47.9-3.5*(1-a*a), 8.7-1.6*abs(a)
        if i%2: spike('ivory', x, y+.6, z, .55, .1, -2.3, .5)
        else: plate('coin', [(x+1.05*cos(j*pi/3), y+1.05*sin(j*pi/3)) for j in range(6)], z+.2, .5)
    # Cinturão de couro largo com fivela em forma de portão, chaves, caveira e lampião.
    group = pelvis
    ring('strap', [(0,28.2,0,20.6,15.4),(0,30.7,.3,20.8,16.0)], .7)
    caixa('steel', 0, 29.5, 8.8, 6.6, 5.0, 1.2)
    caixa('mouth', 0, 29.2, 9.45, 4.4, 3.2, .4)
    for x in (-1.4, 0, 1.4): caixa('steel', x, 29.2, 9.7, .55, 3.4, .5)
    corrente('rim', [(-8.6+1.0*i, 27.4-2.3*(1-((i-3)/3)**2), 8.0+.1*i) for i in range(7)], 1.0)
    ring('steel', [(-10.6,25.4,3.6,1.0,4.4),(-10.6,26.4,3.6,1.0,4.4)], .5)
    for i,(z,L) in enumerate(((2.17,5.73),(3.71,6.87),(5.33,5.09))):
        strip('rim' if i%2 else 'gold', -10.8, 25.4, -11.0-.2*i, 25.4-L, z, .7, .7)
        caixa('rim' if i%2 else 'gold', -11.0-.2*i, 25.87-L, z+.83, .73, 1.43, 1.53)
    ring('ivory', [(10.4,18.6,-3.2,2.4,2.6),(10.6,20.6,-3.2,3.6,3.8),(10.6,23.0,-3.4,3.4,3.8)], .68)
    for z in (-4.1,-2.3): caixa('mouth', 12.35, 21.0, z, .4, 1.0, .9)
    strip('rope', 10.4, 23.2, 9.8, 28.6, -3.2, .6, .6)
    ring('steel', [(-10.8,15.0,-3.4,3.4,3.4),(-10.8,15.8,-3.4,3.8,3.8)], .7)
    ring('coin', [(-10.8,16.0,-3.4,2.0,2.0),(-10.8,19.4,-3.4,2.0,2.0)], .7)
    for sx in (-1,1):
        for sz in (-1,1): caixa('steel', -10.8+sx*1.35, 17.8, -3.4+sz*1.35, .5, 4.0, .5)
    ring('steel', [(-10.8,19.7,-3.4,4.0,4.0),(-10.8,21.6,-3.4,1.6,1.6)], .7)
    strip('rope', -10.8, 21.6, -10.0, 28.4, -3.2, .5, .5)
    # Tiras de pano rasgado sob o gibão.
    for i in range(6):
        x = (i-2.5)*3.3
        strip('cloth', x, 21.2, x*1.06, 14.6-1.1*((i*5)%3), 7.3-.1*abs(i-2.5), 2.7, .8)
        strip('cloth', x, 21.2, x*1.06, 13.8-1.1*((i*7)%3), -7.2+.1*abs(i-2.5), 2.7, .8)
    for tag,s in (('L',1),('R',-1)):
        # Joelheiras de escudo achatado, dedos do pé furando a bota e ataduras.
        group = 'Knee_'+tag
        ring('steel', [(s*6.95,12.2,4.4,5.2,1.6),(s*6.95,14.6,4.8,6.2,2.2),(s*6.95,16.8,4.4,4.6,1.6)], .6)
        spike('spike', s*6.95, 14.6, 5.7, .9, 0, .3, 2.6)
        for y in (10.0, 11.2): ring('rope', [(s*6.8,y,.4,6.9,6.9),(s*6.8,y+.8,.4,7.0,7.0)], .7)
        group = 'Ankle_'+tag
        for i in range(3):
            ring('skin', [(s*7.66+(i-1)*2.3,.5,8.6-.5*abs(i-1),2.0,2.6),(s*7.66+(i-1)*2.3,2.2,8.4-.5*abs(i-1),1.9,2.4)], .66)
            caixa('ivory', s*7.66+(i-1)*2.3, 1.9, 9.8-.5*abs(i-1), 1.1, .7, .5)
        for y in (3.4, 6.2): ring('strap', [(s*6.75,y,.3,7.5,8.0),(s*6.75,y+1.1,.3,7.4,7.9)], .74)
        # Braçadeiras de ferro com argola e corrente partida; dedos e unhas.
        group = 'Elbow_'+tag
        ring('steel', [(s*17.2,27.4,.85,8.2,8.8),(s*16.8,31.4,.6,8.5,9.0)], .72)
        ring('rim', [(s*17.2,27.0,.85,8.6,9.2),(s*17.2,27.9,.85,8.6,9.2)], .72)
        for z in (-2.6, .8, 4.0): caixa('gold', s*21.2, 29.6, z, .7, 1.1, 1.1)
        corrente('rim', [(s*(21.4+.1*i), 27.0-1.25*i, .8) for i in range(4)], 1.1)
        group = 'Wrist_'+tag
        for i in range(4):
            z = -.9+1.75*i
            caixa('finger', s*18.6, 20.6, z, 2.3, 2.6, 1.5, s*.25)
            caixa('finger', s*16.7, 19.0, z, 2.4, 1.7, 1.45, s*-.2)
            caixa('ivory', s*15.5, 19.3, z, .5, .9, .9)
        # Tatuagem de contagem: riscos no antebraço da mão livre.
        group = 'Shoulder_'+tag
        if tag=='R':
            ring('cuff', [(-14.2,47.6,-.3,9.6,11.0),(-12.4,52.6,-.4,8.6,9.8),(-11.0,54.63,-.4,5.4,6.4)], .7)
            for i in range(5):
                strip('cuff', -17.4+.5*i, 48.4+.7*i, -18.6+.6*i, 43.6+.8*(i%2)+.6*i, -4.2+2.1*i, 2.0, 1.4)
            for z in (-3.0, 0, 3.0): spike('ivory', -14.6, 52.4, z, .95, -2.4, 3.2, 0)
    # Cabeça: orelhas rasgadas com argolas, verruga, barba trançada, elmo-panela com alça, colher e vela.
    group = 'Head'
    for s in (-1,1):
        plate('skin', [(4.4*s,56.4),(8.6*s,59.0),(9.6*s,58.4),(7.4*s,54.6),(4.6*s,52.6)], 5.3, 1.7)
        plate('ear', [(5.2*s,55.8),(8.2*s,57.9),(6.8*s,54.8)], 6.2, .3)
        ring('gold', [(s*7.6,53.0,5.4,1.9,.7),(s*7.6,53.7,5.4,1.9,.7)], .5)
        group = 'Brow_'+('L' if s>0 else 'R')
        plate('brow', [(.2*s,56.6),(.6*s,58.5),(4.6*s,59.2),(5.2*s,57.6)], 11.0, 1.7)
        group = 'Head'
    ring('nose', [(1.5,54.2,12.2,.9,.8),(1.5,55.0,12.1,.8,.7)], .6)
    for x,y in ((-2.7,53.0),(2.9,52.3)): caixa('chin', x, y, 11.3, .8, .7, .7, .5)
    ring('pot', [(0,57.0,4.98,12.5,12.2),(0,58.4,4.98,12.4,12.1)], .72)
    for s in (-1,1):
        caixa('steel', s*6.6, 60.6, 5.0, 1.4, 1.0, 3.6)
        ring('rim', [(s*7.7,59.0,5.0,.9,4.4),(s*7.7,60.0,5.0,.9,4.4)], .5)
    strip('rim', 3.2, 58.6, 5.2, 67.0, 8.9, .8, .7)
    ring('rim', [(5.3,66.6,8.9,1.4,1.0),(5.6,68.0,8.9,2.4,1.2),(5.8,69.4,8.9,1.6,1.0)], .6)
    ring('ivory', [(-1.6,63.8,4.6,2.6,2.6),(-1.6,66.8,4.6,2.2,2.2)], .66)
    ring('ivory', [(-1.6,63.6,4.6,4.0,3.8),(-1.6,64.3,4.6,3.2,3.0)], .6)
    spike('coin', -1.6, 66.9, 4.6, .5, .2, 2.4, 0)
    group = 'Jaw'
    for x,L in ((-2.4,5.0),(0,7.4),(2.4,5.0)):
        n = int(L/1.5)
        for i in range(n):
            t = 2.1-.28*i
            caixa('cuff', x+.28*(-1)**i, 47.8-1.5*i, 11.2+.12*i, t, 1.75, t*.8, .4*(-1)**i)
        caixa('gold', x, 47.9-1.5*n, 11.3, 1.2, .9, 1.2)
    for s in (-1,1):
        spike('ivory', 3.9*s, 50.0, 10.6, .95, .9*s, 4.0, .5)
    caixa('gold', 3.95, 51.6, 10.9, 1.7, .7, 1.7)
    # Pálpebra: fica escondida atrás da sobrancelha e desce sobre o olho.
    for tag,s in (('L',1),('R',-1)):
        group = joint('Lid_'+tag, 'Head', s*2.2, 56.2, 4)
        plate('skin', [(.75*s,55.75),(.6*s,57.6),(3.9*s,58.0),(3.9*s,56.3)], 11.15, .9)
    return b
if __name__=='__main__':
    build_model().export_bbmodel(recipe_paths(__file__).model)

