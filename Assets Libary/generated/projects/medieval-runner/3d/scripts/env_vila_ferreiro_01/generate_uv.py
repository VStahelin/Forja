"""Ferreiro · 16 texels/m na construção e 32 no equipamento."""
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
    for mat in ['slate','deck']:
        uv.rule(element=mat+'_*',texture="roof")
    for mat in ['stone','brick','coal']:
        uv.rule(element=mat+'_*',texture="stone")
    for mat in ['iron','stump']:
        uv.rule(element=mat+'_*',texture="tools",density=2)
    uv.save(verbose=True)

if __name__=='__main__':
    main()
