"""Inimigos da run de Stonepass (22/12/2026), no método do herói e dos aldeões.

Humanoides usam o mesmo esqueleto (Pelvis, Body, Head, Hip_*, Knee_*, Ankle_*, Shoulder_*, Elbow_*,
Wrist_*), 16 unidades por metro, frente em +Z, para compartilhar os ciclos de corrida. Rato e javali
são quadrúpedes com juntas próprias (Body, Head, Tail, Leg_FL/FR/BL/BR e Knee_*). Olhos no material
`olho`, que o Godot acende como emissivo. As armas dos inimigos fazem parte do corpo (não trocam).

Variantes: char_inimigo_goblin_01, _rato_01, _esqueleto_01, _arqueiro_01, _escudeiro_01,
_bombardeiro_01, _javali_01, _cultista_01, _xama_01, _brutamonte_01.
"""
from __future__ import annotations

from mr_lib.aldeoes import Kit, corpo, saia, HUMANO

GOB = dict(HUMANO, hip_y=6.6, ombro_y=12.0, pescoco_y=12.9, hip_x=1.25, ombro_x=3.1, tronco_w=4.6, tronco_d=3.2,
           perna_w=1.8, braco_w=1.5, cabeca=4.4, pele='gob')


def olhos(k, head, c, sep=0.2, mat='olho'):
    cy, hs = c['_cy'], c['cabeca']
    for s in (-1, 1):
        k.box(mat, head, (s * hs * sep, cy + hs * 0.06, 0.25 + hs * 0.5), (hs * 0.15, hs * 0.1, 0.14))


def cabeca_goblin(k, head, c):
    cy, hs = c['_cy'], c['cabeca']
    # Nariz comprido, dentes e orelhas pontudas em dois segmentos.
    k.box('gob', head, (0, cy - hs * 0.05, 0.25 + hs * 0.62), (hs * 0.2, hs * 0.22, hs * 0.32))
    k.box('osso', head, (0, cy - hs * 0.32, 0.25 + hs * 0.5), (hs * 0.6, hs * 0.08, 0.14))
    for s in (-1, 1):
        k.box('gob', head, (s * hs * 0.66, cy + hs * 0.12, 0.1), (hs * 0.42, hs * 0.18, 0.3), (0, 0, s * 18))
        k.box('gob', head, (s * hs * 0.98, cy + hs * 0.24, 0.05), (hs * 0.3, hs * 0.1, 0.24), (0, 0, s * 35))
    olhos(k, head, c)


def goblin(k):
    c = dict(GOB, roupa='red', peito='leather', cinto='dark', gola='leather', calca='gobd', bota='dark',
             manga='gob', antebraco='gob', cabelo='gobd')
    pelvis, body, head = corpo(k, c)
    cabeca_goblin(k, head, c)
    cy, hs = c['_cy'], c['cabeca']
    # Elmo enferrujado grande demais, caído na testa; saco nas costas; porrete.
    k.box('ferrugem', head, (0, cy + hs * 0.46, 0.15), (hs * 1.2, hs * 0.42, hs * 1.15), (10, 0, 0))
    k.box('ferrugem', head, (0, cy + hs * 0.27, 0.35), (hs * 1.3, 0.3, hs * 1.25), (10, 0, 0))
    k.box('leather', body, (0, 10.2, -2.3), (3.2, 3.0, 1.8))
    k.box('dark', body, (0, 11.8, -2.3), (1.2, 0.5, 1.0))
    wy, sx = c['wy'], c['ombro_x']
    k.box('wood', 'Wrist_R', (-sx, wy - 1.0, 2.2), (0.8, 0.8, 5.0), (0, 0, 0))
    k.box('wood', 'Wrist_R', (-sx, wy - 1.0, 4.6), (1.5, 1.5, 1.8))
    k.box('iron', 'Wrist_R', (-sx, wy - 1.0, 4.6), (1.7, 0.4, 0.4))


def arqueiro(k):
    c = dict(GOB, roupa='green', peito='leather', cinto='dark', gola='green', calca='gobd', bota='dark',
             manga='gob', antebraco='leather', cabelo='gobd')
    pelvis, body, head = corpo(k, c)
    cabeca_goblin(k, head, c)
    cy, hs = c['_cy'], c['cabeca']
    # Capuz verde curto, aljava alta nas costas, arco curto na esquerda.
    k.box('green', head, (0, cy + hs * 0.3, -0.25), (hs * 1.12, hs * 0.9, hs * 1.0))
    k.box('green', head, (0, cy + hs * 0.6, -hs * 0.55), (hs * 0.5, hs * 0.45, hs * 0.5), (-30, 0, 0))
    k.box('leather', body, (0.9, 10.6, -2.1), (1.4, 4.6, 1.4), (0, 0, -15))
    for i, x in enumerate((0.6, 1.0, 1.4)):
        k.box('pena', body, (x + 0.5, 13.3 + 0.2 * i, -2.1), (0.35, 1.0, 0.6), (0, 0, -15))
    wy, sx = c['wy'], c['ombro_x']
    for i in range(5):
        y = -4.0 + 2.0 * i
        z = 1.4 - 0.18 * (y * y) / 4.0
        k.box('wood', 'Wrist_L', (sx, wy + y * 0.9, z + 0.6), (0.5, 2.1, 0.5), (-y * 8, 0, 0))
    k.box('osso', 'Wrist_L', (sx, wy, -0.2), (0.12, 7.4, 0.12))


def bombardeiro(k):
    c = dict(GOB, roupa='wool', peito='leather', cinto='dark', gola='linen', calca='gobd', bota='dark',
             manga='gob', antebraco='gob', cabelo='gobd')
    pelvis, body, head = corpo(k, c)
    cabeca_goblin(k, head, c)
    cy, hs = c['_cy'], c['cabeca']
    # Pano no rosto, barril de piche nas costas e uma bomba na mão.
    k.box('linen', head, (0, cy - hs * 0.15, 0.25 + hs * 0.45), (hs * 1.05, hs * 0.38, 0.52))
    k.box('wood', body, (0, 10.4, -2.9), (3.6, 4.4, 3.4))
    for y in (8.8, 12.0):
        k.box('iron', body, (0, y, -2.9), (3.8, 0.4, 3.6))
    k.box('piche', body, (0, 12.8, -2.9), (2.6, 0.5, 2.4))
    wy, sx = c['wy'], c['ombro_x']
    k.box('ochre', 'Wrist_R', (-sx, wy - 1.4, 0.6), (1.8, 1.8, 1.8))
    k.box('linen', 'Wrist_R', (-sx, wy - 0.1, 0.72), (0.34, 1.0, 0.34))


def xama(k):
    c = dict(GOB, hip_y=7.2, ombro_y=12.8, pescoco_y=13.7, roupa='pele', peito='pele', cinto='osso', gola='pele',
             calca='gobd', bota='dark', manga='gob', antebraco='gob', cabelo='gobd')
    pelvis, body, head = corpo(k, c)
    cabeca_goblin(k, head, c)
    saia(k, pelvis, 7.6, 2.4, 5.0, 3.6, 'pele', degraus=3, abre=0.12)
    cy, hs = c['_cy'], c['cabeca']
    # Máscara de osso com chifres, colar de ossos, cajado com cristal roxo aceso.
    k.box('osso', head, (0, cy + hs * 0.05, 0.25 + hs * 0.55), (hs * 0.9, hs * 0.8, 0.3))
    k.box('dark', head, (0, cy + hs * 0.08, 0.25 + hs * 0.71), (hs * 0.6, hs * 0.12, 0.1))
    for s in (-1, 1):
        k.box('osso', head, (s * hs * 0.45, cy + hs * 0.75, 0.2), (0.5, hs * 0.6, 0.5), (0, 0, -s * 25))
    for i, x in enumerate((-1.5, -0.5, 0.5, 1.5)):
        k.box('osso', body, (x, 11.6 - 0.25 * (i % 2), 1.75), (0.6, 0.9, 0.3))
    wy, sx = c['wy'], c['ombro_x']
    k.box('wood', 'Wrist_R', (-sx, wy + 3.5, 0.6), (0.6, 18.0, 0.6))
    k.box('magia', 'Wrist_R', (-sx, wy + 13.2, 0.6), (1.3, 1.8, 1.3), (0, 45, 0))
    k.box('osso', 'Wrist_R', (-sx, wy + 12.0, 0.6), (1.5, 0.4, 1.5))


def esqueleto(k):
    c = dict(HUMANO, hip_y=13.6, ombro_y=21.4, pescoco_y=22.6, hip_x=1.4, ombro_x=3.7, tronco_w=4.2, tronco_d=2.6,
             perna_w=1.1, braco_w=1.0, cabeca=3.6, pele='osso', roupa='osso', peito='osso', cinto='ferrugem', gola='osso',
             calca='osso', bota='osso', manga='osso', antebraco='osso', cabelo='osso')
    pelvis, body, head = corpo(k, c)
    cy, hs = c['_cy'], c['cabeca']
    # Costelas, tabardo rasgado, meio elmo enferrujado, lança longa.
    for i in range(4):
        k.box('osso', body, (0, 19.6 - i * 1.2, 0.2), (4.8 - i * 0.35, 0.5, 3.06))
    k.box('red', body, (0, 15.0, 1.5), (3.2, 5.0, 0.25))
    k.box('red', pelvis, (0.6, 11.4, 1.5), (1.6, 3.2, 0.25))
    k.box('ferrugem', body, (0, 21.6, 0), (6.4, 0.9, 3.4))
    k.box('ferrugem', head, (0, cy + hs * 0.45, 0.2), (hs * 1.18, hs * 0.45, hs * 1.15))
    k.box('dark', head, (0, cy - hs * 0.05, 0.25 + hs * 0.5), (hs * 0.8, hs * 0.3, 0.12))
    olhos(k, head, c, 0.22)
    wy, sx = c['wy'], c['ombro_x']
    k.box('wood', 'Wrist_R', (-sx, wy + 5.0, 0.6), (0.55, 28.0, 0.55))
    k.box('iron', 'Wrist_R', (-sx, wy + 19.8, 0.6), (0.9, 2.6, 0.35))


def escudeiro(k):
    c = dict(HUMANO, hip_y=12.6, ombro_y=22.0, pescoco_y=23.4, hip_x=2.0, ombro_x=5.4, tronco_w=8.6, tronco_d=5.4,
             perna_w=3.0, braco_w=2.6, cabeca=4.6, pele='orcg', roupa='leather', peito='iron', cinto='dark', gola='iron',
             calca='orcg', bota='dark', manga='orcg', antebraco='iron', cabelo='dark')
    pelvis, body, head = corpo(k, c)
    cy, hs = c['_cy'], c['cabeca']
    k.box('orcg', head, (0, cy - hs * 0.3, 0.25 + hs * 0.4), (hs * 0.85, hs * 0.35, hs * 0.4))
    for s in (-1, 1):
        k.box('osso', head, (s * hs * 0.25, cy - hs * 0.1, 0.25 + hs * 0.62), (0.45, hs * 0.35, 0.45))
        k.box('iron', 'Shoulder_' + ('L' if s > 0 else 'R'), (s * (c['ombro_x'] + 0.4), 22.0, 0), (4.0, 1.4, 5.4), (0, 0, -s * 28))
    k.box('iron', head, (0, cy + hs * 0.42, 0.2), (hs * 1.2, hs * 0.48, hs * 1.15))
    olhos(k, head, c, 0.2)
    # Escudo de torre na frente, preso no braço esquerdo, em duas partes (para rachar).
    wy, sx = c['wy'], c['ombro_x']
    k.box('wood', 'Elbow_L', (sx - 3.0, wy + 2.5, 3.8), (7.4, 16.0, 0.9))
    k.box('iron', 'Elbow_L', (sx - 3.0, wy + 10.3, 3.8), (7.8, 0.8, 1.1))
    k.box('iron', 'Elbow_L', (sx - 3.0, wy - 5.3, 3.8), (7.8, 0.8, 1.1))
    k.box('iron', 'Elbow_L', (sx - 3.0, wy + 2.5, 4.3), (2.0, 2.0, 0.4))
    k.box('wood', 'Wrist_R', (-sx, wy - 1.0, 2.0), (0.9, 0.9, 6.0))
    k.box('iron', 'Wrist_R', (-sx, wy - 1.0, 5.0), (1.8, 3.0, 0.5))


def brutamonte(k):
    c = dict(HUMANO, hip_y=14.0, ombro_y=26.0, pescoco_y=27.2, hip_x=2.5, ombro_x=7.0, tronco_w=11.0, tronco_d=7.0,
             perna_w=3.8, braco_w=3.4, cabeca=5.0, pele='orcg', roupa='leather', peito='orcg', cinto='iron', gola='pele',
             calca='leather', bota='dark', manga='orcg', antebraco='orcg', cabelo='dark')
    pelvis, body, head = corpo(k, c)
    cy, hs = c['_cy'], c['cabeca']
    k.box('pele', body, (0, 25.8, -0.5), (12.5, 2.4, 7.6))
    for s in (-1, 1):
        k.box('iron', 'Shoulder_' + ('L' if s > 0 else 'R'), (s * (c['ombro_x'] + 0.8), 26.4, 0), (5.0, 1.8, 6.6), (0, 0, -s * 25))
        k.box('osso', head, (s * hs * 0.55, cy + hs * 0.85, 0.2), (0.8, hs * 0.7, 0.8), (0, 0, -s * 30))
        k.box('osso', head, (s * hs * 0.25, cy - hs * 0.15, 0.25 + hs * 0.62), (0.6, hs * 0.38, 0.5))
    k.box('iron', head, (0, cy + hs * 0.45, 0.2), (hs * 1.2, hs * 0.45, hs * 1.15))
    olhos(k, head, c, 0.24)
    wy, sx = c['wy'], c['ombro_x']
    k.box('wood', 'Wrist_R', (-sx, wy - 1.0, 4.0), (1.4, 1.4, 9.0))
    k.box('wood', 'Wrist_R', (-sx, wy - 1.0, 9.0), (3.2, 3.2, 4.0))
    for z in (8.0, 10.0):
        k.box('iron', 'Wrist_R', (-sx, wy - 1.0, z), (3.6, 0.5, 0.5))


def cultista(k):
    c = dict(HUMANO, roupa='roxo', peito='roxo', cinto='dark', gola='roxo', calca='roxo', bota='dark',
             manga='roxo', antebraco='roxo', cabelo='dark')
    pelvis, body, head = corpo(k, c)
    saia(k, pelvis, 13.6, 1.0, 6.4, 4.2, 'roxo', degraus=4, abre=0.1)
    cy, hs = c['_cy'], c['cabeca']
    # Capuz fundo com o rosto na sombra e os olhos acesos; mão com brilho roxo; livro na cintura.
    k.box('roxo', head, (0, cy + hs * 0.2, -0.1), (hs * 1.28, hs * 1.32, hs * 1.22))
    k.box('dark', head, (0, cy, 0.25 + hs * 0.46), (hs * 0.95, hs * 0.95, 0.3))
    olhos(k, head, c, 0.18)
    k.box('roxo', head, (0, cy + hs * 0.7, -hs * 0.5), (hs * 0.6, hs * 0.5, hs * 0.5), (-30, 0, 0))
    k.box('dark', body, (2.9, 12.6, 0.6), (0.9, 2.8, 2.2))
    for side, s in (('L', 1), ('R', -1)):
        k.box('roxo', 'Elbow_' + side, (s * c['ombro_x'], c['wy'] + 0.8, 0), (3.0, 2.4, 3.0))
    k.box('magia', 'Wrist_L', (c['ombro_x'], c['wy'] - 1.4, 0.6), (1.2, 1.2, 1.2), (45, 45, 0))


# ---------------------------------------------------------------- quadrúpedes
class Escala:
    """Repassa caixas e juntas para o Kit multiplicadas por f (rato com 0,5 m, javali com 1,1 m)."""

    def __init__(self, k, f):
        self.k, self.f = k, f

    def joint(self, nome, pai, pivo, rot=(0, 0, 0)):
        return self.k.joint(nome, pai, tuple(v * self.f for v in pivo), rot)

    def box(self, mat, grupo, c, t, rot=(0, 0, 0)):
        self.k.box(mat, grupo, tuple(v * self.f for v in c), tuple(v * self.f for v in t), rot)


def quadrupede(k, comp, alt, larg, cab, mat, perna):
    """Corpo, cabeça, rabo e quatro pernas com joelho. Frente em +Z."""
    body = k.joint('Body', 'root', (0, alt, 0))
    head = k.joint('Head', body, (0, alt + 0.3, comp * 0.5))
    tail = k.joint('Tail', body, (0, alt + 0.2, -comp * 0.5))
    k.box(mat, body, (0, alt + 0.2, 0), (larg, alt * 0.9, comp))
    for nome, x, z in (('FL', 1, 1), ('FR', -1, 1), ('BL', 1, -1), ('BR', -1, -1)):
        leg = k.joint('Leg_' + nome, body, (x * larg * 0.32, alt - alt * 0.2, z * comp * 0.33))
        knee = k.joint('Knee_' + nome, leg, (x * larg * 0.32, alt * 0.4, z * comp * 0.33))
        k.box(mat, leg, (x * larg * 0.32, alt * 0.6, z * comp * 0.33), (perna, alt * 0.55, perna * 1.1))
        k.box(mat, knee, (x * larg * 0.32, alt * 0.2, z * comp * 0.33 + 0.1), (perna * 0.85, alt * 0.42, perna))
        k.box('dark', knee, (x * larg * 0.32, 0.15, z * comp * 0.33 + 0.25), (perna * 0.95, 0.3, perna * 1.3))
    return body, head, tail


def rato(k):
    k = Escala(k, 1.72)
    body, head, tail = quadrupede(k, comp=6.0, alt=2.6, larg=3.0, cab=2.0, mat='ratp', perna=0.8)
    k.box('ratp', head, (0, 3.0, 4.0), (2.2, 2.0, 2.4))
    k.box('ratp', head, (0, 2.6, 5.5), (1.2, 1.1, 1.4))
    k.box('rubi', head, (0, 2.7, 6.3), (0.5, 0.4, 0.3))
    for s in (-1, 1):
        k.box('olho', head, (s * 0.65, 3.5, 5.0), (0.35, 0.35, 0.2))
        k.box('skinb', head, (s * 0.9, 4.2, 3.6), (0.9, 1.1, 0.25))
    for i in range(5):
        k.box('skinb', tail, (0, 2.6 - 0.25 * i, -3.6 - 1.1 * i), (0.4 - 0.05 * i, 0.4 - 0.05 * i, 1.2), (12 + 4 * i, 0, 0))
    for i, z in enumerate((-1.5, 0.0, 1.5)):
        k.box('pele', body, (0, 4.2, z), (2.2, 0.4, 1.0))


def javali(k):
    """Javali de guerra: 1,2 m na crina e 1,8 m de comprimento. Frente pesada (cernelha alta, pescoço
    grosso, cabeça baixa em cunha) e traseira estreita, para a silhueta apontar para onde ele investe."""
    body = k.joint('Body', 'root', (0, 10.0, 0))
    head = k.joint('Head', body, (0, 11.6, 7.2))
    tail = k.joint('Tail', body, (0, 12.0, -10.0))
    # Tronco em volumes que afinam para trás.
    k.box('pelo', body, (0, 11.4, 3.6), (8.2, 8.6, 7.6), (6, 0, 0))
    k.box('pelo', body, (0, 10.8, -2.6), (7.4, 7.2, 7.4))
    k.box('pelo', body, (0, 10.6, -7.6), (6.4, 6.4, 5.6), (-8, 0, 0))
    k.box('pele', body, (0, 7.4, -1.0), (6.0, 1.8, 12.4))
    k.box('pelo', body, (0, 15.4, 2.6), (5.4, 2.6, 6.4), (10, 0, 0))
    for s in (-1, 1):
        k.box('pelo', body, (s * 3.7, 10.0, 4.4), (2.4, 6.6, 5.0), (0, 0, s * 6))
        k.box('pelo', body, (s * 3.0, 9.6, -7.4), (2.2, 5.6, 4.8), (0, 0, s * 5))
    # Crina de cerdas: alta na cernelha, inclinada para trás e sumindo na garupa.
    for i, (z, y, h) in enumerate(((7.2, 16.4, 2.6), (5.6, 17.4, 3.4), (4.0, 17.8, 3.6), (2.4, 17.4, 3.2), (0.8, 16.4, 2.8), (-1.0, 15.4, 2.2))):
        k.box('cerda', body, (0.25 * (-1) ** i, y, z), (1.5 - 0.1 * (i % 2), h, 1.3), (-28, 0, 4 * (-1) ** i))
    # Pescoço e cabeça em cunha, abaixo da cernelha.
    k.box('pelo', head, (0, 11.6, 8.2), (6.6, 7.0, 4.4), (14, 0, 0))
    k.box('pelo', head, (0, 10.8, 11.0), (5.2, 5.6, 4.4), (12, 0, 0))
    k.box('pele', head, (0, 9.4, 14.0), (3.6, 3.6, 4.2), (10, 0, 0))
    k.box('pele', head, (0, 8.6, 16.4), (3.0, 2.8, 2.2), (6, 0, 0))
    k.box('focinho', head, (0, 8.5, 17.7), (3.3, 3.0, 0.7))
    k.box('pele', head, (0, 7.1, 13.8), (2.8, 1.3, 4.6), (4, 0, 0))
    for s in (-1, 1):
        k.box('dark', head, (s * 0.75, 8.6, 18.1), (0.7, 0.9, 0.2))
        # Presas em dois segmentos: saem para o lado e sobem.
        k.box('osso', head, (s * 2.1, 7.9, 15.4), (1.9, 0.95, 1.0), (0, s * -18, s * 14))
        k.box('osso', head, (s * 3.05, 9.3, 15.9), (0.8, 2.7, 0.85), (14, 0, s * -10))
        k.box('osso', head, (s * 2.75, 11.0, 15.6), (0.5, 1.4, 0.55), (-16, 0, s * 16))
        k.box('olho', head, (s * 2.35, 12.0, 13.0), (0.55, 0.65, 0.9))
        k.box('cerda', head, (s * 2.2, 12.9, 12.6), (1.5, 0.7, 2.2), (14, 0, s * -16))
        k.box('pele', head, (s * 3.0, 14.7, 9.4), (1.7, 2.8, 0.7), (-18, s * 14, s * -30))
        k.box('focinho', head, (s * 3.0, 14.6, 9.8), (0.9, 1.7, 0.3), (-18, s * 14, s * -30))
        # Costeletas de cerda na bochecha.
        k.box('cerda', head, (s * 3.0, 9.0, 10.0), (0.9, 4.0, 2.6), (18, 0, s * 8))
    # Testeira de ferro com rebites e um espigão curto.
    k.box('iron', head, (0, 13.4, 12.6), (3.0, 0.7, 4.8), (28, 0, 0))
    k.box('brass', head, (0, 12.9, 14.2), (1.0, 0.5, 1.0), (28, 0, 0))
    k.box('iron', head, (0, 14.7, 12.6), (0.8, 2.4, 0.8), (34, 0, 0))
    # Armadura: manta vermelha, placas de couro sobrepostas nos flancos, cintas e fivelas.
    k.box('red', body, (0, 14.7, -3.6), (6.0, 0.6, 7.6))
    k.box('dark', body, (0, 15.2, -3.4), (4.4, 0.7, 6.0))
    for s in (-1, 1):
        k.box('red', body, (s * 3.95, 11.6, -3.6), (0.5, 6.4, 7.8), (0, 0, s * 2))
        for i, z in enumerate((-0.8, -3.6, -6.4)):
            k.box('dark', body, (s * (4.35 - 0.14 * i), 12.4 - 0.25 * i, z), (0.7, 4.0, 2.9), (0, 0, s * 4))
            k.box('brass', body, (s * (4.8 - 0.14 * i), 13.2 - 0.25 * i, z), (0.4, 0.8, 0.8))
        k.box('iron', body, (s * 5.0, 13.6, 4.2), (1.0, 3.6, 4.6), (0, 0, s * 14))
        k.box('brass', body, (s * 5.45, 13.6, 4.2), (0.5, 1.1, 1.1), (0, 0, s * 14))
    for z in (0.95, -8.6):
        k.box('dark', body, (0, 10.6, z), (8.7 if z > 0 else 7.3, 8.6 if z > 0 else 7.2, 0.8))
    # Pernas curtas e finas para o corpo, coxa larga em cima, casco fendido.
    for nome, sx, z, coxa in (('FL', 1, 4.4, 3.0), ('FR', -1, 4.4, 3.0), ('BL', 1, -7.6, 3.3), ('BR', -1, -7.6, 3.3)):
        x = sx * 2.7
        tras = z < 0
        leg = k.joint('Leg_' + nome, body, (x, 8.2, z))
        knee = k.joint('Knee_' + nome, leg, (x, 4.0, z))
        k.box('pelo', leg, (x, 6.4, z), (coxa * 0.86, 4.8, coxa * 1.1), (-8 if tras else 6, 0, 0))
        k.box('pele', knee, (x, 2.7, z), (1.6, 3.4, 1.7))
        for d in (-1, 1):
            k.box('cerda', knee, (x + d * 0.52, 0.62, z + 0.35), (0.86, 1.24, 2.0))
    # Rabo fino com tufo.
    k.box('pele', tail, (0, 11.2, -10.9), (0.6, 2.6, 0.6), (24, 0, 0))
    k.box('cerda', tail, (0, 9.5, -11.8), (1.0, 1.7, 1.0), (24, 0, 0))


VARIANTES = dict(goblin=goblin, rato=rato, esqueleto=esqueleto, arqueiro=arqueiro, escudeiro=escudeiro,
                 bombardeiro=bombardeiro, javali=javali, cultista=cultista, xama=xama, brutamonte=brutamonte)


def build(asset: str):
    k = Kit(asset)
    VARIANTES[asset.replace('char_inimigo_', '')[:-3]](k)
    return k.b
