"""Monstros v2 do Penumbra (guia v2, prompts 2 a 8 de docs/arte/prompts-personagens.md, variante A).

Humanoides (corredor, cuspidor, brutamontes, sombra, apagador): modelados em pose T sobre o esqueleto
do UAL no tamanho do manequim (1,83 m), como o velador. O Blender (`Penumbra/tools/build_monsters_rig.py`)
prende cada peça ao osso do sufixo `__<osso>`, escala para a altura de cada um e junta as animações.
Quadrúpedes (enxame e rastejante): esqueleto próprio, descrito em QUAD_BONES e montado no Blender.

Frente = +Z, esquerda = +X, metros. Materiais pelo prefixo: bone, flesh, glow (ciano abissal, emissivo),
cloth, soot, iron, stone, leather, wax.
"""
from __future__ import annotations

from functools import partial
from math import cos, sin, tau

import numpy as np

from lib import ModelBuilder
from penumbra_lib.big_props import RAMP, BAYER2, U, pick_clean
from penumbra_lib.stone_paint import _rgb, fbm, texel_xy, value_noise
from penumbra_lib.velador import block, stack

SY, AZ = 1.441, -0.068  # altura e profundidade dos braços na pose T do UAL

RAMP_M = dict(RAMP)
RAMP_M['flesh'] = _rgb(['#1f1218', '#341d27', '#4d2b38', '#6b3d4b', '#8c5560'])
RAMP_M['glow'] = _rgb(['#0b2a2e', '#1f6f70', '#48ecee', '#c8fbf6'])
RAMP_M['cloth'] = _rgb(['#090b18', '#121730', '#1e2648', '#2f3a66', '#4a5788'])
RAMP_M['soot'] = _rgb(['#07080c', '#0d1018', '#16181d', '#262a31', '#3c414b'])
RAMP_M['leather'] = _rgb(['#22181a', '#3a2828', '#563c37', '#7a5a4c', '#a08068'])
RAMP_M['skin'] = _rgb(['#283041', '#3b4558', '#5a6577', '#8590a0'])


def spike(b, name, base, tip, r=.025, sides=4):
    stack(b, name, [(base, r, r), (tip, .004, .004)], axis='y', sides=sides) if abs(tip[1] - base[1]) > 1e-6 \
        else stack(b, name, [(base, r, r), (tip, .004, .004)], axis='x', sides=sides)


def limb(b, name, a, c, r, sides=6, r2=None):
    """Barra entre dois pontos. Só eixos Y ou X (pose T)."""
    axis = 'y' if abs(c[1] - a[1]) > abs(c[0] - a[0]) else 'x'
    stack(b, name, [(a, r, r), (c, r2 or r, r2 or r)], axis=axis, sides=sides)


# ---------------------------------------------------------------------------
# Esqueleto-base humanoide (corredor, cuspidor, brutamontes)
# ---------------------------------------------------------------------------

def bone_body(b, *, arm_r=.03, leg_r=.035, claws=.12, ribs=(.15, .19, .11), sides=6):
    Y = partial(stack, b, axis='y')
    Y('bone_pelvis__pelvis', [((0, .85, -.03), .10, .07), ((0, .93, -.03), .17, .10), ((0, .99, -.04), .12, .07)], sides=8)
    Y('bone_spine__spine_01', [((0, .99, -.07), .035, .035), ((0, 1.18, -.08), .035, .035)], sides=6)
    rx, ry, rz = ribs
    Y('bone_ribs__spine_03', [((0, 1.15, -.03), rx * .8, rz * .8), ((0, 1.30, -.03), ry, rz * 1.25),
                              ((0, 1.44, -.04), rx, rz), ((0, 1.48, -.05), rx * .5, rz * .6)], sides=10)
    Y('bone_neck__neck_01', [((0, 1.47, -.03), .035, .035), ((0, 1.57, -.01), .03, .03)], sides=6)
    for side, s in (('l', 1), ('r', -1)):
        limb(b, f'bone_clavicle_{side}__clavicle_{side}', (.04 * s, 1.45, -.03), (.20 * s, 1.45, -.06), .025, sides=sides)
        limb(b, f'bone_humerus_{side}__upperarm_{side}', (.18 * s, SY, AZ), (.47 * s, SY, AZ), arm_r, r2=arm_r * .85,
             sides=sides)
        limb(b, f'bone_radius_{side}__lowerarm_{side}', (.46 * s, SY, AZ), (.74 * s, SY, AZ), arm_r * .85, r2=arm_r * .75,
             sides=sides)
        block(b, f'bone_palm_{side}__hand_{side}', (.11, .03, .085), (.79 * s, SY - .005, -.06))
        for k, dz in enumerate((-.025, 0, .025)):
            limb(b, f'bone_claw_{side}{k}__middle_01_{side}', (.84 * s, SY - .005, -.06 + dz),
                 ((.84 + claws) * s, SY - .005, -.06 + dz), .01, sides=4)
        limb(b, f'bone_femur_{side}__thigh_{side}', (.089 * s, .93, 0), (.089 * s, .53, 0), leg_r, r2=leg_r * .85,
             sides=sides)
        # A tíbia entra no pé: sem fresta no tornozelo quando a perna anda.
        limb(b, f'bone_tibia_{side}__calf_{side}', (.089 * s, .535, 0), (.089 * s, .05, -.03), leg_r * .85, r2=leg_r * .7,
             sides=sides)
        block(b, f'bone_foot_{side}__foot_{side}', (.08, .05, .20), (.089 * s, .03, .04))
        block(b, f'bone_toes_{side}__ball_{side}', (.08, .03, .08), (.089 * s, .018, .18))


def eyes(b, y, z, gap=.035, size=.022, bone='Head'):
    for side, s in (('l', 1), ('r', -1)):
        block(b, f'glow_eye_{side}__{bone}', (size, size * .8, .01), (gap * s, y, z))


def runner(b):
    """Corredor (1,6 m): crânio de lobo, orelhas de osso, espinhos no alto das costas, lâmina no braço."""
    bone_body(b, arm_r=.028, leg_r=.032)
    # Crânio alongado ao longo de Z (focinho para a frente): anéis no plano XY.
    _zstack(b, 'bone_skull__Head', [((0, 1.66, -.11), .055, .055), ((0, 1.665, -.04), .085, .085),
                                    ((0, 1.65, .06), .065, .07), ((0, 1.62, .18), .03, .035)])
    _zstack(b, 'bone_jaw__Head', [((0, 1.585, -.02), .05, .02), ((0, 1.575, .16), .025, .015)], sides=4)
    for side, s in (('l', 1), ('r', -1)):
        spike(b, f'bone_ear_{side}__Head', (.05 * s, 1.72, -.06), (.07 * s, 1.83, -.09), r=.022)
        stack(b, f'flesh_shoulder_{side}__upperarm_{side}', [((.20 * s, SY, AZ), .06, .065), ((.32 * s, SY, AZ), .045, .05)],
              axis='x', sides=6)
        stack(b, f'flesh_hip_{side}__thigh_{side}', [((.09 * s, .92, 0), .06, .065), ((.09 * s, .75, 0), .045, .05)],
              axis='y', sides=6)
    for k, y in enumerate((1.30, 1.37, 1.44)):
        spike(b, f'bone_back_spike_{k}__spine_03', (0, y, -.16), (0, y + .09, -.25), r=.022)
    # Antebraço direito virou uma lâmina curva de osso.
    stack(b, 'bone_blade__lowerarm_r', [((-.60, SY, AZ), .03, .03), ((-.80, SY + .02, AZ), .045, .02),
                                        ((-1.02, SY + .05, AZ), .03, .014), ((-1.16, SY + .10, AZ), .006, .006)],
          axis='x', sides=4)
    eyes(b, 1.672, .10, gap=.05, size=.018)


def _zstack(b, name, rings, sides=8, parent='root'):
    """Como `stack`, mas com os anéis no plano XY, ao longo de Z (crânios, focinhos)."""
    from lib import MeshDraft
    from penumbra_lib.big_props import m
    draft = MeshDraft(closed=True)
    pts = {}
    centers = [np.array(c, float) for c, _, _ in rings]
    for i, (c, ra, rb) in enumerate(rings):
        for k in range(sides):
            t = tau * k / sides
            pts[f'v{i}_{k}'] = centers[i] + (ra * cos(t), rb * sin(t), 0)
    pts['c0'], pts['c1'] = centers[0], centers[-1]
    for key, p in pts.items():
        draft.vertex(key, m(*p))

    def add(fid, ids, out):
        p = [pts[k] for k in ids]
        if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), out) < 0:
            ids = list(reversed(ids))
        draft.face(fid, ids)

    last = len(rings) - 1
    for i in range(last):
        mid = (centers[i] + centers[i + 1]) / 2
        for k in range(sides):
            n = (k + 1) % sides
            ids = [f'v{i}_{k}', f'v{i}_{n}', f'v{i + 1}_{n}', f'v{i + 1}_{k}']
            add(f's{i}_{k}', ids, np.mean([pts[x] for x in ids], axis=0) - mid)
    for cap, ring, away in (('c0', 0, centers[0] - centers[1]), ('c1', last, centers[-1] - centers[-2])):
        for k in range(sides):
            add(f'{cap}_{k}', [cap, f'v{ring}_{k}', f'v{ring}_{(k + 1) % sides}'], away)
    draft.anchor('base', (0, 0, 0))
    b.add_mesh(name, parent, draft, pivot='base', allow_triangles=True, no_overlap_check=True)


def spitter(b):
    """Cuspidor (1,9 m): ghoul magro, garras longas, espinhos nos ombros, bolsa ciano no peito."""
    bone_body(b, arm_r=.026, leg_r=.032, claws=.20)
    _zstack(b, 'bone_skull__Head', [((0, 1.66, -.10), .06, .06), ((0, 1.67, -.03), .09, .095),
                                    ((0, 1.65, .06), .075, .08), ((0, 1.62, .11), .045, .04)])
    _zstack(b, 'bone_jaw__Head', [((0, 1.55, -.02), .055, .02), ((0, 1.50, .10), .04, .015)], sides=4)
    stack(b, 'glow_sac__Throat', [((0, 1.12, .04), .07, .07), ((0, 1.24, .07), .13, .12), ((0, 1.38, .05), .09, .09)],
          axis='y', sides=10)
    for side, s in (('l', 1), ('r', -1)):
        for k in range(3):
            spike(b, f'bone_shoulder_spike_{side}{k}__clavicle_{side}', ((.10 + .05 * k) * s, 1.47, -.07),
                  ((.12 + .06 * k) * s, 1.60 - .03 * k, -.10), r=.02)
        stack(b, f'flesh_shoulder_{side}__upperarm_{side}', [((.19 * s, SY, AZ), .07, .075), ((.36 * s, SY, AZ), .045, .05)],
              axis='x', sides=6)
        stack(b, f'flesh_forearm_{side}__lowerarm_{side}', [((.50 * s, SY, AZ), .05, .055), ((.68 * s, SY, AZ), .035, .04)],
              axis='x', sides=6)
        stack(b, f'flesh_hip_{side}__thigh_{side}', [((.09 * s, .936, 0), .065, .07), ((.09 * s, .74, 0), .045, .05)],
              axis='y', sides=6)
    for k, y in enumerate((1.20, 1.30, 1.40)):
        spike(b, f'bone_back_spike_{k}__spine_03', (0, y, -.17), (0, y + .07, -.27), r=.022)
    eyes(b, 1.672, .115, gap=.034, size=.02)


def brute(b):
    """Brutamontes (2,6 m): esqueleto gigante coberto de carne, corcunda de lápide, punhos de pedra."""
    bone_body(b, arm_r=.045, leg_r=.05, claws=.06, ribs=(.19, .23, .14), sides=8)
    Y = partial(stack, b, axis='y')
    X = partial(stack, b, axis='x')
    _zstack(b, 'bone_skull__Head', [((0, 1.67, -.10), .08, .08), ((0, 1.68, -.02), .12, .12),
                                    ((0, 1.65, .08), .10, .10), ((0, 1.62, .12), .07, .06)], sides=10)
    _zstack(b, 'bone_jaw__Head', [((0, 1.56, -.04), .10, .035), ((0, 1.55, .135), .085, .03)], sides=6)
    block(b, 'glow_gem__Head', (.04, .04, .02), (0, 1.74, .115))
    Y('flesh_chest__spine_03', [((0, 1.12, -.03), .15, .11), ((0, 1.26, -.02), .21, .15), ((0, 1.40, -.04), .19, .13)],
      sides=12)
    Y('flesh_belly__spine_01', [((0, .955, -.03), .16, .12), ((0, 1.08, -.01), .19, .15), ((0, 1.19, -.025), .15, .11)],
      sides=12)
    # Corcunda: uma lápide inteira cravada nas costas.
    Y('stone_hump__spine_03', [((0, 1.16, -.19), .15, .07), ((0, 1.32, -.25), .25, .12), ((0, 1.50, -.24), .23, .11),
                               ((0, 1.62, -.19), .10, .06)], sides=12)
    Y('iron_collar__neck_01', [((0, 1.465, -.03), .135, .115), ((0, 1.525, -.03), .135, .115)], sides=10)
    block(b, 'stone_tablet__spine_03', (.24, .26, .05), (0, 1.27, .176))
    block(b, 'leather_loin_front__pelvis', (.22, .30, .03), (0, .78, .09))
    block(b, 'leather_loin_back__pelvis', (.24, .34, .03), (0, .76, -.14))
    for side, s in (('l', 1), ('r', -1)):
        # Laje de túmulo presa ao antebraço por cintas de ferro; o punho é um bloco de pedra.
        X(f'stone_slab_{side}__lowerarm_{side}', [((.42 * s, SY, AZ), .13, .11), ((.50 * s, SY, AZ), .16, .14),
                                                  ((.70 * s, SY, AZ), .16, .14), ((.76 * s, SY, AZ), .12, .10)],
          sides=8, phase=tau / 16)
        for k, x in enumerate((.48, .655)):
            X(f'iron_band_{side}{k}__lowerarm_{side}', [((x * s, SY, AZ), .175, .155), ((x * s + .04 * s, SY, AZ), .175, .155)],
              sides=8, phase=tau / 16)
        block(b, f'stone_fist_{side}__hand_{side}', (.15, .15, .16), (.83 * s, SY, -.065))
        Y(f'stone_pauldron_{side}__clavicle_{side}', [((.22 * s, 1.46, -.06), .16, .16), ((.23 * s, 1.56, -.06), .15, .15),
                                                     ((.22 * s, 1.62, -.06), .08, .08)], sides=8)
        for k in range(2):
            spike(b, f'bone_pauldron_spike_{side}{k}__clavicle_{side}', ((.20 + .08 * k) * s, 1.62, -.10 + .07 * k),
                  ((.24 + .10 * k) * s, 1.78 - .04 * k, -.13 + .07 * k), r=.03, sides=6)
        spike(b, f'bone_horn_{side}__Head', (.09 * s, 1.73, -.05), (.20 * s, 1.86, -.12), r=.035, sides=6)
        X(f'flesh_upperarm_{side}__upperarm_{side}', [((.185 * s, SY, AZ), .09, .095), ((.30 * s, SY, AZ), .105, .11),
                                                      ((.44 * s, SY, AZ), .07, .075)], sides=10)
        Y(f'flesh_thigh_{side}__thigh_{side}', [((.09 * s, .92, 0), .085, .09), ((.09 * s, .78, 0), .095, .10),
                                                ((.09 * s, .60, 0), .065, .07)], sides=10)
        Y(f'flesh_calf_{side}__calf_{side}', [((.09 * s, .52, -.005), .07, .075), ((.09 * s, .38, -.01), .08, .085),
                                              ((.09 * s, .16, -.025), .055, .06)], sides=10)
        block(b, f'stone_knee_{side}__calf_{side}', (.15, .12, .09), (.09 * s, .55, .065))
        block(b, f'stone_boot_{side}__foot_{side}', (.16, .09, .28), (.089 * s, .046, .06))
    eyes(b, 1.685, .13, gap=.045, size=.024)


def shade(b):
    """Sombra (2,0 m): cavalheiro esticado de cartola e fraque; rosto é um vazio com dois olhos."""
    Y = partial(stack, b, axis='y')
    Y('cloth_hips__pelvis', [((0, .86, -.02), .17, .13), ((0, 1.04, -.02), .16, .12)])
    Y('cloth_waist__spine_01', [((0, 1.02, -.02), .15, .115), ((0, 1.24, -.025), .17, .125)])
    Y('cloth_chest__spine_03', [((0, 1.22, -.025), .18, .13), ((0, 1.40, -.03), .21, .14), ((0, 1.50, -.04), .10, .08)])
    Y('cloth_collar__neck_01', [((0, 1.46, -.02), .09, .09), ((0, 1.58, -.01), .085, .085)])
    Y('soot_face__Head', [((0, 1.55, .0), .08, .085), ((0, 1.66, .0), .095, .10), ((0, 1.76, -.01), .085, .09)])
    Y('cloth_hat_brim__Head', [((0, 1.755, -.01), .17, .16), ((0, 1.775, -.01), .17, .16)], sides=12)
    Y('cloth_hat__Head', [((0, 1.77, -.01), .095, .095), ((.01, 1.90, -.02), .10, .10), ((.035, 2.03, -.03), .105, .105)],
      sides=10)
    eyes(b, 1.67, .095, gap=.03, size=.016)
    for side, s in (('l', 1), ('r', -1)):
        dy = 0 if s > 0 else .007
        Y(f'cloth_tail_{side}__thigh_{side}', [((.09 * s, 1.02 + dy, -.03), .10, .14), ((.10 * s, .60, -.05), .11, .15),
                                               ((.11 * s, .22 + dy, -.08), .12, .15)])
        Y(f'cloth_leg_{side}__calf_{side}', [((.089 * s, .54, 0), .05, .055), ((.089 * s, .09, -.03), .042, .05)], sides=6)
        block(b, f'leather_shoe_{side}__foot_{side}', (.09, .07, .24), (.089 * s, .035, .05))
        stack(b, f'cloth_arm_{side}__upperarm_{side}', [((.15 * s, SY, AZ), .07, .072), ((.475 * s, SY, AZ), .055, .058)],
              axis='x')
        stack(b, f'cloth_forearm_{side}__lowerarm_{side}', [((.455 * s, SY, AZ), .055, .058), ((.73 * s, SY, AZ), .05, .052)],
              axis='x')
        block(b, f'soot_hand_{side}__hand_{side}', (.11, .05, .08), (.79 * s, SY - .005, -.06))
        for k, dz in enumerate((-.03, -.01, .01, .03)):
            limb(b, f'soot_finger_{side}{k}__middle_01_{side}', (.84 * s, SY - .005, -.06 + dz),
                 (1.02 * s, SY - .01, -.06 + dz), .009, sides=4)


def snuffer(b):
    """Apagador (2,2 m): cabeça de apagador de vela gigante caída sobre o peito, batina de fuligem."""
    Y = partial(stack, b, axis='y')
    Y('soot_robe__pelvis', [((0, .80, -.02), .19, .15), ((0, 1.04, -.02), .17, .13)])
    Y('soot_torso__spine_03', [((0, 1.02, -.02), .16, .12), ((0, 1.38, -.04), .19, .13), ((0, 1.50, -.05), .10, .08)])
    Y('skin_neck__neck_01', [((0, 1.46, -.02), .045, .045), ((0, 1.60, .02), .04, .04)], sides=6)
    # O cone desce na frente do peito: boca aberta para baixo, cheia de olhos.
    Y('iron_cone__Head', [((0, 1.18, .14), .24, .24), ((0, 1.40, .10), .17, .17), ((0, 1.62, .05), .09, .09),
                          ((0, 1.78, .02), .04, .04)], sides=12)
    Y('soot_mantle__spine_03', [((0, 1.28, -.05), .29, .17), ((0, 1.42, -.06), .27, .16), ((0, 1.515, -.07), .16, .10)],
      sides=10)
    Y('iron_finial__Head', [((0, 1.775, .02), .025, .025), ((0, 1.86, .02), .006, .006)], sides=4)
    for side, s in (('l', 1), ('r', -1)):
        dy = 0 if s > 0 else .007
        Y(f'soot_skirt_{side}__thigh_{side}', [((.10 * s, 1.00 + dy, -.02), .13, .17), ((.11 * s, .75, -.025), .14, .18),
                                               ((.12 * s, .45, -.03), .155, .195), ((.14 * s, .12 + dy, -.04), .17, .21)],
          sides=10)
        Y(f'skin_shin_{side}__calf_{side}', [((.089 * s, .50, 0), .035, .035), ((.089 * s, .09, -.03), .03, .03)], sides=6)
        block(b, f'skin_foot_{side}__foot_{side}', (.09, .04, .24), (.089 * s, .022, .05))
        stack(b, f'soot_sleeve_{side}__upperarm_{side}', [((.15 * s, SY, AZ), .075, .075), ((.47 * s, SY, AZ), .07, .07)],
              axis='x')
        stack(b, f'soot_sleeve_low_{side}__lowerarm_{side}', [((.455 * s, SY, AZ), .07, .07), ((.70 * s, SY, AZ), .085, .085)],
              axis='x')
        block(b, f'skin_hand_{side}__hand_{side}', (.11, .04, .08), (.79 * s, SY - .005, -.06))
        for k, dz in enumerate((-.03, -.01, .01, .03)):
            limb(b, f'wax_finger_{side}{k}__middle_01_{side}', (.84 * s, SY - .005, -.06 + dz),
                 (1.06 * s, SY - .015, -.06 + dz), .01, sides=4)


# ---------------------------------------------------------------------------
# Quadrúpedes: esqueleto próprio (cabeça, cauda e ponta em metros, pai)
# ---------------------------------------------------------------------------

QUAD_BONES = {
    'swarm': {
        'root': ((0, 0, 0), (0, .05, 0), None),
        'body': ((0, .14, -.10), (0, .15, .06), 'root'),
        'head': ((0, .15, .06), (0, .15, .20), 'body'),
        'jaw': ((0, .12, .08), (0, .11, .20), 'head'),
        'tail_1': ((0, .14, -.11), (0, .12, -.25), 'body'),
        'tail_2': ((0, .12, -.25), (0, .08, -.40), 'tail_1'),
        'leg_fl': ((.05, .13, .03), (.07, 0, .05), 'body'),
        'leg_fr': ((-.05, .13, .03), (-.07, 0, .05), 'body'),
        'leg_bl': ((.05, .13, -.08), (.07, 0, -.07), 'body'),
        'leg_br': ((-.05, .13, -.08), (-.07, 0, -.07), 'body'),
    },
    'crawler': {
        'root': ((0, 0, 0), (0, .1, 0), None),
        'hips': ((0, .52, -.40), (0, .55, -.15), 'root'),
        'chest': ((0, .55, -.15), (0, .60, .25), 'hips'),
        'neck': ((0, .60, .25), (0, .62, .40), 'chest'),
        'head': ((0, .62, .40), (0, .60, .62), 'neck'),
        'jaw': ((0, .56, .44), (0, .52, .64), 'head'),
        'arm_l': ((.16, .58, .22), (.24, .30, .30), 'chest'),
        'fore_l': ((.24, .30, .30), (.22, .02, .40), 'arm_l'),
        'arm_r': ((-.16, .58, .22), (-.24, .30, .30), 'chest'),
        'fore_r': ((-.24, .30, .30), (-.22, .02, .40), 'arm_r'),
        'thigh_l': ((.12, .50, -.42), (.20, .28, -.30), 'hips'),
        'shin_l': ((.20, .28, -.30), (.18, .02, -.46), 'thigh_l'),
        'thigh_r': ((-.12, .50, -.42), (-.20, .28, -.30), 'hips'),
        'shin_r': ((-.20, .28, -.30), (-.18, .02, -.46), 'thigh_r'),
    },
}


def _seg(b, name, a, c, r, sides=4, r2=None):
    """Barra entre dois pontos quaisquer (sweep)."""
    from lib import Path3D, Profile
    from penumbra_lib.big_props import m
    b.add_sweep(name, 'root', path=Path3D.polyline([m(*a), m(*c)]),
                profile=Profile.circle(r * U, segments=sides), allow_cap_triangles=True, no_overlap_check=True)


def swarm(b):
    """Enxame: rato de osso (0,4 m) de crânio grande, coração ciano entre as costelas."""
    _zstack(b, 'bone_ribs__body', [((0, .15, -.10), .03, .03), ((0, .15, -.03), .055, .06), ((0, .15, .05), .04, .045)],
            sides=8)
    block(b, 'glow_heart__body', (.035, .035, .035), (0, .15, -.02))
    _zstack(b, 'bone_skull__head', [((0, .16, .05), .045, .045), ((0, .165, .10), .06, .06), ((0, .15, .19), .02, .02)],
            sides=8)
    _zstack(b, 'bone_jaw__jaw', [((0, .118, .08), .03, .01), ((0, .115, .20), .015, .008)], sides=4)
    for side, s in (('l', 1), ('r', -1)):
        block(b, f'glow_eye_{side}__head', (.014, .012, .006), (.03 * s, .18, .145))
        for leg, z in (('f', .03), ('b', -.08)):
            _seg(b, f'bone_leg_{leg}{side}__leg_{leg}{side}', (.05 * s, .13, z), (.075 * s, .005, z + .02), .009)
    _seg(b, 'bone_tail_1__tail_1', (0, .14, -.11), (0, .12, -.25), .012)
    _seg(b, 'bone_tail_2__tail_2', (0, .12, -.25), (0, .08, -.40), .008)
    block(b, 'flesh_fur__body', (.07, .025, .08), (0, .19, -.05))


def crawler(b):
    """Rastejante (1,4 m de comprimento, 0,6 m de altura): esqueleto que caça de quatro."""
    _zstack(b, 'bone_pelvis__hips', [((0, .52, -.48), .07, .05), ((0, .52, -.40), .13, .08), ((0, .53, -.32), .07, .05)])
    _seg(b, 'bone_spine__hips', (0, .53, -.33), (0, .55, -.14), .035, sides=6)
    _zstack(b, 'bone_ribs__chest', [((0, .55, -.15), .09, .09), ((0, .56, .02), .15, .15), ((0, .58, .22), .10, .11)], sides=10)
    _seg(b, 'bone_neck__neck', (0, .59, .22), (0, .62, .42), .03, sides=6)
    _zstack(b, 'bone_skull__head', [((0, .64, .38), .07, .07), ((0, .65, .48), .09, .085), ((0, .62, .62), .04, .035)], sides=10)
    _zstack(b, 'bone_jaw_l__jaw', [((.03, .57, .44), .025, .012), ((.04, .55, .62), .012, .008)], sides=4)
    _zstack(b, 'bone_jaw_r__jaw', [((-.03, .57, .44), .025, .012), ((-.04, .55, .62), .012, .008)], sides=4)
    for k, z in enumerate((-.38, -.22, -.06, .10)):
        _seg(b, f'bone_spike_{k}__{"hips" if z < -.15 else "chest"}', (0, .60 + .02 * k, z), (0, .74 + .02 * k, z - .07), .022)
    block(b, 'flesh_hips__hips', (.20, .06, .12), (0, .56, -.40))
    for k, z in enumerate((-.30, -.14, .02, .18)):
        _seg(b, f'bone_rib_spike_{k}__{"hips" if z < -.15 else "chest"}', (0, .66 + .015 * k, z + .05),
             (0, .73 + .015 * k, z), .014)
    _seg(b, 'bone_tail_1__hips', (0, .52, -.48), (0, .46, -.66), .025, sides=6)
    _seg(b, 'bone_tail_2__hips', (0, .46, -.66), (0, .36, -.82), .016, sides=6)
    block(b, 'leather_rag__chest', (.22, .12, .18), (0, .50, .0))
    for side, s in (('l', 1), ('r', -1)):
        block(b, f'glow_eye_{side}__head', (.02, .016, .008), (.04 * s, .665, .55))
        _seg(b, f'bone_arm_{side}__arm_{side}', (.16 * s, .58, .22), (.24 * s, .30, .30), .03, sides=6)
        _seg(b, f'bone_fore_{side}__fore_{side}', (.24 * s, .30, .30), (.22 * s, .04, .40), .026, sides=6)
        _seg(b, f'flesh_shoulder_{side}__arm_{side}', (.17 * s, .57, .23), (.22 * s, .40, .28), .06, sides=8)
        _seg(b, f'flesh_haunch_{side}__thigh_{side}', (.13 * s, .49, -.41), (.18 * s, .34, -.33), .07, sides=8)
        for k, dx in enumerate((-.03, 0, .03)):
            _seg(b, f'bone_claw_{side}{k}__fore_{side}', (.22 * s + dx, .04, .40), (.22 * s + dx * 1.5, .005, .52), .008)
        _seg(b, f'bone_thigh_{side}__thigh_{side}', (.12 * s, .50, -.42), (.20 * s, .28, -.30), .035, sides=6)
        _seg(b, f'bone_shin_{side}__shin_{side}', (.20 * s, .28, -.30), (.18 * s, .03, -.46), .028, sides=6)
        block(b, f'bone_heel_{side}__shin_{side}', (.07, .03, .14), (.18 * s, .015, -.42))


BUILDERS = {'char_runner_01': runner, 'char_spitter_01': spitter, 'char_brute_01': brute,
            'char_shade_01': shade, 'char_snuffer_01': snuffer, 'char_swarm_01': swarm, 'char_crawler_01': crawler}


def build_monster(asset):
    b = ModelBuilder(asset, modeling_mode='free', require_integer_dimensions=False)
    b.add_group('root')
    BUILDERS[asset](b)
    return b


# ---------------------------------------------------------------------------
# Pintura
# ---------------------------------------------------------------------------

BASE = {'bone': 2.4, 'flesh': 2.0, 'glow': 2.6, 'cloth': 1.4, 'soot': 1.6, 'iron': 1.6, 'stone': 2.0,
        'leather': 1.6, 'wax': 3.0, 'skin': 1.6}


def paint_monster(painter, asset):
    def sample(rows, name):
        p = np.asarray(rows.model_position, float) / U
        n = len(p)
        px, py = texel_xy(rows, n)
        nr = np.asarray(rows.model_normal, float)
        x, y, z = p.T
        part = name.split('__')[0]
        material = part.split('_')[0]
        ramp = RAMP_M[material]
        big = fbm(p, .12, 2, 29)
        tone = BASE[material] + nr[:, 1] * .45 + nr[:, 2] * .15 + (big - .5) * .7
        dark = np.zeros(n, bool)
        if material == 'bone':
            crack = (np.abs(fbm(p, .2, 2, 3) - .5) < .012) & (value_noise(p, .3, 9) > .5)
            tone = np.where(crack, tone - 1.8, tone)
            if 'ribs' in part:
                gap = (np.abs(((y if asset not in ('char_swarm_01', 'char_crawler_01') else z) % .05) - .025) < .009) & (np.abs(nr[:, 1]) < .7)
                spine = np.abs(x) < .02
                dark |= gap & ~spine
            if 'skull' in part:
                front = nr[:, 2] > .3
                nose = front & (np.abs(x) < .012) & (z > z.max() - .05)
                tone = np.where(nose, -9, tone)
            if 'jaw' in part:
                teeth = (nr[:, 1] > .5) & ((px // 2) % 2 == 0)
                tone = np.where(teeth, tone + 1.2, tone - .4)
        if material == 'flesh':
            fiber = np.abs(np.sin((x + z) * 90 + y * 15)) > .85
            tone = np.where(fiber, tone - 1, tone)
        if material == 'glow':
            tone = np.where('eye' in part, 3.0, 2.0 + (value_noise(p, .03, 4) > .55) * 1.0 + (nr[:, 1] > .5) * .5)
            if part == 'glow_sac':
                vein = np.abs(np.sin(x * 60 + np.sin(y * 40) * 2)) < .12
                tone = np.where(vein, .2, tone)
        if material == 'cloth' or material == 'soot':
            hem = y < .30 if asset != 'char_swarm_01' else np.zeros(n, bool)
            fade = hem & (BAYER2[py % 2, px % 2] < np.clip((.30 - y) / .25, 0, 1))
            dark |= fade
            if part == 'soot_face':
                dark |= nr[:, 2] > .2
            if 'tail' in part or 'skirt' in part or 'robe' in part:
                fold = np.abs(((x * 8 + np.sin(y * 7) * .3) % 1) - .5) < .035
                tone = np.where(fold, tone - .9, tone)
        if material == 'iron' and asset == 'char_snuffer_01':
            soot = fbm(p, .1, 2, 2) > .55
            tone = np.where(soot, tone - .8, tone)
            mouth = nr[:, 1] < -.6
            ring = mouth & (np.abs((np.hypot(x, z - .14) % .07) - .035) < .012) & ((px // 3 + py // 3) % 2 == 0)
            dark |= mouth & ~ring
        if material == 'stone':
            rune = (asset == 'char_brute_01') & ('pauldron_l' in part) & (nr[:, 1] > .5)
            r = np.hypot(x - .22, z + .06)
            spiral = rune & (np.abs(((np.arctan2(z + .06, x - .22) / tau + r * 18) % 1) - .5) < .12) & (r < .11)
        if material == 'wax':
            tone = tone + .3 * np.sin(x * 200)
        if material == 'skin':
            tone = tone + (value_noise(p, 1 / 30, 5) - .5) * .5
        tone = np.round(tone + (BAYER2[py % 2, px % 2] - .5) * .12)
        colors = pick_clean(ramp, tone, px, py)
        if material == 'stone':
            from penumbra_lib.stone_paint import surface_stone_colors
            colors = surface_stone_colors(rows, p, cell=.16, seed=31)
            colors = np.where(spiral[:, None], RAMP_M['glow'][2], colors)
        colors = np.where(dark[:, None], RAMP_M['abismo'][0], colors)
        return colors

    for element in painter.all_elements():
        element.paint_surface_arrays(partial(sample, name=element.name))
