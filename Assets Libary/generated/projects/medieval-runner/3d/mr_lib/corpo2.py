"""Corpo-base v2 (22/12/2026), sem teto de triângulos. Mesmas juntas, pivôs e assinatura de
aldeoes.corpo, então ciclos e itens presos no punho continuam valendo; o que muda é o volume:
tronco em camadas que afinam na cintura, membros que afinam, joelho, panturrilha, bota com bico e
salto, mão com dedos fechados e polegar, cabeça com testa, maçãs, queixo, nariz e orelhas.

Opções de `c` além das antigas: pele (material), barriga (0 a 1), corcunda (avança a cabeça e o
peito), queixo (largura), maos (escala), pes (escala), rosto (False não desenha feições),
orelhas (False tira), descalco (pé com dedos em vez de bota).
"""
from __future__ import annotations


def corpo(k, c):
    hy, sy, ny = c['hip_y'], c['ombro_y'], c['pescoco_y']
    hx, sx = c['hip_x'], c['ombro_x']
    tw, td = c['tronco_w'], c['tronco_d']
    lw, aw = c['perna_w'], c['braco_w']
    hs = c['cabeca']
    pele = c.get('pele', 'skin')
    barriga, corc = c.get('barriga', 0.0), c.get('corcunda', 0.0)
    mao, pe = c.get('maos', 1.0), c.get('pes', 1.0)
    ky, ay = hy * 0.52, max(1.6, hy * 0.15)
    ey = sy - (sy - hy) * 0.62
    wy = ey - (sy - hy) * 0.52
    H = sy - hy
    pelvis = k.joint('Pelvis', 'root', (0, hy, 0))
    body = k.joint('Body', pelvis, (0, hy, 0))
    head = k.joint('Head', body, (0, ny, 0.2 + corc))
    # ---- tronco: quadril, cintura, costelas e peito
    k.box(c['calca'], pelvis, (0, hy - 0.1 * H, 0), (tw * 0.84, H * 0.30, td * 0.9))
    k.box(c['roupa'], body, (0, hy + H * 0.13, 0), (tw * 0.89, H * 0.24, td * 0.95))
    k.box(c['roupa'], body, (0, hy + H * 0.33, barriga * 0.35), (tw * (0.80 + 0.2 * barriga), H * 0.26, td * (0.86 + 0.32 * barriga)))
    if barriga:
        k.box(c['roupa'], body, (0, hy + H * 0.26, td * 0.36), (tw * 0.62, H * 0.32, td * 0.55 * barriga))
    k.box(c['peito'], body, (0, hy + H * 0.55, corc * 0.35), (tw * 0.92, H * 0.28, td * 0.99))
    k.box(c['peito'], body, (0, hy + H * 0.79, corc * 0.6), (tw * 1.02, H * 0.32, td * 1.06), (corc * 5, 0, 0))
    for s in (-1, 1):
        k.box(c['peito'], body, (s * tw * 0.23, hy + H * 0.76, corc * 0.6 + td * 0.5), (tw * 0.42, H * 0.24, td * 0.16), (-6, s * 5, 0))
    k.box(c['peito'], body, (0, sy + H * 0.0, corc * 0.6 - td * 0.05), (tw * 0.74, H * 0.17, td * 0.82), (corc * 6, 0, 0))
    if corc:
        k.box(c['peito'], body, (0, sy - H * 0.06, -td * 0.36), (tw * 0.7, H * 0.34, td * 0.5), (14, 0, 0))
    # cinto com fivela, passadores e ponta solta
    k.box(c['cinto'], body, (0, hy + H * 0.055, 0), (tw * 0.95, 1.0, td * 1.03))
    k.box('brass', body, (0, hy + H * 0.055, td * 0.53), (1.35, 1.15, 0.26))
    k.box(c['cinto'], body, (0, hy + H * 0.055, td * 0.555), (0.6, 0.5, 0.24))
    k.box(c['cinto'], body, (1.15, hy - H * 0.03, td * 0.51), (0.55, 1.9, 0.2), (0, 0, 9))
    for x in (-0.33, 0.33):
        k.box(c['calca'], body, (tw * x, hy + H * 0.055, td * 0.51), (0.38, 1.4, 0.24))
    # ---- pescoço e gola
    k.box(c['gola'], body, (0, ny - 0.45, corc * 0.8), (hs * 0.72, 0.95, hs * 0.7), (corc * 8, 0, 0))
    k.box(pele, head, (0, ny + 0.35, 0.1 + corc), (hs * 0.44, 1.7, hs * 0.44), (corc * 8, 0, 0))
    # ---- cabeça
    cy = ny + 0.9 + hs * 0.52
    hz = 0.25 + corc
    c['_cy'], c['_hz'] = cy, hz
    q = c.get('queixo', 0.74)
    k.box(pele, head, (0, cy + hs * 0.13, hz), (hs * 0.96, hs * 0.76, hs * 0.94))
    k.box(pele, head, (0, cy - hs * 0.16, hz + hs * 0.03), (hs * 0.88, hs * 0.42, hs * 0.86))
    k.box(pele, head, (0, cy - hs * 0.38, hz + hs * 0.08), (hs * q, hs * 0.26, hs * 0.74))
    if c.get('rosto', True):
        f = hz + hs * 0.47
        k.box(pele, head, (0, cy - hs * 0.42, f - hs * 0.04), (hs * 0.34, hs * 0.18, hs * 0.14))
        k.box(pele, head, (0, cy + hs * 0.0, f + hs * 0.05), (hs * 0.13, hs * 0.26, hs * 0.13), (-10, 0, 0))
        k.box(pele, head, (0, cy - hs * 0.1, f + hs * 0.07), (hs * 0.21, hs * 0.11, hs * 0.16))
        k.box('skinb' if pele == 'skin' else 'dark', head, (0, cy - hs * 0.27, f - hs * 0.015), (hs * 0.32, hs * 0.045, hs * 0.05))
        for s in (-1, 1):
            k.box('eye', head, (s * hs * 0.21, cy + hs * 0.055, f + 0.02), (hs * 0.13, hs * 0.12, hs * 0.05))
            k.box(c['cabelo'], head, (s * hs * 0.22, cy + hs * 0.19, f + hs * 0.025), (hs * 0.27, hs * 0.08, hs * 0.09), (0, 0, s * -6))
            k.box(pele, head, (s * hs * 0.31, cy - hs * 0.1, f - hs * 0.03), (hs * 0.22, hs * 0.16, hs * 0.1))
    if c.get('orelhas', True):
        for s in (-1, 1):
            k.box(pele, head, (s * hs * 0.5, cy + hs * 0.0, hz - hs * 0.02), (hs * 0.1, hs * 0.26, hs * 0.18), (0, s * 14, 0))
    # ---- pernas e braços
    for side, s in (('L', 1), ('R', -1)):
        x = s * hx
        hip = k.joint('Hip_' + side, pelvis, (x, hy, 0))
        knee = k.joint('Knee_' + side, hip, (x, ky, 0))
        ankle = k.joint('Ankle_' + side, knee, (x, ay, 0))
        L1, L2 = hy - ky, ky - ay
        k.box(c['calca'], hip, (x * 1.03, hy - L1 * 0.27, 0), (lw * 1.1, L1 * 0.66, lw * 1.24))
        k.box(c['calca'], hip, (x, ky + L1 * 0.2, 0.05), (lw * 0.93, L1 * 0.56, lw * 1.05))
        k.box(c['calca'], knee, (x, ky + 0.1, lw * 0.16), (lw * 0.88, L1 * 0.34, lw * 0.98))
        k.box(c['calca'], knee, (x, ky - L2 * 0.22, -lw * 0.04), (lw * 0.84, L2 * 0.42, lw * 0.98))
        if c.get('descalco'):
            k.box(pele, knee, (x, ay + L2 * 0.34, -lw * 0.05), (lw * 0.74, L2 * 0.72, lw * 0.82))
            k.box(pele, ankle, (x, ay * 0.5, lw * 0.14), (lw * 0.94 * pe, ay * 0.98, lw * 1.3 * pe))
            for d in (-1, 0, 1):
                k.box(pele, ankle, (x + d * lw * 0.32 * pe, ay * 0.26, lw * (0.95 - 0.06 * abs(d)) * pe), (lw * 0.29 * pe, ay * 0.5, lw * 0.6 * pe), (0, d * 9, 0))
                k.box('osso', ankle, (x + d * lw * 0.36 * pe, ay * 0.2, lw * (1.27 - 0.08 * abs(d)) * pe), (lw * 0.14, ay * 0.24, lw * 0.24), (0, d * 9, 0))
        else:
            k.box(c['bota'], knee, (x, ay + L2 * 0.33, -0.02), (lw * 0.94, L2 * 0.7, lw * 1.04))
            k.box(c['bota'], knee, (x, ay + L2 * 0.69, 0.0), (lw * 1.09, L2 * 0.13, lw * 1.19))
            k.box('dark', knee, (x, ay + L2 * 0.2, 0.02), (lw * 1.0, L2 * 0.08, lw * 1.1))
            k.box(c['bota'], ankle, (x, ay * 0.62, lw * 0.05), (lw * 0.98 * pe, ay * 1.0, lw * 1.16 * pe))
            k.box(c['bota'], ankle, (x, ay * 0.45, lw * 0.72 * pe), (lw * 0.92 * pe, ay * 0.66, lw * 0.76 * pe), (7, 0, 0))
            k.box('dark', ankle, (x, 0.17, lw * 0.36 * pe), (lw * 1.03 * pe, 0.34, lw * 1.52 * pe))
            k.box('dark', ankle, (x, 0.32, -lw * 0.34 * pe), (lw * 0.945 * pe, 0.62, lw * 0.44 * pe))
        x = s * sx
        sh = k.joint('Shoulder_' + side, body, (x, sy, 0))
        el = k.joint('Elbow_' + side, sh, (x, ey, 0))
        wr = k.joint('Wrist_' + side, el, (x, wy, 0))
        A1, A2 = sy - ey, ey - wy
        k.box(c['manga'], sh, (x - s * 0.12, sy - 0.15, 0), (aw * 1.26, A1 * 0.42, aw * 1.34), (0, 0, s * -8))
        k.box(c['manga'], sh, (x, sy - A1 * 0.42, 0), (aw * 1.06, A1 * 0.62, aw * 1.16))
        k.box(c['manga'], sh, (x, ey + A1 * 0.12, 0), (aw * 0.88, A1 * 0.46, aw * 0.98))
        k.box(c['antebraco'], el, (x, ey - A2 * 0.24, 0.03), (aw * 0.98, A2 * 0.58, aw * 1.07))
        k.box(c['antebraco'], el, (x, ey - A2 * 0.66, 0.03), (aw * 0.8, A2 * 0.6, aw * 0.9))
        k.box(c.get('punho', c['antebraco']), el, (x, wy + A2 * 0.13, 0.03), (aw * 0.95, A2 * 0.18, aw * 1.03))
        # mão fechada: palma, dedos dobrados para a frente e polegar por dentro
        m = aw * mao
        luva = c.get('mao', pele)
        k.box(luva, wr, (x, wy - m * 0.27, 0.05), (m * 0.74, m * 0.66, m * 0.9))
        k.box(luva, wr, (x, wy - m * 0.66, m * 0.12), (m * 0.68, m * 0.36, m * 0.84))
        for d in (-1, 0, 1):
            k.box(luva, wr, (x - s * m * 0.05, wy - m * 0.56, m * (0.12 + 0.29 * d)), (m * 0.84, m * 0.34, m * 0.25))
        k.box(luva, wr, (x - s * m * 0.4, wy - m * 0.34, m * 0.42), (m * 0.3, m * 0.56, m * 0.32), (-20, 0, s * 10))
    c.update(ky=ky, ay=ay, ey=ey, wy=wy)
    return pelvis, body, head


def pano(k, grupo, topo, base, w, d, mat, gomos=5, frente=True, tras=True, lados=True, abre=0.12, barra=None):
    """Saia ou manto em gomos verticais: cada gomo tem profundidade própria e barra irregular,
    então a peça parece tecido caindo e não uma pilha de caixas."""
    h = topo - base
    for lado, liga in ((1, frente), (-1, tras)):
        if not liga:
            continue
        for i in range(gomos):
            u = (i + 0.5) / gomos - 0.5
            sobe = 0.35 * ((i * 5 + (lado > 0)) % 3)
            k.box(mat, grupo, (u * w * (1 + abre * 0.5), topo - (h - sobe) * 0.5, lado * (d * 0.5 + 0.16 * (i % 2) + abre * h * 0.24)),
                  (w / gomos * (1.05 + abre * 0.6), h - sobe, 0.75), (-lado * abre * 34, 0, u * abre * 40))
            if barra:
                k.box(barra, grupo, (u * w * (1 + abre * 1.25), base + sobe + 0.5, lado * (d * 0.5 + 0.16 * (i % 2) + abre * h * 0.52 + 0.08)),
                      (w / gomos * (1.08 + abre * 0.6), 0.95, 0.86), (-lado * abre * 34, 0, u * abre * 40))
    if lados:
        n = max(2, int(gomos * d / w + 0.5))
        for s in (-1, 1):
            for i in range(n):
                u = (i + 0.5) / n - 0.5
                sobe = 0.4 * ((i + (s > 0)) % 2)
                k.box(mat, grupo, (s * (w * 0.5 + abre * h * 0.22), topo - (h - sobe) * 0.5, u * d * 1.1), (0.72, h - sobe, d / n * 1.22),
                      (u * -abre * 30, 0, s * abre * 34))


def tiras(k, grupo, y, compr, w, z, mat, n=5, ponta=None, giro=0):
    """Franja de tiras (saia de couro, pano rasgado), com comprimentos alternados."""
    for i in range(n):
        u = (i + 0.5) / n - 0.5
        L = compr * (1 - 0.16 * ((i * 7) % 3))
        k.box(mat, grupo, (u * w, y - L / 2, z), (w / n * 0.86, L, 0.45), (giro, 0, u * -8))
        if ponta:
            k.box(ponta, grupo, (u * w, y - L + 0.35, z + (0.1 if z > 0 else -0.1)), (w / n * 0.5, 0.5, 0.5), (giro, 0, u * -8))


def rebites(k, grupo, pontos, mat='brass', t=0.45, rot=(0, 0, 0)):
    for p in pontos:
        k.box(mat, grupo, p, (t, t, t), rot)
