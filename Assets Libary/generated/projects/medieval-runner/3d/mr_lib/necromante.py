"""Ossian Sete-Palmos, o Necromante (24/12/2026): coveiro magro de cartola amassada, máscara veneziana de
osso, capa preta rasgada e lanterna de fogo verde na mão. Inspiração pedida pelo Vitor: a encenação de
Fear of the Dark nos shows do Iron Maiden (cartola, máscara, capa e lanterna verde). Desenho próprio, sem
logotipo nem mascote da banda.

- char_heroi_necromante_01: corpo e roupa, nas juntas dos outros heróis.
- prop_heroi_pa_01: pá de sete palmos (1,54 m), um anel de latão por palmo. Origem na pegada, lâmina em +Y.
- prop_heroi_lanterna_01: lanterna, origem na alça, pendurada em -Y.
- prop_heroi_caixao_01: caixão das costas, tampa em +Z, luz nas frestas (como o escudo do Paladino).
O que acende usa os materiais `alma` (claro) e `almae` (escuro).
"""
from __future__ import annotations

import math

from mr_lib.aldeoes import Kit
from mr_lib.corpo2 import corpo, pano, rebites
from mr_lib.herois2 import HEROI, capa
from mr_lib.muralha import Kit as Solido
from mr_lib.rosto import Rosto, sem_feicoes

X, Y, Z = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)


def necromante(k):
    c = dict(HEROI, hip_y=13.1, ombro_y=21.0, pescoco_y=22.0, hip_x=1.45, ombro_x=3.85, tronco_w=5.2, tronco_d=3.5,
             perna_w=2.1, braco_w=1.75, cabeca=4.2, corcunda=0.55, queixo=0.56, maos=1.22, pes=1.08, pele='palido',
             roupa='leather', peito='leather', cinto='dark', gola='osso', calca='lutoc', bota='dark', manga='luto',
             antebraco='luto', punho='leather', mao='leather', cabelo='hairg')
    pelvis, body, head = sem_feicoes(k, corpo, c)
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    wy, sx, ay, ky = c['wy'], c['ombro_x'], c['ay'], c['ky']
    f = hz + hs * 0.47

    # ---- rosto: máscara veneziana de osso, da testa às maçãs; por baixo, um homem vivo, pálido e magro
    # A sobrancelha da máscara, a brasa e a boca são ossos do rosto: a máscara reage como se fosse a cara dele.
    M = 'mascara'
    rosto = Rosto(k, head, cy, hs, hz, olho_x=0.24, olho_y=0.04)
    k.box(M, head, (0, cy + hs * 0.31, f + 0.12), (hs * 0.98, hs * 0.26, 0.62), (-9, 0, 0))
    for s in (-1, 1):
        k.box(M, rosto.osso['Brow', s], (s * hs * 0.27, cy + hs * 0.2, f + 0.34), (hs * 0.44, hs * 0.13, 0.62), (-4, s * 10, s * -3))   # sobrancelha arqueada
        k.box(M, head, (s * hs * 0.46, cy + hs * 0.06, f + 0.0), (hs * 0.17, hs * 0.42, 0.66), (0, s * 24, s * -5))    # têmpora
        k.box(M, rosto.osso['Cheek', s], (s * hs * 0.3, cy - hs * 0.13, f + 0.2), (hs * 0.42, hs * 0.2, 0.62), (7, s * 14, s * 17))      # maçã em ponta
        k.box(M, head, (s * hs * 0.42, cy - hs * 0.27, f - 0.02), (hs * 0.17, hs * 0.2, 0.5), (7, s * 20, s * 24))
        k.box('piche', head, (s * hs * 0.24, cy + hs * 0.05, f + 0.1), (hs * 0.3, hs * 0.2, 0.42), (0, s * 8, s * 9))   # órbita
        k.box('alma', rosto.osso['Eye', s], (s * hs * 0.24, cy + hs * 0.04, f + 0.27), (hs * 0.1, hs * 0.09, 0.2), (0, 0, 45))           # brasa no olho
        k.box('brass', rosto.osso['Brow', s], (s * hs * 0.27, cy + hs * 0.275, f + 0.52), (hs * 0.42, 0.24, 0.3), (-4, s * 10, s * -3))
        k.box('palido', head, (s * hs * 0.27, cy - hs * 0.32, f - 0.12), (hs * 0.14, hs * 0.26, 0.4), (0, 0, s * -14))
    k.box(M, head, (0, cy + hs * 0.06, f + 0.62), (hs * 0.16, hs * 0.34, 0.95), (-14, 0, 0))                             # nariz comprido
    k.box(M, head, (0, cy - hs * 0.11, f + 0.98), (hs * 0.18, hs * 0.16, 1.1), (16, 0, 0))
    k.box('brass', head, (0, cy + hs * 0.33, f + 0.55), (0.62, 0.62, 0.3), (-9, 0, 45))
    k.box('alma', head, (0, cy + hs * 0.33, f + 0.68), (0.3, 0.3, 0.2), (-9, 0, 45))
    for i, (x, y, r) in enumerate(((0.33, 0.3, 24), (0.37, 0.2, -30), (0.34, -0.12, 18))):                              # trinca
        k.box('piche', head, (hs * x, cy + hs * y, f + (0.46, 0.62, 0.5)[i]), (0.17, 0.62, 0.2), (0, 12, r))
    k.box('dark', head, (0, cy + hs * 0.12, hz - 0.1), (hs * 1.06, 0.5, hs * 1.0))                                       # correia
    for s in (-1, 1):                                                                                                     # filete de latão sob os olhos
        k.box('brass', rosto.osso['Cheek', s], (s * hs * 0.29, cy - hs * 0.055, f + 0.5), (hs * 0.4, 0.2, 0.3), (7, s * 14, s * 17))
        k.box('brass', rosto.osso['Cheek', s], (s * hs * 0.3, cy - hs * 0.2, f + 0.46), (0.3, 0.62, 0.26), (7, s * 14, s * 17))
    # cavanhaque ralo e boca com um dente de latão
    k.n += 3         # cavanhaque e dente antigos: agora mexem com a boca

    # ---- cabelo escorrido, grisalho, em mechas soltas
    k.box('hairg', head, (0, cy + hs * 0.34, hz - 0.2), (hs * 1.05, hs * 0.36, hs * 0.96))
    k.box('hairg', head, (0, cy - hs * 0.08, hz - hs * 0.5), (hs * 1.06, hs * 1.15, 0.7))                                # fundo cheio: nada de pele na nuca
    for s in (-1, 1):
        k.box('hairg', head, (s * hs * 0.5, cy + hs * 0.02, hz - hs * 0.2), (0.6, hs * 0.95, hs * 0.72))
    for i in range(7):
        u = i / 6 - 0.5
        L = (4.6, 5.4, 4.2, 5.8, 4.9, 5.2, 4.4)[i]
        k.box('hairg', head, (u * hs * 0.98, cy + hs * 0.28 - L / 2, hz - hs * 0.52 - 0.42 - 0.2 * (i % 2)), (hs * 0.19, L, 0.62), (4, u * -40, u * 8))
    for s in (-1, 1):
        for j, L in enumerate((5.2, 4.0)):
            k.box('hairg', head, (s * hs * (0.54 + 0.02 * j), cy + hs * 0.26 - L / 2, hz - 0.35 + 0.95 * j), (0.5, L, 0.85), (0, s * 6, s * (4 + 3 * j)))

    # ---- cartola velha: aba curvada, copa que alarga em cima, amassada e torta, com a tampa descosturando
    by = cy + hs * 0.53
    for i in range(14):
        a = math.tau * i / 14
        r, cai = hs * 0.74, 0.34 * math.cos(2 * a)
        k.box('luto', head, (math.sin(a) * r, by - cai, hz + math.cos(a) * r * 1.04), (hs * 0.4, 0.42, hs * 0.56), (cai * 24, math.degrees(a), 0))
        k.box('lutoc', head, (math.sin(a) * r * 1.33, by - cai * 1.5 + 0.03, hz + math.cos(a) * r * 1.37), (hs * 0.45, 0.5, 0.36), (cai * 24, math.degrees(a), 0))
    k.box('luto', head, (0, by + 0.05, hz), (hs * 1.12, 0.6, hs * 1.12))
    x = z = 0.0
    y = by + 0.2
    for i, (w, h) in enumerate(((1.0, 1.25), (0.99, 1.2), (1.02, 1.2), (1.08, 1.15), (1.16, 1.0))):
        gx, gz = -2.2 * i, -2.6 * i + (3 if i == 2 else 0)
        for q in (0, 45):
            t = hs * w * (0.98 if q == 0 else 0.86)
            k.box('luto', head, (x, y + h / 2, hz + z), (t, h * 1.1, t), (gx, q, gz))
        x += 0.055 * i * h; z -= 0.045 * i * h; y += h
    k.box('lutoc', head, (x, y + 0.02, hz + z), (hs * 1.2, 0.34, hs * 1.2), (-9, 0, -11))
    k.box('luto', head, (x - 0.35, y + 0.42, hz + z - 0.1), (hs * 1.0, 0.36, hs * 1.0), (-13, 8, -17))                  # tampa solta
    for q in (0, 45):
        k.box('forrov', head, (0, by + 0.95, hz), (hs * (1.07 if q == 0 else 0.94), 1.0, hs * (1.07 if q == 0 else 0.94)), (0, q, 0))
    k.box('osso', head, (hs * 0.2, by + 1.0, hz + hs * 0.55), (0.95, 0.9, 0.36), (0, 6, 0))                             # caveirinha da fita
    k.box('osso', head, (hs * 0.2, by + 0.5, hz + hs * 0.55), (0.55, 0.36, 0.34), (0, 6, 0))
    for s in (-1, 1):
        k.box('piche', head, (hs * 0.2 + s * 0.22, by + 1.0, hz + hs * 0.595), (0.24, 0.28, 0.12), (0, 6, 0))
    for j, (a, L) in enumerate(((-26, 4.6), (-40, 3.8), (-12, 3.4))):                                                      # penas de corvo
        r = math.radians(a)
        k.box('corvo', head, (-hs * 0.56 + math.sin(r) * L / 2, by + 0.9 + math.cos(r) * L / 2, hz - 0.2 - 0.35 * j), (0.7, L, 0.2), (-14, 16, -a))
        k.box('osso', head, (-hs * 0.56 + math.sin(r) * L * 0.3, by + 0.9 + math.cos(r) * L * 0.3, hz - 0.06 - 0.35 * j), (0.13, L * 0.6, 0.2), (-14, 16, -a))
    k.box('lutoc', head, (hs * 0.36, by + 2.9, hz + hs * 0.5), (1.1, 1.0, 0.3), (-4, 10, -14))                          # remendo
    for i in range(3):
        k.box('osso', head, (hs * 0.36 - 0.6, by + 2.55 + 0.35 * i, hz + hs * 0.52), (0.5, 0.12, 0.26), (0, 10, -14))

    # ---- casaca: colete de couro com botões, lapelas, lenço de osso e abas sujas de terra
    for s in (-1, 1):
        k.box('luto', body, (s * 1.95, 18.0, 1.85), (1.5, 7.4, 1.0), (-3, s * 6, s * 4))
        k.box('lutoc', body, (s * 1.32, 19.0, 2.55), (0.85, 4.4, 0.42), (-3, s * 6, s * 13))
        k.box('lutoc', body, (s * 1.9, 20.4, 2.4), (1.2, 1.1, 0.46), (-3, s * 6, s * -24))
        k.box('luto', body, (s * 2.45, 17.2, 0), (0.8, 7.2, 3.7))
        k.box('dark', body, (s * 0.62, 14.6, 2.15), (0.9, 1.4, 0.36), (0, 0, s * 26))
    for i in range(5):
        k.box('brass', body, (0.12, 15.1 + 1.02 * i, 2.18 + 0.1 * i), (0.36, 0.36, 0.34), (0, 0, 45))
    k.box('linen', body, (0, 21.1, 2.05), (1.5, 0.9, 0.8), (-12, 0, 0))
    k.box('linen', body, (-0.25, 19.9, 2.6), (0.72, 2.2, 0.36), (-6, 0, 7))
    k.box('linen', body, (0.35, 20.1, 2.62), (0.6, 1.7, 0.34), (-6, 0, -9))
    pano(k, pelvis, 13.7, 3.4, 5.3, 3.9, 'luto', 6, frente=False, abre=0.1, barra='terra')
    for s in (-1, 1):
        for j, (px, L) in enumerate(((2.45, 9.6), (1.5, 8.2))):
            k.box('luto', pelvis, (s * (px + 0.3), 13.6 - L / 2, 2.35 - 0.1 * j), (1.2, L, 0.55), (-6, s * 10, s * 6))
            k.box('terra', pelvis, (s * (px + 0.3 + L * 0.052), 13.9 - L, 2.78 - 0.1 * j), (1.22, 0.9, 0.62), (-6, s * 10, s * 6))
        k.box('lutoc', pelvis, (s * 2.6, 11.7, 2.62), (1.5, 0.6, 0.42), (-6, s * 10, s * 6))
        k.box('brass', pelvis, (s * 2.6, 11.55, 2.9), (0.34, 0.34, 0.3), (-6, 0, 45))

    # ---- capa rasgada com forro verde-escuro, pelerine em pontas e gola alta
    capa(k, c, 'luto', 7.0, 17.6, 9, topo=21.5, rasgo=0.62, forro='forrov', barra='terra')
    for i in range(13):
        a = math.radians(-128 + 256 * i / 12 + 180)
        r = 1.0 + 0.1 * (i % 2)
        L = 3.3 + 0.7 * ((i * 5) % 3) / 2
        cx, cz = math.sin(a), math.cos(a)
        k.box('luto', body, (cx * 4.35 * r, 20.75 - 0.18 * (i % 2), cz * 2.65 * r), (1.75, L, 0.6), (-27, math.degrees(a), 0))
        k.box('lutoc', body, (cx * 5.15 * r, 20.75 - L * 0.46, cz * 3.4 * r), (1.5, 0.5, 0.66), (-27, math.degrees(a), 0))
    for i in range(9):
        a = i / 8 - 0.5
        px, pz, g = a * 6.0, -2.0 + abs(a) * 4.4, (-15 + abs(a) * 20, a * -96, a * -24)
        k.box('luto', body, (px, 22.2 + abs(a) * 1.3, pz), (1.0, 3.6, 0.42), g)
        k.box('forrov', body, (px * 0.92, 22.1 + abs(a) * 1.3, pz + 0.28 - abs(a) * 0.3), (0.94, 3.3, 0.3), g)
        k.box('lutoc', body, (px * 1.06, 23.95 + abs(a) * 1.2, pz - 0.5 + abs(a) * 0.45), (1.02, 0.4, 0.5), g)
    for s in (-1, 1):                                                                                                     # fecho da capa
        k.box('brass', body, (s * 2.0, 21.2, 2.5), (0.95, 0.95, 0.4), (-6, 0, 45))
        k.box('alma', body, (s * 2.0, 21.2, 2.68), (0.42, 0.42, 0.24), (-6, 0, 45))
    for i in range(5):
        u = i / 4 - 0.5
        k.box('brass', body, (u * 3.3, 20.75 + 1.5 * u * u, 2.95), (0.62, 0.3, 0.26), (0, 0, 80 * u))

    # ---- correias do caixão, cruzadas no peito
    for s in (-1, 1):
        k.box('couroc', body, (s * 1.55, 17.6, 2.72), (0.75, 6.0, 0.3), (-3, 0, s * -16))
        k.box('brass', body, (s * 1.35, 18.3, 2.95), (1.0, 0.7, 0.24), (-3, 0, s * -16))
        k.box('dark', body, (s * 1.35, 18.3, 3.03), (0.5, 0.34, 0.22), (-3, 0, s * -16))

    # ---- cinto: corda de baixar caixão, chaves da cripta, sino de sepultura, ossos e saquinho de terra
    for i in range(10):
        a = math.tau * i / 10
        for d in (0, 1):
            k.box('palha', pelvis, (3.55 + 0.45 * d, 11.5 + math.cos(a) * (1.35 - 0.25 * d), 0.1 + math.sin(a) * (1.35 - 0.25 * d)), (0.46, 0.92, 0.46), (math.degrees(a) + 90, 0, 0))
    k.box('dark', pelvis, (3.7, 12.8, 0.1), (1.2, 0.8, 0.6))
    for i in range(8):
        a = math.tau * i / 8
        k.box('iron', pelvis, (-2.3 + math.sin(a) * 0.72, 11.9 + math.cos(a) * 0.72, 3.15), (0.6, 0.24, 0.24), (0, 0, -math.degrees(a)))
    for i, (r, L) in enumerate(((-16, 1.9), (4, 2.3), (22, 1.7))):
        px = -2.3 + 0.42 * (i - 1)
        k.box('brass' if i % 2 else 'iron', pelvis, (px + math.sin(math.radians(r)) * L / 2, 11.2 - L / 2, 3.3 + 0.08 * i), (0.26, L, 0.24), (0, 0, r))
        k.box('brass' if i % 2 else 'iron', pelvis, (px + 0.28 + math.sin(math.radians(r)) * L * 0.85, 11.2 - L * 0.85, 3.3 + 0.08 * i), (0.5, 0.42, 0.22), (0, 0, r))
    k.box('brass', pelvis, (1.95, 11.9, 3.2), (0.95, 0.9, 0.95))
    k.box('brass', pelvis, (1.95, 11.4, 3.2), (1.35, 0.42, 1.35))
    k.box('dark', pelvis, (1.95, 11.05, 3.2), (0.4, 0.4, 0.4))
    k.box('iron', pelvis, (1.95, 12.6, 3.2), (0.34, 0.6, 0.34))
    k.box('leather', pelvis, (-3.5, 11.9, -0.4), (1.3, 2.3, 2.1), (0, 0, -7))
    k.box('terra', pelvis, (-3.42, 13.1, -0.4), (1.15, 0.5, 1.8), (0, 0, -7))
    k.box('couroc', pelvis, (-3.55, 12.7, -0.4), (1.45, 0.35, 2.25), (0, 0, -7))
    for i in range(3):
        k.box('osso', pelvis, (-3.75, 11.0 - 0.15 * i, 1.0 + 0.55 * i), (0.32, 1.9, 0.32), (10 * i - 10, 0, -6))
        k.box('osso', pelvis, (-3.75, 10.05 - 0.15 * i, 1.0 + 0.62 * i), (0.5, 0.42, 0.5), (0, 20, -6))

    # ---- luvas de coveiro, faixas no antebraço e botas enlameadas
    for side, s in (('L', 1), ('R', -1)):
        el, kn, an = 'Elbow_' + side, 'Knee_' + side, 'Ankle_' + side
        k.box('leather', el, (s * sx, wy + 0.95, 0.03), (2.35, 1.9, 2.45))
        k.box('couroc', el, (s * sx, wy + 1.85, 0.03), (2.65, 0.5, 2.75))
        k.box('dark', el, (s * sx, wy + 0.55, 0.03), (2.42, 0.36, 2.52))
        for i in range(3):
            k.box('linen', el, (s * sx, wy + 2.55 + 0.62 * i, 0.03), (1.95 + 0.06 * (i % 2), 0.46, 2.1), (0, 0, s * (9 if i % 2 else -7)))
        k.box('luto', 'Shoulder_' + side, (s * (sx + 0.15), 20.1, 0), (2.5, 2.3, 2.7), (0, 0, s * -9))
        k.box('lutoc', 'Shoulder_' + side, (s * (sx + 1.08), 18.3, 0.1), (0.3, 1.3, 1.2), (0, 0, s * -4))
        x = s * c['hip_x']
        for i, h in enumerate((ay + 1.2, ay + 2.6)):
            k.box('couroc', kn, (x, h, 0.02), (2.32, 0.42, 2.55))
            k.box('brass', kn, (x + s * 1.18, h, 0.1), (0.26, 0.6, 0.6))
        k.box('lutoc', 'Knee_' + side, (x, ky + 0.2, 1.25), (1.7, 1.7, 0.4), (4, 0, s * 4))
        k.box('terra', an, (x, 0.42, 0.75), (2.5, 0.72, 3.9))
        k.box('terra', an, (x + s * 0.5, 1.05, 1.9), (1.1, 0.7, 1.2), (12, 18, 0))


    # ---- pálpebras no fundo escuro da máscara, que descem sobre a brasa, e a boca do homem por baixo dela
    for s in (-1, 1):
        rosto.bloco('piche', s * 0.24, 0.158, 0.2, 0.115, 0.0, 0.098, em=('Lid', s))
    rosto.boca('palido', 0.40, None, 0.15, dente='brass')
    rosto.bloco('hairg', 0, -0.53, 0.2, 0.19, -0.1, 0.085, (-8, 0, 0), 'Jaw')
    rosto.bloco('hairg', 0.02, -0.69, 0.12, 0.2, -0.06, 0.08, (-14, 0, 6), 'Jaw')


# ---------------------------------------------------------------- itens (metros)
def pa(k):
    k.part = 'Pa'
    k.aabb('oak', -0.019, 0.019, -0.44, 0.66, -0.019, 0.019)
    # Punho em D
    k.beam3('oak', (0, -0.42, 0), (-0.06, -0.50, 0), Z, 0.03, 0.028)
    k.beam3('oak', (0, -0.42, 0), (0.06, -0.50, 0), Z, 0.03, 0.028)
    k.aabb('leather', -0.075, 0.075, -0.55, -0.51, -0.02, 0.02)
    for s in (-1, 1):
        k.aabb('iron', s * 0.062, s * 0.084, -0.558, -0.485, -0.024, 0.024)
    # Sete palmos: um anel de latão a cada 22 cm.
    for i in range(1, 6):
        y = -0.55 + 0.22 * i
        k.aabb('brass', -0.026, 0.026, y - 0.009, y + 0.009, -0.026, 0.026)
    for i in range(6):
        k.obox('couroc' if i % 2 else 'leather', (0, -0.085 + 0.034 * i, 0), ((0.985, 0.17, 0), (-0.17, 0.985, 0), Z), (0.025, 0.017, 0.025))
    # Tira de mortalha e ossinho amarrados perto da lâmina
    k.aabb('linen', -0.025, 0.025, 0.40, 0.47, -0.025, 0.025)
    k.beam3('linen', (0.02, 0.43, 0.02), (0.085, 0.30, 0.03), Z, 0.034, 0.007)
    k.beam3('linen', (0.015, 0.42, 0.025), (0.035, 0.25, 0.045), Z, 0.028, 0.007)
    k.beam3('osso', (-0.02, 0.42, 0.028), (-0.06, 0.33, 0.034), Z, 0.013, 0.013)
    k.aabb('osso', -0.073, -0.047, 0.315, 0.335, 0.024, 0.044)
    # Encabadouro, com rebites
    k.aabb('iron', -0.028, 0.028, 0.50, 0.70, -0.028, 0.028)
    k.prism('iron', [(-0.028, 0.66, -0.012), (0.028, 0.66, -0.012), (0.05, 0.75, -0.012), (0, 0.84, -0.012), (-0.05, 0.75, -0.012)], (0, 0, 0.036))
    for y in (0.53, 0.60):
        k.aabb('brass', -0.012, 0.012, y - 0.012, y + 0.012, 0.026, 0.036)
        k.aabb('brass', -0.012, 0.012, y - 0.012, y + 0.012, -0.036, -0.026)
    # Lâmina afiada: folha em ponta, abas de pisar, gume claro e terra grudada
    k.prism('steel', [(-0.125, 0.71, -0.008), (0.125, 0.71, -0.008), (0.132, 0.84, -0.008), (0.088, 0.93, -0.008), (0, 0.985, -0.008),
                      (-0.088, 0.93, -0.008), (-0.132, 0.84, -0.008)], (0, 0, 0.016))
    for s in (-1, 1):
        k.aabb('iron', s * 0.035, s * 0.14, 0.695, 0.72, -0.018, 0.026)
        k.beam3('iron', (s * 0.128, 0.71, 0.01), (s * 0.135, 0.83, 0.012), Z, 0.018, 0.034)
        k.beam3('plate', (s * 0.136, 0.835, 0), (s * 0.092, 0.932, 0), Z, 0.022, 0.012)
        k.beam3('plate', (s * 0.092, 0.932, 0), (0, 0.99, 0), Z, 0.022, 0.012)
        k.beam3('alma', (s * 0.022, 0.86, 0.0), (0, 0.93, 0.0), Z, 0.010, 0.036)      # runa: um V por palmo de terra
        k.beam3('alma', (s * 0.05, 0.80, 0.0), (0, 0.895, 0.0), Z, 0.010, 0.036)
    k.obox('terra', (-0.05, 0.90, 0.010), ((0.8, 0.6, 0), (-0.6, 0.8, 0), Z), (0.036, 0.018, 0.006))
    k.obox('terra', (0.075, 0.86, -0.010), ((0.7, -0.714, 0), (0.714, 0.7, 0), Z), (0.030, 0.022, 0.006))


def lanterna(k):
    k.part = 'Lanterna'
    # Alça na mão, corpo de ferro pendurado. Altura total 0,42 m.
    k.aabb('leather', -0.045, 0.045, -0.012, 0.012, -0.012, 0.012)
    for s in (-1, 1):
        k.beam3('iron', (s * 0.045, 0, 0), (s * 0.075, -0.055, 0), Z, 0.011, 0.011)
        k.beam3('iron', (s * 0.075, -0.05, 0), (s * 0.07, -0.135, 0), Z, 0.011, 0.011)
    # Telhado em degraus com chaminé e respiros acesos
    k.aabb('iron', -0.022, 0.022, -0.085, -0.055, -0.022, 0.022)
    k.aabb('alma', -0.030, 0.030, -0.099, -0.087, -0.030, 0.030)
    for i, r in enumerate((0.038, 0.062, 0.086)):
        k.aabb('iron', -r, r, -0.115 - 0.017 * i, -0.098 - 0.017 * i, -r, r)
    k.aabb('brass', -0.092, 0.092, -0.158, -0.148, -0.092, 0.092)
    # Gaiola: quatro colunas, travessas em cruz e base com pés
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.aabb('iron', sx * 0.066, sx * 0.082, -0.345, -0.155, sz * 0.066, sz * 0.082)
            k.aabb('iron', sx * 0.062, sx * 0.090, -0.425, -0.395, sz * 0.062, sz * 0.090)
            k.obox('brass', (sx * 0.085, -0.142, sz * 0.085), ((0.7071, 0.7071, 0), (-0.7071, 0.7071, 0), Z), (0.010, 0.010, 0.010))
    for s in (-1, 1):
        for y in (-0.20, -0.30):
            k.aabb('iron', -0.07, 0.07, y - 0.004, y + 0.004, s * 0.070, s * 0.078)
            k.aabb('iron', s * 0.070, s * 0.078, y - 0.004, y + 0.004, -0.07, 0.07)
        k.aabb('iron', -0.004, 0.004, -0.345, -0.155, s * 0.070, s * 0.078)
        k.aabb('iron', s * 0.070, s * 0.078, -0.345, -0.155, -0.004, 0.004)
    k.aabb('brass', -0.092, 0.092, -0.358, -0.345, -0.092, 0.092)
    k.aabb('iron', -0.084, 0.084, -0.395, -0.358, -0.084, 0.084)
    # Fogo-fátuo: vidro fosco verde e, no meio, a chama que sobe em três línguas
    k.aabb('almae', -0.060, 0.060, -0.345, -0.158, -0.060, 0.060)
    for c, r, h in (((0, -0.30, 0), 0.052, 0.040), ((0.006, -0.245, 0), 0.040, 0.034), ((-0.006, -0.20, 0), 0.024, 0.030)):
        k.obox('alma', c, (X, Y, Z), (r, h, 0.0635))
        k.obox('alma', c, (X, Y, Z), (0.0635, h, r))
    # Corrente curta com uma chave
    for i in range(3):
        k.obox('iron', (0.095, -0.17 - 0.022 * i, 0), (X, Y, Z) if i % 2 else (Z, Y, (-1, 0, 0)), (0.008, 0.013, 0.004))
    k.aabb('brass', 0.090, 0.100, -0.265, -0.215, -0.005, 0.005)
    k.aabb('brass', 0.100, 0.116, -0.262, -0.246, -0.005, 0.005)


HEX = [(-0.125, 0.40), (0.125, 0.40), (0.205, 0.20), (0.115, -0.42), (-0.115, -0.42), (-0.205, 0.20)]


def _escala(pts, d):
    return [(x + (d if x > 0 else -d), y + (d if y > 0 else -d) * (0.4 if abs(y) < 0.3 else 1)) for x, y in pts]


def _corta(pts, a, b):
    """Recorta o polígono convexo para a <= x <= b."""
    for lim, sinal in ((a, 1), (b, -1)):
        novo = []
        for p, q in zip(pts, pts[1:] + pts[:1]):
            dp, dq = (p[0] - lim) * sinal, (q[0] - lim) * sinal
            if dp >= 0:
                novo.append(p)
            if dp * dq < 0:
                u = dp / (dp - dq)
                novo.append((lim, p[1] + (q[1] - p[1]) * u))
        pts = novo
    return pts


def _meia(y):
    """Meia largura da tampa na altura y."""
    return 0.125 + (0.40 - y) / 0.20 * 0.08 if y > 0.20 else 0.115 + (y + 0.42) / 0.62 * 0.09


def caixao(k):
    k.part = 'Caixao'
    chapa = lambda mat, pts, z, t: k.prism(mat, [(x, y, z) for x, y in pts], (0, 0, t))
    chapa('oak', HEX, 0.0, 0.135)
    chapa('carv', _escala(HEX, 0.012), 0.012, 0.018)
    chapa('carv', _escala(HEX, 0.012), 0.095, 0.022)
    chapa('alma', _escala(HEX, -0.012), 0.135, 0.010)          # o que tem dentro vaza pelas frestas
    # Tampa em cinco tábuas tortas, com fresta entre elas
    cortes = (-0.23, -0.112, -0.040, 0.036, 0.116, 0.23)
    for i, (a, b) in enumerate(zip(cortes, cortes[1:])):
        t = _corta(_escala(HEX, 0.010 - 0.006 * (i % 2)), a + 0.0055, b - 0.0055)
        chapa('wood' if i % 2 else 'carvc', t, 0.147 + 0.003 * (i % 2), 0.026)
    # Cintas de ferro com cravos
    for y, h in ((0.285, 0.020), (-0.06, 0.020), (-0.33, 0.018)):
        w = _meia(y) + 0.016
        k.aabb('iron', -w, w, y - h, y + h, 0.168, 0.186)
        for s in (-1, 1):
            k.aabb('iron', s * (w - 0.006), s * (w + 0.010), y - h, y + h, 0.0, 0.186)
        for u in (-0.8, -0.35, 0.35, 0.8):
            k.obox('brass', (u * w, y, 0.189), ((0.7071, 0.7071, 0), (-0.7071, 0.7071, 0), Z), (0.009, 0.009, 0.007))
    # Caveira entalhada em osso, com os olhos acesos, e duas tíbias
    k.aabb('osso', -0.055, 0.055, 0.105, 0.195, 0.172, 0.206)
    k.aabb('osso', -0.042, 0.042, 0.185, 0.215, 0.172, 0.200)
    k.aabb('osso', -0.034, 0.034, 0.066, 0.108, 0.172, 0.200)
    for s in (-1, 1):
        k.aabb('piche', s * 0.011, s * 0.043, 0.122, 0.158, 0.200, 0.2095)
        k.obox('alma', (s * 0.027, 0.139, 0.216), ((0.7071, 0.7071, 0), (-0.7071, 0.7071, 0), Z), (0.0075, 0.0075, 0.005))
        k.beam3('osso', (s * 0.10, -0.012, 0.184), (-s * 0.10, 0.075, 0.184), Z, 0.020, 0.018 + 0.006 * (s > 0))
        for y, x in ((-0.012, s * 0.10), (0.075, s * 0.10)):
            k.aabb('osso', x - 0.017, x + 0.017, y - 0.016, y + 0.016, 0.172, 0.200)
    k.aabb('piche', -0.007, 0.007, 0.104, 0.122, 0.200, 0.2095)
    for x in (-0.018, 0.0, 0.018):
        k.aabb('piche', x - 0.003, x + 0.003, 0.066, 0.092, 0.196, 0.2035)
    # Corrente na diagonal, com cadeado
    a, b = (-0.150, -0.10), (0.135, -0.27)
    n = 11
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    for i in range(n):
        u = (i + 0.5) / n
        k.obox('iron' if i % 2 else 'plate', (a[0] + dx * u, a[1] + dy * u, 0.186), ((ux, uy, 0), (-uy, ux, 0), Z), (0.019, 0.006 if i % 2 else 0.013, 0.012 if i % 2 else 0.006))
    k.aabb('brass', -0.034, 0.030, -0.235, -0.170, 0.186, 0.214)
    k.aabb('piche', -0.008, 0.004, -0.215, -0.190, 0.212, 0.217)
    # Mão de esqueleto que escapa pela lateral e segura a tampa
    for i in range(4):
        y = 0.135 - 0.034 * i
        w = _meia(y)
        k.aabb('osso', w + 0.004, w + 0.022, y - 0.0045, y + 0.0045, 0.115, 0.190)
        k.aabb('osso', w - 0.050 + 0.008 * (i % 3), w + 0.022, y - 0.004, y + 0.004, 0.176, 0.192)
        k.aabb('osso', w - 0.058 + 0.008 * (i % 3), w - 0.040 + 0.008 * (i % 3), y - 0.006, y + 0.006, 0.172, 0.190)
    # Velas derretidas no ombro do caixão
    for x, y, h in ((-0.150, 0.335, 0.055), (-0.186, 0.262, 0.035)):
        k.aabb('cera', x - 0.015, x + 0.015, y, y + h, 0.055, 0.085)
        k.aabb('cera', x - 0.022, x + 0.022, y - 0.02, y + 0.012, 0.048, 0.092)
        k.obox('alma', (x, y + h + 0.018, 0.07), ((0.7071, 0, 0.7071), Y, (-0.7071, 0, 0.7071)), (0.008, 0.017, 0.008))
    # Musgo e terra no pé
    for x, y, r in ((-0.08, -0.40, 0.030), (0.05, -0.41, 0.040), (0.10, -0.36, 0.018)):
        k.obox('terra', (x, y, 0.172), ((0.94, 0.34, 0), (-0.34, 0.94, 0), Z), (r, r * 0.55, 0.012))
    for x, y, r in ((-0.15, 0.05, 0.022), (-0.12, 0.36, 0.024), (0.15, -0.02, 0.016)):
        k.obox('moss', (x, y, 0.170), ((0.9, -0.43, 0), (0.43, 0.9, 0), Z), (r, r * 0.8, 0.010))


ITENS = dict(pa=pa, lanterna=lanterna, caixao=caixao)


def build(asset: str):
    nome = asset.replace('prop_heroi_', '')[:-3]
    if nome in ITENS:
        k = Solido(asset, 1707)
        ITENS[nome](k)
        return k.b
    k = Kit(asset)
    necromante(k)
    return k.b
