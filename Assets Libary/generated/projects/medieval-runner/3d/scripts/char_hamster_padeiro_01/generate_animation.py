"""Ciclos dos hamsters: mr_lib/hamsters2_anima.py."""
from pathlib import Path
import sys

for _root in Path(__file__).resolve().parents:
    if (_root / 'Tools' / '__init__.py').is_file():
        sys.path.insert(0, str(_root))
        break

from lib import AnimationEditor
from Tools.recipe_context import recipe_paths

if __name__ == '__main__':
    paths = recipe_paths(__file__)
    sys.path.insert(0, str(paths.project))
    from mr_lib.hamsters2_anima import ciclos
    editor = AnimationEditor.from_bbmodel(paths.model)
    ciclos(editor, paths.model.parent.name)
    editor.save()
