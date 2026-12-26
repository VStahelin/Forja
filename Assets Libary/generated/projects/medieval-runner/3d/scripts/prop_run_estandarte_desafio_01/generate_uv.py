"""UV do estandarte do desafio: 64 px/m, panos desdobrados numa grade só e a chama no atlas `glow`."""
from pathlib import Path
import sys

for _root in Path(__file__).resolve().parents:
    if (_root / 'Tools' / '__init__.py').is_file():
        sys.path.insert(0, str(_root))
        break

from Tools.recipe_context import recipe_paths
from Tools.uv_builder import UVBuilder

if __name__ == '__main__':
    uv = UVBuilder(recipe_paths(__file__).model, uv_scale=4, island_padding=1, packer="maxrects", max_size=1024, require_integer_uvs=False).clear()
    uv.rule(element='pano_*', layout='charts')
    uv.rule(element='fire_*', texture='glow')
    uv.save(verbose=True)
