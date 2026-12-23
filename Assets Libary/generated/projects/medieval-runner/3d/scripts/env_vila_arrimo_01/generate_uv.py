"""UV: mr_lib/muralha_uv.py (pedra em atlas cheios de 512, ferro e carvalho a 32 px/m, chama à parte)."""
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
    from mr_lib.muralha_uv import run
    run(paths.model)
