"""Props grandes do Penumbra, lote 01 (docs/arte/props-cenario.md no projeto do jogo).

Guia v2: 128 px/m, low poly com faces planas, detalhe na textura. Lição do Cleaners: áreas
chapadas por peça, junta escura de 1 px, borda clara em cima, pontilhado só na transição.
Medidas em metros; `m()` converte para unidades da Forja (16 = 1 m). Frente do prop = +Z.
"""
from __future__ import annotations

from functools import partial
from math import cos, radians, sin, tau

import numpy as np

from lib import MeshDraft, ModelBuilder, Path3D, Placement, Profile
from penumbra_lib.stone_paint import _rgb, fbm, texel_xy, value_noise

U = 16.0


def m(*v):
    return tuple(float(c) * U for c in v)


# Paleta mestre v2 (docs/arte/guia-de-estilo.md, seção 4). Sombra -> brilho.
PAL = {
    'abismo': ['#07080c', '#0d1018'],
    'stone': ['#1a202b', '#283041', '#3b4558', '#5a6577', '#8590a0'],
    'green': ['#13211f', '#1e3532', '#2f504b', '#4a7268', '#6f9a8c'],
    'iron': ['#16181d', '#262a31', '#3c414b', '#5e6470', '#9aa1ad'],
    'rust': ['#2a140c', '#4a2412', '#73391b', '#9c5426'],
    'wood': ['#1e140f', '#33221a', '#4f3524', '#734d31', '#9a6c44'],
    'bone': ['#3d362e', '#615647', '#8f826b', '#b9ab8f', '#e3d9c0'],
    'brass': ['#2a1f10', '#4a3819', '#74592a', '#a3823f', '#d8bb7a'],
    'moss': ['#18240f', '#263a18', '#3a5424', '#577434'],
}
RAMP = {k: _rgb(v) for k, v in PAL.items()}
RAMP['wax'] = RAMP['bone']
RAMP['glass'] = RAMP['dark'] = _rgb(['#07080c', '#0d1018', '#1a202b', '#283041'])
BAYER2 = np.array([[0, 2], [3, 1]]) / 4.0 + 0.125

# Nomes dos elementos que são caixas (recebem contorno: borda clara em cima, junta escura embaixo).
BOXES: set[str] = set()
SKULLS: dict[str, tuple[float, float, float]] = {}
COFFINS: dict[str, tuple[float, float, float, float]] = {}
GAUGE = {}
FLAMES: list[tuple[float, float, float]] = []


def pick_clean(ramp, fidx, px, py):
    """Índice fracionário na rampa; pontilhado 2x2 só na faixa de transição (0,3 a 0,7)."""
    fidx = np.clip(fidx, 0, len(ramp) - 1)
    i = np.floor(fidx).astype(int)
    f = fidx - i
    up = np.where(f > 0.7, True, np.where(f < 0.3, False, BAYER2[py % 2, px % 2] < 0.5))
    return ramp[np.minimum(i + up.astype(int), len(ramp) - 1)]


# ---------------------------------------------------------------------------
# Primitivas
# ---------------------------------------------------------------------------

def box(b, name, size, center, parent='root'):
    BOXES.add(name)
    b.add_box(name, parent, size=m(*size), at=m(*center), native=False)


def bar(b, name, start, end, radius, sides=4, parent='root'):
    b.add_sweep(name, parent, path=Path3D.polyline([m(*start), m(*end)]),
                profile=Profile.circle(radius * U, segments=sides), allow_cap_triangles=True)


def swept(b, name, points, radius, sides=6, parent='root'):
    b.add_sweep(name, parent, path=Path3D.polyline([m(*p) for p in points]),
                profile=Profile.circle(radius * U, segments=sides), allow_cap_triangles=True)


def lathe(b, name, meridian, segments=8, at=(0, 0, 0), parent='root'):
    """Sólido de revolução em Y; meridiano (raio, altura) em metros relativo a `at`."""
    x, y, z = at
    heights = [h for _, h in meridian]
    mid = (min(heights) + max(heights)) / 2  # a Placement põe o centro da peça na posição
    b.add_revolve(name, parent, meridian=[(max(r, .012) * U, (h - mid) * U) for r, h in meridian],
                  segments=segments, start_cap='flat', end_cap='flat', allow_cap_triangles=True,
                  placement=Placement.at(m(x, y + mid, z)), no_overlap_check=True)


def solid(b, name, verts, faces, parent='root'):
    """Malha convexa: cada face é virada para fora sozinha (normal x centro da peça)."""
    pts = np.array([verts[k] for k in verts], float)
    mid = pts.mean(axis=0)
    draft = MeshDraft(closed=True)
    for k, p in verts.items():
        draft.vertex(k, m(*p))
    for i, face in enumerate(faces):
        p = np.array([verts[k] for k in face], float)
        n = np.cross(p[1] - p[0], p[2] - p[0])
        if np.dot(n, p.mean(axis=0) - mid) < 0:
            face = list(reversed(face))
        draft.face(f'f{i}', list(face))
    draft.anchor('base', (0, 0, 0))
    b.add_mesh(name, parent, draft, pivot='base', allow_triangles=True, no_overlap_check=True)


def yaw_xz(x, z, angle, cx=0.0, cz=0.0):
    a = radians(angle)
    return cx + x * cos(a) - z * sin(a), cz + x * sin(a) + z * cos(a)


def prism_y(b, name, outline, y0, y1, *, yaw=0.0, center=(0.0, 0.0), parent='root', quads=None):
    """Extruda um contorno convexo (x, z) entre y0 e y1, girado em Y e levado a `center`."""
    verts = {}
    for j, y in enumerate((y0, y1)):
        for i, (x, z) in enumerate(outline):
            wx, wz = yaw_xz(x, z, yaw, *center)
            verts[f'v{j}_{i}'] = (wx, y, wz)
    n = len(outline)
    faces = []
    caps = quads or ([list(range(n))] if n <= 4 else None)
    if caps is None:
        cx, cz = np.mean(outline, axis=0)
        for j, y in enumerate((y0, y1)):
            wx, wz = yaw_xz(cx, cz, yaw, *center)
            verts[f'c{j}'] = (wx, y, wz)
            faces += [[f'c{j}', f'v{j}_{i}', f'v{j}_{(i + 1) % n}'] for i in range(n)]
    else:
        for j in (0, 1):
            faces += [[f'v{j}_{i}' for i in quad] for quad in caps]
    for i in range(n):
        k = (i + 1) % n
        faces.append([f'v0_{i}', f'v0_{k}', f'v1_{k}', f'v1_{i}'])
    solid(b, name, verts, faces, parent)


def slab(b, name, size, center, yaw=0.0, parent='root'):
    """Caixa girada em Y (a `add_box` gira em torno de outro pivô)."""
    sx, sy, sz = size
    cx, cy, cz = center
    outline = [(-sx / 2, -sz / 2), (sx / 2, -sz / 2), (sx / 2, sz / 2), (-sx / 2, sz / 2)]
    BOXES.add(name)
    prism_y(b, name, outline, cy - sy / 2, cy + sy / 2, yaw=yaw, center=(cx, cz), parent=parent)


def ring(b, name, center, radius, width, depth, *, plane='xy', count=10, parent='root'):
    """Argola com furo de verdade. plane: 'xy' (de frente), 'xz' (deitada)."""
    draft = MeshDraft(closed=True)
    x, y, z = center
    for j, d in enumerate((-.5 * depth, .5 * depth)):
        for k, inset in enumerate((0, width)):
            for i in range(count):
                t = tau * i / count
                a, c = (radius - inset) * cos(t), (radius - inset) * sin(t)
                off = (a, c, d) if plane == 'xy' else (c, d, a)
                draft.vertex(f'v{j}{k}{i}', m(x + off[0], y + off[1], z + off[2]))
    for i in range(count):
        n = (i + 1) % count
        for k, corners in enumerate((
            [(1, 0, i), (1, 0, n), (1, 1, n), (1, 1, i)],
            [(0, 0, n), (0, 0, i), (0, 1, i), (0, 1, n)],
            [(1, 0, n), (1, 0, i), (0, 0, i), (0, 0, n)],
            [(1, 1, i), (1, 1, n), (0, 1, n), (0, 1, i)],
        )):
            draft.face(f'f{k}_{i}', [f'v{a}{c}{e}' for a, c, e in corners])
    draft.anchor('base', m(*center))
    b.add_mesh(name, parent, draft, pivot='base', no_overlap_check=True)


# ---------------------------------------------------------------------------
# 1. Sarcófago com a tampa deslocada (2,2 x 0,9 x 1,0)
# ---------------------------------------------------------------------------

def sarcophagus(b):
    box(b, 'stone_plinth', (2.2, .12, .9), (0, .06, 0))
    box(b, 'stone_band_low', (2.04, .07, .80), (0, .155, 0))
    box(b, 'stone_body', (1.96, .52, .74), (0, .45, 0))
    box(b, 'stone_band_top', (2.06, .08, .82), (0, .75, 0))
    # Tampa: laje + telhado de duas águas, deslocada e girada, mostra o breu lá dentro.
    yaw, cx, cz = 9.0, .16, .11
    slab(b, 'stone_lid', (1.98, .07, .80), (cx, .825, cz), yaw)
    roof = {}
    for i, (x, z, y) in enumerate(((-.99, -.40, .86), (.99, -.40, .86), (.99, .40, .86),
                                   (-.99, .40, .86), (-.99, 0, .99), (.99, 0, .99))):
        wx, wz = yaw_xz(x, z, yaw, cx, cz)
        roof[f'r{i}'] = (wx, y, wz)
    solid(b, 'stone_lid_roof', roof, [['r0', 'r1', 'r2', 'r3'], ['r0', 'r1', 'r5', 'r4'],
                                      ['r3', 'r2', 'r5', 'r4'], ['r0', 'r3', 'r4'], ['r1', 'r2', 'r5']])
    # Canto da tampa que se partiu e caiu no chão.
    prism_y(b, 'stone_fragment', [(-.10, -.12), (.14, -.15), (.18, .08), (-.04, .13)], .003, .09,
            yaw=-25, center=(-.98, .52))


# ---------------------------------------------------------------------------
# 2. Candelabro votivo de ferro (1,2 x 0,5 x 1,6)
# ---------------------------------------------------------------------------

def votive_stand(b):
    for side in (-1, 1):
        box(b, f'iron_foot_{side}', (.10, .06, .50), (.55 * side, .03, 0))
        bar(b, f'iron_post_{side}', (.55 * side, .06, -.15), (.55 * side, 1.36, -.15), .03)
        bar(b, f'iron_brace_{side}', (.55 * side, .06, .20), (.55 * side, .55, .12), .022)
    bar(b, 'iron_rail_top', (-.58, 1.30, -.15), (.58, 1.30, -.15), .025)
    box(b, 'iron_tray_wax', (1.04, .03, .34), (0, .30, 0))
    for i, wax in enumerate(((-.30, .08, .10), (.12, .06, .14), (.36, .07, .08))):
        x, z, r = wax
        lathe(b, f'wax_puddle_{i}', [(r, 0), (r * .7, .03), (0, .04)], 6, (x, .315, z))
    rng = np.random.default_rng(7)
    for t, (y, z) in enumerate(((.55, .14), (.78, .01), (1.01, -.12))):
        box(b, f'iron_tray_{t}', (1.12, .035, .16), (0, y, z))
        for c in range(5):
            x = -.42 + c * .21 + rng.uniform(-.03, .03)
            h = rng.uniform(.07, .20) if t < 2 else rng.uniform(.12, .24)
            r = rng.uniform(.022, .03)
            base = y + .0175
            lathe(b, f'wax_candle_{t}_{c}', [(r, 0), (r * .92, h - .012), (r * .7, h)], 6, (x, base, z))
            FLAMES.append((round(x, 3), round(base + h + .035, 3), round(z, 3)))
    # Sol da Ordem no topo: argola com oito raios.
    ring(b, 'iron_crest_ring', (0, 1.46, -.15), .12, .03, .035, count=10)
    for k in range(8):
        a = tau * k / 8 + tau / 16
        bar(b, f'iron_ray_{k}', (cos(a) * .12, 1.46 + sin(a) * .12, -.15),
            (cos(a) * .20, 1.46 + sin(a) * .20, -.15), .012, 4)
    bar(b, 'iron_crest_stem', (0, 1.30, -.15), (0, 1.34, -.15), .02)


# ---------------------------------------------------------------------------
# 3. Estante de ossário (2,0 x 0,6 x 2,4), encostada na parede (fundo em z = -0,3)
# ---------------------------------------------------------------------------

def skull(b, name, at, turn=0.0):
    x, y, z = at
    SKULLS[name] = (x, y, z, turn)
    lathe(b, f'bone_{name}', [(.045, 0), (.08, .05), (.066, .12), (0, .14)], 6, (x, y, z))
    fx, fz = yaw_xz(0, .055, turn, x, z)
    slab(b, f'bone_{name}_jaw', (.10, .06, .07), (fx, y + .015, fz), turn)


def ossuary_shelf(b):
    box(b, 'stone_back', (1.66, 2.13, .10), (0, 1.21, -.25))
    for side in (-1, 1):
        box(b, f'stone_side_{side}', (.16, 2.2, .58), (.92 * side, 1.24, -.01))
    box(b, 'stone_base', (2.0, .14, .60), (0, .07, 0))
    box(b, 'stone_shelf_0', (1.68, .09, .50), (0, .835, -.03))
    box(b, 'stone_shelf_1', (1.68, .09, .50), (0, 1.615, -.03))
    box(b, 'stone_cap', (2.06, .12, .62), (0, 2.34, -.005))
    rng = np.random.default_rng(3)
    # Fiadas de ossos longos com a ponta para fora (como nos ossários de Paris).
    for shelf, (y0, rows) in enumerate(((.14, 2), (.88, 1))):
        for r in range(rows):
            for c in range(7):
                x = -.66 + c * .22 + rng.uniform(-.02, .02)
                y = y0 + .045 + r * .085
                bar(b, f'bone_long_{shelf}_{r}_{c}', (x, y, -.18), (x + rng.uniform(-.02, .02), y, .17),
                    .042, 4)
    for i in range(6):
        skull(b, f'skull_a{i}', (-.65 + i * .26, .31, .02 + rng.uniform(-.03, .03)), rng.uniform(-14, 14))
    for i in range(5):
        skull(b, f'skull_b{i}', (-.60 + i * .30, 1.05, .0 + rng.uniform(-.03, .03)), rng.uniform(-14, 14))
    for i in range(5):
        skull(b, f'skull_c{i}', (-.60 + i * .30 + rng.uniform(-.04, .04), 1.66, -.02), rng.uniform(-20, 20))
    skull(b, 'skull_c5', (-.30, 1.80, -.10), 25)
    skull(b, 'skull_c6', (.30, 1.80, -.10), -18)


# ---------------------------------------------------------------------------
# 4. Estátua de um velador antigo, sem cabeça, com lampião (1,0 x 1,0 x 2,6)
# ---------------------------------------------------------------------------

def warden_statue(b):
    """v2 (07/12): velador inteiro, de capuz pontudo, lampião erguido acima da cabeça e espada
    fincada na frente. A v1 (sem cabeça, braços tortos) não lia como figura nenhuma."""
    # Pedestal em três degraus, com placa na frente.
    box(b, 'stone_plinth_low', (1.0, .16, 1.0), (0, .08, 0))
    box(b, 'stone_plinth_mid', (.80, .46, .80), (0, .39, 0))
    box(b, 'stone_plinth_top', (.90, .10, .90), (0, .67, 0))
    box(b, 'stone_plaque', (.48, .24, .03), (0, .40, .415))
    # Sobretudo até os pés, abrindo em saia.
    lathe(b, 'stone_coat', [(.34, 0), (.32, .08), (.26, .45), (.215, .80)], 10, (0, .72, 0))
    lathe(b, 'stone_belt', [(.235, 0), (.235, .07)], 10, (0, 1.50, 0))
    lathe(b, 'stone_torso', [(.215, 0), (.235, .25), (.25, .36), (.15, .45), (0, .47)], 10, (0, 1.55, 0))
    # Capa curta sobre os ombros.
    lathe(b, 'stone_mantle', [(.31, 0), (.29, .06), (.17, .17), (0, .22)], 10, (0, 1.83, -.01))
    # Capuz pontudo da Ordem, com o rosto no escuro.
    lathe(b, 'stone_cowl', [(.13, 0), (.155, .10), (.135, .21), (.07, .30), (0, .37)], 8, (0, 2.00, -.01))
    box(b, 'dark_face', (.15, .15, .04), (0, 2.13, .118))
    # Braço direito ergue o lampião acima da cabeça.
    swept(b, 'stone_arm_r', [(.26, 1.96, 0), (.42, 2.08, .05), (.40, 2.38, .10)], .065, 6)
    lathe(b, 'stone_hand_r', [(.055, 0), (.065, .05), (0, .09)], 6, (.40, 2.36, .10))
    bar(b, 'stone_lantern_handle', (.40, 2.38, .10), (.40, 2.29, .10), .018)
    lathe(b, 'stone_lantern_cap', [(.10, 0), (.065, .05), (.02, .09), (0, .09)], 6, (.40, 2.20, .10))
    box(b, 'glass_lantern', (.13, .17, .13), (.40, 2.115, .10))
    for sx in (-1, 1):
        for sz in (-1, 1):
            bar(b, f'stone_lantern_post_{sx}_{sz}', (.40 + .07 * sx, 2.02, .10 + .07 * sz),
                (.40 + .07 * sx, 2.21, .10 + .07 * sz), .015, 4)
    box(b, 'stone_lantern_base', (.17, .04, .17), (.40, 2.02, .10))
    # Braço esquerdo desce até o punho da espada fincada na frente.
    swept(b, 'stone_arm_l', [(-.26, 1.96, 0), (-.34, 1.70, .08), (-.16, 1.52, .26)], .065, 6)
    lathe(b, 'stone_hand_l', [(.055, 0), (.065, .05), (0, .09)], 6, (-.14, 1.46, .28))
    lathe(b, 'stone_pommel', [(.03, 0), (.04, .03), (0, .05)], 6, (-.13, 1.55, .285))
    bar(b, 'stone_grip', (-.13, 1.55, .285), (-.13, 1.36, .29), .022, 6)
    box(b, 'stone_guard', (.26, .04, .05), (-.13, 1.34, .29))
    slab(b, 'stone_blade', (.07, .62, .025), (-.13, 1.02, .30))


# ---------------------------------------------------------------------------
# 5. Cano de gás com válvula e manômetro (2,0 x 0,6 x 1,6)
# ---------------------------------------------------------------------------

def gas_main_valve(b):
    y = .42
    b.add_cylinder('iron_pipe_main', 'root', radius=.15 * U, height=1.96 * U, segments=8, axis='X',
                   placement=Placement.at(m(0, y, 0)), no_overlap_check=True)
    for i, x in enumerate((-.96, -.42, .42, .96)):
        b.add_cylinder(f'iron_flange_{i}', 'root', radius=.21 * U, height=.07 * U, segments=8, axis='X',
                       placement=Placement.at(m(x, y, 0)), no_overlap_check=True)
    for i, x in enumerate((-.70, .70)):
        box(b, f'iron_saddle_{i}', (.12, .24, .40), (x, .16, 0))
        box(b, f'iron_saddle_foot_{i}', (.20, .04, .48), (x, .02, 0))
    # Tê e válvula de gaveta no meio, volante deitado em cima.
    b.add_cylinder('iron_riser', 'root', radius=.12 * U, height=.62 * U, segments=8, axis='Y',
                   placement=Placement.at(m(0, .80, 0)), no_overlap_check=True)
    b.add_cylinder('iron_valve_body', 'root', radius=.19 * U, height=.26 * U, segments=8, axis='Y',
                   placement=Placement.at(m(0, .86, 0)), no_overlap_check=True)
    b.add_cylinder('iron_valve_bonnet', 'root', radius=.13 * U, height=.10 * U, segments=8, axis='Y',
                   placement=Placement.at(m(0, 1.14, 0)), no_overlap_check=True)
    bar(b, 'brass_stem', (0, 1.19, 0), (0, 1.42, 0), .025, 6)
    ring(b, 'iron_wheel', (0, 1.42, 0), .27, .045, .045, plane='xz', count=12)
    for k in range(3):
        a = tau * k / 3
        bar(b, f'iron_spoke_{k}', (0, 1.42, 0), (cos(a) * .24, 1.42, sin(a) * .24), .018, 4)
    b.add_cylinder('brass_hub', 'root', radius=.05 * U, height=.06 * U, segments=6, axis='Y',
                   placement=Placement.at(m(0, 1.42, 0)), no_overlap_check=True)
    # Manômetro de latão numa derivação para a frente.
    bar(b, 'brass_gauge_pipe', (.16, y, .10), (.16, .78, .10), .025, 6)
    bar(b, 'brass_gauge_neck', (.16, .78, .10), (.16, .78, .21), .025, 6)
    b.add_cylinder('brass_gauge', 'root', radius=.12 * U, height=.07 * U, segments=10, axis='Z',
                   placement=Placement.at(m(.16, .78, .25)), no_overlap_check=True)
    GAUGE['center'] = (.16, .78, .285)
    b.add_cylinder('brass_union', 'root', radius=.17 * U, height=.10 * U, segments=8, axis='X',
                   placement=Placement.at(m(-.20, y, 0)), no_overlap_check=True)


# ---------------------------------------------------------------------------
# 6. Pilha de caixões de madeira (2,0 x 1,2 x 1,4)
# ---------------------------------------------------------------------------

def coffin(b, key, center, y0, yaw, length=1.86, width=.56, height=.40, lid_shift=0.0, lid_yaw=0.0):
    cx, cz = center
    COFFINS[key] = (cx, cz, yaw, y0)
    L, w = length / 2, width / 2
    s = L * .42  # ombro mais perto da cabeça (+x)
    outline = [(-L, -w * .62), (s, -w), (L, -w * .74), (L, w * .74), (s, w), (-L, w * .62)]
    quads = [[0, 1, 4, 5], [1, 2, 3, 4]]
    prism_y(b, f'wood_{key}_box', outline, y0, y0 + height - .05, yaw=yaw, center=center, quads=quads)
    lid = [(x * 1.02, z * 1.06) for x, z in outline]
    lx, lz = yaw_xz(lid_shift, 0, yaw, cx, cz)
    prism_y(b, f'wood_{key}_lid', lid, y0 + height - .05, y0 + height, yaw=yaw + lid_yaw,
            center=(lx, lz), quads=quads)
    for i, hx in enumerate((-L * .45, L * .1)):
        for side in (-1, 1):
            edge = w * (.62 + (.38 * (hx + L) / (s + L)))
            px, pz = yaw_xz(hx, side * (edge + .015), yaw, cx, cz)
            slab(b, f'iron_{key}_handle_{i}_{side}', (.14, .035, .03), (px, y0 + height * .55, pz), yaw)


def coffin_stack(b):
    coffin(b, 'c0', (-.02, -.31), 0.0, 2, width=.54)
    coffin(b, 'c1', (.04, .31), 0.0, -3, width=.54, height=.38)
    coffin(b, 'c2', (.05, .02), .40, 9, width=.58)
    coffin(b, 'c3', (-.06, -.04), .80, -14, length=1.70, width=.52, height=.38, lid_shift=.16, lid_yaw=6)


BUILDERS = {
    'prop_sarcophagus_01': sarcophagus,
    'light_votive_stand_01': votive_stand,
    'prop_ossuary_shelf_01': ossuary_shelf,
    'prop_warden_statue_01': warden_statue,
    'prop_gas_main_valve_01': gas_main_valve,
    'prop_coffin_stack_01': coffin_stack,
}


def build_big_prop(asset):
    for registry in (BOXES, SKULLS, COFFINS, GAUGE):
        registry.clear()
    FLAMES.clear()
    builder = ModelBuilder(asset, modeling_mode='free', require_integer_dimensions=False)
    builder.add_group('root')
    BUILDERS[asset](builder)
    return builder


# ---------------------------------------------------------------------------
# Pintura
# ---------------------------------------------------------------------------

BASE = {'stone': 2.0, 'iron': 1.7, 'rust': 1.6, 'wood': 2.0, 'bone': 2.1, 'wax': 3.0, 'brass': 2.2,
        'glass': 0.6, 'dark': 1.0}


def _outline(name, p, normals, tone):
    """Borda clara no topo e junta escura embaixo e nas quinas verticais das caixas."""
    if name not in BOXES:
        return tone, np.zeros(len(p), bool)
    lo, hi = p.min(axis=0), p.max(axis=0)
    e = 1.2 / 128
    side = np.abs(normals[:, 1]) < .5
    top_edge = side & (p[:, 1] > hi[1] - e * 1.5)
    bottom = side & (p[:, 1] < lo[1] + e)
    corner = np.zeros(len(p), bool)
    for axis in (0, 2):
        near = (p[:, axis] < lo[axis] + e) | (p[:, axis] > hi[axis] - e)
        corner |= near & (np.abs(normals[:, axis]) < .5)
    top_rim = (normals[:, 1] > .5) & corner
    tone = np.where(top_edge | top_rim, tone + 1.1, tone)
    return tone, (bottom | (corner & side))


def paint_big_prop(painter, asset):
    build_big_prop(asset)  # refaz os registros (caixas, crânios, caixões)

    def sample(rows, name):
        p = np.asarray(rows.model_position, float) / U
        n = len(p)
        px, py = texel_xy(rows, n)
        normals = np.asarray(rows.model_normal, float)
        x, y, z = p.T
        material = name.split('_')[0]
        big = fbm(p, .22, 2, 91)
        small = value_noise(p, 1 / 48, 17)
        tone = BASE[material] + normals[:, 1] * .55 + normals[:, 2] * .15 + (big - .5) * .7
        tone += np.where(small > .88, -.6, 0) + np.where(small < .08, .5, 0)
        tone -= np.clip((.25 - y) / .25, 0, 1) * .7  # sombra de contato com o chão
        tone, joint = _outline(name, p, normals, tone)
        ramp = RAMP[material]
        extra = None

        if material == 'stone':
            moss = (fbm(p, .16, 2, 5) > .72) & (normals[:, 1] > -.2)
            if asset == 'prop_warden_statue_01':
                moss |= (fbm(p, .12, 2, 8) > .70) & (y < .9)
                # A figura é de pedra mais clara que o pedestal, para destacar a silhueta.
                if not name.startswith('stone_plinth') and name != 'stone_plaque':
                    tone = tone + .25
            extra = (moss, 'green', .2)
            crack = (np.abs(fbm(p, .35, 2, 44) - .5) < .006) & (fbm(p, .5, 1, 61) > .55)
            tone = np.where(crack, tone - 1.6, tone)
            if name == 'stone_band_top':
                inside = (normals[:, 1] > .5) & (np.abs(x) < .95) & (np.abs(z) < .34)
                tone = np.where(inside, -9, tone)
            if name == 'stone_body':
                frame = (np.abs(normals[:, 2]) > .5) & ((np.abs(np.abs(x) - .80) < .008) |
                                                         (np.abs(y - .28) < .008) | (np.abs(y - .62) < .008))
                frame &= (np.abs(x) < .81) & (y > .27) & (y < .63)
                medal = (np.abs(normals[:, 2]) > .5) & (np.abs(np.hypot(x, y - .45) - .11) < .012)
                tone = np.where(frame | medal, tone - 1.5, tone)
            if name == 'stone_hood':
                stump = normals[:, 1] > .6
                tone = np.where(stump, 3.2 + (small - .5) * 2, tone)
        if material == 'wood':
            key = name.split('_')[1]
            cx, cz, yaw, y0 = COFFINS[key]
            a = radians(-yaw)
            lx = (x - cx) * cos(a) - (z - cz) * sin(a)
            lz = (x - cx) * sin(a) + (z - cz) * cos(a)
            plank_side = np.abs(((y - y0) % .12) - .06) > .053
            plank_top = np.abs((lz % .13) - .065) > .058
            seam = np.where(np.abs(normals[:, 1]) > .5, plank_top, plank_side)
            grain = value_noise(np.stack([lx * 2, y * 30, lz * 30], 1), .5, 4)
            tone = tone + (grain - .5) * .5
            nail = (np.abs(normals[:, 1]) > .5) & (np.abs(np.abs(lx) - .78) < .012) & (np.abs((lz % .13) - .03) < .012)
            tone = np.where(seam, 0.2, np.where(nail, 4.2, tone))
        if material == 'iron':
            rust = (fbm(p, .09, 2, 23) > .70) | ((normals[:, 1] > .5) & (big > .66))
            extra = (rust, 'rust', -1.0)
        if material == 'bone':
            tone += .3
            key = name[len('bone_'):].split('_jaw')[0]
            if key in SKULLS and not name.endswith('_jaw'):
                sx, sy, sz, turn = SKULLS[key]
                a = radians(-turn)
                lx = (x - sx) * cos(a) - (z - sz) * sin(a)
                lz = (x - sx) * sin(a) + (z - sz) * cos(a)
                front = lz > .03
                eye = front & (np.hypot(np.abs(lx) - .034, y - sy - .07) < .022)
                nose = front & (np.abs(lx) < .010) & (y > sy + .025) & (y < sy + .048)
                tone = np.where(eye | nose, -9, tone)
            if name.startswith('bone_long'):
                end = np.abs(normals[:, 2]) > .6
                tone = np.where(end, tone + .7, tone - .3)
                tone = np.where(end & (np.hypot(*(p[:, :2] - p[:, :2].mean(0)).T) < .012), 1.0, tone)
        if material == 'wax':
            top = normals[:, 1] > .6
            tone = tone + .6 + .3 * np.sin(y * 300)
            if name.startswith('wax_candle'):
                wick = top & (np.hypot(x - x.mean(), z - z.mean()) < .007)
                tone = np.where(wick, -9, tone)
        if material == 'brass':
            if name == 'brass_gauge':
                gx, gy, gz = GAUGE['center']
                face = normals[:, 2] > .6
                r = np.hypot(x - gx, y - gy)
                dial = face & (r < .095)
                ticks = dial & (r > .075) & (np.cos(np.arctan2(y - gy, x - gx) * 10) > .8)
                needle = dial & (np.abs((x - gx) * .64 - (y - gy) * .77) < .007) & ((x - gx) * .77 + (y - gy) * .64 > -.01) & (r < .08)
                colors = pick_clean(RAMP['brass'], tone, px, py)
                colors = np.where(dial[:, None], RAMP['bone'][4], colors)
                colors = np.where((ticks | needle)[:, None], RAMP['abismo'][0], colors)
                colors = np.where((dial & (r < .012))[:, None], RAMP['brass'][1], colors)
                return colors
        if material == 'glass':
            tone = np.where(np.abs(normals[:, 1]) < .5, .8 + (np.abs(x - x.mean()) < .02) * 1.2, .5)
            ramp = RAMP['dark']

        if material == 'dark':
            ramp = RAMP['dark']
        dark = tone < -5
        # Áreas chapadas (lição do Cleaners): o tom vira inteiro, sem pontilhado espalhado.
        tone = np.round(tone + (BAYER2[py % 2, px % 2] - .5) * .12)
        colors = pick_clean(ramp, tone, px, py)
        if extra is not None:
            mask, other, shift = extra
            colors = np.where(mask[:, None], pick_clean(RAMP[other], tone + shift, px, py), colors)
        colors = np.where(joint[:, None], RAMP['abismo'][1], colors)
        colors = np.where(dark[:, None], RAMP['abismo'][0], colors)
        return colors

    for element in painter.all_elements():
        element.paint_surface_arrays(partial(sample, name=element.name))

