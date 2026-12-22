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
    from penumbra_lib.big_props import paint_big_prop

    painter = TexturePainter.from_bbmodel(paths.model)
    paint_big_prop(painter, paths.model.parent.name)
    painter.save(paths.texture, edge_dilation=1)
