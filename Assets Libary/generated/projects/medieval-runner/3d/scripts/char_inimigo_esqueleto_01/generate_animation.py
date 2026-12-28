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
    juntas = ['Pelvis', 'Body', 'Head', 'Cape', 'Hem', 'Tail'] + [j + '_' + p for j in ('Leg', 'Knee') for p in ('FL', 'FR', 'BL', 'BR')] + [j + '_' + l for j in ('Hip', 'Knee', 'Ankle', 'Shoulder', 'Elbow', 'Wrist') for l in 'LR']
    return {j for j in juntas if re.search(r'"name"\s*:\s*"%s"' % j, texto)}


if __name__ == '__main__':
    paths = recipe_paths(__file__)
    sys.path.insert(0, str(paths.project))
    from mr_lib.inimigos_anima import ciclos
    editor = AnimationEditor.from_bbmodel(paths.model)
    ciclos(editor, _grupos(paths.model), paths.model.parent.name.replace('char_inimigo_', '')[:-3])
    from mr_lib.run_piloto_anima import ciclos as run_piloto
    run_piloto(editor, set(editor.group_names), paths.model.parent.name)  # Brake, Ride_* e o javali tonto
    from mr_lib.batalha_anima import inimigo
    inimigo(editor, set(editor.group_names), paths.model.parent.name.replace('char_inimigo_', '')[:-3])  # Windup, Strike, Hit_* e Death_*
    from mr_lib.arma_na_mao import firma
    firma(editor, paths.model.parent.name.replace('char_inimigo_', '')[:-3])  # a peça comprida aponta para onde o golpe pede
    from mr_lib.atos_anima import extras
    extras(editor, paths.model.parent.name.replace('char_inimigo_', '')[:-3])  # clipes dos atos 2 e 3
    editor.save()
