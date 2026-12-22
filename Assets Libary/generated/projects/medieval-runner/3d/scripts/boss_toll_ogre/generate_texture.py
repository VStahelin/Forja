"""24 texels/m on the large forms, 32 on the face, rope, coins and weapon. Material masks in the character's rest coordinates."""
from Tools.recipe_context import recipe_paths
from Tools.TexturePainter import TexturePainter
import numpy as np
palette=dict(tunic='5e4433',sleeve='634938',cloth='412e24',flap='54392b',strap='473126',
    skin='716d39',brow='867d49',finger='635f32',nose='817945',neck='615827',cheek='776f3a',
    ear='645831',chin='746e3e',mouth='351f18',socket='3c241a',ivory='c7b795',eye='ff2219',
    leather='714529',pouch='92603b',boot='573620',cuff='815236',rope='947050',
    coin='efae23',gold='c59344',steel='696e70',spike='9b9b9d',rim='8f908c',pot='707475',
    oak='85532f',iron='52525c')
def paint(rows,m,index):
    x,y,z=np.asarray(rows.model_position).T
    nx,ny,nz=np.asarray(rows.model_normal).T
    broad=m in ('tunic','sleeve','cloth','flap','boot','cuff','leather','pouch','pot') or (m=='skin' and np.max(y)<46)
    step=1.5 if broad else 2.0
    a,b,c=np.floor(np.asarray(rows.model_position).T*step)
    x,y,z=(a+.5)/step,(b+.5)/step,(c+.5)/step
    u=np.floor(np.where(abs(nx)>abs(nz),z,x)*2)
    v=np.floor(np.where(abs(ny)>.71,z,y)*2)
    grain=np.sin(u*9.79+v*7.36+index)
    patch=np.sin(u*.39+np.sin(v*.65))+.88*np.cos(v*.49-u*.23)+.36*grain
    noise=np.mod(np.sin(a*37.9+b*19.4+c*83.1)*45726,1)
    tonal=(np.floor(noise*4)-1.5)*.084
    tone=.98+.051*patch+.09*ny+.036*nx+.027*np.sin(index*42)+tonal
    if m in ('pot','steel','rim','spike'):
        tone+=.075*np.cos(a)+.08*(b%6==1)
    if m=='tunic':
        tone-=.18*(abs(y-32)<1.25)+.13*((abs(x+.77*(y-38))<1.42)&(z>4.8))
    if m in ('sleeve','flap','tunic','cloth'):
        tone+=.074*np.sin(a*.86+b*.19)-.13*(abs(y-38)<.73)
        tone-=.16*((y<21)&(m=='flap'))
    if m=='skin':
        tone-=.17*((y<12.4)|((y>16.8)&(y<20.1))|((y>26)&(y<29)))
    base=np.array(list(bytes.fromhex(palette[m])))
    if m in ('sleeve','tunic','flap','cloth','boot','cuff','leather','pouch','strap'):
        tone+=.04*np.cos(u*.45+v*.11)
        tone+=.12*(patch>1.44)
        if m in ['sleeve','flap']:
            tone+=.26*np.clip((30.72-y if m=='sleeve' else 22.76-y)+patch,0,2)*.5
        if m=='tunic':
            tone-=.21*(y>47)*(z>5)
            for cx,cy,r in [(-6.19,37.39,1.6),(5.77,43.71,1.86)]:
                dx,dy=u/2-cx,v/2-cy
                d=np.hypot(dx,dy)
                stitch=np.cos(12*np.arctan2(dy,dx))
                tone=np.where((d<r+.21*grain)&(nz>.45),1.25+.045*patch,tone)
                tone=np.where((abs(d-r)<.47)&(stitch>.24)&(nz>.45),.58,tone)
    if m in ('steel','pot','spike','rim'):
        tone+=.15*np.cos(u*.31+index)*np.sin(v*.16)+.13*ny
        tone+=.15*(patch>1.44)
    if m=='rope':
        tone+=.22*np.sin(1.17*u+v*1.5)
    if m=='oak':
        tone+=.13*np.sin(x*5+y*3+z*.22)+.04*grain
    if m=='coin':tone+=.16*grain
    if m=='eye':tone=np.ones(len(u))
    if m=='skin':
        tone*=np.where((y>46)&(y<52),.64,1.)
    if m=='strap':
        tone*=np.where((abs(x+.765*(y-38)-.17)<.66)&(z>7.5),1.43,.85)
    if m=='rope':
        tone*=np.where((y>31.29)&(y<32.11),1.03,.7)
    if m=='flap':
        tone*=np.where(y<30,1,.68)
    if m=='boot':
        tone*=np.where(y<.74,.55,1.)
    if m=='rim':
        tone*=np.where(ny<-.35,.46,.88)
    # Cool green-grey underpaint in shadow, ochre on worn sun-facing ridges.
    if broad or m in ('steel','spike','rim'):
        cool=np.array([-6,0,6])
        warm=np.array([6,2,-3])
        base=base+np.where((tone<.88)[:,None],cool,np.where((tone>1.1)[:,None],warm,0))
    rgb=base*np.round(np.clip(tone,.42,1.5)*16)[:,None]/16
    if m in ('pot','steel'):
        rgb[(patch<-1.51)&(np.sin(v*.61)<.3)]=[116,82,61]
    return np.column_stack([np.clip(rgb,0,255),np.full(len(x),255)])
if __name__=='__main__':
    p=recipe_paths(__file__)
    painter=TexturePainter.from_bbmodel(p.model)
    for e in painter.all_elements():
        mat,i=e.name.split('_')
        e.paint_surface_arrays(lambda rows:paint(rows,mat,int(i)))
    painter.save(p.texture,edge_dilation=1)



