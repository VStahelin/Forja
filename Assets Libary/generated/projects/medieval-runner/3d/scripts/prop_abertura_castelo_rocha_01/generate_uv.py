"""UV do castelo: 1 px por unidade (4 px/m na cena, visto a 100 m ou mais), brilho (glow) separado para virar emissivo."""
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
    uv = UVBuilder(recipe_paths(__file__).model, uv_scale=1, island_padding=1, packer="maxrects", max_size=2048,
                   require_integer_uvs=False).clear()
    uv.rule(element='miolo_*', layout='flat', per='rule')      # fica escondido
    uv.save(verbose=True)
