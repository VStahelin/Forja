"""UV da casa da boticária, mesma regra da Taverna: 16 texels por metro, 32 nas peças de perto.

Atlas `default` (vigas e vidro apagado), `stone` (alvenaria, cantaria e reboco), `roof` (ardósia
), `madeira` (carvalho), `ervas` (folhas, barro e barris), `vidro` (translúcido), `details` (portas e ferragens, 32 px/m) e `glow` (vidraças acesas e chamas,
material emissivo no Godot). Faces sempre escondidas recebem um texel só.
"""
import json
import math
from pathlib import Path
import sys

for _root in Path(__file__).resolve().parents:
    if (_root / 'Tools' / '__init__.py').is_file():
        sys.path.insert(0, str(_root))
        break

from Tools.recipe_context import recipe_paths
from Tools.uv_builder import UVBuilder
sys.path.insert(0, str(recipe_paths(__file__).project))
from mr_lib.muralha_uv import face_area


CAPACIDADE = 165_000


def main():
    model = recipe_paths(__file__).model
    present = {e['name'].split('_')[0] for e in json.loads(Path(model).read_text(encoding='utf-8'))['elements']}
    uv = UVBuilder(model, uv_scale=1, island_padding=1, packer="maxrects", max_size=512,
                   require_integer_uvs=False).clear()

    def rule(mat, **kw):
        if mat in present:
            uv.rule(element=mat + '_*', **kw)

    rule('plaster', texture='reboco')
    rule('slate', texture='roof')
    for mat in ('wall', 'quoin', 'deck'):
        rule(mat, texture='cantaria')
    # A pedra solta é repartida por área, como na muralha: cada atlas de 512² recebe até CAPACIDADE.
    vaga, usado = 1, 0.0
    for e in json.loads(Path(model).read_text(encoding='utf-8'))['elements']:
        if not e['name'].startswith('stone_'):
            continue
        for f in e['faces'].values():
            pts = [e['vertices'][k] for k in f['vertices']]
            lados = [math.dist(p, pts[(i + 1) % len(pts)]) for i, p in enumerate(pts)]
            usado += face_area(pts) + sum(lados) + 4
        if usado > CAPACIDADE:
            vaga, usado = vaga + 1, 0.0
        uv.rule(element=e['name'], texture='stone' if vaga == 1 else f'stone{vaga}')
    for mat in ('plank', 'crate', 'iron', 'brass', 'sign'):
        rule(mat, density=2, texture='details')
    for mat in ('cask', 'barro'):
        rule(mat, density=2, texture='ervas')
    rule('oak', texture='madeira')
    rule('glow', texture='glow')
    rule('vidro', texture='vidro')
    for mat in ('folha', 'folhb', 'flor', 'florb', 'seca'):
        rule(mat, texture='ervas')
    rule('beam', face='f4', layout='flat', per='rule')
    rule('wall', face='f4', layout='flat', per='rule')
    rule('slate', face='f2', layout='flat', per='rule')
    rule('deck', face='f3', layout='flat', per='rule')
    uv.save(verbose=True)


if __name__ == '__main__':
    main()
