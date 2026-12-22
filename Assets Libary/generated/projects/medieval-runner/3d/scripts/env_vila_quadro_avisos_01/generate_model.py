"""Quadro de avisos do centro da praça da Vila do Portão (direção v3, 21/12/2026).

Referência: Imagens geradas/Vila/Vila do Portão.jpg, o quadro com telhadinho no meio da rua.
Frente em +Z, chão em Y = 0, medidas em metros. Peça próxima: 32 px/m.
Dois postes de carvalho sobre sapatas com mãos-francesas, painel de cinco tábuas horizontais
entre travessas, quatro papéis pregados (sem letras) e uma cobertura de tábuas em uma água
sobre terças. Usa os sólidos do kit da muralha (mr_lib/muralha.py).
Materiais: oak (estrutura), plank (tábuas do painel e do telhado), paper, iron (pregos) e stone.
"""
from pathlib import Path
import math
import sys

for _root in Path(__file__).resolve().parents:
    if (_root / 'Tools' / '__init__.py').is_file():
        sys.path.insert(0, str(_root))
        break

from Tools.recipe_context import recipe_paths

ASSET_BUILD_GEOMETRY = 'recipe'


def build_model():
    paths = recipe_paths(__file__)
    sys.path.insert(0, str(paths.project))
    from mr_lib.muralha import Kit
    k = Kit('env_vila_quadro_avisos_01', 4401)
    rng = k.rng
    PX, PW = 1.10, 0.09          # eixo e meia largura dos postes
    TOP = 2.42                   # topo dos postes
    k.part = 'Estrutura'
    for s in (-1, 1):
        x = s * PX
        k.aabb('stone', x - 0.20, x + 0.20, 0.0, 0.10, -0.32, 0.32)
        k.aabb('oak', x - 0.08, x + 0.08, 0.10, 0.24, -0.46, 0.46)
        k.aabb('oak', x - PW, x + PW, 0.10, TOP, -PW, PW)
        for sz in (-1, 1):
            k.beam3('oak', (x, 0.20, sz * 0.40), (x, 0.62, sz * 0.07), (1, 0, 0), 0.10, 0.10)
    # Travessas do painel, mais largas que o vão, com as pontas aparentes.
    for y in (0.80, 1.98):
        k.aabb('oak', -PX - 0.17, PX + 0.17, y - 0.07, y + 0.07, -0.05, 0.075)
    # Tábuas horizontais desencontradas.
    k.part = 'Painel'
    y = 0.87
    for i in range(5):
        h = 0.222 + rng.uniform(-0.012, 0.012)
        y1 = min(1.91, y + h)
        x0 = -PX + PW - 0.01 + rng.uniform(0.0, 0.02)
        x1 = PX - PW + 0.01 - rng.uniform(0.0, 0.02)
        front = 0.035 + rng.uniform(-0.01, 0.012)
        k.aabb('plank', x0, x1, y + 0.006, y1 - 0.006, -0.03, front)
        y = y1
    k.aabb('plank', -PX + PW, PX - PW, 0.87, 1.91, -0.045, -0.025)
    # Papéis pregados, levemente tortos.
    k.part = 'Papeis'
    for cx, cy, w, h, ang in ((-0.62, 1.45, 0.42, 0.52, -4), (0.05, 1.56, 0.34, 0.40, 3),
                              (0.58, 1.30, 0.40, 0.48, 5), (-0.12, 1.08, 0.30, 0.26, -7)):
        a = math.radians(ang)
        u, v = (math.cos(a), math.sin(a), 0.0), (-math.sin(a), math.cos(a), 0.0)
        z = 0.062
        k.obox('paper', (cx, cy, z), (u, v, (0, 0, 1)), (w / 2, h / 2, 0.004))
        for t in (-1, 1):
            p = (cx + u[0] * t * (w / 2 - 0.05) + v[0] * (h / 2 - 0.05), cy + u[1] * t * (w / 2 - 0.05) + v[1] * (h / 2 - 0.05))
            k.aabb('iron', p[0] - 0.012, p[0] + 0.012, p[1] - 0.012, p[1] + 0.012, z, z + 0.018)
    # Cobertura: terças sobre os postes e tábuas inclinadas para a frente, com beiral.
    k.part = 'Telhado'
    back_y, front_y = TOP + 0.20, TOP - 0.06
    back_z, front_z = -0.48, 0.72
    for z, y in ((-0.30, TOP + 0.10), (0.36, TOP + 0.02)):
        k.aabb('oak', -PX - 0.42, PX + 0.42, y - 0.08, y + 0.06, z - 0.08, z + 0.08)
    for s in (-1, 1):
        k.beam3('oak', (s * PX, TOP - 0.02, -0.40), (s * PX, TOP - 0.10, 0.60), (1, 0, 0), 0.12, 0.10)
        k.beam3('oak', (s * PX, 1.90, PW), (s * PX, TOP - 0.06, 0.46), (1, 0, 0), 0.09, 0.09)
    slope = norm3((0.0, front_y - back_y, front_z - back_z))
    up = norm3((0.0, slope[2], -slope[1]))
    n = 10
    width = (2 * PX + 0.90) / n
    for i in range(n):
        x0 = -PX - 0.45 + i * width
        L = math.dist((back_y, back_z), (front_y, front_z)) + rng.uniform(-0.05, 0.06)
        mid_y = (back_y + front_y) / 2 + rng.uniform(-0.005, 0.01)
        mid_z = (back_z + front_z) / 2 + rng.uniform(-0.03, 0.03)
        c = (x0 + width / 2, mid_y + up[1] * 0.06, mid_z + up[2] * 0.06)
        k.obox('plank', c, (slope, up, (1, 0, 0)), (L / 2, 0.028 + rng.uniform(0, 0.008), width / 2 - 0.012))
    # Ripa de arremate na frente do telhado.
    c = (0.0, front_y + 0.02, front_z - 0.03)
    k.obox('oak', c, (slope, up, (1, 0, 0)), (0.06, 0.05, PX + 0.47))
    return k.b


def norm3(a):
    n = math.sqrt(sum(x * x for x in a))
    return tuple(x / n for x in a)


if __name__ == '__main__':
    build_model().export_bbmodel(recipe_paths(__file__).model)
    print('[model] ok')
