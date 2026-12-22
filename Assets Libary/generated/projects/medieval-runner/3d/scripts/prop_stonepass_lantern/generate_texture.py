from Tools.recipe_context import recipe_paths
from Tools.TexturePainter import TexturePainter
import numpy as np


def sample(rows, material):
    x,y,z=np.asarray(rows.model_position).T
    if material in ('wood','brace','timber'):
        u={'wood':x,'timber':y,'brace':.826*x-.566*y}[material]
        v=x if material=='timber' else y
        stripe=np.floor(2*(u+z))
        tone=1+.16*np.sin(4.2*stripe)+.08*np.sin(1.7*stripe+np.floor(v*.6))+.04*np.cos(np.floor(v*2))
        tone*=np.clip(.52+y*.043,.55,1)
        color=np.array([102,68,43])
    else:
        color=np.array([64,57,49]) if material!='coal' else np.array([94,52,23])
        tone=1+.12*np.sin(np.floor(2*x)*51+np.floor(2*y)*7+np.floor(2*z)*23)
    return np.column_stack([tone[:,None]*color,np.full(len(x),255)])


if __name__=='__main__':
    paths=recipe_paths(__file__)
    p=TexturePainter.from_bbmodel(paths.model)
    for e in p.all_elements():
        e.paint_surface_arrays(lambda rows,m=e.name.split('_')[0]:sample(rows,m))
    p.save(paths.texture,edge_dilation=1)

