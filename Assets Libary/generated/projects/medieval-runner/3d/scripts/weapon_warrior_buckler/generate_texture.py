from Tools.recipe_context import recipe_paths
from Tools.TexturePainter import TexturePainter
import numpy as np
palette=dict(rim='939591',iron='383c42',steel='676d72',rivet='b3aea0',oak='563722',grip='3f2a1a')
def paint(rows,m,index):
    x,y,z=np.floor(np.asarray(rows.model_position).T*2)/2
    nx,ny,nz=np.asarray(rows.model_normal).T
    t=.94+.09*np.cos(1.25*x+.6*y)+.055*np.sin(4*x-2*y)+.06*ny
    if m=='steel':
        t+=.13*np.sin(3*np.arctan2(y,x))-.17*(np.hypot(x,y)<2.36)
    rgb=np.array(list(bytes.fromhex(palette[m])))*np.round(t*12)[:,None]/12
    return np.column_stack([np.clip(rgb,0,255),np.full(len(x),255)])
if __name__=='__main__':
    p=recipe_paths(__file__)
    painter=TexturePainter.from_bbmodel(p.model)
    for e in painter.all_elements():
        mat,i=e.name.split('_')
        e.paint_surface_arrays(lambda rows:paint(rows,mat,int(i)))
    painter.save(p.texture,edge_dilation=1)



