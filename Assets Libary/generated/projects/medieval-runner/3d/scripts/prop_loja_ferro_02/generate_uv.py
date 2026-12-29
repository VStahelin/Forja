"""UV a 128 px/m; a fita sai numa grade só."""
from pathlib import Path
import sys

for _root in Path(__file__).resolve().parents:
    if (_root / 'Tools' / '__init__.py').is_file():
        sys.path.insert(0, str(_root))
        break

from Tools.recipe_context import recipe_paths
from Tools.uv_builder import UVBuilder

if __name__ == '__main__':
    paths = recipe_paths(__file__)
    sys.path.insert(0, str(paths.project))
    from mr_lib.icones_moeda import DENSIDADE
    UVBuilder(paths.model, uv_scale=DENSIDADE, island_padding=1, packer="maxrects", max_size=1024, require_integer_uvs=False).clear().save(verbose=True)
