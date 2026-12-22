"""UV do kit da muralha: 16 px/m na pedra, 32 px/m no ferro e no carvalho.

A pedra é repartida em atlas de até 512 × 512 (`pedra`, `pedra2`, ...) por ordem de construção,
para que cada atlas fique cheio e peças vizinhas fiquem juntas. Ferro e carvalho vão para
`details` (32 px/m) e a chama dos archotes para `glow`, que vira material emissivo no Godot.
A face de trás de cada pedra fica dentro da parede e recebe um texel só, como o núcleo, que só
aparece no fundo das juntas.
"""
import json
import math
from pathlib import Path

from Tools.uv_builder import UVBuilder

CAPACITY = 185_000   # texels úteis por atlas de 512², com folga para margens e empacotamento
HIDDEN = {'block': 'f4', 'base': 'f4'}


def face_area(pts):
    n = [0.0, 0.0, 0.0]
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]
        n[0] += (p[1] - q[1]) * (p[2] + q[2])
        n[1] += (p[2] - q[2]) * (p[0] + q[0])
        n[2] += (p[0] - q[0]) * (p[1] + q[1])
    return 0.5 * math.sqrt(sum(x * x for x in n))


def run(model):
    data = json.loads(Path(model).read_text(encoding='utf-8'))
    uv = UVBuilder(model, uv_scale=1, island_padding=1, packer="maxrects", max_size=512,
                   require_integer_uvs=False).clear()
    slot, used, present = 1, 0.0, set()
    for e in data['elements']:
        mat = e['name'].split('_')[0]
        present.add(mat)
        if mat in ('iron', 'oak', 'fire', 'core'):
            continue
        area = 0.0
        for f in e['faces'].values():
            if HIDDEN.get(mat) == f.get('model_as_code_source_face'):
                continue
            pts = [e['vertices'][k] for k in f['vertices']]
            per = sum(math.dist(p, pts[(i + 1) % len(pts)]) for i, p in enumerate(pts))
            area += face_area(pts) + per + 4
        if used + area > CAPACITY:
            slot, used = slot + 1, 0.0
        used += area
        uv.rule(element=e['name'], texture='pedra' if slot == 1 else f'pedra{slot}')
    for mat in ('iron', 'oak'):
        if mat in present:
            uv.rule(element=mat + '_*', density=2, texture='details')
    if 'fire' in present:
        uv.rule(element='fire_*', texture='glow')
    if 'core' in present:
        # O núcleo só aparece no fundo das juntas: um texel escuro basta.
        uv.rule(element='core_*', texture='pedra', layout='flat', per='rule')
    for mat, face in HIDDEN.items():
        if mat in present:
            uv.rule(element=mat + '_*', face=face, layout='flat', per='rule')
    uv.save(verbose=True)
