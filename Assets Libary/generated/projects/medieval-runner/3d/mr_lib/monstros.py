"""Monstros da run v2 (22/12/2026), sobre o corpo2 e sem teto de triângulos. Os nomes dos assets e das
juntas são os de inimigos_3d.py (que guarda o javali); cada bicho tem postura, silhueta e tralha próprias.
"""
from __future__ import annotations

from mr_lib.aldeoes import Kit, HUMANO
from mr_lib.corpo2 import corpo, pano, tiras, rebites
from mr_lib.inimigos_3d import javali, Escala

GOB = dict(HUMANO, hip_y=6.2, ombro_y=12.0, pescoco_y=12.6, hip_x=1.45, ombro_x=3.5, tronco_w=4.9, tronco_d=3.4,
           perna_w=1.75, braco_w=1.6, cabeca=5.0, pele='gob', corcunda=0.9, barriga=0.55, maos=1.3, pes=1.25,
           queixo=0.66, orelhas=False)


def olhos(k, head, c, sep=0.21, raiva=14, t=1.0):
    """Olhos acesos sob sobrancelha pesada, inclinada para o nariz."""
    cy, hs, f = c['_cy'], c['cabeca'], c['_hz'] + c['cabeca'] * 0.5
    for s in (-1, 1):
        k.box('olho', head, (s * hs * sep, cy + hs * 0.06, f + 0.05), (hs * 0.17 * t, hs * 0.11 * t, 0.3), (0, 0, s * raiva))
        k.box(c.get('pele', 'skin'), head, (s * hs * (sep + 0.01), cy + hs * 0.17, f + 0.12), (hs * 0.33, hs * 0.11, 0.7), (0, 0, s * raiva))


def cara_goblin(k, head, c, orelha=1.0, dentes=True):
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    f = hz + hs * 0.48
    # Nariz adunco em três peças, queixo pontudo, boca rasgada com presas tortas.
    k.box('gob', head, (0, cy + hs * 0.02, f + hs * 0.08), (hs * 0.17, hs * 0.24, hs * 0.2), (-24, 0, 0))
    k.box('gob', head, (0, cy - hs * 0.08, f + hs * 0.25), (hs * 0.19, hs * 0.18, hs * 0.26), (18, 0, 0))
    k.box('gob', head, (0, cy - hs * 0.19, f + hs * 0.33), (hs * 0.13, hs * 0.16, hs * 0.13), (18, 0, 0))
    k.box('gob', head, (0, cy - hs * 0.5, f - hs * 0.02), (hs * 0.26, hs * 0.18, hs * 0.22), (-14, 0, 0))
    if dentes:
        k.box('dark', head, (0, cy - hs * 0.29, f + 0.02), (hs * 0.6, hs * 0.1, 0.24))
        for x, h, r in ((-0.24, 0.17, 8), (-0.1, 0.1, -6), (0.07, 0.12, 5), (0.23, 0.2, -9)):
            k.box('osso', head, (hs * x, cy - hs * 0.28 + hs * h * 0.2, f + 0.14), (hs * 0.075, hs * h, 0.22), (0, 0, r))
    for s in (-1, 1):
        # Orelha comprida em três segmentos com miolo mais claro e uma argola.
        for j, (dx, dy, w, h, r) in enumerate(((0.62, 0.08, 0.34, 0.32, 12), (0.9, 0.17, 0.34, 0.23, 22), (1.17, 0.31, 0.3, 0.12, 34))):
            dx = 0.5 + (dx - 0.5) * orelha
            k.box('gob', head, (s * hs * dx, cy + hs * dy, hz - hs * 0.05 - 0.12 * j), (hs * w, hs * h, 0.55 - 0.1 * j), (0, s * 18, s * r))
        k.box('gobd', head, (s * hs * (0.5 + 0.2 * orelha), cy + hs * 0.1, hz + 0.2), (hs * 0.28, hs * 0.14, 0.2), (0, s * 18, s * 14))
        k.box('gob', head, (s * hs * 0.36, cy - hs * 0.13, f - hs * 0.05), (hs * 0.24, hs * 0.2, hs * 0.16))
    k.box('brass', head, (hs * (0.5 + 0.3 * orelha), cy - hs * 0.04, hz - 0.1), (0.35, 0.8, 0.35))
    olhos(k, head, c)


def _costas(k, body, c, mat='leather'):
    """Correia cruzada no peito e nas costas."""
    k.box(mat, body, (0, 9.4, 2.35), (0.7, 7.6, 0.4), (0, 0, -40))
    k.box(mat, body, (0, 9.4, -2.1), (0.7, 7.6, 0.4), (0, 0, 40))


def goblin(k):
    c = dict(GOB, roupa='gob', peito='red', cinto='leather', gola='red', calca='wool', bota='dark', manga='gob',
             antebraco='gob', punho='leather', cabelo='gobd', descalco=True)
    pelvis, body, head = corpo(k, c)
    cara_goblin(k, head, c)
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    wy, ey, sx = c['wy'], c['ey'], c['ombro_x']
    # Colete rasgado com remendo, tanga em tiras, ombreira de couro num lado só.
    tiras(k, pelvis, 6.6, 3.4, 4.4, 2.0, 'leather', 4, giro=-6)
    tiras(k, pelvis, 6.6, 3.0, 4.4, -1.9, 'leather', 4, giro=6)
    k.box('ochre', body, (-1.2, 10.1, 2.45), (1.3, 1.3, 0.3), (0, 0, 9))
    k.box('leather', 'Shoulder_R', (-sx - 0.25, 12.4, 0), (2.6, 1.1, 3.0), (0, 0, 24))
    k.box('ferrugem', 'Shoulder_R', (-sx - 0.7, 11.6, 0), (2.0, 0.8, 2.6), (0, 0, 30))
    k.box('osso', 'Shoulder_R', (-sx - 0.7, 13.4, 0), (0.55, 1.6, 0.55), (0, 0, 22))
    _costas(k, body, c)
    # Saco de saque estufado, com pão, candelabro e um remendo.
    k.box('linen', body, (-0.3, 9.6, -3.5), (4.2, 4.2, 2.8), (8, 0, 7))
    k.box('linen', body, (-0.4, 8.0, -3.7), (3.4, 2.2, 3.2), (8, 0, 7))
    k.box('linen', body, (0.1, 12.0, -3.1), (2.2, 1.2, 1.8), (8, 0, 7))
    k.box('leather', body, (0.0, 11.5, -3.2), (2.5, 0.45, 2.1), (8, 0, 7))
    k.box('ochre', body, (-1.2, 9.0, -5.05), (1.4, 1.4, 0.3), (8, 0, -12))
    k.box('brass', body, (0.7, 13.4, -3.1), (0.5, 2.4, 0.5), (0, 0, -14))
    k.box('brass', body, (0.95, 14.4, -3.1), (1.9, 0.4, 0.4), (0, 0, -14))
    # Elmo enferrujado grande demais: calota em degraus, aba, guarda-nariz torto e amassado.
    k.box('ferrugem', head, (0.1, cy + hs * 0.36, hz - 0.05), (hs * 1.2, hs * 0.34, hs * 1.18), (7, 0, 4))
    k.box('ferrugem', head, (0.15, cy + hs * 0.58, hz - 0.15), (hs * 1.0, hs * 0.24, hs * 0.98), (7, 0, 4))
    k.box('ferrugem', head, (0.2, cy + hs * 0.73, hz - 0.2), (hs * 0.6, hs * 0.14, hs * 0.6), (7, 0, 4))
    k.box('iron', head, (0.1, cy + hs * 0.22, hz), (hs * 1.34, 0.42, hs * 1.32), (7, 0, 4))
    k.box('iron', head, (0.1, cy + hs * 0.52, hz - 0.1), (hs * 0.16, hs * 0.5, hs * 1.24), (7, 0, 4))
    rebites(k, head, [(hs * x, cy + hs * 0.25, hz + hs * 0.68) for x in (-0.45, -0.15, 0.17, 0.47)], 'brass', 0.4)
    # Porrete com pregos e tiras no cabo.
    k.box('wood', 'Wrist_R', (-sx, wy - 0.7, 1.9), (0.75, 0.75, 5.2))
    k.box('leather', 'Wrist_R', (-sx, wy - 0.7, 0.9), (0.95, 0.95, 1.5))
    k.box('wood', 'Wrist_R', (-sx, wy - 0.7, 4.9), (1.5, 1.45, 2.4))
    k.box('wood', 'Wrist_R', (-sx, wy - 0.7, 6.4), (1.95, 1.85, 1.6))
    for dx, dy, z in ((1.1, 0.1, 5.4), (-1.1, 0.2, 6.3), (0.1, 1.1, 5.8), (0, -1.1, 6.6), (0.8, 0.8, 6.7)):
        k.box('iron', 'Wrist_R', (-sx + dx, wy - 0.7 + dy, z), (0.36 + 0.5 * abs(dx > 1) , 0.36, 0.36))


def arqueiro(k):
    c = dict(GOB, tronco_w=4.4, barriga=0.2, corcunda=1.1, roupa='moss', peito='moss', cinto='leather', gola='green', calca='gobd',
             bota='leather', manga='moss', antebraco='gob', punho='leather', cabelo='gobd')
    pelvis, body, head = corpo(k, c)
    cara_goblin(k, head, c, 1.15)
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    wy, sx = c['wy'], c['ombro_x']
    pano(k, pelvis, 7.0, 3.6, 4.6, 3.4, 'moss', 4, abre=0.1)
    # Capuz com ponta caída, manto curto de folhas nos ombros.
    k.box('green', head, (0, cy + hs * 0.34, hz - hs * 0.12), (hs * 1.1, hs * 0.5, hs * 1.0), (-6, 0, 0))
    k.box('green', head, (0, cy + hs * 0.02, hz - hs * 0.42), (hs * 1.08, hs * 0.8, hs * 0.44))
    k.box('green', head, (0, cy + hs * 0.55, hz - hs * 0.45), (hs * 0.76, hs * 0.42, hs * 0.6), (-24, 0, 0))
    k.box('green', head, (0.2, cy + hs * 0.55, hz - hs * 0.9), (hs * 0.4, hs * 0.32, hs * 0.5), (-52, 0, 6))
    k.box('green', head, (0.35, cy + hs * 0.3, hz - hs * 1.12), (hs * 0.22, hs * 0.4, hs * 0.22), (-14, 0, 6))
    k.box('moss', head, (0, cy + hs * 0.36, hz + hs * 0.42), (hs * 1.16, hs * 0.14, hs * 0.3), (-8, 0, 0))
    for i in range(9):
        a = i / 8 - 0.5
        for y, z, m in ((12.4, 1.9, 'green'), (11.4, 2.2, 'moss')):
            k.box(m, body, (a * 7.4, y - 0.5 * (i % 2), z - abs(a) * 2.6), (1.15, 1.8, 0.5), (-12, a * 50, a * -46))
            k.box(m, body, (a * 7.4, y - 0.5 * ((i + 1) % 2), -z + abs(a) * 2.6), (1.15, 1.8, 0.5), (12, a * -50, a * -46))
    # Aljava de casca nas costas com cinco flechas de pena clara.
    k.box('wood', body, (1.2, 10.6, -3.4), (1.9, 6.0, 1.9), (0, 0, -20))
    for y in (8.6, 12.6):
        k.box('leather', body, (1.2 + (y - 10.6) * 0.36, y, -3.4), (2.15, 0.6, 2.15), (0, 0, -20))
    for i, (dx, dz) in enumerate(((0, 0), (0.5, 0.4), (-0.5, 0.4), (0.45, -0.45), (-0.45, -0.4))):
        k.box('wood', body, (2.55 + dx, 14.4 + 0.3 * (i % 3), -3.4 + dz), (0.24, 2.6, 0.24), (0, 0, -20))
        k.box('pena' if i % 2 else 'red', body, (2.9 + dx, 15.3 + 0.3 * (i % 3), -3.4 + dz), (0.2, 1.3, 0.75), (0, 0, -20))
    k.box('leather', body, (0, 9.4, 2.3), (0.6, 7.4, 0.35), (0, 0, 38))
    # Arco curto recurvo com pontas de osso.
    for i in range(7):
        u = (i - 3) / 3
        k.box('wood', 'Wrist_L', (sx, wy - 0.6 + u * 4.9, 1.5 - 1.9 * u * u + (0.9 if abs(u) == 1 else 0)), (0.62 - 0.14 * abs(u), 1.95, 0.62), (u * 42 * (1 if abs(u) < 1 else -0.6), 0, 0))
    k.box('leather', 'Wrist_L', (sx, wy - 0.6, 1.5), (0.85, 1.8, 0.85))
    for s in (-1, 1):
        k.box('osso', 'Wrist_L', (sx, wy - 0.6 + s * 5.9, 0.9), (0.5, 0.9, 0.5), (s * -40, 0, 0))
    k.box('osso', 'Wrist_L', (sx, wy - 0.6, -0.1), (0.13, 10.6, 0.13))


def bombardeiro(k):
    c = dict(GOB, tronco_w=5.4, barriga=0.85, corcunda=1.0, roupa='wool', peito='leather', cinto='dark', gola='linen', calca='wool',
             bota='dark', manga='gob', antebraco='gob', punho='leather', mao='leather', cabelo='gobd')
    pelvis, body, head = corpo(k, c)
    cara_goblin(k, head, c, 0.85, dentes=False)
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    f = hz + hs * 0.5
    wy, sx = c['wy'], c['ombro_x']
    # Pano no rosto com nó atrás, óculos de vidro na testa, avental chamuscado.
    k.box('linen', head, (0, cy - hs * 0.3, hz + hs * 0.06), (hs * 1.0, hs * 0.38, hs * 0.98))
    k.box('linen', head, (0, cy - hs * 0.32, f + hs * 0.12), (hs * 0.6, hs * 0.32, hs * 0.3), (10, 0, 0))
    k.box('linen', head, (0.4, cy - hs * 0.4, hz - hs * 0.56), (hs * 0.22, hs * 0.5, 0.5), (12, 0, 14))
    k.box('leather', head, (0, cy + hs * 0.38, hz), (hs * 1.06, hs * 0.13, hs * 1.04))
    for s in (-1, 1):
        k.box('brass', head, (s * hs * 0.23, cy + hs * 0.4, f + 0.15), (hs * 0.34, hs * 0.3, 0.7))
        k.box('gem', head, (s * hs * 0.23, cy + hs * 0.4, f + 0.5), (hs * 0.22, hs * 0.18, 0.3))
    k.box('burnt', pelvis, (0, 4.9, 2.4), (4.2, 4.0, 0.5), (-8, 0, 0))
    k.box('burnt', body, (0, 8.9, 3.0), (3.6, 4.4, 0.5), (6, 0, 0))
    k.box('piche', pelvis, (0.8, 4.2, 2.75), (1.5, 1.6, 0.3), (-8, 0, 10))
    # Barril de piche nas costas: aduelas, aros, piche escorrendo e torneira.
    for i in range(5):
        x = (i - 2) * 1.05
        k.box('wood', body, (x, 9.8, -4.4 - 0.5 * (1 - abs(i - 2) / 2)), (1.0, 6.2, 3.4 - 0.4 * abs(i - 2)))
    for y in (7.6, 12.0):
        k.box('iron', body, (0, y, -4.6), (5.6, 0.55, 3.8))
    k.box('wood', body, (0, 13.0, -4.6), (4.6, 0.5, 3.2))
    k.box('piche', body, (0, 13.35, -4.6), (3.8, 0.4, 2.6))
    for x, L in ((-1.5, 3.2), (0.2, 4.6), (1.4, 2.4)):
        k.box('piche', body, (x, 13.2 - L / 2, -6.6), (0.9, L, 0.45))
    k.box('brass', body, (2.9, 8.2, -4.6), (1.4, 0.5, 0.5))
    k.box('brass', body, (3.4, 7.7, -4.6), (0.4, 0.9, 0.4))
    for s in (-1, 1):
        k.box('leather', body, (s * 1.7, 10.4, 0.0), (0.7, 0.6, 5.6), (0, 0, 0))
        k.box('leather', body, (s * 1.7, 9.2, 2.75), (0.7, 5.2, 0.4))
    # Jarros pendurados no cinto e um aceso na mão.
    for x, z in ((-2.7, 0.6), (2.75, 0.2)):
        k.box('ochre', body, (x, 5.7, z), (1.4, 1.6, 1.4))
        k.box('dark', body, (x, 6.7, z), (0.8, 0.5, 0.8))
    k.box('ochre', 'Wrist_R', (-sx, wy - 1.7, 0.9), (2.3, 1.9, 2.3))
    k.box('ochre', 'Wrist_R', (-sx, wy - 1.7, 0.9), (1.8, 2.4, 1.8), (0, 45, 0))
    k.box('dark', 'Wrist_R', (-sx, wy - 0.3, 0.9), (1.1, 0.7, 1.1))
    k.box('linen', 'Wrist_R', (-sx, wy + 0.5, 1.1), (0.35, 1.2, 0.35), (16, 0, 0))
    k.box('olho', 'Wrist_R', (-sx, wy + 1.2, 1.3), (0.6, 0.6, 0.6), (30, 30, 0))


def xama(k):
    c = dict(GOB, hip_y=7.0, ombro_y=13.0, pescoco_y=13.6, corcunda=1.3, barriga=0.3, roupa='pele', peito='pele', cinto='osso',
             gola='pele', calca='gobd', bota='dark', manga='gob', antebraco='gob', punho='osso', cabelo='gobd', descalco=True, rosto=False)
    pelvis, body, head = corpo(k, c)
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    f = hz + hs * 0.5
    wy, sx = c['wy'], c['ombro_x']
    # Máscara de crânio de cervo: testa, focinho, dentes, órbitas com brasa, galhada em quatro pontas.
    k.box('osso', head, (0, cy + hs * 0.18, f - 0.1), (hs * 0.92, hs * 0.52, hs * 0.26), (-6, 0, 0))
    k.box('osso', head, (0, cy - hs * 0.12, f + hs * 0.1), (hs * 0.62, hs * 0.4, hs * 0.38), (14, 0, 0))
    k.box('osso', head, (0, cy - hs * 0.36, f + hs * 0.24), (hs * 0.42, hs * 0.34, hs * 0.3), (18, 0, 0))
    k.box('dark', head, (0, cy - hs * 0.42, f + hs * 0.4), (hs * 0.2, hs * 0.14, 0.3), (18, 0, 0))
    for s in (-1, 1):
        k.box('dark', head, (s * hs * 0.25, cy + hs * 0.13, f + hs * 0.04), (hs * 0.28, hs * 0.24, 0.4), (0, 0, s * 14))
        k.box('olho', head, (s * hs * 0.25, cy + hs * 0.12, f + hs * 0.08), (hs * 0.13, hs * 0.11, 0.35))
        k.box('osso', head, (s * hs * 0.38, cy + hs * 0.33, f + 0.1), (hs * 0.36, hs * 0.13, 0.7), (0, 0, s * -10))
        for y0, x0, L, r, z in ((0.62, 0.42, 2.3, -30, 0), (0.98, 0.68, 2.3, -8, -0.2), (1.32, 0.66, 1.7, 22, -0.3), (0.86, 0.84, 1.4, -62, 0.2), (1.16, 0.9, 1.2, -48, -0.2)):
            k.box('wood', head, (s * hs * x0, cy + hs * y0, hz + z), (0.55, L, 0.55), (-8, 0, s * r))
        k.box('gob', head, (s * hs * 0.72, cy + hs * 0.05, hz - 0.2), (hs * 0.5, hs * 0.26, 0.5), (0, s * 18, s * 16))
        k.box('gob', head, (s * hs * 1.06, cy + hs * 0.18, hz - 0.35), (hs * 0.34, hs * 0.14, 0.4), (0, s * 18, s * 28))
        k.box('red', head, (s * hs * 0.44, cy - hs * 0.2, f), (hs * 0.12, hs * 0.34, 0.3))
    # Manto de peles em camadas, com penas nas pontas, e colar de dentes.
    pano(k, pelvis, 8.0, 2.2, 5.4, 3.8, 'pele', 5, abre=0.13, barra='cerda')
    for i in range(9):
        a = i / 8 - 0.5
        k.box('pele', body, (a * 8.0, 13.0 - 0.4 * (i % 2), 2.0 - abs(a) * 2.8), (1.4, 2.6, 0.8), (-14, a * 46, a * -44))
        k.box('cerda', body, (a * 8.2, 13.2 - 0.5 * (i % 2), -2.4 + abs(a) * 2.4), (1.4, 3.4, 0.8), (14, a * -46, a * -40))
        if i % 2:
            k.box('pena', body, (a * 9.2, 10.9, -2.7 + abs(a) * 2.2), (0.7, 2.2, 0.25), (18, a * -46, a * -34))
        k.box('osso', body, (a * 4.6, 11.0 - 2.2 * (0.25 - a * a) * 2, 2.85 - abs(a)), (0.45, 1.0, 0.45), (0, 0, a * 40))
    for i, (x, y) in enumerate(((-2.3, 6.6), (2.4, 6.8))):
        k.box('osso', pelvis, (x, y - 1.6, 1.9), (1.3, 1.3, 1.2))
        k.box('dark', pelvis, (x, y - 1.5, 2.5), (0.9, 0.35, 0.15))
        k.box('leather', pelvis, (x, y - 0.6, 1.9), (0.25, 1.0, 0.25))
    # Cajado torto com garra segurando o cristal, penas e crânio pendurado.
    p = [(-0.2, -6.4, 0), (0.25, -2.6, 0.2), (-0.15, 1.2, 0), (0.3, 5.0, 0.2), (-0.1, 8.6, 0)]
    for i, (x, y, z) in enumerate(p):
        k.box('wood', 'Wrist_R', (-sx + x, wy + y - 0.6, z + 0.5), (0.85 - 0.06 * i, 4.1, 0.85 - 0.06 * i), (4 * (-1) ** i, 0, 7 * (-1) ** i))
    k.box('leather', 'Wrist_R', (-sx, wy - 0.6, 0.6), (1.05, 2.2, 1.05))
    k.box('magia', 'Wrist_R', (-sx, wy + 12.2, 0.5), (1.5, 2.8, 1.5), (0, 45, 0))
    k.box('magia', 'Wrist_R', (-sx, wy + 14.0, 0.5), (0.8, 1.2, 0.8), (0, 45, 0))
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        k.box('wood', 'Wrist_R', (-sx + dx * 1.15, wy + 11.4, 0.5 + dz * 1.15), (0.5, 2.6, 0.5), (dz * 22, 0, dx * -22))
        k.box('wood', 'Wrist_R', (-sx + dx * 1.2, wy + 13.4, 0.5 + dz * 1.2), (0.4, 1.9, 0.4), (dz * -26, 0, dx * 26))
    for i, m in enumerate(('red', 'pena', 'green')):
        k.box(m, 'Wrist_R', (-sx - 0.9, wy + 8.4 - 0.8 * i, 0.4 + 0.3 * i), (0.25, 2.4, 0.8), (0, 0, -24 - 8 * i))


def esqueleto(k):
    """Ossos de verdade: vértebras, costelas arqueadas, bacia vazada, juntas grossas e ossos finos."""
    c = dict(HUMANO, hip_y=13.6, ombro_y=21.6, pescoco_y=22.8, hip_x=1.5, ombro_x=3.9, tronco_w=4.6, tronco_d=3.0,
             perna_w=1.1, braco_w=1.0, cabeca=4.4)
    hy, sy, ny, hx, sx, hs = c['hip_y'], c['ombro_y'], c['pescoco_y'], c['hip_x'], c['ombro_x'], c['cabeca']
    ky, ay = hy * 0.52, 2.0
    ey = sy - (sy - hy) * 0.62
    wy = ey - (sy - hy) * 0.52
    pelvis = k.joint('Pelvis', 'root', (0, hy, 0))
    body = k.joint('Body', pelvis, (0, hy, 0))
    head = k.joint('Head', body, (0, ny, 0.2))
    o = 'osso'
    # bacia: duas asas, sacro e vão no meio
    for s in (-1, 1):
        k.box(o, pelvis, (s * 1.5, hy + 0.3, 0.1), (1.9, 1.7, 1.2), (0, s * 18, s * 20))
        k.box(o, pelvis, (s * 0.9, hy - 0.9, 0.5), (1.3, 0.7, 0.8), (0, 0, s * -24))
    k.box(o, pelvis, (0, hy + 0.1, -0.7), (1.2, 1.7, 0.7))
    # coluna em vértebras
    for i in range(7):
        y = hy + 1.0 + i * 1.02
        k.box(o, body, (0, y, -0.7 + 0.10 * i), (0.95, 0.66, 0.95))
        k.box(o, body, (0, y - 0.05, -1.35 + 0.1 * i), (0.34, 0.4, 0.8), (22, 0, 0))
    # costelas: lado, frente curva e esterno
    for i in range(5):
        y, w = 20.7 - i * 1.05, 2.45 - 0.13 * abs(i - 1) - 0.08 * i
        for s in (-1, 1):
            k.box(o, body, (s * w, y - 0.2, 0.0), (0.44, 0.5, 2.5), (10, 0, 0))
            k.box(o, body, (s * w * 0.56, y + 0.1, -1.15), (w * 0.95, 0.46, 0.44), (0, s * 14, s * 8))
            k.box(o, body, (s * w * 0.62, y - 0.55, 1.32), (w * 0.82, 0.46, 0.42), (0, s * -16, s * -10))
    k.box(o, body, (0, 18.9, 1.5), (0.9, 3.8, 0.42), (-4, 0, 0))
    for s in (-1, 1):
        k.box(o, body, (s * 2.0, 21.7, 0.7), (3.6, 0.5, 0.55), (0, s * 14, s * 6))
        k.box(o, body, (s * 2.2, 20.3, -1.5), (1.9, 2.5, 0.42), (0, s * 10, s * 10))
    k.box(o, head, (0, ny + 0.1, -0.1), (0.9, 1.9, 0.9))
    # crânio: calota, têmporas fundas, maçãs, órbitas, nariz vazado, dentes e mandíbula solta
    cy = ny + 0.9 + hs * 0.52
    c['_cy'], c['_hz'] = cy, 0.25
    f = 0.25 + hs * 0.46
    k.box(o, head, (0, cy + hs * 0.2, 0.05), (hs * 0.94, hs * 0.6, hs * 1.0))
    k.box(o, head, (0, cy - hs * 0.06, 0.2), (hs * 0.78, hs * 0.34, hs * 0.86))
    k.box(o, head, (0, cy + hs * 0.17, f), (hs * 0.92, hs * 0.13, hs * 0.18))
    k.box(o, head, (0, cy - hs * 0.2, f - hs * 0.06), (hs * 0.54, hs * 0.16, hs * 0.24))
    for s in (-1, 1):
        k.box('dark', head, (s * hs * 0.22, cy + hs * 0.02, f - 0.02), (hs * 0.3, hs * 0.24, 0.35))
        k.box('olho', head, (s * hs * 0.22, cy + hs * 0.02, f + 0.12), (hs * 0.13, hs * 0.12, 0.2))
        k.box(o, head, (s * hs * 0.36, cy - hs * 0.13, f - 0.1), (hs * 0.2, hs * 0.13, hs * 0.22))
        k.box(o, head, (s * hs * 0.36, cy - hs * 0.36, 0.55), (hs * 0.12, hs * 0.34, hs * 0.36), (12, 0, 0))
    k.box('dark', head, (0, cy - hs * 0.11, f + 0.12), (hs * 0.11, hs * 0.13, 0.25))
    for i in range(5):
        k.box(o, head, ((i - 2) * hs * 0.105, cy - hs * 0.31, f + 0.06), (hs * 0.075, hs * 0.11, 0.25))
        k.box(o, head, ((i - 2) * hs * 0.1, cy - hs * 0.45, f - 0.06), (hs * 0.07, hs * 0.09, 0.22))
    k.box(o, head, (0, cy - hs * 0.55, f - hs * 0.16), (hs * 0.52, hs * 0.13, hs * 0.4), (6, 0, 0))
    # membros: osso fino, cabeças largas
    for side, s in (('L', 1), ('R', -1)):
        x = s * hx
        hip = k.joint('Hip_' + side, pelvis, (x, hy, 0))
        knee = k.joint('Knee_' + side, hip, (x, ky, 0))
        ankle = k.joint('Ankle_' + side, knee, (x, ay, 0))
        k.box(o, hip, (x * 1.12, hy - 0.4, 0), (1.35, 1.2, 1.25))
        k.box(o, hip, (x, (hy + ky) / 2, 0), (0.8, hy - ky - 1.2, 0.85))
        k.box(o, hip, (x, ky + 0.75, 0), (1.4, 0.9, 1.3))
        k.box(o, knee, (x, ky - 0.1, 0.55), (1.05, 1.15, 0.7))
        k.box(o, knee, (x + s * 0.02, (ky + ay) / 2, 0.1), (0.72, ky - ay - 0.6, 0.78))
        k.box(o, knee, (x + s * 0.55, (ky + ay) / 2, -0.25), (0.32, ky - ay - 1.0, 0.36), (0, 0, s * 3))
        k.box(o, ankle, (x, 1.35, -0.1), (1.15, 1.1, 1.3))
        for d in (-1, 0, 1):
            k.box(o, ankle, (x + d * 0.44, 0.42, 1.35), (0.36, 0.6, 2.4 - 0.3 * abs(d)), (6, d * 9, 0))
        x = s * sx
        sh = k.joint('Shoulder_' + side, body, (x, sy, 0))
        el = k.joint('Elbow_' + side, sh, (x, ey, 0))
        wr = k.joint('Wrist_' + side, el, (x, wy, 0))
        k.box(o, sh, (x - s * 0.1, sy - 0.1, 0), (1.35, 1.25, 1.3))
        k.box(o, sh, (x, (sy + ey) / 2, 0), (0.72, sy - ey - 1.0, 0.78))
        k.box(o, sh, (x, ey + 0.3, 0), (1.15, 0.9, 1.05))
        k.box(o, el, (x - 0.32, (ey + wy) / 2, 0.1), (0.4, ey - wy, 0.45))
        k.box(o, el, (x + 0.32, (ey + wy) / 2, -0.1), (0.38, ey - wy - 0.2, 0.42), (3, 0, 0))
        k.box(o, wr, (x, wy - 0.5, 0), (0.95, 0.9, 1.1))
        for d in (-1, 0, 1):
            k.box(o, wr, (x - s * 0.1, wy - 1.15, 0.1 + d * 0.42), (0.95, 0.42, 0.3))
            k.box(o, wr, (x - s * 0.5, wy - 0.85, 0.1 + d * 0.42), (0.3, 0.75, 0.28))
    c.update(ky=ky, ay=ay, ey=ey, wy=wy)
    # Restos de soldado: elmo rachado, ombreira única, tabardo em farrapos, grevas e escudo quebrado nas costas.
    k.box('ferrugem', head, (0.1, cy + hs * 0.42, -0.05), (hs * 1.1, hs * 0.34, hs * 1.12), (-5, 0, -4))
    k.box('ferrugem', head, (0.15, cy + hs * 0.62, -0.1), (hs * 0.84, hs * 0.16, hs * 0.86), (-5, 0, -4))
    k.box('iron', head, (0.1, cy + hs * 0.28, 0.0), (hs * 1.18, 0.42, hs * 1.2), (-5, 0, -4))
    k.box('iron', head, (0.1, cy + hs * 0.08, f + 0.4), (0.62, hs * 0.44, 0.3))
    k.box('ferrugem', head, (-hs * 0.55, cy - hs * 0.02, 0.0), (0.35, hs * 0.5, hs * 0.6), (0, 0, -4))
    k.box('ferrugem', 'Shoulder_L', (sx + 0.3, 22.2, 0), (3.0, 0.8, 3.0), (0, 0, -24))
    k.box('ferrugem', 'Shoulder_L', (sx + 0.9, 21.4, 0), (2.4, 0.7, 2.7), (0, 0, -34))
    k.box('ferrugem', 'Shoulder_L', (sx + 1.3, 20.5, 0), (1.8, 0.7, 2.4), (0, 0, -44))
    k.box('leather', body, (0, 14.8, 0), (4.0, 0.9, 2.9))
    k.box('brass', body, (0.3, 14.8, 1.5), (1.1, 1.0, 0.3))
    tiras(k, pelvis, 14.6, 6.2, 3.6, 1.5, 'red', 4, giro=-4)
    tiras(k, pelvis, 14.6, 7.0, 3.6, -1.5, 'red', 4, giro=4)
    k.box('red', body, (-0.9, 18.4, 1.85), (1.7, 5.6, 0.3), (-4, 0, -10))
    k.box('ferrugem', 'Knee_R', (-hx, 4.9, 0.5), (1.5, 4.0, 0.9))
    k.box('leather', 'Knee_R', (-hx, 5.6, 0.0), (1.5, 0.5, 1.5))
    k.box('wood', body, (0.6, 18.4, -2.5), (4.4, 6.2, 0.7), (6, 0, 16))
    k.box('wood', body, (-1.9, 16.8, -2.6), (1.6, 3.4, 0.7), (6, 0, 16))
    k.box('ferrugem', body, (0.4, 18.2, -3.0), (1.7, 1.7, 0.6), (6, 0, 16))
    # Lança longa com ponta em folha, travessa e pano.
    k.box('wood', 'Wrist_R', (-sx, wy + 4.4, 0.35), (0.62, 30.0, 0.62))
    k.box('leather', 'Wrist_R', (-sx, wy - 0.8, 0.35), (0.8, 2.6, 0.8))
    k.box('iron', 'Wrist_R', (-sx, wy + 19.4, 0.35), (0.95, 1.2, 0.95))
    k.box('iron', 'Wrist_R', (-sx, wy + 20.2, 0.35), (2.8, 0.42, 0.42))
    k.box('steel', 'Wrist_R', (-sx, wy + 21.6, 0.35), (1.6, 2.6, 0.36))
    k.box('steel', 'Wrist_R', (-sx, wy + 23.6, 0.35), (1.0, 1.9, 0.32))
    k.box('steel', 'Wrist_R', (-sx, wy + 25.0, 0.35), (0.45, 1.3, 0.28))
    for i, L in enumerate((3.6, 2.6)):
        k.box('red', 'Wrist_R', (-sx + 0.15 * i, wy + 18.4 - L / 2, -0.4 - 0.5 * i), (0.25, L, 0.8), (8, 0, 0))


def cultista(k):
    c = dict(HUMANO, ombro_x=4.1, corcunda=0.7, roupa='roxo', peito='roxo', cinto='linen', gola='roxo', calca='roxo', bota='dark',
             manga='roxo', antebraco='roxo', punho='brass', pele='osso', cabelo='dark', rosto=False, orelhas=False)
    pelvis, body, head = corpo(k, c)
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    f = hz + hs * 0.5
    wy, ey, sx = c['wy'], c['ey'], c['ombro_x']
    pano(k, pelvis, 14.2, 0.9, 6.4, 4.4, 'roxo', 6, abre=0.085, barra='burnt')
    # Estola com símbolos em latão, corda na cintura com nós.
    for z, r in ((2.75, -5), (-2.7, 5)):
        k.box('burnt', body, (0, 17.6, z), (2.4, 6.8, 0.4))
        k.box('burnt', pelvis, (0, 9.2, z * 1.22), (2.4, 9.0, 0.5), (r, 0, 0))
    for y in (20.0, 17.6):
        k.box('brass', body, (0, y, 3.0), (1.2, 0.35, 0.25))
        k.box('brass', body, (0, y, 3.0), (0.35, 1.2, 0.25))
    k.box('magia', body, (0, 18.8, 3.0), (0.8, 0.8, 0.35), (0, 0, 45))
    for i, L in enumerate((4.6, 5.8)):
        k.box('linen', pelvis, (-1.9 + 0.7 * i, 13.4 - L / 2, 2.9), (0.42, L, 0.42), (-6, 0, 3))
        k.box('linen', pelvis, (-1.9 + 0.7 * i, 13.4 - L, 3.2), (0.8, 0.8, 0.8))
    # Capuz fundo em gomos, com bico na testa e ponta caída; rosto é só sombra, olhos e máscara partida.
    k.box('roxo', head, (0, cy + hs * 0.46, hz - 0.25), (hs * 1.22, hs * 0.44, hs * 1.24), (6, 0, 0))
    k.box('roxo', head, (0, cy + hs * 0.0, hz - hs * 0.42), (hs * 1.24, hs * 1.0, hs * 0.52))
    for s in (-1, 1):
        k.box('roxo', head, (s * hs * 0.57, cy + hs * 0.0, hz + 0.1), (hs * 0.24, hs * 1.06, hs * 1.12), (0, s * -5, s * 3))
        k.box('roxo', head, (s * hs * 0.44, cy - hs * 0.52, hz + 0.3), (hs * 0.5, hs * 0.3, hs * 1.0), (0, 0, s * 24))
        k.box('brass', head, (s * hs * 0.56, cy + hs * 0.02, hz + hs * 0.67), (hs * 0.14, hs * 0.98, 0.25), (0, 0, s * 3))
    k.box('roxo', head, (0, cy + hs * 0.6, hz + hs * 0.46), (hs * 0.86, hs * 0.24, hs * 0.5), (22, 0, 0))
    k.box('roxo', head, (0, cy + hs * 0.62, hz - hs * 0.56), (hs * 0.72, hs * 0.5, hs * 0.6), (-26, 0, 0))
    k.box('roxo', head, (0.1, cy + hs * 0.45, hz - hs * 0.98), (hs * 0.38, hs * 0.34, hs * 0.6), (-58, 0, 0))
    k.box('dark', head, (0, cy + hs * 0.02, f + 0.1), (hs * 0.94, hs * 0.98, 0.35))
    k.box('osso', head, (0, cy - hs * 0.2, f + 0.4), (hs * 0.6, hs * 0.44, 0.4), (8, 0, 0))
    k.box('dark', head, (hs * 0.06, cy - hs * 0.2, f + 0.62), (0.18, hs * 0.44, 0.12), (8, 0, 12))
    for i in range(4):
        k.box('dark', head, ((i - 1.5) * hs * 0.13, cy - hs * 0.32, f + 0.64), (hs * 0.05, hs * 0.14, 0.1), (8, 0, 0))
    for s in (-1, 1):
        k.box('olho', head, (s * hs * 0.2, cy + hs * 0.1, f + 0.4), (hs * 0.2, hs * 0.09, 0.3), (0, 0, s * 14))
    # Ombros largos com gola de correntes, mangas de sino, mão acesa e livro acorrentado.
    for i in range(7):
        a = i / 6 - 0.5
        k.box('brass', body, (a * 6.6, 20.9 - 2.6 * (0.25 - a * a) * 2, 3.0 - abs(a) * 1.6), (0.75, 0.42, 0.42), (0, 0, a * 60 + 20 * (-1) ** i))
    for side, s in (('L', 1), ('R', -1)):
        k.box('roxo', 'Shoulder_' + side, (s * (sx + 0.2), 21.2, 0), (3.2, 1.5, 3.8), (0, 0, s * -20))
        k.box('burnt', 'Shoulder_' + side, (s * (sx + 0.6), 20.3, 0), (2.9, 0.6, 4.0), (0, 0, s * -24))
        k.box('roxo', 'Elbow_' + side, (s * sx, wy + 1.6, -0.2), (2.9, 2.6, 3.3))
        k.box('roxo', 'Elbow_' + side, (s * sx, wy + 0.2, -0.8), (3.2, 2.0, 3.2), (12, 0, 0))
        k.box('burnt', 'Elbow_' + side, (s * sx, wy - 0.8, -1.2), (3.35, 0.6, 2.8), (12, 0, 0))
    for d, (x, y, z) in enumerate(((0, -2.6, 0.7), (0.8, -3.4, 0.4), (-0.7, -3.6, 1.0), (0.1, -4.4, 0.7))):
        t = 1.35 - 0.3 * d
        k.box('magia', 'Wrist_L', (sx + x, wy + y, z), (t, t, t), (45, 45 * d, 20))
    k.box('red', pelvis, (3.7, 11.6, 0.8), (1.3, 3.6, 2.8), (0, 0, 6))
    k.box('linen', pelvis, (3.75, 11.6, 1.0), (0.95, 3.2, 2.8), (0, 0, 6))
    k.box('brass', pelvis, (4.4, 11.6, 0.8), (0.3, 1.2, 1.2), (0, 0, 51))


def _orc(**mais):
    return dict(HUMANO, pele='orcg', corcunda=1.2, queixo=1.02, orelhas=False, maos=1.15, **mais)


def cara_orc(k, head, c):
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    f = hz + hs * 0.48
    k.box('orcg', head, (0, cy - hs * 0.33, hz + hs * 0.18), (hs * 1.0, hs * 0.36, hs * 0.76), (-5, 0, 0))
    k.box('dark', head, (0, cy - hs * 0.22, f + hs * 0.07), (hs * 0.66, hs * 0.08, 0.3))
    k.box('orcg', head, (0, cy - hs * 0.04, f + hs * 0.05), (hs * 0.28, hs * 0.17, hs * 0.18))
    for s in (-1, 1):
        k.box('osso', head, (s * hs * 0.29, cy - hs * 0.14, f + hs * 0.13), (hs * 0.13, hs * 0.34, hs * 0.13), (-8, 0, s * -9))
        k.box('osso', head, (s * hs * 0.12, cy - hs * 0.2, f + hs * 0.09), (hs * 0.08, hs * 0.13, hs * 0.08))
        k.box('orcg', head, (s * hs * 0.6, cy + hs * 0.02, hz - 0.2), (hs * 0.34, hs * 0.24, 0.5), (0, s * 20, s * 26))
        k.box('orcg', head, (s * hs * 0.82, cy + hs * 0.13, hz - 0.35), (hs * 0.24, hs * 0.12, 0.4), (0, s * 20, s * 38))
    olhos(k, head, c, 0.21, 16)


def escudeiro(k):
    c = _orc(hip_y=12.4, ombro_y=21.6, pescoco_y=22.6, hip_x=2.1, ombro_x=5.6, tronco_w=8.6, tronco_d=5.4, perna_w=2.9,
             braco_w=2.7, cabeca=5.0, roupa='leather', peito='iron', cinto='dark', gola='leather', calca='wool', bota='dark',
             manga='orcg', antebraco='orcg', punho='iron', cabelo='dark')
    pelvis, body, head = corpo(k, c)
    cara_orc(k, head, c)
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    wy, ey, sx = c['wy'], c['ey'], c['ombro_x']
    # Couraça em lâminas com rebites, saiote de placas sobre pano vermelho.
    for i, y in enumerate((19.6, 17.8, 16.0)):
        k.box('iron', body, (0, y, 0.55), (9.0 - 0.35 * i, 1.55, 6.4 - 0.2 * i), (4, 0, 0))
        rebites(k, body, [(s * (3.7 - 0.2 * i), y, 3.75 - 0.05 * i) for s in (-1, 1)], 'brass', 0.55)
    tiras(k, pelvis, 13.0, 6.4, 7.4, 2.9, 'red', 5, giro=-5)
    tiras(k, pelvis, 13.0, 6.4, 7.4, -2.8, 'red', 5, giro=5)
    for s in (-1, 1):
        for i in range(2):
            k.box('iron', pelvis, (s * (4.1 + 0.3 * i), 11.5 - 1.9 * i, 0), (0.7, 2.4, 4.6 - 0.4 * i), (0, 0, s * 10))
        for x in (0.32, 0.12):
            k.box('leather', pelvis, (s * 8.4 * x, 10.9, 3.35), (1.3, 3.6, 0.5), (-7, 0, 0))
            k.box('brass', pelvis, (s * 8.4 * x, 9.6, 3.75), (0.55, 0.55, 0.3))
    # Ombreiras em três lâminas; a direita tem espinhos.
    for side, s in (('L', 1), ('R', -1)):
        for i in range(3):
            k.box('iron', 'Shoulder_' + side, (s * (sx + 0.35 + 0.5 * i), 22.4 - 1.05 * i, 0), (4.4 - 0.55 * i, 1.0, 5.4 - 0.35 * i), (0, 0, s * (-20 - 11 * i)))
        k.box('leather', 'Shoulder_' + side, (s * sx, 18.6, 0), (3.1, 0.8, 3.3))
        k.box('iron', 'Knee_' + side, (s * c['hip_x'], c['ky'], 1.5), (2.7, 2.4, 1.1), (-6, 0, 0))
        k.box('iron', 'Knee_' + side, (s * c['hip_x'], 4.4, 1.45), (2.3, 3.4, 0.7))
    for z in (-1.4, 1.4):
        k.box('steel', 'Shoulder_R', (-sx - 1.2, 23.9, z), (0.8, 2.3, 0.8), (0, 0, 24))
    # Elmo aberto com crista de crina, protetor de nuca e bochecheiras.
    k.box('iron', head, (0, cy + hs * 0.38, hz - 0.05), (hs * 1.12, hs * 0.36, hs * 1.12))
    k.box('iron', head, (0, cy + hs * 0.58, hz - 0.1), (hs * 0.86, hs * 0.2, hs * 0.9))
    k.box('steel', head, (0, cy + hs * 0.25, hz + 0.05), (hs * 1.2, 0.55, hs * 1.2))
    k.box('steel', head, (0, cy + hs * 0.12, hz + hs * 0.58), (hs * 0.15, hs * 0.34, 0.5))
    k.box('iron', head, (0, cy - hs * 0.02, hz - hs * 0.55), (hs * 1.05, hs * 0.5, 0.5), (12, 0, 0))
    for i in range(6):
        k.box('red', head, (0, cy + hs * (0.86 - 0.035 * (i - 2) ** 2), hz + hs * (0.42 - 0.2 * i)), (0.75, hs * 0.34, hs * 0.22), (-22 + 14 * i, 0, 0))
    # Escudo de torre em tábuas, moldura de ferro, umbo com presa pintada e flechas cravadas.
    X, Y, Z = sx - 3.0, wy + 2.6, 4.4
    for i in range(5):
        k.box('wood', 'Elbow_L', (X + (i - 2) * 1.62, Y - 0.12 * (i % 2), Z + 0.35 * (1 - abs(i - 2) / 2)), (1.56, 16.6 - 0.5 * abs(i - 2), 0.8))
    for y in (-7.9, 0.0, 7.9):
        k.box('iron', 'Elbow_L', (X, Y + y, Z + 0.35), (8.6, 0.95, 1.35))
    for s in (-1, 1):
        k.box('iron', 'Elbow_L', (X + s * 4.15, Y, Z + 0.1), (0.7, 16.4, 1.25))
        for y in (-7.9, 0, 7.9):
            k.box('brass', 'Elbow_L', (X + s * 3.4, Y + y, Z + 1.1), (0.55, 0.55, 0.45))
        k.box('osso', 'Elbow_L', (X + s * 1.2, Y - 3.0, Z + 0.95), (0.9, 3.2, 0.35), (0, 0, s * 16))
        k.box('red', 'Elbow_L', (X + s * 2.0, Y + 4.2, Z + 0.95), (1.7, 1.0, 0.35), (0, 0, s * 18))
    k.box('steel', 'Elbow_L', (X, Y, Z + 1.0), (3.0, 3.0, 0.9))
    k.box('steel', 'Elbow_L', (X, Y, Z + 1.5), (1.8, 1.8, 1.0), (0, 0, 45))
    k.box('steel', 'Elbow_L', (X, Y, Z + 2.3), (0.7, 0.7, 1.2))
    for x, y, r in ((-2.2, 5.6, 14), (1.7, -4.8, -10)):
        k.box('wood', 'Elbow_L', (X + x, Y + y, Z + 2.2), (0.28, 0.28, 3.0), (r, r, 0))
        k.box('pena', 'Elbow_L', (X + x + 0.04 * r, Y + y - 0.03 * r, Z + 3.5), (0.7, 0.18, 0.9), (r, r, 0))
    # Machadinha pesada.
    k.box('wood', 'Wrist_R', (-sx, wy - 0.9, 2.6), (0.85, 0.85, 8.4))
    k.box('leather', 'Wrist_R', (-sx, wy - 0.9, 0.4), (1.05, 1.05, 2.2))
    k.box('iron', 'Wrist_R', (-sx, wy - 0.9, 6.2), (1.3, 1.5, 1.8))
    k.box('steel', 'Wrist_R', (-sx, wy - 2.6, 6.3), (0.5, 2.6, 2.6))
    k.box('steel', 'Wrist_R', (-sx, wy - 4.1, 6.3), (0.36, 1.0, 3.8))


def brutamonte(k):
    c = _orc(hip_y=12.8, ombro_y=26.4, pescoco_y=26.6, hip_x=2.8, ombro_x=7.6, tronco_w=11.6, tronco_d=7.4, perna_w=3.7,
             braco_w=3.9, cabeca=5.2, barriga=0.8, roupa='orcg', peito='orcg', cinto='iron', gola='pele', calca='leather', bota='dark',
             manga='orcg', antebraco='orcg', punho='iron', cabelo='dark')
    c.update(corcunda=2.6, maos=1.3)
    pelvis, body, head = corpo(k, c)
    cara_orc(k, head, c)
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    wy, ey, sx = c['wy'], c['ey'], c['ombro_x']
    # Corpo de força bruta: trapézios, peitorais caídos, umbigo, cicatrizes e pintura de guerra.
    for s in (-1, 1):
        k.box('orcg', body, (s * 3.6, 27.2, 0.2), (4.6, 2.6, 5.4), (0, 0, s * -24))
        k.box('orcg', body, (s * 2.7, 22.6, 4.8), (5.0, 3.0, 1.6), (12, 0, s * 4))
        k.box('red', body, (s * 2.6, 24.6, 5.0), (3.4, 0.7, 0.4), (4, 0, s * -20))
        k.box('red', body, (s * 2.4, 23.4, 5.5), (2.6, 0.6, 0.4), (10, 0, s * -20))
        k.box('orcg', 'Shoulder_' + ('L' if s > 0 else 'R'), (s * (sx + 0.4), 25.4, 0), (5.2, 4.6, 5.6), (0, 0, s * -12))
        k.box('orcg', 'Elbow_' + ('L' if s > 0 else 'R'), (s * (sx + 0.1), ey - 1.8, 0.3), (4.4, 4.4, 4.7))
    k.box('dark', body, (0, 15.9, 6.35), (0.7, 0.7, 0.3))
    for x, y, r in ((-2.6, 18.6, 34), (-1.8, 18.0, 34)):
        k.box('skinb', body, (x, y, 5.9), (0.4, 3.0, 0.3), (0, 0, r))
    # Pele de urso no ombro direito, com cabeça; ombreira de ferro cravejada no esquerdo.
    for i in range(7):
        k.box('pele', body, (-8.6 + 1.9 * i, 28.0 - 0.32 * abs(i - 2), -1.0 - 0.3 * (i % 2)), (2.1, 1.9, 7.4), (8, 0, 20 - 7 * i))
        k.box('cerda', body, (-8.4 + 1.9 * i, 23.6 - 0.8 * (i % 3), -4.9), (2.0, 7.4 - 0.9 * (i % 3), 0.9), (6, 0, 4 - i))
    k.box('pele', 'Shoulder_R', (-sx - 1.2, 28.4, 1.6), (4.6, 3.2, 4.8), (10, 0, 14))
    k.box('pele', 'Shoulder_R', (-sx - 1.4, 27.6, 4.6), (2.6, 2.0, 2.4), (14, 0, 14))
    k.box('dark', 'Shoulder_R', (-sx - 1.4, 27.9, 5.9), (1.2, 0.9, 0.5), (14, 0, 14))
    for s in (-1, 1):
        k.box('pele', 'Shoulder_R', (-sx - 1.2 + s * 1.8, 30.3, 0.9), (1.3, 1.4, 0.8), (10, 0, 14))
        k.box('osso', 'Shoulder_R', (-sx - 1.3 + s * 0.9, 26.3, 5.2), (0.4, 1.0, 0.4), (14, 0, 14))
    for i in range(3):
        k.box('iron', 'Shoulder_L', (sx + 0.7 + 0.7 * i, 28.4 - 1.5 * i, 0), (6.2 - 0.7 * i, 1.4, 7.4 - 0.5 * i), (0, 0, -16 - 12 * i))
    for z in (-2.2, 0, 2.2):
        k.box('steel', 'Shoulder_L', (sx + 1.6, 30.2, z), (1.0, 3.0, 1.0), (0, 0, -24))
    # Cinturão de campeão com caveira, correntes e saiote de couro.
    k.box('iron', body, (0, 13.9, 0.6), (11.6, 2.0, 9.6))
    k.box('osso', body, (0, 14.0, 5.9), (3.2, 2.8, 1.6))
    k.box('osso', body, (0, 12.4, 6.0), (2.0, 1.0, 1.3))
    for s in (-1, 1):
        k.box('dark', body, (s * 0.75, 14.2, 6.75), (0.9, 0.9, 0.3))
    for i in range(6):
        a = i / 5 - 0.5
        k.box('brass', pelvis, (a * 8.4, 12.2 - 3.2 * (0.25 - a * a), 5.2 - abs(a) * 1.2), (1.1, 0.6, 0.6), (0, 0, 35 * (-1) ** i))
    tiras(k, pelvis, 13.0, 6.6, 9.4, 4.2, 'leather', 5, 'iron', giro=-6)
    tiras(k, pelvis, 13.0, 7.0, 9.4, -3.9, 'leather', 5, 'iron', giro=6)
    # Elmo de chifres de touro em três segmentos e viseira de barras.
    k.box('iron', head, (0, cy + hs * 0.4, hz - 0.1), (hs * 1.12, hs * 0.36, hs * 1.1))
    k.box('iron', head, (0, cy + hs * 0.6, hz - 0.15), (hs * 0.82, hs * 0.18, hs * 0.86))
    k.box('steel', head, (0, cy + hs * 0.27, hz), (hs * 1.2, 0.6, hs * 1.18))
    k.box('steel', head, (0, cy + hs * 0.42, hz), (0.8, hs * 0.44, hs * 1.2))
    for s in (-1, 1):
        for x, y, L, t, r in ((0.78, 0.44, 2.5, 1.5, -72), (1.16, 0.7, 2.4, 1.15, -34), (1.3, 1.1, 2.0, 0.7, -4)):
            k.box('osso', head, (s * hs * x, cy + hs * y, hz + 0.1), (t, L, t), (0, 0, s * r))
        k.box('brass', head, (s * hs * 0.62, cy + hs * 0.42, hz + 0.1), (0.7, 1.9, 1.9))
    # Braçadeiras com correntes partidas e joelheira de crânio.
    for side, s in (('L', 1), ('R', -1)):
        k.box('iron', 'Elbow_' + side, (s * sx, wy + 1.7, 0.05), (4.3, 2.6, 4.6))
        rebites(k, 'Elbow_' + side, [(s * sx + d, wy + 1.7, 2.45) for d in (-1.3, 0, 1.3)], 'brass', 0.6)
        for i in range(3):
            k.box('steel', 'Elbow_' + side, (s * (sx + 2.2), wy - 0.1 - 1.0 * i, 0), (0.5, 1.2, 0.5) if i % 2 else (0.5, 0.7, 1.1))
    k.box('osso', 'Knee_L', (c['hip_x'], c['ky'] + 0.3, 2.3), (2.6, 2.4, 1.3), (-6, 0, 0))
    for s in (-1, 1):
        k.box('dark', 'Knee_L', (c['hip_x'] + s * 0.6, c['ky'] + 0.5, 3.0), (0.7, 0.7, 0.25), (-6, 0, 0))
    # Tronco de árvore como clava: casca, aros, cravos e raízes.
    Z = wy - 1.4
    k.box('wood', 'Wrist_R', (-sx, Z, 3.0), (1.6, 1.6, 9.0))
    k.box('leather', 'Wrist_R', (-sx, Z, 0.4), (1.9, 1.9, 4.0))
    k.box('wood', 'Wrist_R', (-sx, Z, 9.6), (3.0, 3.0, 5.6))
    k.box('wood', 'Wrist_R', (-sx, Z, 13.8), (4.2, 4.2, 4.4))
    k.box('wood', 'Wrist_R', (-sx, Z, 13.6), (3.6, 3.6, 4.2), (0, 0, 45))
    for z, t in ((8.0, 3.5), (11.4, 4.3), (15.2, 4.9)):
        k.box('iron', 'Wrist_R', (-sx, Z, z), (t, t, 0.7))
    for dx, dy, z in ((2.6, 0, 13.2), (-2.6, 0.4, 14.2), (0, 2.6, 13.6), (0.5, -2.6, 14.0), (1.9, 1.9, 12.6), (-1.9, -1.9, 13.0), (0, 0, 16.6)):
        n = 1.0 if (dx or dy) else 0
        k.box('steel', 'Wrist_R', (-sx + dx, Z + dy, z), (0.8 + 0.9 * (abs(dx) > 2), 0.8 + 0.9 * (abs(dy) > 2), 0.8 + 1.2 * (1 - n)))


def rato(k):
    """Rato gigante: garupa alta e redonda, cabeça comprida, orelhas rasgadas, rabo em chicote e feridas."""
    k = Escala(k, 1.55)
    body = k.joint('Body', 'root', (0, 2.9, 0))
    head = k.joint('Head', body, (0, 3.4, 3.0))
    tail = k.joint('Tail', body, (0, 3.2, -3.4))
    m = 'ratp'
    k.box(m, body, (0, 3.7, -1.7), (3.5, 3.3, 3.2), (-10, 0, 0))
    k.box(m, body, (0, 4.6, -1.2), (2.6, 1.8, 3.2), (-6, 0, 0))
    k.box(m, body, (0, 3.5, 0.7), (3.0, 2.8, 3.0), (6, 0, 0))
    k.box(m, body, (0, 3.4, 2.4), (2.5, 2.3, 1.8), (10, 0, 0))
    k.box('skinb', body, (0, 2.1, -0.3), (2.3, 0.7, 5.0))
    for s in (-1, 1):
        k.box(m, body, (s * 1.6, 3.0, -1.8), (1.0, 2.6, 2.6), (0, 0, s * 8))
    # Pelo eriçado em tufos no dorso, mancha de sarna e costelas.
    for i in range(7):
        z = 2.6 - 0.95 * i
        y = 4.8 + 0.75 * (1 - abs(i - 4) / 4)
        k.box('cerda', body, (0.3 * (-1) ** i, y, z), (0.7, 1.15, 0.8), (-36, 0, 10 * (-1) ** i))
        if i % 2:
            for s in (-1, 1):
                k.box('cerda', body, (s * 1.1, y - 0.35, z), (0.5, 0.8, 0.6), (-36, 0, s * -28))
    k.box('skinb', body, (1.72, 3.6, 0.6), (0.3, 1.2, 1.3), (6, 0, 0))
    k.box('rubi', body, (1.86, 3.5, 0.5), (0.2, 0.4, 0.7), (6, 0, 0))
    # Cabeça em cunha com dentões, bigodes e orelhas (a esquerda rasgada).
    k.box(m, head, (0, 3.7, 3.9), (2.3, 2.1, 2.2), (6, 0, 0))
    k.box(m, head, (0, 3.35, 5.4), (1.6, 1.5, 1.8), (10, 0, 0))
    k.box(m, head, (0, 3.05, 6.6), (1.05, 1.0, 1.2), (12, 0, 0))
    k.box('focinho', head, (0, 3.1, 7.3), (0.7, 0.55, 0.45))
    k.box('skinb', head, (0, 2.35, 5.6), (1.1, 0.5, 2.0), (-8, 0, 0))
    for s in (-1, 1):
        k.box('osso', head, (s * 0.2, 2.35, 6.95), (0.32, 1.0, 0.3), (-8, 0, 0))
        k.box('olho', head, (s * 0.86, 3.95, 5.15), (0.35, 0.45, 0.6), (0, s * 14, 0))
        k.box(m, head, (s * 0.8, 4.35, 5.0), (0.7, 0.35, 1.0), (8, 0, s * -14))
        h = 1.7 if s < 0 else 1.2
        k.box('focinho', head, (s * 1.25, 5.0, 3.5), (1.4, h, 0.35), (-14, s * 20, s * -18))
        k.box(m, head, (s * 1.25, 4.95, 3.25), (1.65, h + 0.2, 0.3), (-14, s * 20, s * -18))
        for j in (-1, 0, 1):
            k.box('pena', head, (s * 1.2, 2.95 + 0.22 * j, 6.5), (1.5, 0.08, 0.08), (0, s * 16, s * 12 * j))
    k.box('focinho', head, (1.75, 5.65, 3.4), (0.4, 0.7, 0.3), (-14, 20, -30))
    # Rabo em chicote, segmentos rosados que afinam.
    y, z = 3.1, -3.7
    for i in range(8):
        t = 0.72 - 0.07 * i
        k.box('focinho', tail, (0.18 * (i % 2) * (1 if i < 4 else -1), y, z), (t, t, 1.35), (24 - 9 * i, 0, 0))
        y -= 0.42 - 0.13 * i
        z -= 1.12
    # Patas com garras.
    for nome, sx, pz in (('FL', 1, 1.9), ('FR', -1, 1.9), ('BL', 1, -2.0), ('BR', -1, -2.0)):
        tras = pz < 0
        x = sx * (1.25 if tras else 1.05)
        leg = k.joint('Leg_' + nome, body, (x, 2.4, pz))
        knee = k.joint('Knee_' + nome, leg, (x, 1.2, pz))
        k.box(m, leg, (x, 1.95, pz), (1.15 if tras else 0.85, 1.7, 1.5 if tras else 1.0), (-16 if tras else 6, 0, 0))
        k.box('focinho', knee, (x, 0.75, pz), (0.55, 1.1, 0.6))
        k.box('focinho', knee, (x, 0.2, pz + 0.45), (0.85, 0.38, 1.4 if tras else 1.1))
        for d in (-1, 0, 1):
            k.box('osso', knee, (x + d * 0.28, 0.16, pz + (1.3 if tras else 1.1)), (0.14, 0.2, 0.5))


VARIANTES = dict(goblin=goblin, rato=rato, esqueleto=esqueleto, arqueiro=arqueiro, escudeiro=escudeiro,
                 bombardeiro=bombardeiro, javali=javali, cultista=cultista, xama=xama, brutamonte=brutamonte)


def build(asset: str):
    k = Kit(asset)
    VARIANTES[asset.replace('char_inimigo_', '')[:-3]](k)
    return k.b
