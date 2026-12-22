"""UV da casa enxaimel: 16 texels por metro, cinco atlas de até 512 px.

- `plaster`: reboco das paredes e empenas.
- `roof`: ardósia e tabuado.
- `default`: carvalho, tábuas, pedra, ferro e vidro.

Faces sempre escondidas (fundo das vigas e do reboco, face de baixo das placas de ardósia,
topo do tabuado) recebem um texel só.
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
    uv = UVBuilder(recipe_paths(__file__).model, uv_scale=1, island_padding=1, packer="maxrects", max_size=512, require_integer_uvs=False).clear()
    uv.rule(element="plaster_*", texture="plaster")
    uv.rule(element="slate_*", texture="roof")
    uv.rule(element="deck_*", texture="roof")
    uv.rule(element="beam_*", face="f4", layout="flat", per="rule")
    uv.rule(element="plaster_*", face="f4", layout="flat", per="rule")
    uv.rule(element="slate_*", face="f2", layout="flat", per="rule")
    uv.rule(element="deck_*", face="f3", layout="flat", per="rule")
    for material in ['plank','iron','brass','silver','red','fire']:
        uv.rule(element=material+'_*',density=2,texture="details")
    uv.rule(element="stone_*",texture="stone")
    for i in range(449,453):
        uv.rule(element=f"oak_{i}",texture="stone")
    uv.save(verbose=True)


if __name__ == "__main__":
    main()
