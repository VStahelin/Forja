"""Pintura: mr_lib/aldeoes_pinta.py (paleta e manchas no método do herói)."""
from pathlib import Path
import sys

for _root in Path(__file__).resolve().parents:
    if (_root / 'Tools' / '__init__.py').is_file():
        sys.path.insert(0, str(_root))
        break

from Tools.recipe_context import recipe_paths

if __name__ == '__main__':
    paths = recipe_paths(__file__)
    sys.path.insert(0, str(paths.project))
    import mr_lib.carroca_guerra  # registra as cores próprias na paleta
    from mr_lib.pinta2 import paint
    paint(paths.model, paths.texture)
