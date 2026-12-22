"""UV das casas de enchimento, mesma regra da Taverna: 16 texels por metro, 32 nas peças de perto.

Atlas `default` (carvalho e vidro apagado), `stone` (alvenaria, cantaria e reboco), `roof` (ardósia
e tabuado), `details` (portas, ferragens e barris, 32 px/m) e `glow` (vidraças acesas e chamas,
material emissivo no Godot). Faces sempre escondidas recebem um texel só.
"""
import json
from pathlib import Path
import sys

for _root in Path(__file__).resolve().parents:
    if (_root / 'Tools' / '__init__.py').is_file():
        sys.path.insert(0, str(_root))
        break

from Tools.recipe_context import recipe_paths
from Tools.uv_builder import UVBuilder


def main():
    model = recipe_paths(__file__).model
    present = {e['name'].split('_')[0] for e in json.loads(Path(model).read_text(encoding='utf-8'))['elements']}
    uv = UVBuilder(model, uv_scale=1, island_padding=1, packer="maxrects", max_size=512,
                   require_integer_uvs=False).clear()

    def rule(mat, **kw):
        if mat in present:
            uv.rule(element=mat + '_*', **kw)

    rule('plaster', texture='stone')
    for mat in ('slate', 'deck'):
        rule(mat, texture='roof')
    for mat in ('wall', 'stone', 'quoin'):
        rule(mat, texture='stone')
    for mat in ('plank', 'cask', 'crate', 'iron', 'brass'):
        rule(mat, density=2, texture='details')
    for mat in ('glow', 'fire'):
        rule(mat, texture='glow')
    rule('beam', face='f4', layout='flat', per='rule')
    rule('wall', face='f4', layout='flat', per='rule')
    rule('slate', face='f2', layout='flat', per='rule')
    rule('deck', face='f3', layout='flat', per='rule')
    uv.save(verbose=True)


if __name__ == '__main__':
    main()
