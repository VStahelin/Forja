"""Pintura do guerreiro original sobre as UVs do modelo articulado."""
from types import SimpleNamespace
import sys
from Tools.recipe_context import recipe_paths
from Tools.TexturePainter import TexturePainter

# A barra rasgada já está na malha. A máscara antiga recortaria cada dobra.
MATERIALS = dict(cape="cloth", steel="metal", iron="metal", dark="cloth", hide="leather",
                 bone="horn", gold="metal", glove="skin", ember="cloth")


def original_parts(painter):
    for part in painter.all_elements():
        prefix, suffix = part.name.split("_", 1)
        name = MATERIALS.get(prefix, prefix) + "_" + suffix
        yield SimpleNamespace(name=name, paint_surface_arrays=part.paint_surface_arrays)


if __name__ == "__main__":
    paths = recipe_paths(__file__)
    sys.path.insert(0, str(paths.project))
    from mr_lib.paint import paint_model

    painter = TexturePainter.from_bbmodel(paths.model)
    paint_model(SimpleNamespace(all_elements=lambda: original_parts(painter)), paths.model.parent.name)
    painter.save(paths.texture, edge_dilation=1, render_sides="double")

