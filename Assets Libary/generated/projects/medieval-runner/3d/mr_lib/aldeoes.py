"""Aldeões da Vila do Portão (direção v3, 21/12/2026).

Corpo e roupa só. Cajados, armas, ferramentas e o cesto são itens separados (mr_lib/itens_aldeoes.py),
presos ao punho no Godot; os blocos marcados com k.item = True não entram no modelo.

Mesmo método do herói `char_warrior_square`: blocos rígidos em grupos com pivô nas juntas,
16 unidades por metro, frente em +Z, e os mesmos nomes de juntas (Pelvis, Body, Head, Hip_*,
Knee_*, Ankle_*, Shoulder_*, Elbow_*, Wrist_*), para os ciclos poderem ser compartilhados.
O nome de cada bloco começa pelo material da paleta (PALETA), que a pintura usa.

Variantes: char_aldeao_mulher_01, char_aldeao_homem_01, char_aldeao_ferreiro_01,
char_aldeao_cavaleiro_01, char_aldeao_mago_01, char_aldeao_anao_01, char_aldeao_viajante_01.
"""
from __future__ import annotations

from lib import ModelBuilder, MeshDraft

PALETA = dict(gut='c8ba96', resina='c47a22', 
    skin="c08a63", skinb="8e5c3f", hairb="4a3020", hairg="8d8a84", hairr="8e4a24", hairk="2a2420",
    linen="b9a786", wool="6d5b45", red="7c2f26", green="4b5a33", blue="3f4f63", ochre="9b7a3e",
    purple="4f3a5c", leather="60422d", dark="2f2822", steel="858987", iron="535960", brass="af8557",
    wood="89552c", oak="5a3821", white="cfc6b1", apron="7a6650", eye="1c1815", glow="ffc163", gem="7fd0e8",
    carv="3f2a1a", carvc="6a4a30", carve="2a1c12", ardo="16262f", ardoc="24404c", perg="d2c39c", pergs="a89468", ouro="e2ac40", navy="2c3a5c", magia="9a70d6", gob="4f6b34", gobd="34482a", orcg="3f5a36", osso="c9bc9c", ferrugem="7a4424", pele="5a4636", ratp="54483c", roxo="4a2f5e", piche="1c1712", olho="ff4a30", rubi="d83a2a", cerda="2e221a", pelo="5c4030", focinho="8e5c4a", pena="e6e0cf", moss="46583a", mustard="b08a3a", burnt="2a2324", plate="9aa0a0",
    # Cartas (cartas3d.py): metal da moldura, fundo escuro e raio claro de cada raridade.
    mverde="7f9c4e", mazul="7fa6cc", mroxo="9a70c8", fcom="2a3034", fcomb="3f484e", finc="21301f", fincb="3b5a2c",
    frar="1b2f45", frarb="2f5a80", fepi="2c1d43", fepib="573a86", flen="43290f", flenb="8a5a1c",
    fogo="ff8a2a", corvo="454c62", gelo="a8e4f4", geloe="4f9cc8", veneno="86d048", carne="a85a3c", barro="7a4630",
    # Botânica (botanica_dona.py): pele, folhas, flores e vime.
    tez="99633f", labio="7c3a30", iris="4a6a2e", lente="6fa3ad", folha="4f7034", folhac="7d9c48", petala="cf6a94", lilas="8a70c0", palha="a8824a", palhae="7e5c34",
    # Necromante (necromante.py): luto da casaca e da capa, forro, pele pálida, máscara, terra de cova e fogo verde.
    luto="3a3835", lutoc="56524c", forrov="2b4632", palido="a08a76", mascara="ddd3b8", couroc="7a5638", terra="5e4530", cera="d9c79a", alma="8dff8f", almae="2f9a4c",
)


class Kit:
    def __init__(self, asset):
        self.b = ModelBuilder(asset, modeling_mode='free', require_integer_dimensions=False)
        self.b.add_group('root')
        self.n = 0

    def joint(self, name, parent, pivot, rot=(0, 0, 0)):
        self.b.add_transform_group(name, parent, pivot=pivot, rotation=rot)
        return name

    def box(self, mat, group, center, size, rot=(0, 0, 0)):
        if getattr(self, 'item', False):
            return
        self.n += 1
        # Crescimento único por bloco (0,6 a 3,6 mm) para nenhuma face ficar coplanar com a vizinha.
        eps = 0.01 + 0.003 * ((self.n * 7919) % 17)
        size = tuple(d + eps for d in size)
        draft = MeshDraft(closed=True)
        for i in range(8):
            draft.vertex(str(i), tuple((d / 2 if i & (1 << k) else -d / 2) for k, d in enumerate(size)))
        for i, face in enumerate(('0132', '4675', '0451', '2376', '0264', '1573')):
            draft.face('f' + str(i), tuple(face))
        self.b.add_mesh(f'{mat}_{self.n:03d}', group, draft, origin=center, rotation=rot)


def corpo(k: Kit, c: dict):
    """Esqueleto e corpo-base. `c` traz as cotas (unidades) e os materiais de cada parte."""
    hy, sy, ny = c['hip_y'], c['ombro_y'], c['pescoco_y']
    hx, sx = c['hip_x'], c['ombro_x']
    tw, td = c['tronco_w'], c['tronco_d']
    lw, aw = c['perna_w'], c['braco_w']
    hs = c['cabeca']
    ky = hy * 0.52
    ay = max(1.6, hy * 0.15)
    ey = sy - (sy - hy) * 0.62
    wy = ey - (sy - hy) * 0.52
    pelvis = k.joint('Pelvis', 'root', (0, hy, 0))
    body = k.joint('Body', pelvis, (0, hy, 0))
    head = k.joint('Head', body, (0, ny, 0.2))
    # Tronco em duas camadas: cintura e peito, mais um cinto.
    k.box(c['roupa'], body, (0, hy + (sy - hy) * 0.32, 0), (tw * 0.92, (sy - hy) * 0.7, td * 0.95))
    k.box(c['peito'], body, (0, sy - (sy - hy) * 0.28, 0.05), (tw, (sy - hy) * 0.6, td))
    k.box(c['cinto'], body, (0, hy + 0.6, 0), (tw * 0.98, 1.0, td * 1.03))
    k.box('brass', body, (0, hy + 0.6, td * 0.52), (1.2, 0.8, 0.3))
    k.box(c['gola'], body, (0, ny - 0.35, 0), (tw * 0.66, 1.1, td * 0.9))
    k.box(c.get('pele', 'skin'), head, (0, ny + 0.4, 0.1), (hs * 0.42, 1.2, hs * 0.42))
    # Cabeça com olhos, nariz e sobrancelhas.
    cy = ny + 0.9 + hs * 0.52
    k.box(c.get('pele', 'skin'), head, (0, cy, 0.25), (hs, hs * 1.05, hs * 0.95))
    k.box(c.get('pele', 'skin'), head, (0, cy - hs * 0.08, 0.25 + hs * 0.5), (hs * 0.17, hs * 0.3, hs * 0.18))
    for s in (-1, 1):
        k.box('eye', head, (s * hs * 0.21, cy + hs * 0.05, 0.25 + hs * 0.48), (hs * 0.13, hs * 0.11, 0.12))
        k.box(c['cabelo'], head, (s * hs * 0.22, cy + hs * 0.18, 0.25 + hs * 0.48), (hs * 0.24, hs * 0.07, 0.14))
        k.box(c.get('pele', 'skin'), head, (s * hs * 0.52, cy, 0.25), (0.35, hs * 0.26, hs * 0.2))
    c['_cy'] = cy
    for side, s in (('L', 1), ('R', -1)):
        hip = k.joint('Hip_' + side, pelvis, (s * hx, hy, 0))
        knee = k.joint('Knee_' + side, hip, (s * hx, ky, 0))
        ankle = k.joint('Ankle_' + side, knee, (s * hx, ay, 0))
        k.box(c['calca'], hip, (s * hx, (hy + ky) / 2, 0), (lw, hy - ky + 0.6, lw * 1.12))
        k.box(c['calca'], knee, (s * hx, (ky + ay) / 2 + 0.5, 0), (lw * 0.92, ky - ay, lw))
        k.box(c['bota'], knee, (s * hx, ay + (ky - ay) * 0.35, 0.02), (lw * 1.0, (ky - ay) * 0.62, lw * 1.08))
        k.box(c['bota'], ankle, (s * hx, ay * 0.55, 0.75), (lw * 1.04, ay * 1.05, lw * 1.7))
        k.box('dark', ankle, (s * hx, 0.22, 0.75), (lw * 1.08, 0.44, lw * 1.76))
        sh = k.joint('Shoulder_' + side, body, (s * sx, sy, 0))
        el = k.joint('Elbow_' + side, sh, (s * sx, ey, 0))
        wr = k.joint('Wrist_' + side, el, (s * sx, wy, 0))
        k.box(c['manga'], sh, (s * sx, (sy + ey) / 2, 0), (aw, sy - ey + 0.6, aw * 1.1))
        k.box(c['manga'], sh, (s * (sx - 0.15), sy - 0.2, 0), (aw * 1.2, 1.4, aw * 1.25))
        k.box(c['antebraco'], el, (s * sx, (ey + wy) / 2, 0), (aw * 0.92, ey - wy, aw))
        k.box(c.get('pele', 'skin'), wr, (s * sx, wy - 0.85, 0.05), (aw * 0.82, 1.7, aw * 0.85))
        k.box(c.get('pele', 'skin'), wr, (s * (sx - 0.75), wy - 0.6, 0.55), (0.6, 0.95, 0.9))
    c.update(ky=ky, ay=ay, ey=ey, wy=wy)
    return pelvis, body, head


def saia(k: Kit, grupo, topo, base, w, d, mat, degraus=3, abre=0.18):
    """Saia ou túnica em degraus que se abrem para baixo."""
    h = (topo - base) / degraus
    for i in range(degraus):
        y1 = topo - i * h
        f = 1 + abre * (i + 1)
        k.box(mat, grupo, (0, y1 - h / 2, 0), (w * f, h + 0.05, d * f))


def cabelo_curto(k, head, c, mat):
    cy, hs = c['_cy'], c['cabeca']
    k.box(mat, head, (0, cy + hs * 0.5, 0.15), (hs * 1.08, hs * 0.22, hs * 1.02))
    k.box(mat, head, (0, cy + hs * 0.15, -hs * 0.27), (hs * 1.08, hs * 0.75, hs * 0.5))
    for s in (-1, 1):
        k.box(mat, head, (s * hs * 0.5, cy + hs * 0.22, 0.0), (hs * 0.14, hs * 0.6, hs * 0.8))


def barba(k, head, c, mat, comprida=1.0):
    cy, hs = c['_cy'], c['cabeca']
    k.box(mat, head, (0, cy - hs * 0.42, 0.25 + hs * 0.36), (hs * 0.9, hs * 0.38 * comprida, hs * 0.3))
    k.box(mat, head, (0, cy - hs * 0.62 - 0.4 * comprida, 0.25 + hs * 0.34), (hs * 0.6, hs * 0.4 * comprida, hs * 0.26))
    k.box(mat, head, (0, cy - hs * 0.16, 0.25 + hs * 0.5), (hs * 0.5, hs * 0.09, 0.16))
    for s in (-1, 1):
        k.box(mat, head, (s * hs * 0.44, cy - hs * 0.2, 0.25 + hs * 0.15), (hs * 0.16, hs * 0.55, hs * 0.6))


HUMANO = dict(hip_y=13.0, ombro_y=20.85, pescoco_y=22.25, hip_x=1.65, ombro_x=4.35, tronco_w=6.2, tronco_d=3.9,
              perna_w=2.55, braco_w=2.05, cabeca=3.9)


def mulher(k):
    c = dict(HUMANO, hip_y=12.6, ombro_y=20.1, pescoco_y=21.5, hip_x=1.45, ombro_x=3.85, tronco_w=5.3,
             tronco_d=3.5, perna_w=2.25, braco_w=1.8, cabeca=3.75, roupa='green', peito='linen', cinto='leather',
             gola='linen', calca='wool', bota='leather', manga='linen', antebraco='linen', cabelo='hairr')
    pelvis, body, head = corpo(k, c)
    saia(k, pelvis, 13.6, 1.6, 5.8, 4.1, 'green', degraus=4, abre=0.09)
    k.box('apron', pelvis, (0, 8.2, 2.45), (3.8, 9.0, 0.35))
    k.box('red', body, (0, 18.2, 1.85), (4.9, 3.8, 0.35))
    for s in (-1, 1):
        k.box('red', body, (s * 1.5, 19.6, 1.9), (0.5, 1.2, 0.3))
    cabelo_curto(k, head, c, 'hairr')
    cy, hs = c['_cy'], c['cabeca']
    # Lenço e trança.
    k.box('white', head, (0, cy + hs * 0.55, 0.0), (hs * 1.14, hs * 0.3, hs * 1.1))
    k.box('white', head, (0, cy + hs * 0.2, -hs * 0.42), (hs * 1.0, hs * 0.7, hs * 0.3))
    for i in range(4):
        k.box('hairr', head, (0, cy - hs * 0.3 - i * 0.95, -hs * 0.5 - 0.1 * i), (0.85 - 0.08 * i, 0.95, 0.85 - 0.08 * i))
    # Cesto no braço esquerdo.
    k.item = True  # item separado (prop_aldeao_*), preso ao punho no Godot
    for y, w in ((c['wy'] - 2.4, 3.0), (c['wy'] - 1.7, 3.3)):
        k.box('wood', 'Wrist_L', (c['ombro_x'] + 1.2, y, 1.2), (w, 0.8, 2.3))
    k.box('wood', 'Wrist_L', (c['ombro_x'] + 1.2, c['wy'] - 3.0, 1.2), (2.7, 0.5, 2.0))
    k.box('red', 'Wrist_L', (c['ombro_x'] + 1.2, c['wy'] - 1.2, 1.2), (2.3, 0.6, 1.5))
    k.box('wood', 'Wrist_L', (c['ombro_x'] + 1.2, c['wy'] - 0.2, 1.2), (2.6, 0.35, 0.35))


def homem(k):
    c = dict(HUMANO, roupa='blue', peito='blue', cinto='leather', gola='linen', calca='wool', bota='leather',
             manga='linen', antebraco='linen', cabelo='hairb')
    pelvis, body, head = corpo(k, c)
    saia(k, pelvis, 13.8, 10.0, 6.4, 4.2, 'blue', degraus=2, abre=0.06)
    cabelo_curto(k, head, c, 'hairb')
    barba(k, head, c, 'hairb', 0.6)
    cy, hs = c['_cy'], c['cabeca']
    # Chapéu de feltro de abas largas.
    k.box('ochre', head, (0, cy + hs * 0.62, 0.2), (hs * 1.7, 0.4, hs * 1.6))
    k.box('ochre', head, (0, cy + hs * 0.95, 0.15), (hs * 1.05, hs * 0.55, hs * 1.0))
    k.box('leather', head, (0, cy + hs * 0.72, 0.15), (hs * 1.08, 0.35, hs * 1.03))
    # Saco nas costas pendurado no ombro direito.
    k.box('linen', body, (-0.8, 17.5, -3.0), (4.6, 5.6, 2.6), (0, 0, 12))
    k.box('linen', body, (-0.6, 20.4, -3.0), (2.0, 1.2, 1.4), (0, 0, 12))
    k.box('leather', body, (0.6, 18.8, 1.95), (0.5, 7.4, 0.3), (0, 0, -38))


def ferreiro(k):
    c = dict(HUMANO, tronco_w=6.9, tronco_d=4.3, ombro_x=4.7, braco_w=2.35, roupa='wool', peito='linen', cinto='dark',
             gola='linen', calca='dark', bota='leather', manga='linen', antebraco='skin', cabelo='hairk')
    pelvis, body, head = corpo(k, c)
    # Avental de couro do peito aos joelhos.
    k.box('leather', body, (0, 17.4, 2.25), (5.6, 8.6, 0.4))
    k.box('leather', pelvis, (0, 9.4, 2.45), (5.0, 7.2, 0.4))
    for s in (-1, 1):
        k.box('leather', body, (s * 2.0, 21.3, 0.2), (0.6, 0.5, 4.6))
    cy, hs = c['_cy'], c['cabeca']
    k.box('hairk', head, (0, cy + hs * 0.5, 0.0), (hs * 1.06, hs * 0.14, hs * 0.9))
    barba(k, head, c, 'hairk', 1.0)
    # Martelo na mão direita, cabo de madeira e cabeça de ferro.
    k.item = True  # item separado (prop_aldeao_*), preso ao punho no Godot
    wy, sx = c['wy'], c['ombro_x']
    k.box('wood', 'Wrist_R', (-sx, wy - 1.4, 1.6), (0.7, 0.7, 6.2), (0, 0, 0))
    k.box('iron', 'Wrist_R', (-sx, wy - 1.4, 4.7), (1.3, 1.5, 2.6))
    k.box('iron', 'Wrist_R', (-sx, wy - 1.4, 3.3), (0.9, 0.9, 0.5))
    k.item = False
    # Luvas de couro.
    for side, s in (('L', 1), ('R', -1)):
        k.box('leather', 'Wrist_' + side, (s * sx, wy - 0.4, 0.05), (2.3, 1.2, 2.3))


def cavaleiro(k):
    c = dict(HUMANO, tronco_w=6.8, tronco_d=4.4, ombro_x=4.6, roupa='red', peito='steel', cinto='leather',
             gola='iron', calca='iron', bota='iron', manga='iron', antebraco='steel', cabelo='hairb')
    pelvis, body, head = corpo(k, c)
    # Tabardo vermelho sobre a cota, com faixa de latão.
    k.box('red', body, (0, 16.4, 2.15), (4.6, 7.2, 0.35))
    k.box('red', pelvis, (0, 10.4, 2.3), (4.2, 5.8, 0.35))
    k.box('red', pelvis, (0, 10.4, -2.3), (4.2, 5.8, 0.35))
    k.box('brass', body, (0, 18.6, 2.36), (0.6, 3.2, 0.12))
    k.box('brass', body, (0, 19.2, 2.36), (2.2, 0.55, 0.12))
    saia(k, pelvis, 13.6, 9.6, 6.6, 4.4, 'iron', degraus=2, abre=0.05)
    for side, s in (('L', 1), ('R', -1)):
        k.box('steel', 'Shoulder_' + side, (s * (c['ombro_x'] + 0.3), 20.9, 0), (3.6, 1.4, 4.4), (0, 0, -30 * s))
        k.box('iron', 'Shoulder_' + side, (s * (c['ombro_x'] + 0.85), 20.0, 0), (3.0, 0.6, 4.6), (0, 0, -30 * s))
        k.box('steel', 'Knee_' + side, (s * c['hip_x'], c['ky'], 0.4), (2.7, 1.8, 3.0))
    # Elmo fechado com fresta e crista.
    cy, hs = c['_cy'], c['cabeca']
    k.box('steel', head, (0, cy + 0.1, 0.25), (hs * 1.16, hs * 1.2, hs * 1.1))
    k.box('dark', head, (0, cy + hs * 0.08, 0.25 + hs * 0.56), (hs * 0.95, hs * 0.16, 0.15))
    k.box('iron', head, (0, cy - hs * 0.15, 0.25 + hs * 0.57), (0.45, hs * 0.55, 0.18))
    k.box('iron', head, (0, cy + hs * 0.62, 0.2), (0.6, 0.9, hs * 1.12))
    k.box('red', head, (0, cy + hs * 0.95, -0.2), (0.5, 1.1, hs * 1.0))
    # Lança na direita, escudo na esquerda.
    k.item = True  # item separado (prop_aldeao_*), preso ao punho no Godot
    wy, sx = c['wy'], c['ombro_x']
    k.box('wood', 'Wrist_R', (-sx, wy + 6.0, 0.3), (0.6, 30.0, 0.6))
    k.box('steel', 'Wrist_R', (-sx, wy + 22.2, 0.3), (0.9, 2.6, 0.4))
    k.box('steel', 'Wrist_R', (-sx, wy + 24.0, 0.3), (0.5, 1.2, 0.3))
    k.box('red', 'Wrist_R', (-sx, wy + 19.4, 0.3), (0.8, 1.6, 0.75))
    k.box('wood', 'Wrist_L', (sx + 1.1, wy + 1.0, 0.6), (0.6, 7.6, 5.8))
    k.box('red', 'Wrist_L', (sx + 1.45, wy + 1.0, 0.6), (0.2, 6.6, 4.8))
    k.box('brass', 'Wrist_L', (sx + 1.6, wy + 1.0, 0.6), (0.2, 1.4, 1.4))
    k.box('iron', 'Wrist_L', (sx + 1.4, wy + 4.6, 0.6), (0.4, 0.5, 6.0))
    k.box('iron', 'Wrist_L', (sx + 1.4, wy - 2.6, 0.6), (0.4, 0.5, 6.0))


def mago(k):
    c = dict(HUMANO, hip_y=13.4, ombro_y=21.2, pescoco_y=22.6, roupa='purple', peito='purple', cinto='brass',
             gola='purple', calca='purple', bota='dark', manga='purple', antebraco='purple', cabelo='hairg')
    pelvis, body, head = corpo(k, c)
    saia(k, pelvis, 14.0, 1.2, 6.4, 4.4, 'purple', degraus=4, abre=0.11)
    # Mangas largas que caem do antebraço.
    for side, s in (('L', 1), ('R', -1)):
        k.box('purple', 'Elbow_' + side, (s * c['ombro_x'], c['wy'] + 0.6, 0), (3.2, 2.2, 3.2))
    k.box('brass', body, (0, 19.0, 2.1), (0.5, 5.0, 0.2))
    cy, hs = c['_cy'], c['cabeca']
    barba(k, head, c, 'hairg', 2.2)
    k.box('hairg', head, (0, cy + hs * 0.1, -hs * 0.35), (hs * 1.06, hs * 0.9, hs * 0.4))
    # Chapéu pontudo em degraus, com a ponta caída.
    k.box('purple', head, (0, cy + hs * 0.56, 0.2), (hs * 1.9, 0.45, hs * 1.85))
    y = cy + hs * 0.8
    for i, (w, hgt) in enumerate(((1.1, 1.4), (0.85, 1.3), (0.6, 1.2), (0.38, 1.1))):
        k.box('purple', head, (0.25 * i, y + hgt / 2, 0.2 - 0.3 * i), (hs * w, hgt, hs * w), (0, 0, -8 * i))
        y += hgt
    k.box('brass', head, (0, cy + hs * 0.86, 0.2), (hs * 1.14, 0.35, hs * 1.12))
    # Cajado com cristal aceso.
    k.item = True  # item separado (prop_aldeao_*), preso ao punho no Godot
    wy, sx = c['wy'], c['ombro_x']
    k.box('wood', 'Wrist_R', (-sx, wy + 5.5, 0.4), (0.75, 26.0, 0.75))
    for y in (wy + 18.6, wy + 19.4):
        k.box('wood', 'Wrist_R', (-sx, y, 0.4), (1.5, 0.5, 1.5))
    k.box('glow', 'Wrist_R', (-sx, wy + 20.6, 0.4), (1.1, 1.8, 1.1), (0, 45, 0))
    k.box('brass', 'Wrist_R', (-sx, wy + 19.7, 0.4), (1.3, 0.35, 1.3))


def anao(k):
    c = dict(HUMANO, hip_y=7.6, ombro_y=15.4, pescoco_y=16.7, hip_x=1.95, ombro_x=4.9, tronco_w=7.8, tronco_d=5.2,
             perna_w=3.0, braco_w=2.5, cabeca=4.4, roupa='green', peito='iron', cinto='leather', gola='leather',
             calca='wool', bota='leather', manga='green', antebraco='leather', cabelo='hairr')
    pelvis, body, head = corpo(k, c)
    saia(k, pelvis, 8.4, 4.8, 8.0, 5.4, 'green', degraus=2, abre=0.06)
    k.box('brass', body, (0, 8.2, 2.75), (2.0, 1.4, 0.3))
    cy, hs = c['_cy'], c['cabeca']
    # Barba enorme em tranças e elmo redondo com bordas.
    barba(k, head, c, 'hairr', 2.4)
    for s in (-1, 1):
        for i in range(3):
            k.box('hairr', head, (s * hs * 0.22, cy - hs * 1.25 - i * 1.0, 0.25 + hs * 0.4), (0.9, 1.0, 0.9))
        k.box('brass', head, (s * hs * 0.22, cy - hs * 1.25 - 3.0, 0.25 + hs * 0.4), (1.0, 0.5, 1.0))
    k.box('steel', head, (0, cy + hs * 0.45, 0.2), (hs * 1.14, hs * 0.5, hs * 1.08))
    k.box('steel', head, (0, cy + hs * 0.78, 0.2), (hs * 0.8, hs * 0.3, hs * 0.76))
    k.box('brass', head, (0, cy + hs * 0.24, 0.2), (hs * 1.2, 0.5, hs * 1.14))
    k.box('steel', head, (0, cy, 0.25 + hs * 0.58), (0.5, hs * 0.5, 0.3))
    # Machado de duas lâminas na direita.
    k.item = True  # item separado (prop_aldeao_*), preso ao punho no Godot
    wy, sx = c['wy'], c['ombro_x']
    k.box('wood', 'Wrist_R', (-sx, wy + 2.0, 0.4), (0.8, 13.0, 0.8))
    for s in (-1, 1):
        k.box('steel', 'Wrist_R', (-sx, wy + 7.2, 0.4 + s * 1.6), (0.35, 3.4, 2.4))
        k.box('steel', 'Wrist_R', (-sx, wy + 7.2, 0.4 + s * 2.9), (0.3, 4.4, 0.5))
    k.box('iron', 'Wrist_R', (-sx, wy + 7.2, 0.4), (1.1, 1.6, 1.1))


def viajante(k):
    c = dict(HUMANO, roupa='wool', peito='wool', cinto='leather', gola='dark', calca='dark', bota='leather',
             manga='wool', antebraco='wool', cabelo='hairk')
    pelvis, body, head = corpo(k, c)
    saia(k, pelvis, 13.8, 3.0, 6.6, 4.4, 'wool', degraus=3, abre=0.10)
    # Capa com capuz e mochila de mercador.
    for i, x in enumerate((-2.6, -1.3, 0.0, 1.3, 2.6)):
        k.box('dark', body, (x, 13.6, -2.4 - 0.08 * (i % 2)), (1.35, 15.6 - 0.6 * (i % 2), 0.45))
    k.box('dark', body, (0, 20.8, -1.4), (6.8, 1.6, 3.2))
    cy, hs = c['_cy'], c['cabeca']
    k.box('dark', head, (0, cy + hs * 0.2, -0.1), (hs * 1.26, hs * 1.3, hs * 1.2))
    k.box('eye', head, (0, cy + hs * 0.05, 0.25 + hs * 0.45), (hs * 0.95, hs * 0.95, 0.3))
    k.box('skin', head, (0, cy - hs * 0.05, 0.25 + hs * 0.5), (hs * 0.72, hs * 0.7, 0.2))
    for s in (-1, 1):
        k.box('eye', head, (s * hs * 0.18, cy + hs * 0.02, 0.25 + hs * 0.62), (hs * 0.13, hs * 0.11, 0.1))
    k.box('dark', head, (0, cy + hs * 0.6, -hs * 0.6), (hs * 0.6, hs * 0.5, hs * 0.5), (-25, 0, 0))
    k.box('leather', body, (0, 17.2, -4.4), (5.2, 6.6, 2.6))
    k.box('wood', body, (0, 21.0, -4.4), (6.0, 0.7, 0.7))
    k.box('ochre', body, (0, 15.0, -5.75), (3.2, 2.0, 0.3))
    wy, sx = c['wy'], c['ombro_x']
    k.item = True  # cajado e lanterna são itens separados (prop_aldeao_*)
    k.box('wood', 'Wrist_R', (-sx, wy + 3.6, 0.4), (0.7, 22.0, 0.7), (0, 0, 3))
    k.box('wood', 'Wrist_R', (-sx + 0.3, wy + 14.8, 0.4), (1.2, 1.0, 1.2))
    k.box('glow', 'Wrist_L', (sx + 0.2, wy - 3.2, 0.9), (1.2, 1.4, 1.2))
    for y in (wy - 2.3, wy - 4.1):
        k.box('iron', 'Wrist_L', (sx + 0.2, y, 0.9), (1.6, 0.3, 1.6))
    k.box('iron', 'Wrist_L', (sx + 0.2, wy - 1.3, 0.9), (0.3, 1.8, 0.3))


VARIANTES = dict(mulher=mulher, homem=homem, ferreiro=ferreiro, cavaleiro=cavaleiro, mago=mago, anao=anao,
                 viajante=viajante)


def build(asset: str) -> ModelBuilder:
    k = Kit(asset)
    VARIANTES[asset.replace('char_aldeao_', '')[:-3]](k)
    return k.b
