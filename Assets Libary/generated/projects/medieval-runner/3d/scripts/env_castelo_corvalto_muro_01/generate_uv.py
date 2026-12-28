"""UV: mr_lib/castelo_corvalto.py."""
from pathlib import Path
import sys

for _root in Path(__file__).resolve().parents:
    if (_root / 'Tools' / '__init__.py').is_file():
        sys.path.insert(0, str(_root))
        break

from Tools.recipe_context import recipe_paths

if __name__ == '__main__':
    p = recipe_paths(__file__)
    sys.path.insert(0, str(p.project))
    from mr_lib.castelo_corvalto import uv
    uv(p.model)
