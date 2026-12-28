"""Pintura: mr_lib/corvalto_pinta.mjs, com o atlas da muralha e das casas."""
from pathlib import Path
import subprocess
import sys

for _root in Path(__file__).resolve().parents:
    if (_root / 'Tools' / '__init__.py').is_file():
        sys.path.insert(0, str(_root))
        break

from Tools.recipe_context import recipe_paths

if __name__ == '__main__':
    p = recipe_paths(__file__)
    subprocess.run(['node', str(Path(p.project) / 'mr_lib' / 'corvalto_pinta.mjs'), str(p.model)], check=True)
