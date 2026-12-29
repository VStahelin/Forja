"""Aldeões da Vila do Portão v2 (22/12/2026), sobre o corpo2 e sem teto de triângulos. Mesmas juntas,
proporções e nomes; ferramentas e armas continuam sendo itens separados presos no punho (itens_aldeoes).
Cada um conta o próprio ofício pela roupa e pela tralha que carrega."""
from __future__ import annotations

import math

from mr_lib.aldeoes import Kit, HUMANO
from mr_lib.corpo2 import corpo, pano, tiras, rebites
from mr_lib.herois2 import cabelo, trancas
from mr_lib.rosto import Rosto, barba_viva, sem_feicoes

GENTE = dict(HUMANO, cabeca=4.2, pescoco_y=22.0, maos=1.1)


def _gola_camisa(k, body, mat='linen'):
    for s in (-1, 1):
        k.box(mat, body, (s * 1.0, 21.4, 2.0), (1.7, 0.8, 0.6), (-14, 0, s * -28))


def _bolso(k, grupo, x, y, z, mat='leather', giro=0):
    k.box(mat, grupo, (x, y, z), (1.7, 1.9, 1.3), (0, 0, giro))
    k.box('dark', grupo, (x, y + 0.6, z + 0.12), (1.85, 0.8, 1.35), (0, 0, giro))
    k.box('brass', grupo, (x, y + 0.15, z + 0.78), (0.42, 0.42, 0.25), (0, 0, giro))


def mulher(k):
    c = dict(GENTE, hip_y=12.6, ombro_y=20.1, pescoco_y=21.2, hip_x=1.45, ombro_x=3.75, tronco_w=5.1, tronco_d=3.5, perna_w=2.1,
             braco_w=1.7, cabeca=4.1, roupa='green', peito='linen', cinto='leather', gola='linen', calca='wool', bota='leather',
             manga='linen', antebraco='skin', punho='linen', cabelo='hairr', queixo=0.6)
    pelvis, body, head = sem_feicoes(k, corpo, c, fino=True)     # o rosto animado entra no fim
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    wy, sx = c['wy'], c['ombro_x']
    # Saia rodada em gomos sobre anágua clara, avental com bolso e barra bordada.
    pano(k, pelvis, 13.4, 2.0, 5.4, 4.0, 'green', 6, abre=0.125, barra='ochre')
    pano(k, pelvis, 5.0, 1.0, 6.6, 5.2, 'linen', 6, abre=0.05)
    for x in (-1.35, 0, 1.35):
        k.box('white', pelvis, (x, 8.3 - 0.25 * (x == 0), 3.45), (1.42, 9.4, 0.5), (-6, 0, x * 1.4))
        k.box('red', pelvis, (x * 1.12, 4.5 - 0.25 * (x == 0), 3.98), (1.46, 0.5, 0.45), (-6, 0, x * 1.4))
    k.box('linen', pelvis, (0.9, 8.6, 3.85), (1.8, 1.9, 0.4), (-6, 0, 0))
    k.box('red', pelvis, (0.9, 9.4, 3.85), (1.9, 0.36, 0.45), (-6, 0, 0))
    k.box('white', body, (0, 13.4, 0), (5.46, 0.9, 4.1))
    for s in (-1, 1):
        k.box('white', body, (s * 1.0, 13.0, -2.4), (1.7, 1.1, 0.6), (0, 0, s * 24))
        k.box('white', pelvis, (s * 0.8, 10.8, -2.8), (0.8, 3.8, 0.4), (5, 0, s * 6))
    # Corpete vermelho com cadarço, blusa bufante de mangas arregaçadas, xale.
    for s in (-1, 1):
        k.box('red', body, (s * 1.5, 17.0, 1.95), (2.0, 5.0, 0.6), (-3, 0, s * 4))
        k.box('red', body, (s * 1.5, 19.8, 0), (0.7, 0.6, 4.2))
        for i in range(4):
            k.box('linen', body, (0, 18.7 - 1.15 * i, 2.35), (1.5, 0.2, 0.2), (0, 0, s * 26))
        k.box('linen', 'Shoulder_' + ('L' if s > 0 else 'R'), (s * (sx + 0.1), 18.8, 0), (2.7, 2.9, 2.9))
        k.box('linen', 'Elbow_' + ('L' if s > 0 else 'R'), (s * sx, c['ey'] - 0.5, 0.05), (2.25, 1.1, 2.5))
    k.box('red', body, (0, 16.8, -1.9), (4.4, 5.0, 0.5))
    for i in range(7):
        a = i / 6 - 0.5
        k.box('ochre', body, (a * 6.0, 20.2 - 0.3 * (i % 2) - 0.6 * (1 - abs(a) * 2), -1.9 + abs(a) * 2.8), (1.15, 2.4, 0.5), (12, a * -56, a * -36))
        k.box('mustard', body, (a * 6.2, 18.8 - 0.3 * (i % 2) - 0.6 * (1 - abs(a) * 2), -2.15 + abs(a) * 2.8), (0.5, 0.9, 0.4), (12, a * -56, a * -36))
    # Lenço amarrado, mechas ruivas, brincos e trança grossa com fita.
    cabelo(k, head, c, 'hairr', nuca=0.7)
    k.box('white', head, (0, cy + hs * 0.5, hz - 0.35), (hs * 1.12, hs * 0.28, hs * 1.0), (-8, 0, 0))
    k.box('white', head, (0, cy + hs * 0.22, hz - hs * 0.5), (hs * 1.1, hs * 0.62, hs * 0.3), (4, 0, 0))
    for i in range(5):
        k.box('red', head, ((i - 2) * hs * 0.22, cy + hs * (0.45 - 0.02 * abs(i - 2)), hz + hs * 0.16), (0.42, 0.42, hs * 0.1))
    for s in (-1, 1):
        k.box('white', head, (s * 0.7, cy - hs * 0.12, hz - hs * 0.7), (1.3, 0.8, 0.5), (0, 0, s * 26))
        k.box('brass', head, (s * hs * 0.55, cy - hs * 0.2, hz), (0.36, 0.6, 0.36))
    trancas(k, head, 'hairr', 0.0, cy - hs * 0.35, hz - hs * 0.62, 6, 1.35, 1.0, 'red', -0.1)
    r = Rosto(k, head, cy, hs, hz, sobe=0.07, olho_x=0.215)
    r.olhos('skin', 'hairr', 'leather', w=0.20, h=0.135, sob=(0.19, 0.036), cilio='dark')
    r.nariz('skin', 0.115, 0.10)
    r.boca_fina('skin', 'carne', 0.13)


def homem(k):
    c = dict(GENTE, roupa='blue', peito='linen', cinto='leather', gola='linen', calca='wool', bota='leather', manga='linen',
             antebraco='skin', punho='linen', cabelo='hairb', barriga=0.35, queixo=0.8)
    pelvis, body, head = sem_feicoes(k, corpo, c)     # o rosto animado entra no fim
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    wy, sx = c['wy'], c['ombro_x']
    # Colete aberto azul sobre camisa, suspensórios, remendos e joelheiras de pano.
    for s in (-1, 1):
        k.box('blue', body, (s * 2.35, 17.2, 2.0), (2.0, 6.8, 0.7), (-2, s * 8, s * 3))
        k.box('leather', body, (s * 1.25, 17.8, 2.35), (0.6, 7.0, 0.35), (-2, 0, s * -3))
        k.box('leather', body, (s * 1.25, 21.5, 0), (0.6, 0.4, 4.2))
        k.box('brass', body, (s * 1.3, 14.9, 2.6), (0.6, 0.6, 0.3))
        k.box('linen', 'Elbow_' + ('L' if s > 0 else 'R'), (s * sx, c['ey'] - 0.5, 0.05), (2.6, 1.2, 2.9))
        k.box('blue', body, (s * 2.9, 17.4, 0), (1.1, 6.6, 4.3))
    k.box('blue', body, (0, 17.4, -2.1), (5.9, 6.8, 0.6))
    _gola_camisa(k, body)
    k.box('red', body, (0, 21.6, 0.1), (4.0, 0.8, 4.0))
    k.box('red', body, (0.5, 20.6, 2.35), (1.5, 1.6, 0.5), (0, 0, 14))
    k.box('ochre', 'Knee_L', (c['hip_x'], 6.9, 1.6), (1.7, 1.7, 0.35), (0, 0, 8))
    for d in (-1, 1):
        k.box('linen', 'Knee_L', (c['hip_x'] + d * 0.95, 6.9, 1.75), (0.14, 1.3, 0.2), (0, 0, 8))
    k.box('ochre', 'Hip_R', (-c['hip_x'], 10.0, 1.7), (1.5, 1.4, 0.3), (0, 0, -6))
    # Saco de grãos nas costas, com boca amarrada, espigas e remendo; corda no ombro.
    k.box('linen', body, (-0.6, 16.4, -3.9), (5.0, 5.2, 3.2), (6, 0, 9))
    k.box('linen', body, (-0.9, 14.2, -4.0), (4.4, 2.8, 3.6), (6, 0, 9))
    k.box('linen', body, (-0.2, 19.6, -3.6), (3.2, 1.6, 2.2), (6, 0, 9))
    k.box('leather', body, (0.0, 20.5, -3.5), (1.9, 0.7, 1.6), (6, 0, 9))
    k.box('linen', body, (0.1, 21.4, -3.5), (2.6, 1.2, 1.9), (6, 0, 9))
    k.box('ochre', body, (-1.9, 16.0, -5.6), (1.7, 1.7, 0.3), (6, 0, -8))
    for i in range(4):
        k.box('mustard', body, (-0.5 + 0.5 * i, 22.9 + 0.3 * (i % 2), -3.5 + 0.2 * (i % 2)), (0.42, 2.2, 0.42), (8 * (-1) ** i, 0, 16 - 10 * i))
    k.box('leather', body, (0, 18.0, 2.75), (0.8, 8.6, 0.35), (0, 0, -36))
    _bolso(k, body, 2.7, 12.7, 1.3)
    k.box('wood', pelvis, (-3.2, 11.6, 0.4), (0.6, 3.4, 0.6), (0, 0, -8))
    k.box('steel', pelvis, (-3.5, 9.6, 0.9), (0.4, 0.9, 2.0), (30, 0, -8))
    # Chapéu de palha trançada de aba larga e gasta, com fita e raminho.
    cabelo(k, head, c, 'hairb', nuca=0.7)
    for i in range(12):
        a = math.tau * i / 12
        cai = 0.5 * math.sin(a * 2 + 0.6)
        k.box('mustard' if i % 2 else 'ochre', head, (math.sin(a) * hs * 0.86, cy + hs * 0.47 + cai * 0.4, hz + math.cos(a) * hs * 0.86), (hs * 0.56, 0.46, hs * 0.8), (9 + cai * 10, math.degrees(a), 0))
    k.box('mustard', head, (0, cy + hs * 0.52, hz), (hs * 1.4, 0.55, hs * 1.4))
    k.box('ochre', head, (0, cy + hs * 0.73, hz - 0.1), (hs * 1.075, hs * 0.36, hs * 1.075))
    k.box('mustard', head, (0, cy + hs * 0.94, hz - 0.1), (hs * 0.84, hs * 0.16, hs * 0.84))
    k.box('red', head, (0, cy + hs * 0.62, hz - 0.05), (hs * 1.1, hs * 0.13, hs * 1.1))
    k.box('green', head, (hs * 0.56, cy + hs * 0.8, hz + 0.3), (0.3, 1.9, 0.8), (-12, 0, -14))
    r = Rosto(k, head, cy, hs, hz, sobe=0.05, olho_x=0.225)
    r.olhos('skin', 'hairb', 'leather', w=0.20, h=0.125, sob=(0.24, 0.05))
    r.nariz('skin', 0.165, 0.14)
    barba_viva(k, r, c, 'hairb', 2, 0.62, 0.16)


def ferreiro(k):
    c = dict(GENTE, tronco_w=7.4, tronco_d=4.6, ombro_x=5.1, braco_w=2.75, perna_w=2.7, hip_x=1.8, cabeca=4.4, barriga=0.45, roupa='wool',
             peito='wool', cinto='dark', gola='skin', calca='dark', bota='leather', manga='skin', antebraco='skin', punho='leather',
             mao='leather', cabelo='hairk', queixo=0.9, maos=1.2, corcunda=0.4)
    pelvis, body, head = sem_feicoes(k, corpo, c)     # o rosto animado entra no fim
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    wy, ey, sx = c['wy'], c['ey'], c['ombro_x']
    # Avental de couro grosso, chamuscado, com bolsos, rebites e tiras cruzadas nas costas.
    k.box('leather', body, (0, 17.4, 2.95), (5.2, 6.6, 0.7), (-2, 0, 0))
    for x in (-1.8, 0, 1.8):
        k.box('leather', pelvis, (x, 8.9 - 0.3 * (x == 0), 3.45), (1.95, 9.2, 0.7), (-5, 0, x * 1.2))
    k.box('burnt', pelvis, (1.2, 5.2, 4.05), (1.9, 1.5, 0.3), (-5, 0, 14))
    k.box('burnt', body, (-1.2, 16.0, 3.4), (1.4, 1.2, 0.25), (0, 0, 20))
    k.box('dark', body, (1.1, 18.6, 3.4), (2.1, 1.9, 0.4))
    k.box('steel', body, (0.7, 19.9, 3.45), (0.4, 1.8, 0.35))
    k.box('wood', body, (1.5, 19.9, 3.45), (0.4, 1.5, 0.35))
    rebites(k, body, [(s * 2.3, y, 3.4) for s in (-1, 1) for y in (15.2, 20.2)], 'brass', 0.55)
    for s in (-1, 1):
        k.box('leather', body, (s * 2.1, 21.9, 0.4), (0.8, 0.6, 5.2), (0, 0, s * -8))
        k.box('leather', body, (0, 17.4, -2.7), (0.8, 8.4, 0.45), (0, 0, s * 32))
    k.box('brass', body, (0, 17.4, -2.95), (1.5, 1.5, 0.35), (0, 0, 45))
    # Braços nus e fortes, com cicatriz de queimadura e luvas compridas.
    for side, s in (('L', 1), ('R', -1)):
        k.box('skin', 'Shoulder_' + side, (s * (sx + 0.2), 19.6, 0.1), (3.4, 3.2, 3.6), (0, 0, s * -6))
        k.box('wool', 'Shoulder_' + side, (s * (sx + 0.05), 21.2, 0), (3.6, 1.5, 3.8), (0, 0, s * -12))
        k.box('leather', 'Elbow_' + side, (s * sx, wy + 1.5, 0.05), (3.0, 2.7, 3.3))
        k.box('dark', 'Elbow_' + side, (s * sx, wy + 2.9, 0.05), (3.3, 0.6, 3.6))
    k.box('skinb', 'Shoulder_L', (sx + 1.75, 19.2, 0.4), (0.2, 1.8, 0.7), (18, 0, -6))
    # Ferramentas no cinto: tenaz, talhadeira e pano sujo.
    for d in (-1, 1):
        k.box('iron', pelvis, (4.1, 10.8, 0.6 + d * 0.32), (0.4, 5.2, 0.4), (d * 5, 0, 8))
    k.box('iron', pelvis, (4.0, 13.0, 0.6), (0.6, 0.7, 1.3))
    k.box('steel', pelvis, (-4.0, 11.4, 0.9), (0.5, 3.6, 0.5), (0, 0, -8))
    k.box('wood', pelvis, (-3.85, 13.0, 0.9), (0.75, 1.5, 0.75), (0, 0, -8))
    k.box('linen', pelvis, (-2.6, 10.6, -2.9), (1.8, 4.2, 0.5), (6, 0, -7))
    # Careca com coroa de cabelo, bandana, barba cheia presa com argola e fuligem no rosto.
    k.box('hairk', head, (0, cy - hs * 0.02, hz - hs * 0.47), (hs * 0.98, hs * 0.5, hs * 0.2))
    for s in (-1, 1):
        k.box('hairk', head, (s * hs * 0.49, cy - hs * 0.02, hz - hs * 0.16), (hs * 0.1, hs * 0.44, hs * 0.5))
    k.box('red', head, (0, cy + hs * 0.33, hz), (hs * 1.05, hs * 0.18, hs * 1.03), (-4, 0, 0))
    k.box('red', head, (0.4, cy + hs * 0.2, hz - hs * 0.62), (0.8, 2.4, 0.5), (14, 0, 12))
    k.box('red', head, (-0.4, cy + hs * 0.22, hz - hs * 0.62), (0.7, 1.9, 0.5), (14, 0, -16))
    r = Rosto(k, head, cy, hs, hz, sobe=0.03, olho_x=0.225)
    r.olhos('skin', 'hairk', 'leather', w=0.19, h=0.115, sob=(0.235, 0.062))
    r.nariz('skin', 0.20, 0.15)
    barba_viva(k, r, c, 'hairk', 4, 0.86, 0.25, 0.075)
    k.box('brass', 'Jaw', (0, cy - hs * 1.24, hz + hs * 0.48), (hs * 0.3, hs * 0.13, hs * 0.26))
    r.bloco('dark', 0.34, -0.17, 0.13, 0.05, -0.02, 0.035, (0, 0, 18))


def cavaleiro(k):
    c = dict(GENTE, tronco_w=6.8, tronco_d=4.4, ombro_x=4.7, perna_w=2.6, braco_w=2.25, roupa='iron', peito='steel', cinto='leather', gola='iron',
             calca='iron', bota='iron', manga='iron', antebraco='steel', punho='leather', mao='iron', cabelo='hairb', maos=1.2,
             rosto=False, orelhas=False)
    pelvis, body, head = corpo(k, c)
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    f = hz + hs * 0.5
    ey, wy, sx = c['ey'], c['wy'], c['ombro_x']
    # Tabardo vermelho em pontas com torre em latão (o portão da vila), sobre cota de malha.
    for zs in (1, -1):
        z = zs * 2.95
        k.box('red', body, (0, 17.4, z), (4.8, 7.6, 0.55))
        for x in (-1.6, 0, 1.6):
            k.box('red', pelvis, (x, 9.2 - 0.5 * (x == 0), zs * 3.15), (1.65, 8.4 + (x == 0), 0.5), (-zs * 4, 0, 0))
            k.box('brass', pelvis, (x, 5.2 - (x == 0), zs * 3.46), (1.65, 0.45, 0.5), (-zs * 4, 0, 0))
        k.box('brass', body, (0, 17.6, z + zs * 0.32), (2.0, 2.6, 0.3))
        for x in (-0.8, 0, 0.8):
            k.box('brass', body, (x, 19.3, z + zs * 0.32), (0.5, 0.9, 0.3))
        k.box('red', body, (0, 16.9, z + zs * 0.45), (0.8, 1.3, 0.25))
    for i in range(4):
        k.box('iron', pelvis, (0, 12.4 - 1.0 * i, 0), (6.7 + 0.18 * i, 0.72, 4.7 + 0.18 * i))
    k.box('leather', body, (0, 13.7, 0), (7.0, 1.1, 5.9))
    k.box('brass', body, (0, 13.7, 3.2), (1.6, 1.5, 0.4))
    # Espada curta embainhada, molho de chaves do portão e corneta.
    k.box('leather', pelvis, (4.2, 9.6, -0.9), (0.9, 8.0, 1.3), (22, 0, 5))
    k.box('brass', pelvis, (4.4, 13.5, 0.75), (0.8, 0.6, 2.8), (22, 0, 5))
    k.box('leather', pelvis, (4.5, 14.6, 1.2), (0.6, 1.9, 0.6), (22, 0, 5))
    k.box('brass', pelvis, (4.6, 15.8, 1.7), (0.95, 0.9, 0.95), (22, 0, 5))
    for i in range(3):
        k.box('iron', pelvis, (-3.9, 11.6 - 0.2 * (i % 2), 1.0 + 0.5 * i), (0.3, 2.0, 0.3), (10 * (i - 1), 0, 0))
        k.box('iron', pelvis, (-3.9, 10.7 - 0.2 * (i % 2), 1.25 + 0.55 * i), (0.3, 0.5, 0.7))
    k.box('osso', pelvis, (-4.0, 12.4, -1.4), (0.8, 0.8, 2.4), (28, 0, 0))
    k.box('osso', pelvis, (-4.0, 11.9, -2.9), (1.2, 1.2, 1.2), (28, 0, 0))
    for side, s in (('L', 1), ('R', -1)):
        S, E, K = 'Shoulder_' + side, 'Elbow_' + side, 'Knee_' + side
        for i in range(3):
            k.box('steel', S, (s * (sx + 0.15 + 0.5 * i), 21.9 - 0.95 * i, 0), (3.8 - 0.5 * i, 0.95, 4.8 - 0.3 * i), (0, 0, s * (-16 - 12 * i)))
            k.box('iron', S, (s * (sx + 0.95 + 0.6 * i), 21.45 - 1.15 * i, 0), (0.4, 0.45, 4.95 - 0.3 * i), (0, 0, s * (-16 - 12 * i)))
        for i in range(3):
            k.box('iron', S, (s * sx, 18.6 - 0.7 * i, 0), (2.7 - 0.05 * i, 0.46, 3.0 - 0.05 * i))
        k.box('steel', E, (s * sx, ey, 0.1), (2.5, 1.5, 2.7))
        k.box('steel', E, (s * sx, wy + 1.1, 0.05), (2.6, 1.8, 2.8))
        x = s * c['hip_x']
        k.box('steel', K, (x, c['ky'] + 0.2, 1.35), (2.6, 2.1, 1.2), (-5, 0, 0))
        k.box('steel', K, (x, 4.3, 1.25), (2.2, 3.6, 0.7))
        k.box('leather', K, (x, 5.4, 0), (2.6, 0.4, 2.9))
    # Elmo de guarda: calota com nervura, aba, viseira gradeada e penacho curto; olhos na sombra.
    k.box('steel', head, (0, cy + hs * 0.32, hz - 0.1), (hs * 1.16, hs * 0.6, hs * 1.16))
    k.box('steel', head, (0, cy + hs * 0.68, hz - 0.15), (hs * 0.9, hs * 0.18, hs * 0.92))
    k.box('steel', head, (0, cy - hs * 0.22, hz - 0.25), (hs * 1.1, hs * 0.6, hs * 0.9))
    k.box('dark', head, (0, cy - hs * 0.05, f - 0.1), (hs * 0.9, hs * 0.66, 0.6))
    k.box('iron', head, (0, cy + hs * 0.18, hz + 0.05), (hs * 1.34, 0.55, hs * 1.36))
    for i in range(5):
        k.box('iron', head, ((i - 2) * hs * 0.2, cy - hs * 0.12, f + hs * 0.14 - 0.18 * abs(i - 2)), (0.42, hs * 0.62, 0.42))
    k.box('iron', head, (0, cy - hs * 0.42, f + hs * 0.05), (hs * 0.98, 0.5, 0.8))
    k.box('brass', head, (0, cy + hs * 0.46, hz - 0.1), (hs * 0.16, hs * 0.7, hs * 1.24))
    for s in (-1, 1):
        k.box('eye', head, (s * hs * 0.2, cy + hs * 0.05, f + 0.25), (hs * 0.13, hs * 0.1, 0.2))
        k.box('brass', head, (s * hs * 0.6, cy + 0.0, hz), (0.4, 1.1, 1.1), (45, 0, 0))
    for i in range(6):
        k.box('red', head, (0.1 * (-1) ** i, cy + hs * (1.0 - 0.03 * (i - 1) ** 2), hz + 1.6 - 0.95 * i), (0.85, 1.9, 1.05), (16 - 16 * i, 0, 4 * (-1) ** i))


def mago(k):
    c = dict(GENTE, hip_y=13.4, ombro_y=21.2, pescoco_y=22.3, corcunda=0.7, roupa='purple', peito='purple', cinto='brass', gola='purple',
             calca='purple', bota='dark', manga='purple', antebraco='linen', punho='brass', cabelo='hairg', queixo=0.62)
    pelvis, body, head = sem_feicoes(k, corpo, c)     # o rosto animado entra no fim
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    f = hz + hs * 0.48
    wy, sx = c['wy'], c['ombro_x']
    pano(k, pelvis, 14.2, 1.0, 6.2, 4.3, 'purple', 6, abre=0.095, barra='brass')
    k.box('linen', pelvis, (0, 7.8, 3.3), (2.0, 12.0, 0.5), (-4, 0, 0))
    # Estola comprida bordada com luas, sobre ombros largos.
    for s in (-1, 1):
        k.box('navy', body, (s * 1.8, 17.6, 2.85), (1.5, 8.0, 0.5), (-4, 0, s * 4))
        k.box('navy', pelvis, (s * 2.0, 9.0, 3.6), (1.5, 9.4, 0.5), (-4, 0, s * 1))
        k.box('brass', pelvis, (s * 2.05, 4.5, 4.0), (1.6, 0.7, 0.5), (-4, 0, s * 1))
        for i, y in enumerate((19.4, 16.6)):
            k.box('brass', body, (s * 1.8, y, 3.15), (0.8, 0.8, 0.3), (0, 0, 45))
        for y in (11.4, 8.2):
            k.box('brass', pelvis, (s * 2.0, y, 3.95 - (y - 8.2) * 0.06), (0.8, 0.8, 0.3), (0, 0, 45))
        side = 'L' if s > 0 else 'R'
        k.box('purple', 'Shoulder_' + side, (s * (sx + 0.2), 21.0, 0), (3.2, 1.6, 3.8), (0, 0, s * -18))
        k.box('brass', 'Shoulder_' + side, (s * (sx + 0.65), 20.2, 0), (2.9, 0.42, 3.95), (0, 0, s * -22))
        k.box('purple', 'Elbow_' + side, (s * sx, wy + 2.3, -0.1), (2.8, 2.6, 3.2))
        k.box('purple', 'Elbow_' + side, (s * sx, wy + 0.9, -0.8), (3.2, 2.2, 3.5), (14, 0, 0))
        k.box('brass', 'Elbow_' + side, (s * sx, wy - 0.1, -1.15), (3.35, 0.45, 3.4), (14, 0, 0))
    # Cinto com pergaminhos, frascos, astrolábio e bolsa.
    k.box('leather', body, (0, 14.0, 0.1), (6.4, 1.2, 4.8))
    for i, x in enumerate((-2.4, -1.6)):
        k.box('linen', body, (x, 13.0, 2.9), (0.75, 3.0, 0.75), (0, 0, 8 - 14 * i))
        k.box('red', body, (x, 13.0, 2.9), (0.85, 0.4, 0.85), (0, 0, 8 - 14 * i))
    for x, m in ((1.5, 'gem'), (2.4, 'moss')):
        k.box(m, body, (x, 12.6, 2.8), (0.8, 1.3, 0.8))
        k.box('leather', body, (x, 13.5, 2.8), (0.5, 0.6, 0.5))
    k.box('brass', pelvis, (-3.9, 11.6, 0.8), (0.4, 1.9, 1.9), (45, 0, 0))
    k.box('brass', pelvis, (-4.05, 11.6, 0.8), (0.4, 0.35, 2.4), (20, 0, 0))
    # Cabelo e barba brancos até a cintura, sobrancelhas de tufo e óculos de meia-lua.
    k.box('hairg', head, (0, cy + hs * 0.1, hz - hs * 0.46), (hs * 1.04, hs * 0.9, hs * 0.26))
    for i in range(5):
        k.box('hairg', head, ((i - 2) * 0.86, cy - hs * 0.62 - 0.5 * (i % 2), hz - hs * 0.52), (0.95, 3.4, 0.9), (8, 0, (i - 2) * 3))
    for s in (-1, 1):
        k.box('hairg', head, (s * hs * 0.4, cy - hs * 0.42, f + hs * 0.05), (hs * 0.1, hs * 0.62, hs * 0.12), (0, 0, s * 9))
    # Chapéu alto e amassado, com aba irregular, faixa, lua e remendo.
    for i in range(12):
        a = math.tau * i / 12
        on = 0.45 * math.sin(a * 2 + 1)
        k.box('purple', head, (math.sin(a) * hs * 0.92, cy + hs * 0.45 + on * 0.6, hz + math.cos(a) * hs * 0.92), (hs * 0.58, 0.52, hs * 0.76), (7 + on * 12, math.degrees(a), 0))
    k.box('purple', head, (0, cy + hs * 0.5, hz), (hs * 1.45, 0.6, hs * 1.45))
    k.box('brass', head, (0, cy + hs * 0.62, hz), (hs * 1.16, hs * 0.16, hs * 1.16))
    x, y, z = 0.0, cy + hs * 0.66, hz
    for i, (w, h) in enumerate(((1.1, 1.9), (0.92, 1.9), (0.74, 1.8), (0.56, 1.7), (0.4, 1.6), (0.26, 1.6))):
        r = (0, 6, -10, 14, 34, 58)[i]
        k.box('purple', head, (x, y + h / 2, z), (hs * w, h * 1.14, hs * w), (-7 * i, 0, r * -1))
        x += 0.02 * r * 0.9; y += h * (0.98 - 0.09 * max(0, i - 2)); z -= 0.12 * i * h
    k.box('brass', head, (0, cy + hs * 1.02, hz + hs * 0.5), (1.5, 1.5, 0.3), (-6, 0, 45))
    k.box('purple', head, (0.45, cy + hs * 1.08, hz + hs * 0.52), (1.2, 1.2, 0.3), (-6, 0, 45))
    k.box('ochre', head, (-hs * 0.36, cy + hs * 0.86, hz + hs * 0.42), (1.2, 1.2, 0.3), (-6, -30, 12))
    r = Rosto(k, head, cy, hs, hz, sobe=0.075, olho_x=0.215)
    r.olhos('skin', 'hairg', 'blue', w=0.19, h=0.12, sob=(0.29, 0.075))
    r.nariz('skin', 0.15, 0.15, comprido=0.03)
    barba_viva(k, r, c, 'hairg', 7, 0.8, 0.3, 0.08)
    # Óculos de meia-lua na ponta do nariz, abaixo dos olhos: assim eles não tapam o olhar.
    for s in (-1, 1):
        r.bloco('brass', s * 0.2, -0.125, 0.25, 0.10, 0.08, 0.115)
        r.bloco('lente', s * 0.2, -0.118, 0.19, 0.06, 0.09, 0.128)
    r.bloco('brass', 0, -0.10, 0.18, 0.035, 0.10, 0.175)


def anao(k):
    c = dict(GENTE, hip_y=7.4, ombro_y=15.4, pescoco_y=16.2, hip_x=2.1, ombro_x=5.3, tronco_w=8.2, tronco_d=5.4, perna_w=3.0, braco_w=2.75,
             cabeca=4.9, barriga=0.65, roupa='leather', peito='green', cinto='dark', gola='pele', calca='wool', bota='leather',
             manga='green', antebraco='leather', punho='iron', cabelo='hairr', queixo=0.9, maos=1.25, pes=1.15)
    pelvis, body, head = sem_feicoes(k, corpo, c)     # o rosto animado entra no fim
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    f = hz + hs * 0.48
    wy, ey, sx = c['wy'], c['ey'], c['ombro_x']
    # Loriga de escamas em fileiras, cinturão enorme, gola de pele e saiote.
    for j in range(4):
        for i in range(6):
            x = (i - 2.5) * 1.3 + 0.3 * (j % 2)
            for zs in (1, -1):
                k.box('iron' if (i + j) % 3 else 'steel', body, (x, 14.3 - 1.2 * j, zs * (3.15 + 0.12 * j - abs(x) * 0.16)), (1.25, 1.5, 0.45), (-zs * 10, 0, 0))
    for i in range(10):
        a = math.tau * (i + 0.5) / 10
        k.box('pele', body, (math.sin(a) * 4.0, 15.9 + 0.25 * (i % 2), math.cos(a) * 2.8), (2.7, 1.5, 2.0), (-22, math.degrees(a), 0))
    k.box('leather', body, (0, 8.5, 0.2), (8.4, 2.0, 6.6))
    k.box('brass', body, (0, 8.5, 3.7), (3.2, 2.6, 0.6))
    k.box('iron', body, (0, 8.5, 4.0), (1.9, 1.4, 0.4))
    for i in range(10):
        a = math.tau * (i + 0.5) / 10
        k.box('leather', pelvis, (math.sin(a) * 4.0, 6.0 - 0.3 * (i % 2), math.cos(a) * 3.0), (2.2, 3.6, 0.6), (-7, math.degrees(a), 0))
        k.box('brass', pelvis, (math.sin(a) * 4.3, 5.0 - 0.3 * (i % 2), math.cos(a) * 3.3), (0.6, 0.6, 0.5), (-7, math.degrees(a), 0))
    k.box('ochre', pelvis, (4.7, 7.2, 1.0), (1.7, 2.6, 1.9))
    k.box('brass', pelvis, (4.7, 8.6, 1.0), (1.9, 0.5, 2.1))
    k.box('wood', pelvis, (4.7, 9.3, 1.0), (0.7, 0.9, 0.7))
    # Ombreiras com rosto de carneiro, braçadeiras e botas de bico de ferro.
    for side, s in (('L', 1), ('R', -1)):
        S = 'Shoulder_' + side
        for i in range(2):
            k.box('steel', S, (s * (sx + 0.3 + 0.7 * i), 16.4 - 1.2 * i, 0), (4.3 - 0.7 * i, 1.2, 5.2 - 0.4 * i), (0, 0, s * (-16 - 14 * i)))
            k.box('brass', S, (s * (sx + 1.4 + 0.8 * i), 15.9 - 1.4 * i, 0), (0.5, 0.55, 5.3 - 0.4 * i), (0, 0, s * (-16 - 14 * i)))
        k.box('steel', 'Elbow_' + side, (s * sx, wy + 1.3, 0.05), (3.1, 1.7, 3.3))
        k.box('iron', 'Ankle_' + side, (s * c['hip_x'], 0.9, 3.3), (3.0, 1.4, 1.5), (6, 0, 0))
        k.box('pele', 'Knee_' + side, (s * c['hip_x'], 3.5, 0), (3.5, 0.9, 3.7))
    # Picareta e corda nas costas (tralha de mina; o machado é item separado).
    k.box('wood', body, (0, 12.6, -4.3), (0.8, 11.0, 0.8), (0, 0, 32))
    k.box('steel', body, (-2.9, 17.0, -4.3), (5.6, 0.95, 0.9), (0, 0, 44))
    for s in (-1, 1):
        k.box('steel', body, (-2.9 + s * 2.5 * 0.72 - 0.35, 17.0 + s * 2.5 * 0.69 - 0.6, -4.3), (2.0, 0.6, 0.7), (0, 0, 44 - s * 24))
    for i in range(3):
        k.box('linen', body, (1.8, 10.8, -4.1 - 0.42 * i), (3.2 - 0.4 * i, 3.2 - 0.4 * i, 0.42), (0, 0, 45))
    # Rosto: nariz grande e corado; elmo redondo com faixa rúnica e chifres curtos.
    k.box('skinb', head, (0, cy - hs * 0.13, f + hs * 0.12), (hs * 0.23, hs * 0.18, hs * 0.2))
    k.box('steel', head, (0, cy + hs * 0.38, hz - 0.05), (hs * 1.14, hs * 0.4, hs * 1.14))
    k.box('steel', head, (0, cy + hs * 0.6, hz - 0.1), (hs * 0.92, hs * 0.18, hs * 0.92))
    k.box('steel', head, (0, cy + hs * 0.72, hz - 0.1), (hs * 0.56, hs * 0.12, hs * 0.56))
    k.box('brass', head, (0, cy + hs * 0.23, hz), (hs * 1.22, hs * 0.16, hs * 1.22))
    for i in range(5):
        k.box('gem', head, ((i - 2) * hs * 0.21, cy + hs * 0.23, hz + hs * 0.62), (0.3, 0.55, 0.2), (0, 0, 30 * (-1) ** i))
    k.box('brass', head, (0, cy + hs * 0.46, hz), (hs * 0.15, hs * 0.6, hs * 1.22))
    k.box('brass', head, (0, cy + hs * 0.06, f + hs * 0.16), (hs * 0.14, hs * 0.28, 0.5), (-8, 0, 0))
    for s in (-1, 1):
        for x, y, t, L, r in ((0.68, 0.36, 1.2, 1.4, -74), (0.9, 0.5, 0.95, 1.4, -38), (0.98, 0.76, 0.55, 1.3, -6)):
            k.box('osso', head, (s * hs * x, cy + hs * y, hz), (t, L, t), (0, 0, s * r))
        # Bigode e duas tranças com argolas.
        k.box('hairr', head, (s * hs * 0.42, cy - hs * 0.36, f + hs * 0.1), (hs * 0.16, hs * 0.34, hs * 0.16), (0, 0, s * 14))
        trancas(k, head, 'hairr', s * hs * 0.3, cy - hs * 0.78, f + hs * 0.16, 4, 1.35, 1.05, 'brass', 0.05)
    k.box('hairr', head, (0, cy - hs * 0.1, hz - hs * 0.5), (hs * 1.06, hs * 0.7, hs * 0.26))
    r = Rosto(k, head, cy, hs, hz, sobe=-0.015, olho_x=0.245)
    r.olhos('skin', 'hairr', 'moss', w=0.20, h=0.12, sob=(0.27, 0.07))
    barba_viva(k, r, c, 'hairr', 5, 0.98, 0.24, 0.10)


def viajante(k):
    c = dict(GENTE, corcunda=0.8, roupa='wool', peito='wool', cinto='leather', gola='dark', calca='dark', bota='leather', manga='wool',
             antebraco='linen', punho='leather', mao='leather', cabelo='hairk', orelhas=False)
    pelvis, body, head = sem_feicoes(k, corpo, c)     # o rosto animado entra no fim
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    f = hz + hs * 0.48
    wy, ey, sx = c['wy'], c['ey'], c['ombro_x']
    # Casacão de viagem aberto na frente, com abas, botões e barra enlameada.
    pano(k, pelvis, 13.8, 4.2, 6.0, 4.2, 'wool', 6, abre=0.105, barra='burnt')
    for s in (-1, 1):
        k.box('wool', body, (s * 1.9, 17.4, 2.75), (2.3, 7.2, 0.6), (-3, 0, s * 4))
        k.box('dark', body, (s * 1.3, 20.2, 2.95), (1.2, 2.2, 0.5), (-6, 0, s * 18))
        for y in (18.4, 16.6, 14.9):
            k.box('brass', body, (s * 1.25, y, 3.1), (0.42, 0.42, 0.3))
    k.box('linen', body, (0, 18.0, 2.5), (1.7, 6.6, 0.4), (-3, 0, 0))
    k.box('red', body, (0.2, 20.6, 3.0), (2.3, 1.3, 0.8), (0, 0, -6))
    k.box('red', body, (0.9, 18.8, 3.2), (0.9, 2.9, 0.4), (0, 0, 9))
    # Capa gasta com capuz fundo: gomos nas costas e nos ombros.
    for i in range(9):
        a = i / 8 - 0.5
        k.box('dark', body, (a * 7.6, 20.8 - 0.35 * (i % 2), -2.0 + abs(a) * 3.0), (1.35, 3.4, 0.6), (12, a * -56, a * -40))
    for i in range(6):
        a = (i + 0.5) / 6 - 0.5
        k.box('dark', body, (a * 6.6, 14.6 - 0.3 * (i * 5 % 3), -2.6 - 0.25 * (i % 2)), (1.2, 10.6 - 0.8 * (i * 5 % 3), 0.55), (3, 0, a * 7))
    k.box('ochre', body, (-1.7, 11.4, -3.05), (1.3, 1.5, 0.3), (3, 0, 8))
    k.box('dark', head, (0, cy + hs * 0.48, hz - 0.35), (hs * 1.18, hs * 0.36, hs * 1.12), (2, 0, 0))
    k.box('dark', head, (0, cy + hs * 0.0, hz - hs * 0.46), (hs * 1.18, hs * 1.055, hs * 0.46))
    for s in (-1, 1):
        k.box('dark', head, (s * hs * 0.57, cy + hs * 0.02, hz + 0.05), (hs * 0.22, hs * 1.06, hs * 1.04), (0, s * -5, s * 3))
        k.box('wool', head, (s * hs * 0.55, cy + hs * 0.03, hz + hs * 0.56), (hs * 0.22, hs * 1.0, 0.45), (0, 0, s * 4))
        k.box('dark', head, (s * hs * 0.42, cy - hs * 0.54, hz + 0.1), (hs * 0.52, hs * 0.28, hs * 1.0), (0, 0, s * 24))
    k.box('wool', head, (0, cy + hs * 0.52, hz + hs * 0.5), (hs * 0.98, hs * 0.18, 0.7), (16, 0, 0))
    k.box('dark', head, (0, cy + hs * 0.55, hz - hs * 0.58), (hs * 0.74, hs * 0.46, hs * 0.5), (-26, 0, 0))
    k.box('dark', head, (0, cy + hs * 0.38, hz - hs * 0.94), (hs * 0.4, hs * 0.34, hs * 0.5), (-50, 0, 0))
    k.box('hairk', head, (hs * 0.1, cy + hs * 0.33, f + 0.2), (hs * 0.62, hs * 0.18, hs * 0.13), (0, 0, -8))
    # Mochila alta: saco, rolo de dormir, panela, mapa, lampião apagado e bolsos laterais.
    k.box('leather', body, (0, 16.8, -5.3), (5.4, 6.8, 3.4))
    k.box('leather', body, (0, 20.6, -5.2), (5.0, 1.5, 3.7), (6, 0, 0))
    k.box('dark', body, (0, 18.8, -7.1), (4.6, 2.8, 0.5), (5, 0, 0))
    for s in (-1, 1):
        k.box('dark', body, (s * 1.4, 16.4, -7.15), (0.6, 6.0, 0.45))
        k.box('brass', body, (s * 1.4, 16.6, -7.45), (0.95, 0.8, 0.3))
        k.box('leather', body, (s * 3.3, 15.6, -5.2), (1.5, 3.2, 2.4))
        k.box('leather', body, (s * 2.2, 18.4, 3.05), (0.85, 6.0, 0.4), (-3, 0, s * -5))
        k.box('leather', body, (s * 2.2, 21.6, 0), (0.85, 0.6, 5.6))
    k.box('red', body, (0, 22.4, -5.3), (6.6, 2.0, 2.0))
    k.box('red', body, (0, 22.4, -5.3), (6.5, 1.8, 1.8), (45, 0, 0))
    for s in (-1, 1):
        k.box('leather', body, (s * 1.9, 22.4, -5.3), (0.55, 2.3, 2.3))
        k.box('ochre', body, (s * 3.32, 22.4, -5.3), (0.3, 1.1, 1.1), (45, 0, 0))
    k.box('linen', body, (3.4, 19.4, -5.4), (0.9, 5.6, 0.9), (6, 0, -8))
    k.box('iron', body, (-3.6, 17.6, -6.4), (0.7, 2.9, 2.9), (0, 20, 0))
    k.box('iron', body, (-3.6, 20.0, -6.4), (0.4, 2.4, 0.6), (0, 20, 0))
    k.box('steel', body, (0, 12.6, -5.6), (1.4, 1.7, 1.4))
    k.box('brass', body, (0, 13.7, -5.6), (1.0, 0.6, 1.0))
    _bolso(k, body, 3.0, 12.6, 1.4)
    k.box('leather', pelvis, (-3.3, 10.8, 0.6), (0.8, 4.4, 1.1), (10, 0, -4))
    k.box('osso', pelvis, (-3.3, 13.6, 1.1), (0.55, 1.6, 0.55), (10, 0, -4))
    r = Rosto(k, head, cy, hs, hz, sobe=0.05, olho_x=0.215)
    r.olhos('skin', 'hairk', 'leather', w=0.185, h=0.115, sob=(0.21, 0.045))
    r.nariz('skin', 0.14, 0.14)
    barba_viva(k, r, c, 'hairk', 2, 0.66, 0.15, 0.05)


VARIANTES = dict(mulher=mulher, homem=homem, ferreiro=ferreiro, cavaleiro=cavaleiro, mago=mago, anao=anao, viajante=viajante)


def build(asset: str):
    k = Kit(asset)
    VARIANTES[asset.replace('char_aldeao_', '')[:-3]](k)
    return k.b
