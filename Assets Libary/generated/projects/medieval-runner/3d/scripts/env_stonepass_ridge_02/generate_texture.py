from Tools.recipe_context import recipe_paths
from Tools.TexturePainter import TexturePainter
from pathlib import Path
from PIL import Image
import numpy as np


def paint():
    paths = recipe_paths(__file__)
    name = paths.model.parent.name
    atlas = np.asarray(Image.open(Path(__file__).with_name("source.png")).convert("RGB"))
    density = 16 if "wall" in name or "ridge" in name else 20
    offset = int(name[-1])-1 if name[-1].isdigit() else 0

    def project(rows):
        x,y,z = np.asarray(rows.model_position).T*density/16
        nx,ny,nz = np.abs(np.asarray(rows.model_normal).T)
        u = np.where((nx>ny)&(nx>nz),z,x)
        v = np.where((ny>nx)&(ny>nz),z,-y)
        px = np.floor(u+offset*40).astype(int)%atlas.shape[1]
        py = np.floor(v+offset*24).astype(int)%atlas.shape[0]
        rgb = atlas[py,px].astype(float)
        if "ridge" in name:
            rgb *= np.clip(.76+y[:,None]*.002+ny[:,None]*.14,.6,1.12)
        return np.column_stack([rgb,np.full(len(x),255)])

    painter = TexturePainter.from_bbmodel(paths.model)
    for element in painter.all_elements():
        element.paint_surface_arrays(project)
    painter.save(paths.texture,edge_dilation=1)


if __name__ == '__main__':
    paint()

