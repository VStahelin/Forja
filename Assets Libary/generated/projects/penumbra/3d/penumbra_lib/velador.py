"""O velador v2 (SK_Char_Velador_01): modelado sobre o esqueleto do UAL (Universal Animation Library).

Cada peça é rígida e presa a um osso: o nome do elemento termina em `__<osso>`
(ex.: `cloth_chest__spine_03`). O script `Penumbra/tools/build_velador_rig.py` (Blender) lê esse
sufixo, junta as peças, prende ao esqueleto do UAL e exporta com as 43 animações.

Medidas em metros, no tamanho do manequim do UAL (1,83 m). O Blender reduz o esqueleto para 0,93,
e o velador fica com 1,70 m no jogo. Frente = +Z, esquerda do personagem = +X, pose T.
Prompt de referência: docs/arte/prompts-personagens.md, 1A (capuz da Ordem).
"""
from __future__ import annotations

from functools import partial
from math import cos, sin, tau

import numpy as np

from lib import MeshDraft, ModelBuilder
from penumbra_lib.big_props import RAMP, BAYER2, U, m, pick_clean
from penumbra_lib.stone_paint import _rgb, fbm, texel_xy, value_noise

RAMP_V = dict(RAMP)
RAMP_V['cloth'] = _rgb(['#090b18', '#121730', '#1e2648', '#2f3a66', '#4a5788'])
RAMP_V['leather'] = _rgb(['#22181a', '#3a2828', '#563c37', '#7a5a4c', '#a08068'])
RAMP_V['wax'] = RAMP['bone']

SHOULDER_Y, ARM_Z = 1.441, -0.068


def _ring_off(axis, ra, rb, t):
    if axis == 'y':
        return np.array((ra * cos(t), 0, rb * sin(t)))
    if axis == 'x':
        return np.array((0, ra * cos(t), rb * sin(t)))
    return np.array((ra * cos(t), rb * sin(t), 0))


def stack(b, name, rings, *, axis='y', sides=12, parent='root', phase=0.0, shape=None):
    """Tubo low poly feito de anéis elípticos ligados por quads, com tampas em leque.

    rings: [(centro (x, y, z), raio_a, raio_b)]. axis 'y': anel no plano XZ (a = X, b = Z);
    axis 'x': anel no plano YZ (a = Y, b = Z); axis 'z': anel no plano XY (a = X, b = Y).
    shape(i, k, t, off) pode deformar cada vértice (ex.: a abertura funda do capuz). A orientação
    das faces vem da forma sem deformação, então reentrâncias ficam com as normais certas.
    """
    draft = MeshDraft(closed=True)
    centers = [np.array(c, float) for c, _, _ in rings]
    ref, pts = {}, {}
    for i, (c, ra, rb) in enumerate(rings):
        for k in range(sides):
            t = tau * k / sides + phase
            off = _ring_off(axis, ra, rb, t)
            ref[f'v{i}_{k}'] = centers[i] + off
            if shape is not None:
                off = np.asarray(shape(i, k, t, off), float)
            pts[f'v{i}_{k}'] = centers[i] + off
            draft.vertex(f'v{i}_{k}', m(*pts[f'v{i}_{k}']))
    for i, c in enumerate((centers[0], centers[-1])):
        draft.vertex(f'c{i}', m(*c))
        ref[f'c{i}'] = pts[f'c{i}'] = c

    def add(fid, ids, outward):
        p = [ref[k] for k in ids]
        n = np.cross(p[1] - p[0], p[2] - p[0])
        if np.dot(n, outward) < 0:
            ids = list(reversed(ids))
        draft.face(fid, ids)

    last = len(rings) - 1
    for i in range(last):
        mid = (centers[i] + centers[i + 1]) / 2
        for k in range(sides):
            n = (k + 1) % sides
            ids = [f'v{i}_{k}', f'v{i}_{n}', f'v{i + 1}_{n}', f'v{i + 1}_{k}']
            add(f's{i}_{k}', ids, np.mean([ref[x] for x in ids], axis=0) - mid)
    for cap, ring, away in (('c0', 0, centers[0] - centers[1]), ('c1', last, centers[-1] - centers[-2])):
        for k in range(sides):
            add(f'{cap}_{k}', [cap, f'v{ring}_{k}', f'v{ring}_{(k + 1) % sides}'], away)
    draft.anchor('base', (0, 0, 0))
    b.add_mesh(name, parent, draft, pivot='base', allow_triangles=True, no_overlap_check=True)


def block(b, name, size, center, parent='root'):
    b.add_box(name, parent, size=m(*size), at=m(*center), native=False)


# Capuz: (centro, raio X, raio Z) do pescoço até a ponta caída para trás.
HOOD_RINGS = [((0, 1.48, .0), .14, .15), ((0, 1.54, .01), .155, .17), ((0, 1.61, .012), .168, .182),
              ((0, 1.68, .005), .168, .18), ((0, 1.755, -.02), .145, .155), ((0, 1.83, -.06), .10, .105),
              ((0, 1.89, -.11), .05, .05), ((0, 1.92, -.15), .015, .015)]
# Fundo da abertura: fração do raio Z que sobra em cada anel (vértice da frente, vizinhos).
HOOD_DEPTH = {1: (.30, .55), 2: (.20, .42), 3: (.24, .46), 4: (.58, .82)}


def _hood_notch(i, k, t, off):
    if i not in HOOD_DEPTH or k not in (0, 1, 13):
        return off
    f = HOOD_DEPTH[i][0 if k == 0 else 1]
    return (off[0], off[1], off[2] * f)


def boots(b, side, s, dy):
    """Bota de cano alto: cano com dobra e tira, pé arredondado com peito alto, biqueira e sola."""
    x = .089 * s
    Y = partial(stack, b, axis='y')
    Z = partial(stack, b, axis='z')
    Y(f'leather_boot_{side}__calf_{side}', [((x, .50, 0), .078, .085), ((x, .40, -.004), .076, .082),
                                            ((x, .28, -.012), .068, .076), ((x, .16, -.025), .06, .068),
                                            ((x, .10, -.03), .058, .066)])
    Y(f'leather_cuff_{side}__calf_{side}', [((x, .43 + dy, -.003), .088, .095), ((x, .47 + dy, -.002), .097, .104),
                                            ((x, .545 + dy, 0), .101, .108)])
    Y(f'leather_strap_{side}__calf_{side}', [((x, .165 + dy, -.024), .066, .074), ((x, .205 + dy, -.02), .068, .076)])
    Z(f'leather_foot_{side}__foot_{side}', [((x, .055, -.10), .05, .05), ((x, .06, -.05), .06, .06),
                                            ((x, .065, .02), .064, .062), ((x, .052, .09), .066, .05),
                                            ((x, .045, .135), .066, .044)])
    Z(f'leather_toe_{side}__ball_{side}', [((x, .044, .125), .066, .043), ((x, .04, .19), .063, .039),
                                           ((x, .034, .24), .052, .03), ((x, .028, .262), .03, .018)])
    block(b, f'leather_sole_{side}__foot_{side}', (.13, .022, .245), (x, .011, .02))
    block(b, f'leather_soletoe_{side}__ball_{side}', (.122, .019, .125), (x, .0115, .197))


def hand(b, side, s):
    """Mão de luva com três dedos: polegar e dois dedos largos. Cada falange vai num osso do UAL:
    o dedo de cima usa os ossos do médio e o de baixo os do anelar (o rig apaga indicador e mindinho)."""
    X = partial(stack, b, axis='x', sides=8)
    X(f'leather_palm_{side}__hand_{side}', [((.72 * s, 1.441, -.066), .032, .044), ((.80 * s, 1.441, -.068), .037, .057),
                                            ((.862 * s, 1.441, -.07), .029, .055)])
    for finger, zc, bones in (('a', -.045, ((.855, .905), (.900, .940), (.935, .978))),
                              ('b', -.097, ((.853, .900), (.895, .932), (.927, .965)))):
        bone = 'middle' if finger == 'a' else 'ring'
        for j, (x0, x1) in enumerate(bones):
            r0 = (.020 - j * .002, .022 - j * .002)
            r1 = (.010, .012) if j == 2 else (r0[0] - .001, r0[1] - .001)
            X(f'leather_finger{finger}{j + 1}_{side}__{bone}_0{j + 1}_{side}',
              [((x0 * s, 1.441, zc), *r0), ((x1 * s, 1.441, zc), *r1)], sides=6)
    from penumbra_lib.big_props import swept
    for j, (p0, p1, r) in enumerate((((.762, 1.42, -.035), (.80, 1.399, -.014), .025),
                                     ((.797, 1.40, -.016), (.839, 1.377, .006), .021),
                                     ((.836, 1.379, .004), (.876, 1.356, .026), .017))):
        swept(b, f'leather_thumb{j + 1}_{side}__thumb_0{j + 1}_{side}',
              [(p0[0] * s, p0[1], p0[2]), (p1[0] * s, p1[1], p1[2])], r, 6)


def build_velador(asset='char_velador_01'):
    b = ModelBuilder(asset, modeling_mode='free', require_integer_dimensions=False)
    b.add_group('root')
    Y = partial(stack, b, axis='y')
    # Tronco: quadril, cintura, peito, capa curta e cachecol.
    Y('cloth_hips__pelvis', [((0, .84, -.02), .20, .15), ((0, .91, -.02), .207, .153), ((0, .98, -.02), .21, .155), ((0, 1.06, -.02), .19, .14)])
    Y('cloth_waist__spine_01', [((0, 1.04, -.02), .185, .135), ((0, 1.13, -.022), .19, .138), ((0, 1.23, -.025), .205, .145)])
    Y('cloth_chest__spine_03', [((0, 1.21, -.025), .21, .15), ((0, 1.36, -.03), .235, .16),
                                ((0, 1.46, -.04), .21, .14), ((0, 1.51, -.04), .11, .09)])
    Y('cloth_cape__spine_03', [((0, 1.25, -.045), .34, .25), ((0, 1.40, -.045), .31, .23),
                               ((0, 1.525, -.045), .17, .145)])
    Y('cloth_scarf__neck_01', [((0, 1.47, -.01), .105, .10), ((0, 1.57, 0), .09, .09)], sides=10)
    block(b, 'brass_clasp__spine_03', (.06, .05, .03), (0, 1.47, .095))
    # Capuz pontudo da Ordem, com a ponta caída para trás. A frente é uma abertura funda de verdade
    # (cabeça oca): os vértices da frente entram até perto do eixo e o fundo é pintado de breu.
    Y('cloth_hood__Head', HOOD_RINGS, sides=14, phase=tau / 4, shape=_hood_notch)
    # Cinto com fivela, bolsas e o apagador de ferro.
    Y('leather_belt__pelvis', [((0, .955, -.02), .218, .163), ((0, 1.035, -.02), .214, .16)])
    block(b, 'brass_buckle__pelvis', (.075, .065, .022), (0, .995, .145))
    for s in (-1, 1):
        block(b, f'leather_pouch_{s}__pelvis', (.085, .10, .055), (.125 * s, .935, .12))
    # Rolo de pavio pendurado no cinto, do lado direito.
    from penumbra_lib.big_props import ring
    ring(b, 'wax_wick_coil__pelvis', (-.215, .90, .155), .05, .018, .025, count=8)
    stack(b, 'iron_snuffer__pelvis', [((.235, .95, .0), .012, .012), ((.235, .80, .02), .012, .012)],
          axis='y', sides=4)
    for side, s in (('l', 1), ('r', -1)):
        X = partial(stack, b, axis='x')
        # Abas do sobretudo presas às coxas: abrem quando as pernas andam.
        dy = 0 if s > 0 else .007  # as duas metades não podem ter tampas no mesmo plano
        Y(f'cloth_coat_{side}__thigh_{side}', [((.105 * s, 1.00 + dy, -.02), .125, .165),
                                              ((.11 * s, .85, -.02), .128, .172),
                                              ((.115 * s, .70, -.02), .135, .18),
                                              ((.122 * s, .55, -.022), .142, .188),
                                              ((.13 * s, .40 + dy, -.025), .15, .195)])
        Y(f'cloth_thigh_{side}__thigh_{side}', [((.089 * s, .92, 0), .085, .09), ((.089 * s, .54, 0), .07, .078)],
          sides=6)
        boots(b, side, s, dy)
        # Braço em pose T ao longo de X.
        X(f'cloth_upperarm_{side}__upperarm_{side}', [((.15 * s, SHOULDER_Y, ARM_Z), .088, .09),
                                                    ((.23 * s, SHOULDER_Y, ARM_Z), .086, .088),
                                                    ((.31 * s, SHOULDER_Y, ARM_Z), .082, .084),
                                                    ((.475 * s, SHOULDER_Y, ARM_Z), .075, .076)])
        X(f'cloth_forearm_{side}__lowerarm_{side}', [((.455 * s, SHOULDER_Y, ARM_Z), .074, .075), ((.56 * s, SHOULDER_Y, ARM_Z), .071, .072),
                                                   ((.66 * s, SHOULDER_Y, ARM_Z), .066, .068)])
        X(f'cloth_sleeve_cuff_{side}__lowerarm_{side}', [((.62 * s, SHOULDER_Y, ARM_Z), .084, .086),
                                                       ((.725 * s, SHOULDER_Y, ARM_Z), .082, .084)])
        hand(b, side, s)
    return b


# ---------------------------------------------------------------------------
# Pintura (pixel art 128 px/m, rampas noite, couro, latão, ferro)
# ---------------------------------------------------------------------------

BASE = {'cloth': 1.8, 'leather': 2.0, 'brass': 2.6, 'iron': 1.8, 'wax': 2.6}


def paint_velador(painter):
    def sample(rows, name):
        p = np.asarray(rows.model_position, float) / U
        n = len(p)
        px, py = texel_xy(rows, n)
        nr = np.asarray(rows.model_normal, float)
        x, y, z = p.T
        part = name.split('__')[0]
        material = part.split('_')[0]
        big = fbm(p, .18, 2, 13)
        tone = BASE[material] + nr[:, 1] * .5 + nr[:, 2] * .2 + (big - .5) * .6
        tone -= np.clip((1.0 - y) / 1.0, 0, 1) * .25
        ramp = RAMP_V[material]
        dark = np.zeros(n, bool)
        if part == 'cloth_hood':
            # Abertura funda: tudo o que fica para dentro da frente do capuz é breu, e a borda brilha.
            front = (z > -.03) & (np.abs(x) < .095) & (y > 1.50) & (y < 1.80)
            cavity = front & (z < .125)
            rim = (z >= .125) & (np.abs(x) < .13) & (y > 1.49) & (y < 1.80) & ~cavity
            tone = np.where(rim, tone + .6, tone)
            dark |= cavity
            seam = (np.abs(x) < .006) & (z < 0)
            tone = np.where(seam, tone - 1.2, tone)
        if part.startswith('cloth_coat'):
            fold = np.abs(((x * 7 + np.sin(y * 9) * .2) % 1) - .5) < .03
            hem = y < .43
            tone = np.where(fold, tone - 1, tone)
            tone = np.where(hem, tone - .9, tone)
            front_edge = (np.abs(x) < .02) & (z > .1)
            tone = np.where(front_edge, tone + 1, tone)
        if part == 'cloth_chest':
            buttons = (z > .1) & (np.abs(np.abs(x) - .07) < .011) & (np.abs(((y - 1.24) % .07) - .035) < .011) & (y > 1.22) & (y < 1.44)
            seal = (z > .1) & (np.hypot(x + .11, y - 1.38) < .03)
            flame = seal & (np.abs(x + .11) < .3 * (1.40 - y) + .002) & (y < 1.40) & (y > 1.36)
            colors_seal = (seal, flame)
            placket = (z > .1) & (np.abs(x) < .012)
            tone = np.where(placket, tone - 1, tone)
        if part == 'cloth_cape':
            hem = y < 1.28
            tone = np.where(hem, tone - .8, tone + .3)
        if part.startswith('cloth_upperarm') or part.startswith('cloth_forearm'):
            elbow = (np.abs(np.abs(x) - .47) < .05) & (z < -.08)
            tone = np.where(elbow, tone + 1, tone)
            stitch = elbow & ((np.abs(np.abs(x) - .47) > .043)) & ((px + py) % 2 == 0)
            tone = np.where(stitch, tone - 2.2, tone)
        if 'cuff' in part:
            tone = tone - .6
        if material == 'leather':
            tone = tone + (value_noise(p, 1 / 40, 3) - .5) * .4
            if part == 'leather_belt':
                edge = (np.abs(y - .958) < .007) | (np.abs(y - 1.032) < .007)
                tone = np.where(edge, tone - 1.3, tone)
            if 'boot' in part:
                crease = (np.abs(y - .30) < .006) | (np.abs(y - .36) < .005)
                tone = np.where(crease, tone - 1.0, tone)
            if 'strap' in part:
                tone = tone - .9
            if 'sole' in part:
                tone = tone - 1.4
            if part.startswith('leather_foot'):
                lace = (nr[:, 1] > .3) & (np.abs(np.abs(x) - .089) < .012) & (z > -.04) & (z < .08)
                cross = lace & (np.abs(((z + .04) % .03) - .015) < .005)
                tone = np.where(cross, tone + 1.2, np.where(lace, tone - .8, tone))
            if part.startswith('leather_toe'):
                tone = np.where(nr[:, 1] > .5, tone + .7, tone)
            if part.startswith('leather_finger') or part.startswith('leather_thumb'):
                knuckle = nr[:, 1] > .6
                tone = np.where(knuckle, tone + .5, tone - .2)
        tone = np.round(tone + (BAYER2[py % 2, px % 2] - .5) * .12)
        colors = pick_clean(ramp, tone, px, py)
        if part == 'cloth_chest':
            colors = np.where(buttons[:, None], RAMP_V['brass'][3], colors)
            colors = np.where(colors_seal[0][:, None], RAMP_V['wax'][3], colors)
            colors = np.where(colors_seal[1][:, None], RAMP_V['dark'][1], colors)
        if part.startswith('leather_strap'):
            buckle = (np.abs(np.arctan2(z + .02, x - x.mean()) - np.pi / 2) < .35) & (np.abs(y - .185) < .016)
            colors = np.where(buckle[:, None], RAMP_V['brass'][3], colors)
        colors = np.where(dark[:, None], RAMP_V['abismo'][0], colors)
        return colors

    for element in painter.all_elements():
        element.paint_surface_arrays(partial(sample, name=element.name))
