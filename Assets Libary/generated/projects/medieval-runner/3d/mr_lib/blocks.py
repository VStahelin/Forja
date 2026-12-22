"""Geometria do lote 01 do Medieval Run Battle (19/12/2026).

Tudo em cubos nativos (modo box, estilo Blockbench). Unidades da Forja: 16 = 1 m.
Frente do modelo = +Z; lado _L = +X (esquerda do personagem). No Godot, girar 180° no Y.

Nome de cada cubo = `<material>_<parte>`: o prefixo escolhe a rampa de cor em `paint.py`.
Personagens: cada parte móvel fica num transform group com o pivô na junta. Nomes fixos
(o código Godot anima por nome): Body, Head, Hip_L, Hip_R, Shoulder_L, Shoulder_R, Cape;
inimigos também têm os cubos Eye_L e Eye_R.
"""
from __future__ import annotations

from lib.model_builder import ModelBuilder


class Kit:
    def __init__(self, asset: str):
        self.b = ModelBuilder(asset, modeling_mode='box')
        self.b.add_group('root')

    def group(self, name, parent, pivot):
        self.b.add_transform_group(name, parent, pivot=pivot)

    def box(self, name, parent, x, y, z, **kw):
        """x, y, z = (início, fim) em unidades."""
        self.b.add_cube(name, parent, from_=(min(x), min(y), min(z)), to_=(max(x), max(y), max(z)), **kw)

    def pair(self, name, parent_l, parent_r, x, y, z, rot_z=0.0, origin=None):
        """Cria `<name>_L` em +X e o espelho `<name>_R` em -X."""
        for side, parent, sgn in (('L', parent_l, 1), ('R', parent_r, -1)):
            kw = {}
            if rot_z or origin:
                ox, oy, oz = origin
                kw = dict(origin=(ox * sgn, oy, oz), rotation=(0, 0, rot_z * sgn))
            self.box(f'{name}_{side}', parent, (x[0] * sgn, x[1] * sgn), y, z, **kw)

    def quad(self, name, parent, from_, size, normal):
        self.b.add_axis_quad(name, parent, from_=from_, size=size, normal=normal)


def rig(k: Kit, hip, body, head, shoulder, cape):
    """Grupos padrão de personagem. Cada argumento é o pivô (x, y, z); hip/shoulder usam o lado L."""
    k.group('Hip_L', 'root', hip)
    k.group('Hip_R', 'root', (-hip[0], hip[1], hip[2]))
    k.group('Body', 'root', body)
    k.group('Head', 'Body', head)
    k.group('Shoulder_L', 'Body', shoulder)
    k.group('Shoulder_R', 'Body', (-shoulder[0], shoulder[1], shoulder[2]))
    k.group('Cape', 'Body', cape)


LR = ('Hip_L', 'Hip_R')
SH = ('Shoulder_L', 'Shoulder_R')


# ---------------------------------------------------------------------------
# Personagens
# ---------------------------------------------------------------------------

def warrior(k: Kit):
    """Guerreiro 1,70 m (chifres até 1,81): elmo com chifres em degraus, ombreiras, capa, tocha na mão direita."""
    rig(k, hip=(2.5, 12, 0), body=(0, 12, 0), head=(0, 21, 0), shoulder=(6.5, 20, 0), cape=(0, 21, -4))
    # Pernas e botas grandes.
    k.pair('leather_leg', *LR, (0.5, 4.5), (4, 12), (-2, 2))
    k.pair('leather_boot', *LR, (0, 5), (0, 4), (-2.5, 3.5))
    k.pair('metal_knee', *LR, (1, 4), (7, 9), (2, 3))
    # Tronco: cinto, gibão de couro, peitoral de aço.
    k.box('leather_belt', 'Body', (-5.5, 5.5), (11, 13), (-3.5, 3.5))
    k.box('leather_torso', 'Body', (-5, 5), (13, 21), (-3, 3))
    k.box('metal_chest', 'Body', (-4, 4), (15, 20), (3, 4))
    # Elmo cúbico com nasal e dois chifres em degraus.
    k.box('metal_helmet', 'Head', (-3.5, 3.5), (21, 27), (-3.5, 3.5))
    k.box('metal_nasal', 'Head', (-0.5, 0.5), (22, 25), (3.5, 4.5))
    k.pair('horn_a', 'Head', 'Head', (3.5, 5.5), (23, 25), (-1, 1))
    k.pair('horn_b', 'Head', 'Head', (4.5, 6.5), (25, 27), (-1, 1))
    k.pair('horn_c', 'Head', 'Head', (5.5, 6.5), (27, 29), (-0.5, 0.5))
    # Braços, braçadeiras, mãos e ombreiras inclinadas.
    k.pair('leather_arm', *SH, (5, 8), (12, 20), (-1.5, 1.5))
    k.pair('metal_bracer', *SH, (4.5, 8.5), (12.5, 15.5), (-2, 2))
    k.pair('skin_hand', *SH, (5, 8), (10, 12), (-1.5, 1.5))
    k.pair('metal_pauldron', *SH, (4, 10), (18, 22), (-3.5, 3.5), rot_z=-22.5, origin=(6.5, 20, 0))
    # Tocha na mão direita (-X), inclinada para a frente; a chama é 2D no Godot.
    torch = dict(origin=(-6.5, 11, 0), rotation=(22.5, 0, 22.5))
    k.box('wood_torch', 'Shoulder_R', (-7, -6), (6, 18), (-0.5, 0.5), **torch)
    k.box('cloth_torchhead', 'Shoulder_R', (-8, -5), (17, 20), (-1.5, 1.5), **torch)
    # Capa: um plano nas costas, ponta rasgada pintada com transparência.
    k.quad('cape_cloth', 'Cape', from_=(-4.5, 6, -4), size=(9, 15), normal='-Z')


def goblin_raider(k: Kit):
    """Goblin saqueador 1,1 m: elmo enferrujado enorme, orelhas, nariz comprido, cutelo."""
    rig(k, hip=(1.5, 5, 0), body=(0, 5, 0), head=(0, 10, 0), shoulder=(3.5, 9, 0), cape=(0, 10, -2.5))
    k.pair('gskin_leg', *LR, (0.5, 2.5), (1, 5), (-1, 1))
    k.pair('leather_foot', *LR, (0, 3), (0, 1), (-1, 2))
    k.box('leather_torso', 'Body', (-3.5, 3.5), (5, 10), (-2.5, 2.5))
    k.box('gskin_head', 'Head', (-3, 3), (10, 15), (-2.5, 2.5))
    k.pair('gskin_ear', 'Head', 'Head', (3, 6), (11, 13), (-0.5, 0.5))
    k.box('gskin_nose', 'Head', (-0.5, 0.5), (11, 13), (2.5, 4.5))
    k.box('Eye_L', 'Head', (1, 2), (12, 13), (2, 3))
    k.box('Eye_R', 'Head', (-2, -1), (12, 13), (2, 3))
    k.box('rust_helmet', 'Head', (-4, 4), (14, 18), (-4, 4))
    k.box('rust_brim', 'Head', (-4.5, 4.5), (13, 14), (-4.5, 4.5))
    k.pair('gskin_arm', *SH, (3.5, 5.5), (3, 9), (-1, 1))
    k.box('wood_grip', 'Shoulder_R', (-5, -4), (3, 4), (1, 3))
    k.box('rust_cleaver', 'Shoulder_R', (-5, -4), (2, 5), (3, 7))
    k.quad('cape_rag', 'Cape', from_=(-2.5, 4, -3), size=(5, 6), normal='-Z')


def skeleton_block(k: Kit):
    """Esqueleto 1,75 m: ossos finos, costelas pintadas, espada enferrujada."""
    rig(k, hip=(1.5, 13, 0), body=(0, 13, 0), head=(0, 22, 0), shoulder=(4.5, 21, 0), cape=(0, 22, -2.5))
    k.pair('bone_leg', *LR, (0.5, 2.5), (2, 13), (-1, 1))
    k.pair('bone_foot', *LR, (0.5, 2.5), (0, 2), (-1, 2))
    k.box('bone_pelvis', 'Body', (-3, 3), (12, 14), (-1.5, 1.5))
    k.box('bone_spine', 'Body', (-1, 1), (14, 17), (-1, 1))
    k.box('bone_ribs', 'Body', (-3.5, 3.5), (17, 22), (-2, 2))
    k.box('bone_neck', 'Head', (-0.5, 0.5), (21.5, 23.5), (-0.5, 0.5))
    k.box('bone_skull', 'Head', (-2.5, 2.5), (23, 28), (-2.5, 2.5))
    k.box('bone_jaw', 'Head', (-2, 2), (22, 23), (-1, 3))
    k.box('Eye_L', 'Head', (0.5, 1.5), (25, 26), (2, 3))
    k.box('Eye_R', 'Head', (-1.5, -0.5), (25, 26), (2, 3))
    k.pair('bone_arm', *SH, (3.5, 5.5), (11, 21), (-1, 1))
    k.pair('bone_hand', *SH, (3.5, 5.5), (9, 11), (-1, 1))
    k.box('wood_hilt', 'Shoulder_R', (-5, -4), (8, 12), (-0.5, 0.5))
    k.box('rust_sword', 'Shoulder_R', (-5, -4), (9, 11), (1, 10))
    k.quad('cape_shroud', 'Cape', from_=(-3, 13, -2.5), size=(6, 9), normal='-Z')


def orc_shield(k: Kit):
    """Orc 1,9 m: corpo largo, cabeça projetada à frente, presas, escudo de torre na mão esquerda."""
    rig(k, hip=(3, 12, 0), body=(0, 12, 0), head=(0, 23, 1), shoulder=(8, 22, 0), cape=(0, 23, -4))
    k.pair('leather_leg', *LR, (1, 5), (3, 12), (-2, 2))
    k.pair('metal_boot', *LR, (0.5, 5.5), (0, 3), (-2.5, 3.5))
    k.box('leather_belt', 'Body', (-6.5, 6.5), (11, 14), (-4, 4))
    k.box('oskin_torso', 'Body', (-6, 6), (14, 23), (-3.5, 3.5))
    k.box('oskin_head', 'Head', (-3, 3), (22, 28), (-1, 5))
    k.box('metal_helm', 'Head', (-3.5, 3.5), (26, 30), (-1.5, 5.5))
    k.pair('horn_tusk', 'Head', 'Head', (1, 2), (23, 25), (5, 6))
    k.box('Eye_L', 'Head', (1, 2), (25, 26), (4.5, 5.5))
    k.box('Eye_R', 'Head', (-2, -1), (25, 26), (4.5, 5.5))
    k.pair('oskin_arm', *SH, (6, 10), (12, 22), (-2, 2))
    k.pair('oskin_fist', *SH, (6, 10), (9, 12), (-2, 2))
    k.pair('metal_pauldron', *SH, (5.5, 11.5), (20, 24), (-3, 3))
    # Escudo de torre (1 × 1,4 m) na frente, preso ao braço esquerdo.
    k.box('plank_shield', 'Shoulder_L', (2, 18), (3, 25), (7, 8))
    k.box('metal_rim_top', 'Shoulder_L', (1.5, 18.5), (23, 25), (8, 9))
    k.box('metal_rim_bottom', 'Shoulder_L', (1.5, 18.5), (3, 5), (8, 9))
    k.box('metal_boss', 'Shoulder_L', (8, 12), (12, 16), (8, 9))
    k.quad('cape_hide', 'Cape', from_=(-5, 10, -4.5), size=(10, 12), normal='-Z')


# ---------------------------------------------------------------------------
# Kit da estrada (pivô na base, centro da peça; grade de 2 m = 32 unidades)
# ---------------------------------------------------------------------------

def road_cobble(k: Kit):
    k.quad('cobble_road', 'root', from_=(-16, 0, -16), size=(32, 32), normal='+Y')


def curb(k: Kit):
    k.box('curb_stone', 'root', (-16, 16), (0, 3), (-2.5, 2.5))


def sidewalk(k: Kit):
    k.box('slab_walk', 'root', (-16, 16), (0, 3), (-16, 16))


def ruin_wall(height_m):
    def build(k: Kit):
        top = height_m * 16
        body = top - 8
        if body > 0:
            k.box('wall_body', 'root', (-16, 16), (0, body), (-4, 4))
        # Fiada de cima quebrada: blocos de 0,5 m, uns inteiros, uns pela metade, uns faltando.
        pattern = {1: (8, 4, 0, 8), 2: (8, 8, 4, 0), 3: (4, 8, 8, 0)}[height_m]
        for i, h in enumerate(pattern):
            if h:
                x0 = -16 + i * 8
                k.box(f'wall_top{i}', 'root', (x0, x0 + 8), (body, body + h), (-4, 4))
    return build


def lamp_post(k: Kit):
    """Poste de madeira em forca (3,2 m) com lampião em gaiola pendurado. Chama 2D em (0,84; 2,34; 0) m."""
    k.box('stone_foot', 'root', (-3, 3), (0, 2), (-3, 3))
    k.box('wood_post', 'root', (-1.5, 1.5), (2, 51), (-1.5, 1.5))
    k.box('wood_arm', 'root', (-1, 15), (46, 49), (-1, 1))
    k.box('wood_brace', 'root', (4.75, 6.75), (35.5, 47.5), (-0.5, 0.5), origin=(5.75, 41.5, 0), rotation=(0, 0, -45))
    k.box('metal_chain', 'root', (13, 14), (41, 46), (-0.5, 0.5))
    k.group('Lantern', 'root', (13.5, 37.5, 0))
    k.box('metal_cap', 'Lantern', (11, 16), (40, 41), (-2.5, 2.5))
    k.box('metal_base', 'Lantern', (11.5, 15.5), (34, 35), (-2, 2))
    for i, (x, z) in enumerate(((11.5, -2), (14.5, -2), (11.5, 1), (14.5, 1))):
        k.box(f'metal_bar{i}', 'Lantern', (x, x + 1), (35, 40), (z, z + 1))


def gate_frame(k: Kit):
    """Pilares e arco de pedra para portal de 7 m de vão (sem a superfície). Pegada 10 × 1 m."""
    for side, sgn in (('L', 1), ('R', -1)):
        k.box(f'stone_pillar_{side}', 'root', (56 * sgn, 80 * sgn), (6, 80), (-8, 8))
        k.box(f'stone_plinth_{side}', 'root', (54 * sgn, 82 * sgn), (0, 6), (-9, 9))
        k.box(f'stone_corbel_{side}', 'root', (48 * sgn, 56 * sgn), (70, 80), (-7, 7))
        k.box(f'stone_corbelb_{side}', 'root', (40 * sgn, 48 * sgn), (75, 80), (-7, 7))
    for i in range(4):  # lintel em 4 blocos de 2,5 m (cabe no atlas de 512)
        k.box(f'stone_lintel{i}', 'root', (-80 + 40 * i, -40 + 40 * i), (80, 94), (-8, 8))
    k.box('stone_keystone', 'root', (-4, 4), (76, 96), (-9, 9))
    for i, x in enumerate((-80, -56, -32, -8, 16, 40, 64)):
        if x == -8:
            continue
        k.box(f'stone_merlon{i}', 'root', (x, x + 16), (94, 100), (-8, 8))


def throwing_axe(k: Kit):
    """Machado de arremesso 0,56 m, pivô no centro (gira em voo)."""
    k.box('wood_handle', 'root', (-0.5, 0.5), (-4, 4), (-0.5, 0.5))
    k.box('metal_head', 'root', (-0.5, 0.5), (1, 4), (0.5, 2.5))
    k.box('metal_edge', 'root', (-0.5, 0.5), (0, 5), (2.5, 3.5))
    k.box('metal_poll', 'root', (-0.5, 0.5), (2, 3), (-1.5, -0.5))
    k.box('leather_wrap', 'root', (-1, 1), (-3, -1), (-1, 1))


def barrel(k: Kit):
    k.box('wood_body', 'root', (-4.5, 4.5), (0, 14), (-4.5, 4.5))
    k.box('wood_belly', 'root', (-5, 5), (3, 11), (-5, 5))
    k.box('metal_hoop_low', 'root', (-5, 5), (1, 2), (-5, 5))
    k.box('metal_hoop_high', 'root', (-5, 5), (12, 13), (-5, 5))


BUILDERS = {
    'char_warrior_01': warrior,
    'char_goblin_raider_01': goblin_raider,
    'char_skeleton_block_01': skeleton_block,
    'char_orc_shield_01': orc_shield,
    'env_road_cobble_2x2_01': road_cobble,
    'env_road_cobble_2x2_02': road_cobble,
    'env_road_cobble_2x2_03': road_cobble,
    'env_curb_2m': curb,
    'env_sidewalk_2x2': sidewalk,
    'env_ruin_wall_2m_h1': ruin_wall(1),
    'env_ruin_wall_2m_h2': ruin_wall(2),
    'env_ruin_wall_2m_h3': ruin_wall(3),
    'prop_lamp_post_01': lamp_post,
    'prop_gate_frame_01': gate_frame,
    'prop_throwing_axe_01': throwing_axe,
    'prop_barrel_01': barrel,
}

# id na Forja -> (nome na engine, tipo do perfil)
ENGINE = {
    'char_warrior_01': ('SK_Char_Warrior_01', 'personagem'),
    'char_goblin_raider_01': ('SK_Char_GoblinRaider_01', 'inimigo'),
    'char_skeleton_block_01': ('SK_Char_SkeletonBlock_01', 'inimigo'),
    'char_orc_shield_01': ('SK_Char_OrcShield_01', 'inimigo'),
    'env_road_cobble_2x2_01': ('SM_Env_RoadCobble_2x2_01', 'cenario'),
    'env_road_cobble_2x2_02': ('SM_Env_RoadCobble_2x2_02', 'cenario'),
    'env_road_cobble_2x2_03': ('SM_Env_RoadCobble_2x2_03', 'cenario'),
    'env_curb_2m': ('SM_Env_Curb_2m', 'cenario'),
    'env_sidewalk_2x2': ('SM_Env_Sidewalk_2x2', 'cenario'),
    'env_ruin_wall_2m_h1': ('SM_Env_RuinWall_2m_H1', 'cenario'),
    'env_ruin_wall_2m_h2': ('SM_Env_RuinWall_2m_H2', 'cenario'),
    'env_ruin_wall_2m_h3': ('SM_Env_RuinWall_2m_H3', 'cenario'),
    'prop_lamp_post_01': ('SM_Prop_LampPost_01', 'prop_grande'),
    'prop_gate_frame_01': ('SM_Prop_GateFrame_01', 'prop_grande'),
    'prop_throwing_axe_01': ('SM_Prop_ThrowingAxe_01', 'arma'),
    'prop_barrel_01': ('SM_Prop_Barrel_01', 'prop'),
}


def build(asset: str) -> ModelBuilder:
    k = Kit(asset)
    BUILDERS[asset](k)
    return k.b
