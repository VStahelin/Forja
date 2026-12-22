"""Receita da textura: penumbra_lib/big_props.py (pixel art 128 px/m, paleta v2)."""
from pathlib import Path
import sys

for root in Path(__file__).resolve().parents:
    if (root / 'Tools' / '__init__.py').is_file():
        sys.path.insert(0, str(root))
        break

from Tools.recipe_context import recipe_paths
from Tools.TexturePainter import TexturePainter


if __name__ == '__main__':
    paths = recipe_paths(__file__)
    sys.path.insert(0, str(paths.project))
    import numpy as np
    from PIL import Image
    source = Path(__file__).resolve().parents
    forge = next(parent for parent in source if (parent / 'noct-asset-forge-v2.5').is_dir())
    textures = forge / 'noct-asset-forge-v2.5/projects/penumbra/assets/env/library'
    types = {'wood':'edge','brass':'gold','bone':'paper','iron':'iron','dark':'blue'}
    painter = TexturePainter.from_bbmodel(paths.model)
    for part in painter.all_elements():
        tile = np.asarray(Image.open(textures / (types[part.name.split('_')[0]] + '.png')).convert('RGBA'))
        def sample(rows):
            pos = np.floor(np.asarray(rows.model_position)*8).astype(int)
            axis = np.argmax(np.abs(rows.model_normal),axis=1)
            u = np.where(axis==0,pos[:,2],pos[:,0])
            v = np.where(axis==1,pos[:,2],pos[:,1])
            return tile[v%256,u%256]
        part.paint_surface_arrays(sample)
    painter.save(paths.texture, edge_dilation=1)

