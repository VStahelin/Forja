"""Ciclos: mr_lib/herois_anima.py (Idle, Run, Sprint, Strafe, Attack e Victory nas juntas do guerreiro)."""
from pathlib import Path
import json
import re
import sys

for _root in Path(__file__).resolve().parents:
    if (_root / 'Tools' / '__init__.py').is_file():
        sys.path.insert(0, str(_root))
        break

from lib import AnimationEditor
from Tools.recipe_context import recipe_paths


def _grupos(model):
    texto = Path(model).read_text(encoding='utf-8')
    juntas = ['Pelvis', 'Body', 'Head', 'Cape', 'Hem'] + [j + '_' + l for j in ('Hip', 'Knee', 'Ankle', 'Shoulder', 'Elbow', 'Wrist') for l in 'LR']
    return {j for j in juntas if re.search(r'"name"\s*:\s*"%s"' % j, texto)}


if __name__ == '__main__':
    paths = recipe_paths(__file__)
    sys.path.insert(0, str(paths.project))
    from mr_lib.herois_anima import ciclos
    editor = AnimationEditor.from_bbmodel(paths.model)
    ciclos(editor, _grupos(paths.model), 'patrulheira')
    from mr_lib.batalha_anima import heroi
    heroi(editor, _grupos(paths.model), 'patrulheira')  # Hurt e, no guerreiro, os golpes de perto
    editor.save()
