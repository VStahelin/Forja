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
from pathlib import Path
import sys
sys.path.insert(0,str(recipe_paths(__file__).project))
from mr_lib.pinta2 import ruido
METAL=('steel','rim','spike','pot','iron','gold','coin')
def paint(rows,m,index):
    """Manchas orgânicas grandes no lugar do ruído de pixel; veio na madeira, ferrugem e gasto no metal."""
    p=np.asarray(rows.model_position,dtype=float)
    n=np.asarray(rows.normalized_position,dtype=float)
    base=np.array(list(bytes.fromhex(palette[m])),dtype=float)
    if m=='eye':return np.column_stack([np.tile(base,(len(p),1)),np.full(len(p),255)])
    esc=np.array([.34,.34,.34])
    if m in('oak','ivory','cuff'):esc=np.array([.9,.17,.9])
    if m=='oak' and np.ptp(p[:,0])>np.ptp(p[:,1]):esc=np.array([.17,.9,.9])
    v=.64*ruido(p*esc,1)+.36*ruido(p*esc*2.3+7,2)
    tom=np.select([v<.36,v<.5,v<.66],[-.17,-.06,.03],.13)
    if m=='skin' or m in('finger','chin','cheek','nose','brow'):tom=tom*.85-.1*(p[:,1]<4)
    if m in METAL:
        borda=np.minimum(n,1-n);borda=np.sort(borda,1)[:,1]
        tom=tom*.8+np.where((borda<.07)&(ruido(p*.6,5)>.42),.17,0)
    if m in('tunic','sleeve','cloth','flap'):
        tom=tom-.12*np.clip((24-p[:,1])/12,0,1)
    tom=tom+((index*7919)%7-3)*.012
    rgb=np.clip((1+tom[:,None])*base,0,255)
    if m in('steel','pot'):rgb[ruido(p*.42,9)>.74]=[116,82,61]
    return np.column_stack([rgb,np.full(len(p),255)])
if __name__=='__main__':
    p=recipe_paths(__file__)
    painter=TexturePainter.from_bbmodel(p.model)
    for e in painter.all_elements():
        mat,i=e.name.split('_')
        e.paint_surface_arrays(lambda rows:paint(rows,mat,int(i)))
    painter.save(p.texture,edge_dilation=1)



