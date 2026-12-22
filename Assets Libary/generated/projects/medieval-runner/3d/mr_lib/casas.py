"""Casas de enchimento da Vila do Portão (direção v3, 21/12/2026).

Quatro variantes sobre as peças da Taverna (mr_lib/casas_base.py), para preencher a praça
atrás do ferreiro, das casas e do Salão das Guildas. Frente em +Z, chão em Y = 0.

- env_vila_casa_vila_01: sobrado todo em enxaimel, balanço na frente, chaminé à esquerda.
- env_vila_casa_vila_02: casa térrea de pedra, telhado íngreme e chaminé à direita.
- env_vila_casa_vila_03: sobrado com térreo de pedra, enxaimel em cima e água-furtada.
- env_vila_casa_vila_04: casa térrea em enxaimel com telheiro lateral e barris, sem chaminé.
"""
from __future__ import annotations

import math

from mr_lib import casas_base as B

VARIANTES = {
    '01': dict(hx=3.0, hz=2.6, andares=2, terreo='enxaimel', balanco=0.40, caimento=1.15, chamine=-1,
               porta=(-1.75, -0.65), janelas_frente=[(0.55, 1.45, 'glow')],
               janelas_sobrado=[(-2.05, -1.25, 'glow'), (-0.35, 0.45, 'glass'), (1.35, 2.15, 'glow')],
               janela_fundo=(-0.4, 0.4), lateral=True, lanterna=-2.05),
    '02': dict(hx=2.6, hz=2.2, andares=1, terreo='pedra', topo=2.8, caimento=1.25, chamine=1,
               porta=(-0.95, 0.10), janelas_frente=[(0.75, 1.75, 'glow')], janela_fundo=(-0.4, 0.4),
               lateral=True),
    '03': dict(hx=3.6, hz=2.8, andares=2, terreo='pedra', balanco=0.45, caimento=1.05, chamine=1, agua_furtada=True,
               porta=(-0.55, 0.55), janelas_frente=[(-2.70, -1.70, 'glow'), (1.70, 2.70, 'glass')],
               janelas_sobrado=[(-2.75, -1.95, 'glass'), (-0.40, 0.40, 'glow'), (1.95, 2.75, 'glow')],
               janela_fundo=(-0.4, 0.4), lateral=True, lanterna=0.95),
    '04': dict(hx=3.2, hz=2.5, andares=1, terreo='enxaimel', topo=3.0, caimento=1.40, chamine=0, telheiro=True,
               porta=(-0.50, 0.50), janelas_frente=[(-2.35, -1.55, 'glow'), (1.55, 2.35, 'glass')],
               janela_fundo=(-0.4, 0.4), lateral=False),
}


def configurar(v):
    hx, hz = v['hx'], v['hz']
    dois = v['andares'] == 2
    jetty = v.get('balanco', 0.0) if dois else 0.0
    g_top = 3.25 if dois else v['topo']
    eave = 6.25 if dois else g_top + 0.25
    zf = hz + jetty
    gh = (zf + hz) / 2
    c = dict(HX=hx, HZ=hz, G_TOP=g_top, BAND=3.45, JETTY=jetty, ZF=zf, U_SILL=3.56, U_TOP=6.0, EAVE=eave,
             ZC=(zf - hz) / 2, GH=gh, SLOPE=v['caimento'], RIDGE=eave + gh * v['caimento'], RX=hx + 0.45,
             DORMER=bool(v.get('agua_furtada')))
    c['D_RIDGE'] = B.D_TOP + B.D_HALF * B.D_SLOPE
    for k, val in c.items():
        setattr(B, k, val)


def porta_pedra(h, wall, t0, t1):
    wall.block('stone', t0 - 0.15, t1 + 0.15, 2.35, 2.62, -B.WALL, 0.05)
    wall.block('stone', t0, t1, 0.30, B.PLINTH, -B.WALL, 0.08)
    wall.plank_door(t0, t1, B.PLINTH, 2.35, 4, h.rng)
    for y in (0.85, 1.95):
        wall.block('iron', t0 + 0.06, t1 - 0.10, y - 0.04, y + 0.04, -0.225, -0.19)
    wall.block('iron', t1 - 0.24, t1 - 0.16, 1.30, 1.42, -0.22, -0.17)
    return (t0, t1, 0.30, 2.62)


def lanterna(h, x, z):
    h.part = "Lanternas"
    h.aabb('iron', x - 0.05, x + 0.05, 2.55, 2.85, z - 0.02, z + 0.05)
    h.aabb('iron', x - 0.03, x + 0.03, 2.76, 2.82, z + 0.02, z + 0.40)
    for y in (2.21, 2.58):
        h.aabb('iron', x - 0.15, x + 0.15, y, y + 0.05, z + 0.19, z + 0.49)
    for dx in (-0.12, 0.12):
        for dz in (0.22, 0.46):
            h.aabb('iron', x + dx - 0.017, x + dx + 0.017, 2.26, 2.58, z + dz - 0.017, z + dz + 0.017)
    h.aabb('fire', x - 0.09, x + 0.09, 2.27, 2.55, z + 0.25, z + 0.43)


def build(asset: str):
    key = asset[-2:]
    v = VARIANTES[key]
    configurar(v)
    b = B.ModelBuilder(asset, modeling_mode="free", require_integer_dimensions=False)
    b.add_group("root")
    h = B.Tavern(b)
    h.rng.seed(3100 + int(key) * 17)
    HX, HZ, G_TOP = B.HX, B.HZ, B.G_TOP
    dois = v['andares'] == 2
    pedra = v['terreo'] == 'pedra'
    d0, d1 = v['porta']
    janelas = [(a, b_, 1.10, 2.10, p) for a, b_, p in v['janelas_frente']]
    jf = v['janela_fundo']
    lado = (-0.4, 0.4, 1.15, 2.05)

    h.part = "Alicerce"
    skip = [('front', d0 - 0.2, d1 + 0.2)]
    if v['chamine']:
        skip.append(('right' if v['chamine'] > 0 else 'left', -0.9, 0.9))
    B.plinth(h, skip=skip)
    front = B.Wall(h, (0, 0, HZ), (1, 0, 0), (0, 0, 1))
    back = B.Wall(h, (0, 0, -HZ), (-1, 0, 0), (0, 0, -1))
    left = B.Wall(h, (-HX, 0, 0), (0, 0, 1), (-1, 0, 0))
    right = B.Wall(h, (HX, 0, 0), (0, 0, -1), (1, 0, 0))
    if pedra:
        B.quoins(h)
        h.part = "Terreo"
        holes = [porta_pedra(h, front, d0, d1)]
        for a, b_, y0, y1, p in janelas:
            B.stone_window(front, a, b_, y0, y1, p, shutters=(p == 'glow'))
            holes.append((a, b_, y0, y1))
        B.masonry_wall(h, front, -HX, HX, holes)
        B.stone_window(back, jf[0], jf[1], 1.15, 2.05, 'glass')
        B.masonry_wall(h, back, -HX, HX, [(jf[0], jf[1], 1.15, 2.05)])
        for wall, pane in ((left, 'glass'), (right, 'glow')):
            hs = []
            if v.get('lateral'):
                B.stone_window(wall, *lado, pane)
                hs.append(lado)
            B.masonry_wall(h, wall, -HZ + B.WALL, HZ - B.WALL, hs)
    else:
        h.part = "Terreo"
        top = G_TOP - 0.10
        B.corner_posts(h, B.PLINTH, G_TOP + 0.02, HZ, -HZ)
        tx, tz = HX - 0.06, HZ - 0.06
        B.floor_frame(front, -tx, tx, 0.53, top, [(d0, d1, B.PLINTH + 0.02, 2.30, 'door')] + janelas)
        B.floor_frame(back, -tx, tx, 0.53, top, [(jf[0], jf[1], 1.15, 2.05, 'glass')])
        for wall, pane in ((left, 'glass'), (right, 'glow')):
            B.floor_frame(wall, -tz, tz, 0.53, top, [(*lado, pane)] if v.get('lateral') else [])
    h.part = "Escada"
    h.aabb('stone', d0 - 0.25, d1 + 0.25, 0.0, 0.17, HZ - 0.05, HZ + 0.60)
    h.aabb('stone', d0 - 0.10, d1 + 0.10, 0.17, 0.31, HZ - 0.05, HZ + 0.32)

    if dois:
        h.part = "Cinta"
        zf = B.ZF
        for x in (-HX, HX):
            h.aabb('oak', x - 0.11, x + 0.11, G_TOP - 0.03, B.BAND, -HZ - 0.09, zf + 0.06)
        h.aabb('oak', -HX + 0.09, HX - 0.09, G_TOP - 0.03, B.BAND, -HZ - 0.09, -HZ + 0.07)
        h.aabb('oak', -HX + 0.09, HX - 0.09, G_TOP - 0.03, B.BAND - 0.20, HZ - 0.09, HZ + 0.07)
        n = int(2 * HX / 0.75)
        for i in range(n + 1):
            x = -HX + 0.25 + i * (2 * HX - 0.5) / n
            h.aabb('oak', x - 0.08, x + 0.08, G_TOP - 0.02, B.BAND - 0.02, HZ - 0.30, zf + 0.16)
        h.aabb('oak', -HX, HX, B.BAND - 0.08, B.BAND, HZ - 0.05, zf)
        h.part = "Sobrado"
        B.corner_posts(h, B.BAND, B.U_TOP + 0.12, zf, -HZ)
        tx = HX - 0.06
        up = [(a, b_, 4.30, 5.30, p) for a, b_, p in v['janelas_sobrado']]
        B.floor_frame(B.Wall(h, (0, 0, zf), (1, 0, 0), (0, 0, 1)), -tx, tx, B.U_SILL, B.U_TOP, up)
        B.floor_frame(B.Wall(h, (0, 0, -HZ), (-1, 0, 0), (0, 0, -1)), -tx, tx, B.U_SILL, B.U_TOP,
                      [(-0.85, -0.05, 4.30, 5.30, 'glass'), (0.9, 1.7, 4.30, 5.30, 'glow')])
        sh = B.GH - 0.06
        B.floor_frame(B.Wall(h, (HX, 0, B.ZC), (0, 0, -1), (1, 0, 0)), -sh, sh, B.U_SILL, B.U_TOP,
                      [(-0.4 - 0.6, 0.4 - 0.6, 4.30, 5.30, 'glass')])
        B.floor_frame(B.Wall(h, (-HX, 0, B.ZC), (0, 0, 1), (-1, 0, 0)), -sh, sh, B.U_SILL, B.U_TOP,
                      [(0.2, 1.0, 4.30, 5.30, 'glow')])
    else:
        h.part = "Terreo"
        for z, sz in ((HZ, 1), (-HZ, -1)):
            h.aabb('oak', -HX - 0.08, HX + 0.08, G_TOP - 0.02, B.EAVE - 0.14, z - sz * 0.14, z + sz * 0.10)
    h.part = "Empenas"
    B.gable(h, HX, 1)
    B.gable(h, -HX, -1)
    h.part = "Cobertura"
    B.roof(h)
    if B.DORMER:
        h.part = "Mansarda"
        B.dormer(h)
    if v['chamine']:
        h.part = "Chamine"
        h.mx = v['chamine'] < 0
        B.chimney(h)
        h.mx = False
    if v.get('telheiro'):
        h.part = "Telheiro"
        B.lean_to(h)
    if v.get('lanterna') is not None:
        lanterna(h, v['lanterna'], HZ)
    return b
