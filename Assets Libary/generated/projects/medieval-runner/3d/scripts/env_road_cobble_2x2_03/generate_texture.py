"""Receita da textura: mr_lib/paint.py (pixel art 32 px/m, paleta do perfil medieval-runner)."""
from pathlib import Path
import sys

for _root in Path(__file__).resolve().parents:
    if (_root / 'Tools' / '__init__.py').is_file():
        sys.path.insert(0, str(_root))
        break

from Tools.recipe_context import recipe_paths
from Tools.TexturePainter import TexturePainter


if __name__ == '__main__':
    paths = recipe_paths(__file__)
    sys.path.insert(0, str(paths.project))
    from mr_lib.paint import paint_model

    painter = TexturePainter.from_bbmodel(paths.model)
    paint_model(painter, paths.model.parent.name)
    painter.save(paths.texture, edge_dilation=1)
