"""Adaptador da Forja para o mapeamento de materiais em Node."""
from pathlib import Path
import subprocess,sys
for root in Path(__file__).resolve().parents:
    if (root/'Tools'/'__init__.py').is_file():
        sys.path.insert(0,str(root))
        break
from Tools.recipe_context import recipe_paths
if __name__=='__main__':
    subprocess.run(['node',str(Path(__file__).with_name('mapear.mjs')),str(recipe_paths(__file__).model)],check=True)
