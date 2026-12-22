"""Receita do modelo: penumbra_lib/big_props.py (props grandes, lote 01)."""
from pathlib import Path
import sys

for root in Path(__file__).resolve().parents:
    if (root / 'Tools' / '__init__.py').is_file():
        sys.path.insert(0, str(root))
        break

from Tools.recipe_context import recipe_paths

ASSET_BUILD_GEOMETRY = 'recipe'


def build_model():
    paths = recipe_paths(__file__)
    sys.path.insert(0, str(paths.project))
    from penumbra_lib.big_props import build_big_prop

    from penumbra_lib.big_props import BUILDERS, box
    def desk(b):
        box(b,'wood_top',(3.8,.14,1.45),(0,1.01,0))
        box(b,'brass_lip',(3.74,.035,1.41),(0,.925,0))
        for i,x in enumerate((-1.42,1.42)):
            box(b,f'wood_foot_{i}',(.39,.13,1.17),(x,.065,0))
            box(b,f'wood_pier_{i}',(.23,.71,.81),(x,.485,0))
            box(b,f'wood_cap_{i}',(.43,.14,1.24),(x,.855,0))
        box(b,'iron_stretcher',(2.8,.11,.11),(0,.31,0))
        for i in range(3):
            x=-1.06+.032*i
            y=1.08+.084*i
            box(b,f'wood_binding_{i}',(.76,.025,.47),(x,y+.0125,.12))
            box(b,f'bone_leaves_{i}',(.73,.059,.44),(x,y+.0545,.12))
        for i,x in enumerate((.7,1.2)):
            box(b,f'dark_cover_{i}',(.5,.032,.72),(x,1.096,-.08))
            box(b,f'bone_atlas_{i}',(.48,.045,.7),(x,1.134,-.08))
            for j in range(4):
                box(b,f'iron_ink_{i}_{j}',(.28-.03*(j%2),.008,.014),(x,1.16,-.28+j*.11))
    BUILDERS['prop_library_desk_01'] = desk
    return build_big_prop(paths.model.parent.name)


if __name__ == '__main__':
    build_model().export_bbmodel(recipe_paths(__file__).model)

