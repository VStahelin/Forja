"""Heróis das classes (21/12/2026): Maga, Patrulheira, Paladino e Bardo, nas fichas de docs/personagens.

Mesmo método e mesmas juntas do herói char_warrior_square (Pelvis, Body, Head, Hip_*, Knee_*, Ankle_*,
Shoulder_*, Elbow_*, Wrist_*), mais Cape e Hem para capa e barra, para usar os ciclos de corrida do
guerreiro. 16 unidades por metro, 1,70 m, frente em +Z. Armas, aljava, escudo e alaúde são itens
separados (mr_lib/armas_herois.py), presos no Godot ao punho ou às costas.
"""
from __future__ import annotations

from mr_lib.aldeoes import Kit, corpo, saia, barba, cabelo_curto, HUMANO

HEROI = dict(HUMANO, hip_x=1.72, hip_y=12.6, ombro_y=20.9, pescoco_y=22.3, cabeca=4.3, tronco_w=6.4, tronco_d=4.0,
             perna_w=2.6, braco_w=2.15)


def capa(k, c, mat, larg, compr, tiras=5, topo=None, recorte=0.0):
    """Capa em duas partes: Cape (do ombro à cintura) e Hem (barra), em tiras desencontradas."""
    topo = topo or c['ombro_y'] + 0.2
    cape = k.joint('Cape', 'Body', (0, topo, -c['tronco_d'] * 0.5 - 0.2))
    meio = topo - compr * 0.55
    hem = k.joint('Hem', cape, (0, meio, -c['tronco_d'] * 0.5 - 0.55))
    w = larg / tiras
    for i in range(tiras):
        x = -larg / 2 + w * (i + 0.5)
        k.box(mat, cape, (x, (topo + meio) / 2, -c['tronco_d'] * 0.5 - 0.35 - 0.05 * (i % 2)), (w + 0.05, topo - meio, 0.42))
        fim = compr * 0.45 - recorte * ((i * 7) % 3)
        k.box(mat, hem, (x, meio - fim / 2, -c['tronco_d'] * 0.5 - 0.6 - 0.06 * (i % 2)), (w * 0.96, fim, 0.38))


def maga(k):
    c = dict(HEROI, hip_y=12.8, ombro_y=20.4, pescoco_y=21.8, ombro_x=3.95, hip_x=1.5, tronco_w=5.4, tronco_d=3.6,
             perna_w=2.3, braco_w=1.85, cabeca=4.2, roupa='navy', peito='navy', cinto='leather', gola='brass',
             calca='navy', bota='leather', manga='navy', antebraco='dark', cabelo='hairk')
    pelvis, body, head = corpo(k, c)
    # Manto em sino até o tornozelo, com barra queimada.
    saia(k, pelvis, 13.4, 3.0, 5.8, 4.2, 'navy', degraus=4, abre=0.13)
    k.box('burnt', pelvis, (0, 2.5, 0), (5.8 * 1.56, 1.0, 4.2 * 1.56))
    for i, x in enumerate((-3.6, -1.2, 1.4, 3.7)):
        k.box('burnt', pelvis, (x, 1.75, 0.2 * (i % 2)), (1.4, 0.6, 6.4))
    # Estrelas de latão bordadas nas costas do manto.
    for x, y in ((-1.8, 17.5), (1.4, 15.6), (-0.4, 12.0), (2.0, 9.5), (-2.4, 7.0)):
        k.box('brass', body if y > 12.8 else pelvis, (x, y, -2.0 - (0.4 if y < 12.8 else 0) * (13.4 - y) / 5), (0.7, 0.7, 0.2))
    # Faixa de couro com frascos e livro preso na cintura.
    k.box('leather', body, (0, 13.4, 0), (5.9, 0.9, 4.0))
    for x, col in ((-1.7, 'magia'), (-0.5, 'gem'), (0.8, 'glow')):
        k.box(col, body, (x, 12.6, 2.1), (0.7, 1.2, 0.7))
        k.box('dark', body, (x, 13.35, 2.1), (0.4, 0.4, 0.4))
    k.box('red', pelvis, (2.9, 11.8, -0.6), (0.9, 3.2, 2.4))
    k.box('linen', pelvis, (2.95, 11.8, -0.6), (0.85, 2.9, 2.2))
    k.box('brass', pelvis, (3.4, 11.8, -0.6), (0.15, 1.0, 1.0))
    # Mangas largas.
    for side, s in (('L', 1), ('R', -1)):
        k.box('navy', 'Elbow_' + side, (s * c['ombro_x'], c['wy'] + 0.9, 0), (2.9, 2.4, 2.9))
        k.box('brass', 'Elbow_' + side, (s * c['ombro_x'], c['wy'] - 0.2, 0), (2.95, 0.35, 2.95))
    cy, hs = c['_cy'], c['cabeca']
    cabelo_curto(k, head, c, 'hairk')
    for i in range(4):
        k.box('hairk', head, (0, cy - hs * 0.3 - i * 1.1, -hs * 0.45), (hs * (0.9 - 0.12 * i), 1.15, hs * 0.35))
    # Chapéu pontudo largo e torto: aba larga e cone em degraus caindo para trás e para o lado.
    k.box('navy', head, (0, cy + hs * 0.55, 0.2), (hs * 2.5, 0.5, hs * 2.4))
    k.box('dark', head, (0, cy + hs * 0.5, 0.2), (hs * 2.42, 0.2, hs * 2.32))
    k.box('brass', head, (0, cy + hs * 0.88, 0.2), (hs * 1.18, 0.4, hs * 1.16))
    y = cy + hs * 0.82
    for i, (w, hgt) in enumerate(((1.12, 1.7), (0.9, 1.6), (0.68, 1.5), (0.48, 1.4), (0.3, 1.2))):
        k.box('navy', head, (0.3 * i, y + hgt / 2, 0.2 - 0.55 * i), (hs * w, hgt, hs * w), (-10 * i, 0, -9 * i))
        y += hgt * 0.92
    k.box('brass', head, (1.4, y + 0.1, -2.6), (0.7, 0.7, 0.7), (0, 45, 0))


def patrulheira(k):
    c = dict(HEROI, hip_y=13.2, ombro_y=20.6, pescoco_y=22.0, ombro_x=3.95, hip_x=1.52, tronco_w=5.3, tronco_d=3.5,
             perna_w=2.3, braco_w=1.8, cabeca=4.1, roupa='leather', peito='leather', cinto='dark', gola='moss',
             calca='wool', bota='leather', manga='moss', antebraco='leather', cabelo='hairr')
    pelvis, body, head = corpo(k, c)
    # Gibão de couro com saia curta em tiras e cinto com fivela.
    saia(k, pelvis, 13.6, 10.2, 5.6, 3.8, 'leather', degraus=2, abre=0.08)
    for x in (-2.2, -0.75, 0.75, 2.2):
        k.box('dark', pelvis, (x, 10.6, 2.15), (0.18, 2.6, 0.2))
    k.box('brass', body, (0.8, 13.2, 2.05), (0.9, 0.9, 0.2))
    k.box('dark', body, (0, 18.2, 1.85), (0.2, 4.0, 0.2), (0, 0, 35))
    # Botas altas amarradas e braçadeira no braço do arco.
    for side, s in (('L', 1), ('R', -1)):
        for y in (4.6, 6.0, 7.4):
            k.box('dark', 'Knee_' + side, (s * c['hip_x'], y, 0.0), (2.5, 0.3, 2.7))
        k.box('leather', 'Knee_' + side, (s * c['hip_x'], 7.9, 0.05), (2.7, 0.9, 2.9))
    k.box('dark', 'Elbow_L', (c['ombro_x'], c['wy'] + 1.5, 0), (2.1, 2.6, 2.2))
    k.box('brass', 'Elbow_L', (c['ombro_x'], c['wy'] + 1.5, 1.1), (0.6, 0.6, 0.2))
    # Capa com capuz verde-musgo, barra esfiapada.
    capa(k, c, 'moss', 6.6, 13.0, tiras=6, recorte=0.9)
    cy, hs = c['_cy'], c['cabeca']
    # Capuz pontudo: casca em volta da cabeça e ponta caindo para trás.
    k.box('moss', head, (0, cy + hs * 0.18, -0.15), (hs * 1.24, hs * 1.28, hs * 1.16))
    k.box('dark', head, (0, cy, 0.25 + hs * 0.48), (hs * 0.92, hs * 0.92, 0.25))
    k.box('skin', head, (0, cy - hs * 0.04, 0.25 + hs * 0.52), (hs * 0.74, hs * 0.74, 0.2))
    for s in (-1, 1):
        k.box('eye', head, (s * hs * 0.18, cy + hs * 0.02, 0.25 + hs * 0.63), (hs * 0.13, hs * 0.11, 0.1))
    k.box('moss', head, (0, cy + hs * 0.62, -hs * 0.55), (hs * 0.62, hs * 0.55, hs * 0.55), (-28, 0, 0))
    k.box('moss', head, (0, cy + hs * 0.55, -hs * 0.95), (hs * 0.34, hs * 0.38, hs * 0.4), (-48, 0, 0))
    # Trança ruiva saindo do capuz pelas costas.
    for i in range(4):
        k.box('hairr', body, (0.6, 19.6 - i * 1.15, -2.3 - 0.1 * i), (0.95 - 0.08 * i, 1.1, 0.95 - 0.08 * i))
    # Correia da aljava atravessando o peito.
    k.box('dark', body, (0, 17.4, 1.95), (0.55, 9.4, 0.25), (0, 0, -42))
    k.box('dark', body, (0, 17.4, -1.95), (0.55, 9.4, 0.25), (0, 0, 42))


def paladino(k):
    c = dict(HEROI, hip_y=12.8, ombro_y=21.0, pescoco_y=22.4, ombro_x=4.75, hip_x=1.8, tronco_w=7.2, tronco_d=4.6,
             perna_w=2.85, braco_w=2.35, cabeca=4.4, roupa='plate', peito='plate', cinto='leather', gola='iron',
             calca='iron', bota='plate', manga='iron', antebraco='plate', cabelo='hairb')
    pelvis, body, head = corpo(k, c)
    # Peitoral em placas sobrepostas e tabardo azul com sol de latão (frente e costas).
    for i, y in enumerate((19.6, 18.0, 16.4)):
        k.box('plate', body, (0, y, 0.1), (7.65 - 0.27 * i, 1.6, 4.9 - 0.15 * i))
    for zs in (1, -1):
        k.box('navy', body, (0, 16.0, zs * 2.55), (4.6, 7.4, 0.3))
        k.box('navy', pelvis, (0, 9.6, zs * 2.55), (4.2, 6.6, 0.3))
        k.box('brass', body, (0, 16.8, zs * 2.75), (1.8, 1.8, 0.15))
        for a in (0, 45):
            k.box('brass', body, (0, 16.8, zs * 2.78), (3.2, 0.4, 0.12), (0, 0, a))
            k.box('brass', body, (0, 16.8, zs * 2.78), (0.4, 3.2, 0.12), (0, 0, a))
    k.box('brass', body, (0, 13.1, 0), (7.5, 0.6, 4.95))
    saia(k, pelvis, 13.4, 9.8, 7.2, 4.8, 'iron', degraus=2, abre=0.06)
    # Ombreiras em três lâminas, joelheiras e manoplas grandes.
    for side, s in (('L', 1), ('R', -1)):
        for i in range(3):
            k.box('plate', 'Shoulder_' + side, (s * (c['ombro_x'] + 0.4 + 0.25 * i), 21.2 - 0.9 * i, 0),
                  (3.8 - 0.3 * i, 1.0, 4.8 - 0.2 * i), (0, 0, -28 * s))
        k.box('brass', 'Shoulder_' + side, (s * (c['ombro_x'] + 0.6), 21.85, 0), (3.0, 0.3, 4.9), (0, 0, -28 * s))
        k.box('plate', 'Knee_' + side, (s * c['hip_x'], c['ky'], 0.5), (3.0, 2.0, 3.2))
        k.box('plate', 'Wrist_' + side, (s * c['ombro_x'], c['wy'] - 0.9, 0.05), (2.9, 2.2, 2.9))
        k.box('plate', 'Elbow_' + side, (s * c['ombro_x'], c['wy'] + 0.6, 0), (2.8, 1.2, 2.8))
    # Capa curta azul.
    capa(k, c, 'navy', 7.2, 9.0, tiras=4, recorte=0.4)
    # Elmo fechado com fresta em cruz e pluma vermelha.
    cy, hs = c['_cy'], c['cabeca']
    k.box('plate', head, (0, cy + 0.1, 0.25), (hs * 1.18, hs * 1.24, hs * 1.14))
    k.box('plate', head, (0, cy + hs * 0.7, 0.2), (hs * 0.9, 0.6, hs * 0.95))
    k.box('dark', head, (0, cy + hs * 0.1, 0.25 + hs * 0.58), (hs * 0.95, hs * 0.15, 0.15))
    k.box('dark', head, (0, cy - hs * 0.15, 0.25 + hs * 0.58), (hs * 0.16, hs * 0.5, 0.15))
    k.box('brass', head, (0, cy - hs * 0.52, 0.25), (hs * 1.2, 0.4, hs * 1.16))
    k.box('brass', head, (0, cy + hs * 0.95, 0.2), (0.7, 0.5, 0.7))
    for i in range(5):
        k.box('red', head, (0, cy + hs * 1.1 + 0.35 * min(i, 2), 0.6 - 1.05 * i), (0.8 - 0.06 * i, 1.0, 1.3), (12 * i, 0, 0))


def bardo(k):
    c = dict(HEROI, hip_x=1.72, roupa='mustard', peito='red', cinto='leather', gola='linen', calca='red', bota='leather',
             manga='mustard', antebraco='red', cabelo='hairb')
    pelvis, body, head = corpo(k, c)
    # Gibão listrado vermelho e mostarda (frente e costas) e saia curta.
    for i, y in enumerate((14.4, 15.8, 17.2, 18.6, 20.0)):
        if i % 2:
            k.box('mustard', body, (0, y, 0.05), (c['tronco_w'] * 1.02, 1.4, c['tronco_d'] * 1.04))
    saia(k, pelvis, 13.8, 10.8, 6.55, 4.3, 'red', degraus=1, abre=0.1)
    k.box('mustard', pelvis, (0, 10.9, 0), (7.1, 0.5, 4.7))
    # Calça bufante, sapatos de bico, bolsa de moedas.
    for side, s in (('L', 1), ('R', -1)):
        k.box('red', 'Hip_' + side, (s * c['hip_x'], 9.0, 0), (3.34, 4.4, 3.4))
        k.box('mustard', 'Hip_' + side, (s * c['hip_x'], 9.0, 0), (3.25, 0.5, 3.45))
        k.box('leather', 'Ankle_' + side, (s * c['hip_x'], 0.6, 2.6), (1.4, 0.8, 1.8), (-18, 0, 0))
        k.box('mustard', 'Shoulder_' + side, (s * (c['ombro_x'] + 0.1), 19.6, 0), (2.8, 2.6, 2.9))
    k.box('leather', pelvis, (-2.9, 11.4, 1.0), (1.2, 1.8, 1.5))
    k.box('brass', pelvis, (-2.9, 12.4, 1.0), (1.3, 0.35, 1.0))
    # Capa curta de retalhos coloridos.
    capa(k, c, 'blue', 6.8, 9.6, tiras=5, recorte=0.5)
    cores = ['red', 'mustard', 'moss', 'blue', 'purple']
    for i, x in enumerate((-2.7, -1.35, 0.0, 1.35, 2.7)):
        k.box(cores[i], 'Cape', (x, 19.2 - 1.3 * (i % 2), -2.85), (1.2, 1.5, 0.15))
    cy, hs = c['_cy'], c['cabeca']
    cabelo_curto(k, head, c, 'hairb')
    k.box('hairb', head, (0, cy - hs * 0.45, 0.25 + hs * 0.5), (hs * 0.45, 0.35, 0.15))
    # Chapéu de abas largas com pena enorme.
    k.box('red', head, (0, cy + hs * 0.56, 0.2), (hs * 2.3, 0.45, hs * 2.2), (0, 0, 6))
    k.box('red', head, (0, cy + hs * 0.95, 0.15), (hs * 1.15, hs * 0.65, hs * 1.1), (0, 0, 6))
    k.box('mustard', head, (0, cy + hs * 0.72, 0.15), (hs * 1.18, 0.35, hs * 1.13), (0, 0, 6))
    for i in range(7):
        k.box('pena', head, (-hs * 0.55 - 0.15 * i, cy + hs * 1.0 + 0.85 * i, -0.6 - 0.75 * i), (0.6, 1.1, 0.35),
              (32 + 4 * i, 0, 14))
        if i in (2, 4):
            k.box('pena', head, (-hs * 0.85 - 0.15 * i, cy + hs * 1.0 + 0.85 * i, -0.6 - 0.75 * i), (0.9, 0.3, 0.3),
                  (32 + 4 * i, 0, 14))


VARIANTES = dict(maga=maga, patrulheira=patrulheira, paladino=paladino, bardo=bardo)


def build(asset: str):
    k = Kit(asset)
    VARIANTES[asset.replace('char_heroi_', '')[:-3]](k)
    return k.b
