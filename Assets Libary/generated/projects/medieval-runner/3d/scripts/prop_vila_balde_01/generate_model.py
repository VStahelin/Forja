"""Geometria de cleaners_lib.cleanup_props.bucket, convertida para Stonepass."""
from __future__ import annotations

import math
import random
from pathlib import Path
import sys

for _root in Path(__file__).resolve().parents:
    if (_root / "Tools" / "__init__.py").is_file():
        sys.path.insert(0, str(_root))
        break

from lib import ModelBuilder, Path3D, Profile
from math import cos, sin, pi
from Tools.recipe_context import recipe_paths
ASSET_BUILD_GEOMETRY = "recipe"
U = 16
def m(*coords):
    return tuple(c*U for c in coords)
def m_profile(points):
    return [m(*p) for p in points]
def bucket():
    model = ModelBuilder("prop_vila_balde_01", modeling_mode="free", require_integer_dimensions=False)
    model.add_group("root")
    meridian = [
        (.111, 0), (.124, 0), (.132, .028), (.137, .047), (.134, .055),
        (.148, .276), (.155, .287), (.158, .335), (.148, .35),
        (.132, .35), (.128, .321), (.106, .040),
    ]
    model.add_revolve("oak_01_Balde", "root", meridian=m_profile(meridian), segments=10,
                      allow_cap_triangles=True)
    handle = [m(.158 * cos(i * pi / 8), .275 - .065 * sin(i * pi / 8), .166 * sin(i * pi / 8))
              for i in range(9)]
    model.add_sweep("iron_02_Alca", "root", path=Path3D.polyline(handle), profile=Profile.circle(.007 * U, segments=6),
                    y_hint=(0, 1, 0), allow_cap_triangles=True)
    return model



if __name__=="__main__":
    bucket().export_bbmodel(recipe_paths(__file__).model)
