"""UV dos aldeões: 32 px/m como o herói, um atlas, brilho (glow) separado para virar emissivo."""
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
    uv = UVBuilder(recipe_paths(__file__).model, uv_scale=2, island_padding=1, packer="maxrects", max_size=512,
                   require_integer_uvs=False).clear()
    # Peças pequenas do rosto: com 2 px por unidade a face tem menos de um pixel e pega a cor da vizinha na compressão.
    for osso in ('Brow_*', 'Lid_*', 'Eye_*', 'Cheek_*', 'Mouth_*'):
        uv.rule(parent=osso, density=8)
    for bloco in ('pena_279', 'pena_284', 'dark_290', 'pena_291', 'skin_292', 'dark_293'):
        uv.rule(element=bloco + '*', density=8)
    uv.save(verbose=True)
