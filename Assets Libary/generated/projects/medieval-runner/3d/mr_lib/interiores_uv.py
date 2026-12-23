"""UV dos interiores: 32 px/m em tudo, repartido em atlas de até 512² por ordem de construção."""
import json
import math
from pathlib import Path

from Tools.uv_builder import UVBuilder
from mr_lib.muralha_uv import face_area

CAP = 33_000


def run(model):
    els = json.loads(Path(model).read_text(encoding='utf-8'))['elements']
    uv = UVBuilder(model, uv_scale=2, island_padding=1, packer='maxrects', max_size=512, require_integer_uvs=False).clear()
    slot, usado, tem = 1, 0.0, set()
    for e in els:
        mat = e['name'].split('_')[0]
        tem.add(mat)
        if mat in ('core', 'fire', 'noite', 'vidro'):
            continue
        area = 0.0
        for f in e['faces'].values():
            p = [e['vertices'][v] for v in f['vertices']]
            area += face_area(p) + sum(math.dist(a, p[(i + 1) % len(p)]) for i, a in enumerate(p)) + 4
        if usado + area > CAP:
            slot, usado = slot + 1, 0.0
        usado += area
        uv.rule(element=e['name'], texture=f'obra{slot}')
    if 'core' in tem:
        uv.rule(element='core_*', texture='obra1', layout='flat', per='rule')
    for m in ('fire', 'noite', 'vidro'):
        if m in tem:
            uv.rule(element=m + '_*', texture='glow')
    uv.save(verbose=True)
