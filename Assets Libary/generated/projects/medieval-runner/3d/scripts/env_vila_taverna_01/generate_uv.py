"""UV da taverna: 16 texels por metro na construção, 32 nas peças de perto.

Atlas por função, cada um até 512 px:
- `roof`: ardósia e tabuado.
- `stone`: alvenaria, cantaria, cunhais e o reboco do sobrado, das empenas e da água-furtada.
- `default`: carvalho das vigas.
- `details` (32 px/m): portas, portadas, barris, caixotes, placa e ferragens.
- `glow`: vidraças acesas e chamas, material emissivo separado no Godot.

Faces sempre escondidas (fundo das vigas, do reboco e da alvenaria, face de baixo da
ardósia, topo do tabuado) recebem um texel só.
"""
from __future__ import annotations

from pathlib import Path
import sys

for _root in Path(__file__).resolve().parents:
    if (_root / "Tools" / "__init__.py").is_file():
        sys.path.insert(0, str(_root))
        break

from Tools.recipe_context import recipe_paths
from Tools.uv_builder import UVBuilder


def main():
    uv = UVBuilder(recipe_paths(__file__).model, uv_scale=1, island_padding=1, packer="maxrects", max_size=512,
                   require_integer_uvs=False).clear()
    uv.rule(element="plaster_*", texture="stone")
    for mat in ('slate', 'deck'):
        uv.rule(element=mat + '_*', texture="roof")
    for mat in ('wall', 'stone', 'quoin'):
        uv.rule(element=mat + '_*', texture="stone")
    for mat in ('plank', 'cask', 'crate', 'sign', 'iron', 'brass', 'foam'):
        uv.rule(element=mat + '_*', density=2, texture="details")
    for mat in ('glow', 'fire'):
        uv.rule(element=mat + '_*', texture="glow")
    uv.rule(element="beam_*", face="f4", layout="flat", per="rule")
    uv.rule(element="wall_*", face="f4", layout="flat", per="rule")
    uv.rule(element="slate_*", face="f2", layout="flat", per="rule")
    uv.rule(element="deck_*", face="f3", layout="flat", per="rule")
    uv.save(verbose=True)


if __name__ == "__main__":
    main()
