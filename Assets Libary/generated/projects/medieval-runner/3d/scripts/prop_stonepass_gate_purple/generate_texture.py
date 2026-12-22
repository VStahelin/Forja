from Tools.recipe_context import recipe_paths
from Tools.TexturePainter import TexturePainter
import numpy as np

paths = recipe_paths(__file__)
kind = paths.model.parent.name.split('_')[-1]
# Angular carvings in local stone coordinates.

patterns = [
'0363 306336','063063','03033360 3363','0315306303','0330633603 3633','00063660',
'06336330 0333','3600303363','0330633603 3656 3616','06003363','0330633603 3616',
'003360 0336','063063 033663','033063 3663','003366 3036']
def rune(u,v,idx):
    ink = np.zeros(len(u),bool)
    for stroke in patterns[idx].split():
        coords = [(int(a)-3,int(b)-3) for a,b in zip(stroke[::2],stroke[1::2])]
        for (a,b),(c,d) in zip(coords,coords[1:]):
            dx,dy=c-a,d-b
            t=np.clip(((u-a)*dx+(v-b)*dy)/max(1,dx*dx+dy*dy),0,1)
            ink |= (u-a-dx*t)**2+(v-b-dy*t)**2 < .23
    return ink

def shade(rows, part, seed):
    x,y,z=np.asarray(rows.model_position).T
    nx,ny,nz=np.abs(np.asarray(rows.model_normal).T)
    u,v=np.floor(np.where(nx>nz,z,x)*2),np.floor(np.where(ny>.8,z,y)*2)
    grain=np.sin(u*3.4+v*.73+seed)
    cloud=np.sin(u*.42+v*.22+np.sin(v*.67))+np.cos(v*.56-u*.11)+.45*grain
    tone=1+.055*cloud+.09*ny+.04*np.sin(seed*7)
    ink=np.zeros(len(x),bool)
    if part=='oak':
        base=[122,79,46]
        if np.ptp(x)>10:
            u,v=np.floor((y+.29*abs(x))*2),np.floor(x*2)
        w=u+.54*np.sin(v*.21+u*.6)
        tone+=.135*np.cos(w*1.4)+.078*np.sin(w*.63+v*.08)-.15*(np.cos(w*2.9+v*.13)>.81)
        tone*=np.clip(.62+y*.043,.64,1)
    elif part in ['link','iron','steel']:
        base={'link':[119,94,134],'iron':[85,82,86],'steel':[144,126,115]}[part]
        tone+=.16*ny-.11*nx+.14*np.sin(seed*.6)
    else:
        base={'gold':[151,141,119],'blue':[102,138,148],'purple':[82,72,90]}[kind]
        if part.startswith('arch'):
            i=int(part[4:])
            a=(i+.5)*np.pi/9
            r=x*np.cos(a)+(y-26.5)*np.sin(a)
            half=4.85 if i==4 else 4.1
            du=(x*np.sin(a)-(y-26.5)*np.cos(a))/(r*.175+.01)
            dv=(r-14.78)/half-1
            idx=6+i
        else:
            du=(abs(x)-19)/(4.05 if part!='stone' else 5.3)
            if part.startswith('post'):
                idx=int(part[4:])
                dv=(y-8.1-5.78*(idx%3))/2.87
            else:
                idx=0
                dv=np.where(y<10,(y-2.6)/2.6,(y-24.5)/2)
        edge=np.maximum(abs(du),abs(dv))+.033*cloud
        tone-=.25*(edge>.88)+.13*(edge>.97)
        tone+=.14*((edge>.70)&(edge<.86)&(cloud>-.4))
        tone+=.07*np.sin(u*.19+v*.18)
        if kind=='purple':
            tone-=.42*(abs(du+.17*np.floor(dv*3)+.1*grain+.4*np.sin(seed))<.10)
        if kind=='blue' and part!='stone':
            ink=rune(du*5.15,dv*4.85,idx)&(nz>.8)
            for ax,ay,angle in [(19,10,.35),(19,19,-.4)]:
                shadow=np.abs(y-ay-(abs(x)-ax)*angle)
                tone*=np.where(shadow<1.72,.5,1)
            angle=np.arctan2(y-26.5,abs(x))
            if part.startswith('arch'):
                tone*=np.where(np.minimum(abs(angle-2*np.pi/9),abs(angle-3.5*np.pi/9))<.085,.45,1)
    rgb=np.clip((np.round(tone*14)/14)[:,None]*base,0,255)
    rgb[ink]=[74,239,255]
    return np.column_stack([rgb,np.full(len(x),255)])

if __name__=='__main__':
    p=TexturePainter.from_bbmodel(paths.model)
    for e in p.all_elements():
        mat,num=e.name.split('_')
        e.paint_surface_arrays(lambda rows:shade(rows,mat,int(num)))
    p.save(paths.texture,edge_dilation=1)


