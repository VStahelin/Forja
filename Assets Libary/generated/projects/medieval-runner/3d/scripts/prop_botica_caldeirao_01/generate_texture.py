"""Pintura: mr_lib/botanica_pinta.py."""
from pathlib import Path
import subprocess, sys
for root in Path(__file__).resolve().parents:
    if (root / 'Tools' / '__init__.py').is_file():
        sys.path.insert(0, str(root))
        break
from Tools.recipe_context import recipe_paths
if __name__ == '__main__':
    p = recipe_paths(__file__)
    subprocess.run([sys.executable, str(Path(p.project) / 'mr_lib' / 'botanica_pinta.py'), str(p.model)], check=True)
