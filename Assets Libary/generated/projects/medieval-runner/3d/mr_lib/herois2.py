"""Heróis das classes v2 (22/12/2026), sobre o corpo2 e sem teto de triângulos, nas fichas de
docs/personagens. Mesmas juntas (com Cape e Hem) e proporções dos anteriores: ciclos, ataques e armas
separadas (HeroiArmas no Godot) continuam valendo. Lidos de costas na maior parte do jogo, então cada
classe tem o seu desenho mais forte nas costas e na silhueta de cima.
"""
from __future__ import annotations

from mr_lib.aldeoes import Kit, HUMANO
from mr_lib.corpo2 import corpo, pano, tiras, rebites
from mr_lib.rosto import Rosto, sem_feicoes

HEROI = dict(HUMANO, hip_x=1.72, hip_y=12.6, ombro_y=20.9, pescoco_y=22.1, cabeca=4.5, tronco_w=6.4, tronco_d=4.0,
             perna_w=2.6, braco_w=2.15, maos=1.12)


def capa(k, c, mat, larg, compr, gomos=7, topo=None, rasgo=0.0, forro=None, barra=None):
    """Capa em gomos verticais com profundidade alternada: Cape (ombro à cintura) e Hem (barra)."""
    topo = topo or c['ombro_y'] + 0.5
    z = -c['tronco_d'] * 0.53 - 0.45
    cape = k.joint('Cape', 'Body', (0, topo, z))
    meio = topo - compr * 0.5
    hem = k.joint('Hem', cape, (0, meio, z - 0.35))
    for i in range(gomos):
        u = (i + 0.5) / gomos - 0.5
        fundo = 0.34 * (i % 2)
        w = larg / gomos
        k.box(mat, cape, (u * larg * 0.9, (topo + meio) / 2, z - fundo), (w * 1.02, topo - meio + 0.4, 0.62), (3, 0, u * 5))
        L = compr * 0.5 - rasgo * ((i * 5) % 4)
        k.box(mat, hem, (u * larg * 1.08, meio - L / 2 + 0.2, z - 0.45 - fundo), (w * 1.12, L, 0.6), (5, 0, u * 12))
        if barra:
            k.box(barra, hem, (u * larg * 1.13, meio - L + 0.5, z - 0.62 - fundo), (w * 1.14, 0.8, 0.72), (5, 0, u * 12))
        if forro:
            k.box(forro, hem, (u * larg * 1.08, meio - L / 2 + 0.3, z - 0.02 - fundo), (w * 1.0, L - 0.5, 0.3), (5, 0, u * 12))
    return cape, hem


def cabelo(k, head, c, mat, franja=True, nuca=0.8):
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    k.box(mat, head, (0, cy + hs * 0.46, hz - 0.1), (hs * 1.04, hs * 0.24, hs * 1.04))
    k.box(mat, head, (0, cy + hs * 0.56, hz - 0.3), (hs * 0.8, hs * 0.14, hs * 0.8), (0, 8, 0))
    k.box(mat, head, (0, cy + hs * (0.4 - nuca * 0.5), hz - hs * 0.45), (hs * 1.02, hs * nuca, hs * 0.26))
    for s in (-1, 1):
        k.box(mat, head, (s * hs * 0.49, cy + hs * 0.18, hz - hs * 0.14), (hs * 0.14, hs * 0.6, hs * 0.6))
        k.box(mat, head, (s * hs * 0.48, cy + hs * 0.02, hz + hs * 0.22), (hs * 0.11, hs * 0.44, hs * 0.18), (0, 0, s * 5))
    if franja:
        for i, (x, h, r) in enumerate(((-0.34, 0.22, 14), (-0.12, 0.17, 6), (0.12, 0.2, -10), (0.34, 0.24, -16))):
            k.box(mat, head, (hs * x, cy + hs * 0.37, hz + hs * 0.49), (hs * 0.25, hs * h, hs * 0.13), (-6, 0, r))


def trancas(k, grupo, mat, x, y, z, n, t=1.1, passo=1.0, laco='brass', dz=-0.1, dx=0.0):
    """Trança: gomos virados alternadamente, amarra e tufo na ponta."""
    for i in range(n):
        f = 1 - 0.45 * i / n
        k.box(mat, grupo, (x + dx * i + 0.13 * (-1) ** i, y - passo * i, z + dz * i), (t * f, passo * 1.15, t * f * 0.9), (0, 0, 24 * (-1) ** i))
    k.box(laco, grupo, (x + dx * n, y - passo * n + 0.15, z + dz * n), (t * 0.62, 0.42, t * 0.62))
    k.box(mat, grupo, (x + dx * n, y - passo * n - 0.6, z + dz * n), (t * 0.5, 1.1, t * 0.5))


def maga(k):
    c = dict(HEROI, hip_y=12.8, ombro_y=20.4, pescoco_y=21.6, ombro_x=3.95, hip_x=1.5, tronco_w=5.3, tronco_d=3.7,
             perna_w=2.3, braco_w=1.8, cabeca=4.4, roupa='navy', peito='navy', cinto='leather', gola='navy', calca='navy',
             bota='leather', manga='navy', antebraco='dark', punho='leather', cabelo='hairk', queixo=0.62)
    pelvis, body, head = sem_feicoes(k, corpo, c, fino=True)
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    wy, sx = c['wy'], c['ombro_x']
    # Manto em sino, aberto na frente sobre túnica clara, com barra queimada e brasa.
    pano(k, pelvis, 13.6, 1.9, 5.4, 4.0, 'navy', 6, abre=0.115, barra='burnt')
    k.box('linen', pelvis, (0, 8.0, 2.9), (1.9, 10.4, 0.6), (-4, 0, 0))
    for s in (-1, 1):
        k.box('brass', pelvis, (s * 1.15, 8.0, 3.15), (0.35, 10.4, 0.7), (-4, 0, s * 1))
        k.box('navy', body, (s * 1.7, 17.4, 2.35), (1.9, 6.6, 0.5), (-3, 0, s * 7))
        k.box('brass', body, (s * 0.85, 17.4, 2.55), (0.3, 6.6, 0.4), (-3, 0, s * 7))
    k.box('linen', body, (0, 17.6, 2.2), (1.4, 6.2, 0.4), (-3, 0, 0))
    for x, y in ((-2.4, 2.6), (1.6, 2.3), (3.0, 2.7)):
        k.box('glow', pelvis, (x, y, 4.35 - abs(x) * 0.12), (0.4, 0.4, 0.4), (20, 30, 0))
    # Gola alta em pétalas e capa curta de constelações nas costas.
    for i in range(7):
        a = i / 6 - 0.5
        k.box('navy', body, (a * 5.0, 22.2, -1.7 + abs(a) * 3.0), (1.05, 2.5, 0.5), (-16 + abs(a) * 22, a * -80, a * -22))
        k.box('brass', body, (a * 5.35, 23.35, -1.95 + abs(a) * 3.1), (1.05, 0.36, 0.55), (-16 + abs(a) * 22, a * -80, a * -22))
    capa(k, c, 'navy', 6.4, 13.6, 7, topo=20.9, barra='brass')
    z = -3.35
    pts = [(-1.9, 19.0), (-0.3, 17.6), (1.5, 18.6), (0.9, 15.9), (-1.2, 15.2)]
    for i, (x, y) in enumerate(pts):
        t = 0.95 if i in (1, 3) else 0.62
        k.box('brass', 'Cape', (x, y, z), (t, t, 0.3), (0, 0, 45))
        k.box('brass', 'Cape', (x, y, z - 0.05), (t * 0.8, t * 0.8, 0.3))
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        import math
        L = math.hypot(x2 - x1, y2 - y1)
        k.box('linen', 'Cape', ((x1 + x2) / 2, (y1 + y2) / 2, z + 0.08), (L, 0.14, 0.2), (0, 0, math.degrees(math.atan2(y2 - y1, x2 - x1))))
    k.box('brass', 'Hem', (0.2, 11.4, -4.1), (2.6, 2.6, 0.3), (5, 0, 45))
    k.box('navy', 'Hem', (0.75, 11.9, -4.2), (2.2, 2.2, 0.36), (5, 0, 45))
    # Cinturão de frascos, bolsa de ervas e grimório com cantoneiras.
    k.box('leather', body, (0, 13.5, 0), (5.7, 1.1, 4.3))
    k.box('brass', body, (0, 13.5, 2.3), (1.3, 1.4, 0.4))
    for x, col in ((-2.1, 'magia'), (-1.25, 'gem'), (1.35, 'glow'), (2.15, 'moss')):
        k.box(col, body, (x, 12.2, 2.45), (0.66, 1.1, 0.66))
        k.box('steel', body, (x, 12.95, 2.45), (0.42, 0.5, 0.42))
        k.box('leather', body, (x, 13.3, 2.45), (0.5, 0.35, 0.5))
    k.box('red', pelvis, (3.55, 11.5, -0.4), (1.3, 3.8, 3.0), (0, 0, 7))
    k.box('linen', pelvis, (3.6, 11.5, -0.15), (0.95, 3.4, 2.9), (0, 0, 7))
    for y in (10.0, 13.0):
        for dz in (-1.7, 0.9):
            k.box('brass', pelvis, (3.6 - (y - 11.5) * 0.1, y, dz), (1.45, 0.65, 0.65), (0, 0, 7))
    k.box('magia', pelvis, (4.25, 11.5, -0.4), (0.3, 1.0, 1.0), (45, 0, 7))
    k.box('leather', pelvis, (-3.3, 11.8, 0.3), (1.3, 2.0, 1.9), (0, 0, -7))
    for i in range(3):
        k.box('moss', pelvis, (-3.3 + 0.35 * (i - 1), 13.2, 0.1 + 0.4 * i), (0.4, 1.3, 0.4), (14 * i - 14, 0, 12 * (i - 1)))
    # Mangas de sino em duas camadas.
    for side, s in (('L', 1), ('R', -1)):
        k.box('navy', 'Shoulder_' + side, (s * (sx + 0.1), 20.3, 0), (2.9, 1.9, 3.1), (0, 0, s * -12))
        k.box('brass', 'Shoulder_' + side, (s * (sx + 0.35), 19.3, 0), (2.7, 0.36, 3.2), (0, 0, s * -12))
        k.box('navy', 'Elbow_' + side, (s * sx, wy + 2.0, -0.2), (2.5, 2.3, 2.9))
        k.box('navy', 'Elbow_' + side, (s * sx, wy + 0.8, -0.8), (2.9, 1.9, 3.3), (14, 0, 0))
        k.box('brass', 'Elbow_' + side, (s * sx, wy - 0.05, -1.05), (3.05, 0.4, 3.2), (14, 0, 0))
    # Cabelo preto comprido com mecha roxa e trança.
    cabelo(k, head, c, 'hairk', nuca=1.0)
    for i in range(5):
        k.box('hairk', head, ((i - 2) * 0.85, cy - hs * 0.55 - 0.5 * (i % 2), hz - hs * 0.5), (0.95, 3.4, 0.9), (6, 0, (i - 2) * 3))
    k.box('magia', head, (hs * 0.46, cy - hs * 0.1, hz + hs * 0.3), (0.42, 2.6, 0.5), (0, 0, 4))
    # Chapéu enorme e torto: aba ondulada em pétalas, faixa com broche e cone que dobra três vezes.
    for i in range(12):
        import math
        a = math.tau * i / 12
        r, on = hs * 0.98, 0.3 * math.sin(a * 3)
        k.box('navy', head, (math.sin(a) * r, cy + hs * 0.44 + on, hz + math.cos(a) * r), (hs * 0.62, 0.55, hs * 0.72), (6 + on * 14, math.degrees(a), 0))
        k.box('brass', head, (math.sin(a) * r * 1.36, cy + hs * 0.41 + on, hz + math.cos(a) * r * 1.36), (hs * 0.72, 0.42, 0.42), (6 + on * 14, math.degrees(a), 0))
    k.box('navy', head, (0, cy + hs * 0.47, hz), (hs * 1.5, 0.6, hs * 1.5))
    k.box('leather', head, (0, cy + hs * 0.6, hz), (hs * 1.18, hs * 0.18, hs * 1.18))
    k.box('brass', head, (0, cy + hs * 0.6, hz + hs * 0.6), (1.5, 1.3, 0.4))
    k.box('magia', head, (0, cy + hs * 0.6, hz + hs * 0.65), (0.8, 0.8, 0.45), (0, 0, 45))
    x, y, zz, rx, rz = 0.0, cy + hs * 0.66, hz, 0, 0
    for i, (w, h) in enumerate(((1.12, 1.9), (0.96, 1.9), (0.78, 1.8), (0.6, 1.7), (0.42, 1.6), (0.26, 1.5))):
        rx, rz = -9 * i, 8 * i
        k.box('navy', head, (x, y + h / 2, zz), (hs * w, h * 1.12, hs * w), (rx, 0, -rz))
        x += 0.06 * i * h; y += h * (0.96 - 0.06 * i); zz -= 0.17 * i * h
    k.box('brass', head, (x + 0.1, y + 0.1, zz - 0.2), (0.95, 0.95, 0.95), (45, 0, 45))
    for px, py, pz in ((-1.7, 3.6, 1.55), (1.2, 2.5, 2.2), (-0.7, 5.4, 0.85)):
        k.box('brass', head, (px, cy + hs * 0.5 + py, hz + pz), (0.6, 0.6, 0.3), (-10, 0, 45))
    # Jovem e confiante: olho grande violeta, cílio, sobrancelha fina, nariz e queixo pequenos.
    r = Rosto(k, head, cy, hs, hz, sobe=0.055, olho_x=0.215)
    r.olhos('skin', 'hairk', 'purple', w=0.215, h=0.17, sob=(0.18, 0.03), cilio='eye')
    r.nariz('skin', 0.10, 0.09)
    r.boca_fina('skin', 'carne', 0.135)
    for s in (-1, 1):        # mechas que emolduram e afinam o rosto
        r.bloco('hairk', s * 0.435, -0.06, 0.13, 0.62, -0.2, 0.05, (0, 0, s * 3))
        r.bloco('hairk', s * 0.40, -0.40, 0.10, 0.22, -0.2, 0.035, (0, 0, s * -8))


def patrulheira(k):
    c = dict(HEROI, hip_y=13.2, ombro_y=20.6, pescoco_y=21.8, ombro_x=3.9, hip_x=1.52, tronco_w=5.2, tronco_d=3.6,
             perna_w=2.25, braco_w=1.75, cabeca=4.2, roupa='leather', peito='leather', cinto='dark', gola='moss',
             calca='wool', bota='leather', manga='moss', antebraco='moss', punho='dark', cabelo='hairr', queixo=0.6)
    pelvis, body, head = sem_feicoes(k, corpo, c, fino=True)
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    wy, sx = c['wy'], c['ombro_x']
    # Gibão de couro em placas costuradas, com cadarço na frente e saiote em pétalas.
    for s in (-1, 1):
        k.box('leather', body, (s * 1.35, 17.6, 2.2), (2.3, 5.4, 0.55), (-3, 0, s * 3))
        k.box('dark', body, (s * 2.55, 17.4, 1.95), (0.3, 5.6, 0.5), (0, 0, s * 3))
        for i in range(4):
            k.box('linen', body, (0, 19.4 - 1.25 * i, 2.6), (1.7, 0.2, 0.2), (0, 0, s * 26))
    for i in range(8):
        import math
        a = math.tau * (i + 0.5) / 8
        m = 'leather' if i % 2 else 'pele'
        k.box(m, pelvis, (math.sin(a) * 2.75, 11.2 - 0.4 * (i % 2), math.cos(a) * 2.1), (1.9, 4.2, 0.6), (-7, math.degrees(a), 0))
        k.box('dark', pelvis, (math.sin(a) * 3.0, 9.4 - 0.4 * (i % 2), math.cos(a) * 2.32), (1.7, 0.35, 0.66), (-7, math.degrees(a), 0))
    # Cinto com bolsas, faca de caça e corda.
    for x, zc in ((-2.4, 1.3), (2.6, 0.9)):
        k.box('leather', body, (x, 12.6, zc), (1.5, 1.7, 1.2))
        k.box('dark', body, (x, 13.1, zc + 0.1), (1.6, 0.7, 1.25))
        k.box('brass', body, (x, 12.7, zc + 0.68), (0.4, 0.4, 0.25))
    k.box('dark', pelvis, (-2.0, 11.2, -2.4), (0.8, 4.0, 0.7), (0, 0, 52))
    k.box('wood', pelvis, (-3.7, 12.5, -2.4), (0.55, 1.9, 0.55), (0, 0, 52))
    k.box('brass', pelvis, (-3.05, 12.0, -2.4), (0.5, 0.4, 1.2), (0, 0, 52))
    for i in range(3):
        k.box('linen', pelvis, (3.0, 11.3 + 0.0 * i, -0.9 - 0.42 * i), (0.5, 2.6, 0.36), (0, 0, 6 * (i - 1)))
    # Botas até a coxa, com cadarço cruzado e joelheira macia; braçadeira do arco com fivelas.
    for side, s in (('L', 1), ('R', -1)):
        x = s * c['hip_x']
        k.box('leather', 'Knee_' + side, (x, 7.4, 0.1), (2.5, 1.5, 2.8))
        k.box('pele', 'Knee_' + side, (x, 8.2, 0.0), (2.75, 0.7, 3.0))
        for y in (3.4, 4.5, 5.6):
            for d in (-1, 1):
                k.box('linen', 'Knee_' + side, (x, y, 1.35), (1.7, 0.2, 0.25), (0, 0, d * 28))
    k.box('dark', 'Elbow_L', (sx, wy + 1.8, 0.05), (2.05, 2.9, 2.3))
    for y in (0.9, 2.6):
        k.box('brass', 'Elbow_L', (sx + 1.0, wy + y, 0.0), (0.3, 0.45, 1.1))
    k.box('leather', 'Elbow_R', (-sx, wy + 1.4, 0.05), (1.95, 1.7, 2.15))
    k.box('leather', 'Shoulder_L', (sx + 0.35, 21.0, 0), (2.7, 0.85, 3.2), (0, 0, -20))
    k.box('leather', 'Shoulder_L', (sx + 0.75, 20.2, 0), (2.4, 0.8, 2.9), (0, 0, -30))
    # Capa de folhas e pano esfiapado, broche de galhada no ombro.
    capa(k, c, 'moss', 6.6, 14.4, 8, rasgo=0.75)
    for i in range(9):
        a = i / 8 - 0.5
        for j, m in enumerate(('green', 'moss', 'green')):
            k.box(m, body, (a * (6.6 + j * 0.9), 21.3 - 1.15 * j - 0.35 * ((i + j) % 2), -2.1 - 0.35 * j + abs(a) * (3.4 + j)), (1.2, 1.9, 0.42), (16, a * -62, a * -40))
    k.box('brass', body, (2.3, 20.7, 2.2), (1.2, 1.2, 0.4), (0, 0, 45))
    k.box('osso', body, (1.8, 21.6, 2.3), (0.3, 1.5, 0.3), (0, 0, 28))
    k.box('osso', body, (2.9, 21.6, 2.3), (0.3, 1.5, 0.3), (0, 0, -28))
    # Correia da aljava.
    k.box('dark', body, (0, 17.6, 2.65), (0.75, 9.0, 0.35), (0, 0, -40))
    k.box('brass', body, (-0.6, 18.4, 2.85), (1.0, 0.9, 0.3), (0, 0, -40))
    # Capuz pontudo em gomos, com abertura funda; rosto visível, sardas e mechas ruivas.
    k.box('moss', head, (0, cy + hs * 0.47, hz - 0.35), (hs * 1.16, hs * 0.34, hs * 1.08), (-4, 0, 0))
    k.box('moss', head, (0, cy + hs * 0.0, hz - hs * 0.46), (hs * 1.16, hs * 1.0, hs * 0.44))
    for s in (-1, 1):
        k.box('moss', head, (s * hs * 0.57, cy + hs * 0.02, hz - 0.15), (hs * 0.2, hs * 1.04, hs * 0.96), (0, s * -4, s * 4))
        k.box('green', head, (s * hs * 0.55, cy + hs * 0.04, hz + hs * 0.38), (hs * 0.24, hs * 1.0, 0.5), (0, 0, s * 5))
        k.box('moss', head, (s * hs * 0.4, cy - hs * 0.54, hz - 0.1), (hs * 0.52, hs * 0.26, hs * 0.96), (0, 0, s * 26))
        k.box('hairr', head, (s * hs * 0.42, cy - hs * 0.02, hz + hs * 0.44), (hs * 0.17, hs * 0.66, hs * 0.14), (0, 0, s * 4))
    k.box('green', head, (0, cy + hs * 0.52, hz + hs * 0.36), (hs * 1.0, hs * 0.2, 0.7), (18, 0, 0))
    k.box('hairr', head, (-hs * 0.12, cy + hs * 0.35, hz + hs * 0.48), (hs * 0.5, hs * 0.2, hs * 0.14), (0, 0, 14))
    k.box('hairr', head, (hs * 0.26, cy + hs * 0.36, hz + hs * 0.48), (hs * 0.34, hs * 0.17, hs * 0.14), (0, 0, -16))
    k.box('moss', head, (0, cy + hs * 0.55, hz - hs * 0.55), (hs * 0.78, hs * 0.44, hs * 0.5), (-26, 0, 0))
    k.box('moss', head, (0, cy + hs * 0.46, hz - hs * 0.92), (hs * 0.46, hs * 0.34, hs * 0.5), (-46, 0, 0))
    k.box('moss', head, (0.1, cy + hs * 0.22, hz - hs * 1.14), (hs * 0.24, hs * 0.46, hs * 0.24), (-14, 0, 5))
    k.n += 4         # sardas antigas: agora ficam na bochecha
    trancas(k, body, 'hairr', 1.5, 20.6, -3.75, 7, 1.25, 1.05, 'leather', -0.06, -0.05)
    # Seca e atenta: olho verde estreito, sardas, sobrancelha ruiva reta e boca pequena.
    r = Rosto(k, head, cy, hs, hz, sobe=0.07, olho_x=0.205)
    r.olhos('skin', 'hairr', 'green', w=0.18, h=0.12, sob=(0.18, 0.038), cilio='dark')
    r.nariz('skin', 0.125, 0.12)
    r.boca_fina('skin', 'carne', 0.13)
    r.bloco('hairr', 0, 0.40, 0.92, 0.2, -0.1, 0.04)      # cabelo entre a franja e o capuz, onde sobrava testa
    for sx, dy in ((0.15, -0.012), (0.205, 0.012), (0.25, -0.014)):
        for s in (-1, 1):
            r.bloco('skinb', s * sx, r.ey - 0.096 + dy, 0.03, 0.026, 0.0, 0.062, em=('Cheek', s))
    for x, y in ((-0.02, -0.075), (0.03, -0.055)):
        r.bloco('skinb', x, r.ey + y, 0.028, 0.026, 0.0, 0.108)


def paladino(k):
    c = dict(HEROI, hip_y=12.8, ombro_y=21.0, pescoco_y=22.3, ombro_x=4.85, hip_x=1.85, tronco_w=7.2, tronco_d=4.6,
             perna_w=2.8, braco_w=2.35, cabeca=4.4, roupa='plate', peito='plate', cinto='leather', gola='steel', calca='iron',
             bota='plate', manga='iron', antebraco='plate', punho='brass', mao='plate', cabelo='hairb', maos=1.25,
             rosto=False, orelhas=False)
    pelvis, body, head = corpo(k, c)
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    f = hz + hs * 0.5
    wy, ey, sx = c['wy'], c['ey'], c['ombro_x']
    import math
    # Couraça com quilha central, gorjal, faulds articuladas e filetes de latão.
    k.box('plate', body, (0, 18.6, 0.35), (7.6, 4.6, 5.3))
    for s in (-1, 1):
        k.box('plate', body, (s * 1.75, 18.9, 2.85), (3.6, 4.4, 0.8), (-4, s * 14, 0))
        k.box('brass', body, (s * 3.55, 18.7, 2.5), (0.3, 4.6, 0.5), (0, s * 14, 0))
    k.box('steel', body, (0, 21.7, 0.2), (5.6, 1.0, 5.0))
    k.box('brass', body, (0, 22.2, 0.2), (5.2, 0.35, 4.7))
    for i in range(3):
        k.box('plate', body if i < 1 else pelvis, (0, 15.6 - 1.5 * i, 0.15), (7.1 + 0.35 * i, 1.35, 5.1 + 0.3 * i))
        k.box('brass', body if i < 1 else pelvis, (0, 14.98 - 1.5 * i, 0.15), (7.25 + 0.35 * i, 0.28, 5.25 + 0.3 * i))
    # Tabardo com o sol de latão em relevo, frente e costas, e barra em pontas.
    for zs in (1, -1):
        z = zs * 3.45
        k.box('navy', body, (0, 17.4, z), (4.4, 7.4, 0.4))
        for x in (-1.45, 0, 1.45):
            k.box('navy', pelvis, (x, 8.9 - 0.5 * (x == 0), zs * 3.55), (1.5, 8.6 + 1.0 * (x == 0), 0.45), (-zs * 4, 0, 0))
            k.box('brass', pelvis, (x, 4.7 - 0.9 * (x == 0), zs * 3.86), (1.5, 0.5, 0.5), (-zs * 4, 0, 0))
        for s in (-1, 1):
            k.box('brass', body, (s * 2.2, 17.4, z), (0.32, 7.4, 0.5))
        k.box('brass', body, (0, 18.0, z + zs * 0.25), (1.9, 1.9, 0.4))
        k.box('brass', body, (0, 18.0, z + zs * 0.22), (1.9, 1.9, 0.4), (0, 0, 45))
        k.box('glow', body, (0, 18.0, z + zs * 0.42), (0.9, 0.9, 0.3), (0, 0, 45))
        for i in range(8):
            a = math.tau * i / 8
            L = 1.1 if i % 2 else 1.5
            k.box('brass', body, (math.sin(a) * (1.35 + L / 2), 18.0 + math.cos(a) * (1.35 + L / 2), z + zs * 0.2), (0.42, L, 0.34), (0, 0, -math.degrees(a)))
    k.box('leather', body, (0, 13.6, 0.1), (7.4, 1.1, 5.7))
    k.box('brass', body, (0, 13.6, 3.7), (1.9, 1.6, 0.4))
    # Ombreiras grandes em quatro lâminas com quilha, cotoveleiras com asa, manoplas e grevas.
    for side, s in (('L', 1), ('R', -1)):
        S = 'Shoulder_' + side
        for i in range(4):
            r = -14 - 13 * i
            k.box('plate', S, (s * (sx + 0.15 + 0.62 * i), 22.5 - 0.95 * i, 0), (4.4 - 0.55 * i, 0.95, 5.6 - 0.35 * i), (0, 0, s * r))
            k.box('brass', S, (s * (sx + 1.1 + 0.72 * i), 22.0 - 1.15 * i, 0), (0.4, 0.5, 5.75 - 0.35 * i), (0, 0, s * r))
        k.box('steel', S, (s * (sx + 0.4), 23.3, 0), (3.2, 0.6, 0.7), (0, 0, s * -16))
        E = 'Elbow_' + side
        k.box('steel', E, (s * sx, ey, 0.1), (2.7, 1.6, 2.9))
        k.box('brass', E, (s * (sx + 1.35), ey, 0.1), (0.4, 2.2, 2.2), (45, 0, 0))
        k.box('plate', E, (s * sx, wy + 1.0, 0.05), (2.8, 1.9, 3.0))
        k.box('plate', E, (s * sx, wy + 2.2, 0.05), (2.5, 1.2, 2.7))
        x = s * c['hip_x']
        K = 'Knee_' + side
        k.box('plate', K, (x, c['ky'] + 0.2, 1.4), (2.7, 2.3, 1.4), (-4, 0, 0))
        k.box('brass', K, (x, c['ky'] + 0.2, 2.15), (1.1, 1.1, 0.35), (-4, 0, 45))
        k.box('plate', K, (x, 4.2, 1.35), (2.3, 3.8, 0.8))
        k.box('steel', K, (x, 4.2, 1.8), (0.55, 3.8, 0.4))
        k.box('plate', 'Hip_' + side, (x * 1.06, 9.6, 0.9), (3.0, 3.6, 2.2))
        for i in range(3):
            k.box('plate', 'Ankle_' + side, (x, 1.35 - 0.22 * i, 1.0 + 0.75 * i), (2.5 - 0.14 * i, 0.55, 0.95), (12, 0, 0))
    # Capa azul curta com barra de latão, presa por dois discos.
    capa(k, c, 'navy', 7.0, 11.6, 7, topo=21.6, barra='brass')
    for s in (-1, 1):
        k.box('brass', body, (s * 3.0, 21.7, 2.4), (1.3, 1.3, 0.5), (0, 0, 45))
    # Elmo fechado: calota em degraus, viseira em quilha com fendas, respiros, asas de latão e pluma cheia.
    # A frente é aberta e a viseira levanta no osso Visor (dobradiça na faixa de latão): na corrida fica fechada, e na vila
    # e nas falas mostra o rosto. O número dos blocos trocados continua contado.
    visor = k.joint('Visor', head, (0, cy + hs * 0.25, hz + hs * 0.36))
    k.n += 1         # casco inteiriço antigo: virou nuca, lados e testa, no fim
    k.box('plate', head, (0, cy + hs * 0.67, hz - 0.15), (hs * 0.92, hs * 0.18, hs * 0.96))
    k.box('steel', head, (0, cy + hs * 0.55, hz - 0.05), (hs * 0.2, hs * 0.56, hs * 1.26))
    for s in (-1, 1):
        k.box('plate', visor, (s * hs * 0.28, cy - hs * 0.16, f + hs * 0.13), (hs * 0.58, hs * 0.66, hs * 0.12), (0, s * 20, 0))
        k.box('dark', visor, (s * hs * 0.28, cy + hs * 0.03, f + hs * 0.17), (hs * 0.42, hs * 0.07, 0.3), (0, s * 20, 0))
        for i in range(4):
            k.box('dark', visor, (s * hs * (0.2 + 0.09 * (i % 2)), cy - hs * (0.14 + 0.09 * i), f + hs * 0.18), (hs * 0.05, hs * 0.05, 0.3), (0, s * 20, 0))
        k.box('brass', head, (s * hs * 0.6, cy + hs * 0.1, hz), (0.5, 1.5, 1.5), (45, 0, 0))
        for i in range(3):
            k.box('brass', head, (s * hs * (0.66 + 0.04 * i), cy + hs * (0.34 + 0.15 * i), hz - 0.4 - 0.75 * i), (0.35, 2.4 - 0.5 * i, 0.75), (-34 - 12 * i, 0, s * -8))
    k.box('brass', head, (0, cy + hs * 0.23, hz), (hs * 1.18, 0.4, hs * 1.2))
    k.box('brass', head, (0, cy - hs * 0.53, hz + 0.05), (hs * 1.16, 0.42, hs * 1.16))
    k.box('steel', visor, (0, cy - hs * 0.14, f + hs * 0.24), (0.45, hs * 0.68, 0.5))
    for i in range(8):
        a = i / 7
        k.box('red', head, (0.12 * (-1) ** i, cy + hs * (0.98 + 0.42 * math.sin(math.pi * min(1, a * 1.35))) - 2.6 * max(0, a - 0.55) ** 1.2 * 2, hz + 1.8 - 6.4 * a),
              (0.95 - 0.06 * i, 2.5 - 0.1 * i, 1.35), (34 - 96 * a, 0, 5 * (-1) ** i))
    k.box('plate', head, (0, cy + hs * 0.44, hz - 0.1), (hs * 1.12, hs * 0.46, hs * 1.14))
    k.box('plate', head, (0, cy - hs * 0.14, hz - hs * 0.34), (hs * 1.12, hs * 0.72, hs * 0.46))
    for s in (-1, 1):
        k.box('plate', head, (s * hs * 0.51, cy - hs * 0.14, hz + hs * 0.12), (hs * 0.1, hs * 0.72, hs * 0.86))
    # Veterano sereno: olho azul, sobrancelha grisalha cheia, bigode e barba curta aparada.
    r = Rosto(k, head, cy, hs, hz, sobe=0.045, olho_x=0.215)
    r.olhos('skin', 'hairg', 'blue', w=0.19, h=0.125, sob=(0.215, 0.05))
    r.nariz('skin', 0.15, 0.125)

    def bigode(s):
        r.bloco('hairg', s * 0.105, -0.258, 0.215, 0.07, -0.03, 0.115, (0, 0, s * -2), ('Mouth', s))
        r.bloco('hairg', s * 0.225, -0.268, 0.07, 0.085, -0.03, 0.10, (0, 0, s * 6), ('Mouth', s))
    r.boca('skin', 0.44, None, 0.14, bigode, fundo_queixo=-0.487)
    r.bloco('hairg', 0, -0.436, 0.50, 0.102, -0.1, 0.085, em='Jaw')     # curta: aberta, não passa por baixo do aro do elmo
    for s in (-1, 1):
        r.bloco('hairg', s * 0.40, -0.30, 0.13, 0.42, -0.25, 0.03)


def bardo(k):
    c = dict(HEROI, hip_x=1.72, roupa='red', peito='red', cinto='leather', gola='linen', calca='red', bota='leather',
             manga='linen', antebraco='mustard', punho='linen', cabelo='hairb', queixo=0.68)
    pelvis, body, head = sem_feicoes(k, corpo, c)
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    f = hz + hs * 0.48
    wy, sx = c['wy'], c['ombro_x']
    import math
    # Gibão listrado em gomos verticais, botões de latão e aba em pétalas alternadas.
    for i in range(7):
        a = i / 6 - 0.5
        m = 'mustard' if i % 2 else 'red'
        for zs in (1, -1):
            k.box(m, body, (a * 6.0, 17.3, zs * (2.35 - abs(a) * 0.7)), (0.95, 6.6, 0.55), (-zs * 3, 0, a * 5))
    for i in range(5):
        k.box('brass', body, (0, 20.0 - 1.35 * i, 2.75), (0.5, 0.5, 0.35), (0, 0, 45))
    for i in range(10):
        a = math.tau * (i + 0.5) / 10
        k.box('mustard' if i % 2 else 'red', pelvis, (math.sin(a) * 3.3, 11.6 - 0.35 * (i % 2), math.cos(a) * 2.35), (1.95, 3.0, 0.6), (-12, math.degrees(a), 0))
        k.box('linen', pelvis, (math.sin(a) * 3.62, 10.2 - 0.35 * (i % 2), math.cos(a) * 2.62), (1.7, 0.36, 0.62), (-12, math.degrees(a), 0))
    # Rufo de linho em leque.
    for i in range(12):
        a = math.tau * i / 12
        k.box('linen', body, (math.sin(a) * 2.35, 21.9 + 0.22 * (i % 2), 0.2 + math.cos(a) * 2.2), (1.05, 0.62, 1.8), (-14 + 12 * (i % 2), math.degrees(a), 0))
    # Mangas bufantes fendidas e calção bufante com meias de cores trocadas.
    for side, s in (('L', 1), ('R', -1)):
        S = 'Shoulder_' + side
        k.box('mustard', S, (s * (sx + 0.15), 19.7, 0), (3.3, 3.4, 3.5))
        for d in (-1, 0, 1):
            k.box('red', S, (s * (sx + 0.2), 19.7, d * 1.2), (3.55, 3.0, 0.5))
        k.box('linen', S, (s * sx, 17.8, 0), (2.7, 0.7, 2.9))
        k.box('linen', 'Elbow_' + side, (s * sx, wy + 0.4, 0.1), (2.7, 0.8, 2.9), (0, 0, 6))
        x = s * c['hip_x']
        k.box('red', 'Hip_' + side, (x * 1.12, 9.7, 0), (3.5, 4.0, 3.9))
        for d in (-1, 0, 1):
            k.box('mustard', 'Hip_' + side, (x * 1.12 + d * 1.15, 9.7, 0), (0.55, 3.8, 4.15))
        k.box('brass', 'Hip_' + side, (x, 7.6, 0), (2.9, 0.5, 3.1))
        k.box('linen' if s > 0 else 'mustard', 'Knee_' + side, (x, 6.2, 0), (2.35, 1.9, 2.6))
        for i in range(3):
            k.box('leather', 'Ankle_' + side, (x, 0.75 + 0.42 * i, 3.0 + 0.62 * i), (1.5 - 0.35 * i, 0.95 - 0.12 * i, 1.1), (-22 - 20 * i, 0, 0))
        k.box('brass', 'Ankle_' + side, (x, 2.25, 4.75), (0.6, 0.6, 0.6), (30, 30, 0))
    # Capa curta de retalhos costurados sobre um ombro.
    cape, hem = capa(k, c, 'blue', 6.6, 11.0, 7, rasgo=0.35, barra='mustard')
    cores = ['red', 'mustard', 'moss', 'purple', 'linen', 'ochre']
    for i in range(12):
        x, y = -2.5 + 1.65 * (i % 4), 19.8 - 1.9 * (i // 4)
        k.box(cores[(i * 5 + i // 4) % 6], cape, (x + 0.25 * (i // 4 % 2), y, -3.25 - 0.1 * (i % 2)), (1.55, 1.75, 0.35), (3, 0, 5 * (-1) ** i))
        k.box('linen', cape, (x + 0.8, y, -3.42), (0.6, 0.14, 0.16), (3, 0, 0))
    # Bolsa de moedas, flauta e rolo de partituras no cinto.
    k.box('leather', pelvis, (-3.6, 11.2, 1.0), (1.9, 2.1, 1.9), (0, 20, -6))
    k.box('leather', pelvis, (-3.5, 12.5, 1.0), (1.1, 0.8, 1.1), (0, 20, -6))
    k.box('brass', pelvis, (-3.9, 11.4, 2.0), (0.6, 0.6, 0.3))
    k.box('wood', pelvis, (3.7, 11.0, 0.8), (0.55, 4.8, 0.55), (0, 0, 14))
    k.box('linen', pelvis, (3.5, 12.0, -1.2), (1.1, 4.0, 1.1), (0, 0, 18))
    k.box('red', pelvis, (3.5, 12.0, -1.2), (1.2, 0.45, 1.2), (0, 0, 18))
    # Cabelo ondulado, bigode de pontas viradas e cavanhaque.
    cabelo(k, head, c, 'hairb', nuca=0.9)
    for i in range(4):
        k.box('hairb', head, ((i - 1.5) * 1.05, cy - hs * 0.42, hz - hs * 0.5), (1.1, 1.7, 0.9), (10 * (-1) ** i, 0, 8 * (-1) ** i))
    k.n += 5         # bigode e cavanhaque antigos: agora mexem com a boca
    k.box('brass', head, (hs * 0.55, cy - hs * 0.13, hz), (0.4, 0.7, 0.4))
    # Chapéu de aba larga dobrada de um lado, fita e pena gigante com barbas.
    for i in range(12):
        a = math.tau * i / 12
        sobe = 1.5 * max(0, math.sin(a)) ** 2
        k.box('red', head, (math.sin(a) * hs * 0.9, cy + hs * 0.46 + sobe * 0.5, hz + math.cos(a) * hs * 0.9), (hs * 0.6, 0.5, hs * 0.72), (4 - sobe * 22, math.degrees(a), 0))
        k.box('mustard', head, (math.sin(a) * hs * (1.24 - sobe * 0.09), cy + hs * 0.44 + sobe * 0.98, hz + math.cos(a) * hs * 1.24), (hs * 0.68, 0.42, 0.42), (4 - sobe * 22, math.degrees(a), 0))
    k.box('red', head, (0, cy + hs * 0.5, hz), (hs * 1.35, 0.6, hs * 1.35))
    k.box('red', head, (0, cy + hs * 0.76, hz - 0.1), (hs * 1.08, hs * 0.46, hs * 1.06), (-4, 0, 5))
    k.box('red', head, (0.1, cy + hs * 1.0, hz - 0.2), (hs * 0.86, hs * 0.2, hs * 0.84), (-4, 0, 5))
    k.box('mustard', head, (0, cy + hs * 0.62, hz - 0.05), (hs * 1.14, hs * 0.16, hs * 1.12), (-4, 0, 5))
    k.box('brass', head, (-hs * 0.56, cy + hs * 0.66, hz + 0.3), (0.5, 1.3, 1.3), (0, 0, 5))
    px, py, pz = -hs * 0.6, cy + hs * 0.7, hz - 0.1
    for i in range(10):
        a = i / 9
        ang = 8 - 84 * a ** 1.25
        L = 1.35
        py += L * math.cos(math.radians(ang)); pz += L * math.sin(math.radians(ang)); px -= 0.05
        larg = 2.9 * math.sin(math.pi * min(0.97, 0.18 + 0.8 * a))
        k.box('osso', head, (px, py, pz), (0.34, L * 1.1, 0.34), (ang, 0, 6))
        for s in (-1, 1):
            k.box('pena' if (i + (s > 0)) % 4 else 'mustard', head, (px + s * larg * 0.3, py + 0.1, pz), (larg * 0.6, L * 0.92, 0.22), (ang, 0, 6 + s * -20))
    # Falastrão simpático: olho castanho grande, nariz redondo, bigode de pontas viradas e cavanhaque no queixo.
    r = Rosto(k, head, cy, hs, hz, sobe=0.075, olho_x=0.225)
    r.olhos('skin', 'hairb', 'leather', w=0.20, h=0.135, sob=(0.215, 0.05))
    r.nariz('skin', 0.17, 0.15)

    def bigode(s):
        r.bloco('hairb', s * 0.105, -0.262, 0.21, 0.062, -0.03, 0.125, (0, 0, s * -7), ('Mouth', s))
        r.bloco('hairb', s * 0.225, -0.262, 0.075, 0.062, -0.03, 0.115, (0, 0, s * 18), ('Mouth', s))
        r.bloco('hairb', s * 0.262, -0.222, 0.05, 0.085, -0.03, 0.105, (0, 0, s * -10), ('Mouth', s))
    r.boca('skin', 0.44, None, 0.15, bigode)
    r.bloco('hairb', 0, -0.385, 0.075, 0.05, 0.0, 0.085, em='Jaw')
    r.bloco('hairb', 0, -0.505, 0.15, 0.17, -0.05, 0.10, (-6, 0, 0), 'Jaw')


# Distância, em cabeças, da frente do rosto ao pivô do queixo e ao das outras peças.
ROSTO_QUEIXO, ROSTO_PIVO = 2.0, 0.8


def rosto_guerreiro(k, head, cy, hs, hz):
    """Rosto do Guerreiro. No zero ele é neutro: sobrancelha reta, olho aberto, boca fechada. Medidas em fração da cabeça.
    Só há peças e ossos aqui; as expressões são do jogo (godot/dados/rosto/guerreiro.tres e scripts/rosto_heroi.gd).
    Ossos: Jaw (lábio e barba de baixo), Brow (sobrancelha), Lid (pálpebra), Eye (pupila), Cheek (bochecha) e Mouth (canto da boca
    e bigode), com _L e _R. Só giram, porque o combate do jogo copia só o giro dos clipes. O pivô fica atrás
    da cabeça: girar em X sobe e desce a peça; em Z, inclina."""
    f = hz + hs * 0.47     # frente da pele
    osso = {'Jaw': k.joint('Jaw', head, (0, cy - hs * 0.45, f - hs * ROSTO_QUEIXO))}
    for nome, x, y in (('Brow', 0.25, 0.05), ('Lid', 0.25, -0.055), ('Eye', 0.25, -0.055), ('Mouth', 0.075, -0.32), ('Cheek', 0.28, -0.15)):
        for lado, s in (('L', 1), ('R', -1)):
            osso[nome, s] = k.joint(nome + '_' + lado, head, (s * hs * x, cy + hs * y, f - hs * ROSTO_PIVO))

    def bloco(mat, x, y, w, h, fundo, frente, rot=(0, 0, 0), em=None):
        k.box(mat, osso[em] if em else head, (hs * x, cy + hs * y, f + hs * (fundo + frente) / 2), (hs * w, hs * h, hs * (frente - fundo)), rot)

    for s in (-1, 1):
        bloco('pena', s * 0.25, -0.055, 0.22, 0.12, -0.04, 0.024)
        bloco('eye', s * 0.235, -0.057, 0.10, 0.112, -0.03, 0.036, em=('Eye', s))
        bloco('skin', s * 0.25, 0.063, 0.25, 0.13, -0.05, 0.068, em=('Lid', s))
        bloco('hairr', s * 0.25, 0.05, 0.225, 0.048, -0.03, 0.095, em=('Brow', s))
        bloco('skin', s * 0.28, -0.15, 0.32, 0.07, -0.06, 0.063, em=('Cheek', s))
    # Boca: pele em volta, vão escuro e dentes de cima. O lábio de baixo sobe com o queixo e tapa o vão quando ela fecha.
    bloco('skin', 0, -0.45, 0.68, 0.63, -0.08, 0.04)
    bloco('dark', 0, -0.44, 0.26, 0.25, -0.048, 0.05)
    bloco('pena', 0, -0.342, 0.20, 0.036, -0.036, 0.058)
    bloco('skin', 0, -0.385, 0.36, 0.115, -0.06, 0.075, em='Jaw')
    bloco('dark', 0, -0.322, 0.17, 0.024, -0.03, 0.085)
    for s in (-1, 1):
        bloco('dark', s * 0.12, -0.322, 0.10, 0.0242, -0.032, 0.087, em=('Mouth', s))
        bloco('hairr', s * 0.125, -0.257, 0.25, 0.072, -0.06, 0.15, (0, 0, s * -3), ('Mouth', s))
    # Barba: laterais na cabeça; mechas de baixo no queixo, mais salientes, por cima da gola de pele.
    for s in (-1, 1):
        bloco('hairr', s * 0.405, -0.40, 0.165, 0.42, -0.3, 0.13)
        bloco('hairr', s * 0.335, -0.51, 0.22, 0.23, -0.3, 0.30, em='Jaw')
    for x, y, w, h, frente in ((-0.165, -0.535, 0.18, 0.25, 0.35), (0.0, -0.555, 0.19, 0.27, 0.38), (0.165, -0.54, 0.18, 0.26, 0.36)):
        bloco('hairr', x, y, w, h, -0.3, frente, em='Jaw')


def guerreiro(k):
    c = dict(HEROI, hip_x=1.85, ombro_y=21.4, pescoco_y=22.4, ombro_x=5.3, tronco_w=7.6, tronco_d=4.7, perna_w=2.75, braco_w=2.6, cabeca=4.5,
             roupa='leather', peito='steel', cinto='leather', gola='pele', calca='leather', bota='dark', manga='iron',
             antebraco='skin', punho='leather', cabelo='hairr', queixo=0.86, maos=1.2)
    # As feições do corpo-base saem e o rosto próprio entra no fim. O número de cada bloco tirado continua
    # contado: a pintura e a troca de elmo do jogo (modelo_heroi.gd) dependem da numeração dos outros.
    def sem_rosto(mat, grupo, centro, *resto):
        if grupo == 'Head' and centro[2] > 0.25 + c['cabeca'] * 0.3:
            k.n += 1
        else:
            Kit.box(k, mat, grupo, centro, *resto)
    k.box = sem_rosto
    pelvis, body, head = corpo(k, c)
    del k.box
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    f = hz + hs * 0.48
    wy, ey, sx = c['wy'], c['ey'], c['ombro_x']
    import math
    # Triângulo invertido: peitoral de placas amassado, com quilha, rebites e remendo; cintura estreita.
    for s in (-1, 1):
        k.box('steel', body, (s * 1.95, 19.4, 2.65), (3.9, 3.9, 0.9), (-6, s * 10, 0))
        k.box('iron', body, (s * 1.7, 16.9, 2.35), (3.2, 1.5, 0.8), (4, s * 8, s * 5))
        rebites(k, body, [(s * 3.5, y, 2.75) for y in (18.2, 19.6, 21.0)], 'brass', 0.45)
    k.box('steel', body, (0, 19.0, 3.05), (0.6, 4.6, 0.6), (-4, 0, 0))
    k.box('iron', body, (2.1, 19.6, 3.2), (1.7, 1.5, 0.35), (-6, 10, 12))
    k.box('steel', body, (0, 19.2, -2.45), (6.6, 4.4, 0.7))
    # Pele de lobo nos ombros, em tufos.
    for i in range(11):
        a = math.tau * (i + 0.5) / 11
        k.box('pele', body, (math.sin(a) * 4.0, 22.1 + 0.3 * (i % 2), math.cos(a) * 2.7 - 0.2), (2.4, 1.5, 2.0), (-24, math.degrees(a), 0))
        k.box('cerda', body, (math.sin(a) * 4.7, 21.2 - 0.3 * (i % 2), math.cos(a) * 3.3 - 0.2), (1.5, 1.9, 0.8), (-20, math.degrees(a), 0))
    # Cinturão largo com caveira, saiote de couro com tachas sobre pano.
    k.box('leather', body, (0, 13.9, 0), (6.9, 1.9, 4.9))
    k.box('brass', body, (0, 13.9, 2.6), (2.2, 2.0, 0.5))
    k.box('osso', body, (0, 14.0, 2.95), (1.2, 1.2, 0.4))
    for s in (-1, 1):
        k.box('dark', body, (s * 0.28, 14.1, 3.2), (0.3, 0.34, 0.15))
    for i in range(10):
        a = math.tau * (i + 0.5) / 10
        x, z, L = math.sin(a) * 3.35, math.cos(a) * 2.5, 5.2 - 0.6 * (i % 2)
        k.box('leather', pelvis, (x * 1.04, 12.9 - L / 2, z * 1.04), (1.9, L, 0.6), (-8, math.degrees(a), 0))
        for j in range(3):
            k.box('brass', pelvis, (x * (1.1 + 0.05 * j), 11.6 - 1.35 * j, z * (1.13 + 0.05 * j)), (0.42, 0.42, 0.42), (-8, math.degrees(a), 0))
    tiras(k, pelvis, 12.6, 6.6, 3.0, 2.9, 'red', 3, giro=-6)
    # Ombreiras enormes em lâminas com chifre; cota de malha nos braços; braçadeiras.
    for side, s in (('L', 1), ('R', -1)):
        S, E, K = 'Shoulder_' + side, 'Elbow_' + side, 'Knee_' + side
        for i in range(3):
            r = -12 - 14 * i
            k.box('steel', S, (s * (sx + 0.1 + 0.75 * i), 22.9 - 1.25 * i, 0), (4.9 - 0.7 * i, 1.25, 5.9 - 0.4 * i), (0, 0, s * r))
            k.box('iron', S, (s * (sx + 1.25 + 0.85 * i), 22.35 - 1.5 * i, 0), (0.6, 0.6, 6.0 - 0.4 * i), (0, 0, s * r))
            rebites(k, S, [(s * (sx + 0.9 + 0.8 * i), 23.2 - 1.55 * i, d) for d in (-1.9, 1.9)], 'brass', 0.5, (0, 0, s * r))
        for j, (dx, dy, t, L, r) in enumerate(((1.0, 24.1, 1.1, 1.6, -40), (1.9, 25.1, 0.8, 1.6, -24), (2.35, 26.4, 0.45, 1.5, -6))):
            k.box('osso', S, (s * (sx + dx), dy, 0), (t, L, t), (0, 0, s * r))
        for i in range(4):
            k.box('iron', S, (s * sx, 19.6 - 0.75 * i, 0), (3.0 - 0.08 * i, 0.5, 3.3 - 0.08 * i))
        k.box('leather', E, (s * sx, wy + 1.9, 0.05), (2.7, 3.0, 2.9))
        for y in (1.0, 2.7):
            k.box('iron', E, (s * sx, wy + y, 0.05), (2.9, 0.55, 3.1))
        k.box('pele', E, (s * sx, wy + 3.6, 0.05), (2.9, 0.8, 3.1))
        x = s * c['hip_x']
        k.box('pele', K, (x, 6.3, 0), (3.1, 1.3, 3.4))
        k.box('cerda', K, (x, 5.5, 0), (2.9, 0.7, 3.2))
        k.box('iron', K, (x, c['ky'] + 0.7, 1.55), (2.6, 2.2, 1.0), (-5, 0, 0))
        k.box('iron', K, (x, 3.7, 1.45), (2.2, 2.9, 0.6))
        k.box('iron', 'Ankle_' + side, (x, 1.1, 2.7), (2.5, 1.3, 1.6), (8, 0, 0))
    # Capa curta e rasgada cor de estandarte, com um buraco de batalha e símbolo gasto.
    cape, hem = capa(k, c, 'red', 7.6, 12.6, 8, topo=21.4, rasgo=1.0)
    k.box('burnt', hem, (1.6, 12.0, -4.05), (1.0, 1.3, 0.4), (5, 0, 14))
    for r in (45, -45):
        k.box('mustard', cape, (0, 18.2, -3.4), (0.6, 4.4, 0.3), (3, 0, r))
    # Elmo com chifres em quatro segmentos, guarda-nariz, bochecheiras e barba ruiva trançada.
    k.box('steel', head, (0, cy + hs * 0.34, hz - 0.1), (hs * 1.14, hs * 0.44, hs * 1.14))
    k.box('steel', head, (0, cy + hs * 0.6, hz - 0.15), (hs * 0.92, hs * 0.2, hs * 0.94))
    k.box('steel', head, (0, cy + hs * 0.73, hz - 0.2), (hs * 0.56, hs * 0.14, hs * 0.58))
    k.box('brass', head, (0, cy + hs * 0.19, hz), (hs * 1.22, 0.65, hs * 1.22))
    k.box('iron', head, (0, cy + hs * 0.5, hz - 0.1), (0.75, hs * 0.56, hs * 1.22))
    k.box('iron', head, (hs * 0.0, cy + hs * 0.5, hz - 0.1), (hs * 1.2, hs * 0.5, 0.75))
    k.box('brass', head, (0, cy + hs * 0.03, f + hs * 0.15), (0.75, hs * 0.44, 0.5), (-5, 0, 0))
    k.box('steel', head, (0, cy - hs * 0.1, hz - hs * 0.55), (hs * 1.06, hs * 0.5, 0.55), (10, 0, 0))
    for s in (-1, 1):
        k.box('steel', head, (s * hs * 0.54, cy - hs * 0.14, hz + 0.35), (0.5, hs * 0.62, hs * 0.56), (0, 0, s * -4))
        k.box('brass', head, (s * hs * 0.6, cy + hs * 0.34, hz), (0.8, 1.6, 1.6))
        for x, y, t, L, r in ((0.72, 0.38, 1.3, 1.7, -78), (0.98, 0.52, 1.1, 1.7, -46), (1.14, 0.84, 0.85, 1.8, -14), (1.12, 1.2, 0.5, 1.6, 12)):
            k.box('osso', head, (s * hs * x, cy + hs * y, hz), (t, L, t), (0, 0, s * r))
        k.n += 2     # bigode e lateral antigos: a barba fica em rosto_guerreiro
    k.n += 2         # queixo antigo
    for s in (-1, 1):
        trancas(k, head, 'hairr', s * hs * 0.17, cy - hs * 0.98, f + 0.25, 2, 0.75, 0.75, 'brass', 0.05)
    trancas(k, body, 'hairr', 0, 21.6, -4.1, 7, 1.5, 1.1, 'brass', -0.05)
    rosto_guerreiro(k, head, cy, hs, hz)


VARIANTES = dict(maga=maga, patrulheira=patrulheira, paladino=paladino, bardo=bardo, guerreiro=guerreiro)


def build(asset: str):
    k = Kit(asset)
    VARIANTES[asset.replace('char_heroi_', '')[:-3]](k)
    return k.b
