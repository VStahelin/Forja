"""Receita do modelo: penumbra_lib/big_props.py (props grandes, lote 01)."""
from pathlib import Path
import sys

for root in Path(__file__).resolve().parents:
    if (root / 'Tools' / '__init__.py').is_file():
        sys.path.insert(0, str(root))
        break

from Tools.recipe_context import recipe_paths

ASSET_BUILD_GEOMETRY = 'recipe'


def build_model():
    paths = recipe_paths(__file__)
    sys.path.insert(0, str(paths.project))
    from penumbra_lib.big_props import build_big_prop

    return build_big_prop(paths.model.parent.name)


if __name__ == '__main__':
    build_model().export_bbmodel(recipe_paths(__file__).model)
