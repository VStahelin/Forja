"""Juntas extras e clipes do dragão: mr_lib/credor_anima.py. Não muda forma, UV nem textura."""
from pathlib import Path
import json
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
    from mr_lib import credor_anima
    j = json.loads(paths.model.read_text(encoding='utf-8'))
    if credor_anima.rig(j): paths.model.write_text(json.dumps(j, indent=2, ensure_ascii=False), encoding='utf-8')
    editor = AnimationEditor.from_bbmodel(paths.model)
    credor_anima.clipes(editor, {g['name']: credor_anima.np.array(g['origin'], float) for g in j['groups']})
    editor.save()
    print('[animation] ok')
