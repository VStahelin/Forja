"""UV do portal maldito: 64 px/m, 128 nos ossos, e o que brilha no atlas `glow`."""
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
    from mr_lib.portal_maldito import faces_finas
    uv = UVBuilder(paths.model, uv_scale=4, island_padding=1, packer="shelf", max_size=2048, require_integer_uvs=False).clear()
    for face in faces_finas():
        uv.rule(element='corpo_*', face=face, density=8)
    uv.rule(element='magia_*', texture='glow')
    uv.save(verbose=True)
