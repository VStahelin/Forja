"""UV dos itens de mão: 64 px/m, o mesmo grão dos itens vestidos; a chama da lanterna vai para o atlas `glow` (emissivo no Godot)."""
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
    model = recipe_paths(__file__).model
    present = {e['name'].split('_')[0] for e in json.loads(Path(model).read_text(encoding='utf-8'))['elements']}
    uv = UVBuilder(model, uv_scale=4, island_padding=1, packer="maxrects", max_size=512, require_integer_uvs=False).clear()
    if 'fire' in present:
        uv.rule(element='fire_*', texture='glow')
    if 'alma' in present:
        uv.rule(element='alma*', texture='glow')
    if 'magia' in present:
        uv.rule(element='magia_*', texture='glow')
    uv.save(verbose=True)
