"""Objetos de mão do velador (v2.1, 07/12): a vela de mão e o revólver da Era do Gás.

Como no velador, cada peça termina em `__<osso>`. O script `Penumbra/tools/build_held_items_rig.py`
(Blender) cria o esqueleto pequeno de cada objeto, prende as peças e grava as animações.

Origem = onde a mão segura. Medidas em metros, frente = +Z (o jogo gira 180° para o cano ir a -Z).
- prop_hand_candle_01 (SM_Prop_HandCandle_01): castiçal de mão de latão com alça de dedo,
  vela com escorridos e pavio. Ossos: root (alça), candle (vela), wick (pavio), flame (chama).
- weapon_revolver_01 (SM_Wep_Revolver_01): revólver de seis tiros, cano octogonal com
  faixa de latão, tambor estriado, cão, gatilho, guarda-mato de latão e cabo de madeira em bico.
  Ossos: root (cabo), cylinder (tambor), hammer (cão), trigger (gatilho).
"""
from __future__ import annotations

from functools import partial
from math import cos, pi, sin, tau

import numpy as np

from lib import MeshDraft, ModelBuilder
from penumbra_lib.big_props import RAMP, BAYER2, U, m, pick_clean
from penumbra_lib.stone_paint import fbm, texel_xy, value_noise
from penumbra_lib.velador import stack

# ---------------------------------------------------------------------------
# Vela de mão
# ---------------------------------------------------------------------------

DISH_Z = .085  # centro do prato, à frente da alça


def loop(b, name, center, radius, width, depth, *, count=10, parent='root'):
    """Argola em pé no plano YZ (o dedo entra pelo eixo X), com furo de verdade."""
    draft = MeshDraft(closed=True)
    x, y, z = center
    for j, d in enumerate((-.5 * depth, .5 * depth)):
        for k, inset in enumerate((0, width)):
            for i in range(count):
                t = tau * i / count
                draft.vertex(f'v{j}{k}{i}', m(x + d, y + (radius - inset) * sin(t), z + (radius - inset) * cos(t)))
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


def hand_candle(b):
    Y = partial(stack, b, axis='y')
    z = DISH_Z
    # Prato com borda levantada e o copo que segura a vela.
    Y('brass_dish__root', [((0, -.032, z), .042, .042), ((0, -.026, z), .062, .062),
                           ((0, -.016, z), .067, .067), ((0, -.012, z), .061, .061)], sides=14)
    Y('brass_socket__root', [((0, -.013, z), .026, .026), ((0, .010, z), .024, .024),
                             ((0, .016, z), .031, .031), ((0, .019, z), .029, .029)], sides=10)
    # Alça: argola para o dedo e uma aba para o polegar em cima.
    loop(b, 'brass_loop__root', (0, -.018, .0), .022, .007, .012)
    stack(b, 'brass_arm__root', [((0, -.020, .014), .006, .004), ((0, -.020, .026), .006, .004)], axis='z', sides=6)
    b.add_box('brass_thumbrest__root', 'root', size=m(.022, .005, .030), at=m(0, .0065, .004), native=False)
    # Poça de cera no prato, fora do centro.
    Y('wax_pool__root', [((.012, -.0135, z + .01), .042, .036), ((.012, -.0085, z + .01), .036, .031)], sides=10)
    # Vela meio gasta, topo derretido, com três escorridos.
    Y('wax_candle__candle', [((0, .014, z), .021, .021), ((0, .10, z), .0205, .0205),
                             ((0, .138, z), .0195, .0195), ((0, .146, z), .016, .016)], sides=10)
    for i, (ang, top, low) in enumerate(((.5, .145, .085), (2.4, .142, .105), (4.3, .144, .064))):
        cx, cz = .0195 * cos(ang), z + .0195 * sin(ang)
        Y(f'wax_drip{i}__candle', [((cx, top, cz), .006, .006), ((cx * 1.04, low + .012, cz), .005, .005),
                                   ((cx * 1.08, low + .004, cz), .0075, .0075), ((cx * 1.08, low, cz), .003, .003)],
          sides=6)
    stack(b, 'dark_wick__wick', [((0, .140, z), .0025, .0025), ((0, .163, z + .003), .002, .002)], axis='y', sides=4)


# ---------------------------------------------------------------------------
# Revólver
# ---------------------------------------------------------------------------

G = np.array((0, .025, .048))  # leva o centro do cabo para a origem
BORE_Y = .055


def g(*p):
    return tuple(np.array(p, float) + G)


def gbox(b, name, size, center):
    b.add_box(name, 'root', size=m(*size), at=m(*g(*center)), native=False)


def revolver(b):
    Z = partial(stack, b, axis='z')
    Y = partial(stack, b, axis='y')
    oct_phase = pi / 8
    # Cano octogonal, boca levemente alargada, faixa de latão, alça de mira e trilho em cima.
    Z('iron_barrel__root', [(g(0, BORE_Y, .052), .0135, .0135), (g(0, BORE_Y, .196), .0122, .0122)],
      sides=8, phase=oct_phase)
    Z('iron_muzzle__root', [(g(0, BORE_Y, .193), .0142, .0142), (g(0, BORE_Y, .206), .0145, .0145)],
      sides=8, phase=oct_phase)
    Z('brass_band__root', [(g(0, BORE_Y, .118), .0148, .0148), (g(0, BORE_Y, .131), .0148, .0148)],
      sides=8, phase=oct_phase)
    gbox(b, 'iron_sight__root', (.004, .010, .012), (0, .0715, .192))
    gbox(b, 'iron_rib__root', (.007, .006, .13), (0, .069, .122))
    # Vareta do extrator e a capa dela, por baixo do cano.
    Z('iron_ejector__root', [(g(0, .036, .058), .0052, .0052), (g(0, .036, .175), .0052, .0052)], sides=6)
    Z('iron_ejector_head__root', [(g(0, .036, .175), .0068, .0068), (g(0, .036, .183), .0068, .0068)], sides=6)
    gbox(b, 'iron_ejector_case__root', (.013, .015, .062), (0, .039, .088))
    # Armação: tira de cima, base de latão, luva do cano e escudo atrás do tambor.
    gbox(b, 'iron_topstrap__root', (.026, .009, .094), (0, .0745, .004))
    gbox(b, 'brass_frame__root', (.031, .019, .096), (0, .0245, .004))
    gbox(b, 'iron_lug__root', (.032, .046, .022), (0, .050, .044))
    gbox(b, 'iron_shield__root', (.033, .052, .022), (0, .047, -.045))
    # Tambor de seis tiros (estrias pintadas) com o eixo na frente.
    Z('iron_cylinder__cylinder', [(g(0, .051, -.032), .0185, .0185), (g(0, .051, -.029), .0205, .0205),
                                  (g(0, .051, .029), .0205, .0205), (g(0, .051, .032), .0185, .0185)], sides=12)
    # Cão com espora serrilhada.
    gbox(b, 'iron_hammer__hammer', (.009, .020, .016), (0, .083, -.054))
    gbox(b, 'iron_spur__hammer', (.010, .006, .013), (0, .0895, -.066))
    # Gatilho e guarda-mato de latão.
    gbox(b, 'iron_trigger__trigger', (.005, .021, .006), (0, .007, .003))
    loop(b, 'brass_guard__root', g(0, .010, .006), .019, .0045, .008, count=12)
    # Cabo em bico de pássaro: desce e volta para trás, com chapa de latão na ponta.
    Y('wood_grip__root', [(g(0, .021, -.033), .0158, .025), (g(0, -.010, -.044), .0172, .026),
                          (g(0, -.044, -.056), .0178, .027), (g(0, -.070, -.067), .0165, .024)], sides=8)
    Y('brass_butt__root', [(g(0, -.069, -.068), .0172, .0245), (g(0, -.081, -.071), .0155, .021),
                           (g(0, -.086, -.071), .010, .014)], sides=8)
    gbox(b, 'iron_backstrap__root', (.012, .006, .016), (0, .0235, -.058))


BUILDERS = {'prop_hand_candle_01': hand_candle, 'weapon_revolver_01': revolver}


def build_held_item(asset):
    b = ModelBuilder(asset, modeling_mode='free', require_integer_dimensions=False)
    b.add_group('root')
    BUILDERS[asset](b)
    return b


# ---------------------------------------------------------------------------
# Pintura
# ---------------------------------------------------------------------------

BASE = {'iron': 1.9, 'brass': 2.4, 'wood': 2.2, 'wax': 3.0, 'dark': .6}


def paint_held_item(painter, asset):
    def sample(rows, name):
        p = np.asarray(rows.model_position, float) / U
        n = len(p)
        px, py = texel_xy(rows, n)
        nr = np.asarray(rows.model_normal, float)
        x, y, z = p.T
        part = name.split('__')[0]
        material = part.split('_')[0]
        big = fbm(p, .05, 2, 7)
        tone = BASE[material] + nr[:, 1] * .6 + nr[:, 2] * .15 + (big - .5) * .5
        ramp = RAMP[material]
        if material == 'brass':
            # Latão gasto: brilho nas quinas de cima, escuro nos fundos.
            tone = tone + np.where(nr[:, 1] > .6, .5, 0) - np.where(nr[:, 1] < -.5, .7, 0)
        if part == 'iron_cylinder':
            # Seis estrias e as bocas das câmaras na frente.
            ang = np.arctan2(y - (BORE_Y - .004 + G[1]), x)
            flute = (np.abs(nr[:, 2]) < .5) & (np.abs(((ang / tau * 6) % 1) - .5) < .14)
            tone = np.where(flute, tone - 1.2, tone)
            front = nr[:, 2] > .5
            hole = np.zeros(n, bool)
            for k in range(6):
                a = tau * k / 6 + pi / 6
                hole |= np.hypot(x - .012 * cos(a), y - (.051 + G[1]) - .012 * sin(a)) < .0045
            tone = np.where(front & hole, -5, tone)
        if part == 'iron_muzzle':
            bore = (nr[:, 2] > .5) & (np.hypot(x, y - (BORE_Y + G[1])) < .006)
            tone = np.where(bore, -5, tone)
        if part == 'iron_spur':
            tone = np.where((nr[:, 1] > .5) & ((px % 2) == 0), tone - 1, tone + .4)
        if part == 'wood_grip':
            # Xadrez entalhado nas laterais, moldura lisa em volta.
            side = np.abs(nr[:, 0]) > .6
            inner = side & (y > -.04 + G[1] - .04) & (y < .01 + G[1])
            check = inner & (((px + py) % 3 == 0) | ((px - py) % 3 == 0))
            tone = np.where(check, tone - .9, tone + .2)
            tone = tone + (value_noise(np.stack([x * 4, y * 40, z * 40], 1), .5, 9) - .5) * .5
        if material == 'wax':
            tone = tone + np.where(nr[:, 1] > .6, .6, 0) - np.clip((.10 - (y - .0)) * 4, 0, .6)
        if part == 'dark_wick':
            tone = tone * 0 + .3
        tone = np.round(tone + (BAYER2[py % 2, px % 2] - .5) * .12)
        return pick_clean(ramp, tone, px, py)

    for element in painter.all_elements():
        element.paint_surface_arrays(partial(sample, name=element.name))
