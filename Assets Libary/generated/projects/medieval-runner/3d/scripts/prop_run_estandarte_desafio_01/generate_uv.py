"""UV do estandarte do desafio: 64 px/m, 256 no pano e no escudo, panos desdobrados numa grade só e a chama no atlas `glow`."""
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
    from mr_lib.estandarte_desafio import faces_finas
    uv = UVBuilder(paths.model, uv_scale=4, island_padding=1, packer="maxrects", max_size=1024, require_integer_uvs=False).clear()
    uv.rule(element='pano_*', layout='charts', density=16)
    for face in faces_finas():
        uv.rule(element='corpo_*', face=face, density=16)
    uv.rule(element='fire_*', texture='glow')
    uv.save(verbose=True)
