"""Paleta independente para o guerreiro de placas."""
from Tools.recipe_context import recipe_paths
from Tools.TexturePainter import TexturePainter
import numpy as np

palette = dict(steel="858987", iron="535960", dark="312921", hide="60422d",
               brass="af8557", cloth="403228", cape="45362a", bone="c2b398",
               glove="865436", wood="89552c", coal="f6993f")


def paint(rows, name):
    mat = name.split('_')[0]
    base = np.array(list(bytes.fromhex(palette[mat])))
    x,y,z = np.asarray(rows.model_position).T
    a,b,c = np.floor(2*np.asarray(rows.model_position).T)
    noise = np.mod(np.sin(a*37.9+b*19.4+c*83.1)*45726,1)
    tone = (np.floor(noise*4)-1.5)*.098
    if mat in ('steel','iron'):
        tone += .09*np.cos(a) + .1*(b%6==1)
    if mat == 'cape':
        tone += .11*np.sin(a*1.64)-.17*(y<10)-.21*(abs(y-18-.43*abs(x))<.6)
    if name == 'dark_visor':
        tone -= .55
    return np.column_stack([np.clip((1+tone[:,None])*base,0,255),np.full(len(x),255)])


if __name__ == '__main__':
    paths = recipe_paths(__file__)
    p = TexturePainter.from_bbmodel(paths.model)
    for e in p.all_elements():
        e.paint_surface_arrays(lambda rows, name=e.name: paint(rows,name))
    p.save(paths.texture, edge_dilation=1)

