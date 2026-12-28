"""UV dos hamsters v2: 64 px/m, porque o bicho tem meio metro e o pelo some a 32 px/m."""
import json
from pathlib import Path
import sys

for _root in Path(__file__).resolve().parents:
    if (_root / 'Tools' / '__init__.py').is_file():
        sys.path.insert(0, str(_root))
        break

from Tools.recipe_context import recipe_paths
from Tools.uv_builder import UVBuilder

if __name__ == '__main__':
    uv = UVBuilder(recipe_paths(__file__).model, uv_scale=4, island_padding=1, packer="maxrects", max_size=512,
                   require_integer_uvs=False).clear()
    uv.save(verbose=True)
