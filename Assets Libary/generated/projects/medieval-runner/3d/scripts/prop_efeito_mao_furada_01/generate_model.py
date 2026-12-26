"""Receita do modelo: mr_lib/aldeoes.py (aldeões da Vila do Portão, no método do herói)."""
from pathlib import Path
import sys

for _root in Path(__file__).resolve().parents:
    if (_root / 'Tools' / '__init__.py').is_file():
        sys.path.insert(0, str(_root))
        break

from Tools.recipe_context import recipe_paths

ASSET_BUILD_GEOMETRY = 'recipe'


def build_model():
    paths = recipe_paths(__file__)
    sys.path.insert(0, str(paths.project))
    from mr_lib.efeitos3d import build
    return build(paths.model.parent.name)


if __name__ == '__main__':
    build_model().export_bbmodel(recipe_paths(__file__).model)
    print('[model] ok')
