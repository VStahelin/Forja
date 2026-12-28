"""Casas geminadas de Corvalto (28/12/2026): feitas para encostar uma na outra e formar rua.

Seis frentes diferentes, de dois e três pisos, com enxaimel, reboco em quatro tons, loja no térreo, sacada, janelão em
balanço e telhado de ardósia. As laterais têm enxaimel e uma janela, para a ponta da fileira; a casa vizinha encosta nelas. Largura = 2 × hx, sem sobra.
Pedra da muralha (castelo_corvalto.py) e enxaimel da Taverna (casas_base.py). Frente em +Z, chão em Y = 0.
"""
from __future__ import annotations

from math import atan, atan2, cos, hypot, sin

from mr_lib import casas_base as B
from mr_lib.castelo_corvalto import Face, X, Y, Z, Kit as KitCastelo, duas_aguas, janela
from mr_lib.muralha import add, cross, mul, norm, sub

HZ = 3.2
CASAS = {
    '01': dict(hx=2.3, pisos=(3.1, 2.7, 2.5), terreo='pedra', cor='plaster', telhado='frente', caimento=1.35, loja='toldo', chamine=-1, flor=(1,)),
    '02': dict(hx=3.0, pisos=(3.0, 2.7), terreo='pedra', cor='plastero', telhado='beiral', caimento=1.15, mansardas=(-1.4, 1.4), chamine=1, flor=(1,)),
    '03': dict(hx=2.6, pisos=(2.9, 2.8), terreo='enxaimel', cor='plasterr', telhado='frente', caimento=1.45, balcao='janelao', chamine=1),
    '04': dict(hx=2.7, pisos=(3.3, 3.0, 2.6), terreo='pedra', cor='pedra', telhado='degraus', caimento=1.3, loja='placa', chamine=0),
    '05': dict(hx=2.5, pisos=(3.0, 2.6, 2.5), terreo='pedra', cor='plasterv', telhado='beiral', caimento=1.05, mansardas=(0,), balcao='sacada', chamine=-1, flor=(2,)),
    '06': dict(hx=3.1, pisos=(2.9, 2.5), terreo='enxaimel', cor='plaster', telhado='beiral', caimento=1.4, mansardas=(-1.6, .5), loja='placa', chamine=1, flor=(1,)),
}


class Kit(KitCastelo):
    gira = False      # gira a peça 90°: a cumeeira que corre em X passa a correr em Z

    reboco = 'plaster'    # o enxaimel da Taverna só conhece o reboco claro; aqui ele sai no tom da casa

    def solid(self, mat, verts, faces):
        mat = self.reboco if mat == 'plaster' else mat
        super().solid(mat, [(v[2], v[1], -v[0]) for v in verts] if self.gira else verts, faces)

    def beam3(self, mat, a, b, n, w, d):
        ax = norm(sub(b, a)); self.obox(mat, mul(add(a, b), .5), (ax, norm(cross(n, ax)), n), (hypot(*sub(b, a)) / 2, w / 2, d / 2))


def floreira(w, t0, t1, y):
    k = w.h; w.block('oak', t0 - .08, t1 + .08, y - .3, y - .08, .06, .32); n = round((t1 - t0) / .17)
    for i in range(n):
        t = t0 + (t1 - t0) * (i + .5) / n; h = k.rng.uniform(.06, .2)
        w.block('folha', t - .08, t + .08, y - .1, y - .02 + h * .5, .09, .33); w.block(k.rng.choice(('flor', 'flora', 'flor', 'folha')), t - .055, t + .055, y - .03 + h * .4, y + .04 + h, .15 + .05 * (i % 2), .27 + .05 * (i % 2))


def porta(w, t0, t1, alto):
    """Porta de tábuas com batente e verga de cantaria, dobradiças e degrau."""
    w.plank_door(t0, t1, .22, alto, 4, w.h.rng, -.3, -.16)
    for y in (.75, alto - .5): w.block('iron', t0 + .05, t1 - .12, y - .04, y + .04, -.17, -.12)
    w.block('iron', t1 - .22, t1 - .14, 1.2, 1.34, -.17, -.09); w.block('trim', t0 - .2, t1 + .2, -.4, .14, -.3, .5); w.block('trim', t0 - .06, t1 + .06, .14, .26, -.3, .22)


def lanterna(w, t, y):
    w.block('iron', t - .05, t + .05, y + .25, y + .6, -.02, .05); w.block('iron', t - .03, t + .03, y + .5, y + .56, .02, .42)
    for q in (0, .36): w.block('iron', t - .15, t + .15, y + q, y + q + .05, .2, .5)
    w.block('fire', t - .09, t + .09, y + .05, y + .36, .26, .44)
    for a in (-.13, .13):
        for b in (.22, .48): w.block('iron', t + a - .017, t + a + .017, y + .05, y + .36, b - .017, b + .017)


def loja(k, w, t0, t1, tipo):
    """Vão largo de loja: vidraça, balcão de fora e toldo listrado ou placa pendurada."""
    w.block('oak', t0 - .1, t1 + .1, .78, .9, -.1, .5)
    for t in (t0 + .12, t1 - .12): k.beam3('oak', w.P(t, .3, .02), w.P(t, .8, .42), norm(cross(sub(w.P(t, .8, .42), w.P(t, .3, .02)), X)), .09, .09)
    for i in range(4): w.block(('flora', 'flor', 'barro', 'folha')[i], t0 + .12 + .3 * i, t0 + .34 + .3 * i, .9, 1.02 + .05 * (i % 2), .1, .4)
    if tipo == 'toldo':
        n = 7; L = t1 - t0 + .5
        for i in range(n):
            a = t0 - .25 + L * i / n; b = a + L / n; m = 'toldo' if i % 2 == 0 else 'toldob'; s = .01 * (i % 2)
            c = w.P((a + b) / 2, 2.36, .55 + s); d = norm((0, -.38, 1)); k.obox(m, c, (X, norm(cross(d, X)), d), (L / n / 2, .025, .58)); w.block(m, a, b, 1.98, 2.17, 1.06 + s, 1.1 + s)
        for t in (t0 - .2, t1 + .2): k.beam3('iron', w.P(t, 1.75, .02), w.P(t, 2.12, 1.05), X, .04, .04)


def placa(w, t, y, cor):
    w.block('iron', t - .03, t + .03, y + .5, y + .57, -.05, .95); w.block('iron', t - .02, t + .02, y + .2, y + .5, .32, .36); w.block('iron', t - .02, t + .02, y + .2, y + .5, .8, .84)
    w.block('oak', t - .05, t + .05, y - .4, y + .22, .22, .94); w.block(cor, t - .07, t + .07, y - .3, y + .12, .32, .84); w.block('brass', t - .09, t + .09, y - .2, y + .02, .47, .69)


def fachada(k, v, w, hx, y0, y1, piso, cor):
    """Frente de um piso em enxaimel com duas ou três janelas."""
    n = 3 if hx >= 2.9 else 2; J = []; passo = 2 * hx / n; m = .4 if hx >= 2.5 else .36
    for i in range(n): t = -hx + passo * (i + .5); J.append((t - m, t + m, y0 + .85, y0 + 1.85, 'glass' if (i * 3 + piso * 2 + round(hx * 10)) % 4 == 0 else 'glow'))
    B.floor_frame(w, -hx + .1, hx - .1, y0 + .11, y1 - .1, J)
    if piso in v.get('flor', ()):
        for t0, t1, a, _, _ in J[:: 2 if n == 3 else 1]: floreira(w, t0, t1, a)
    return J


def lateral(k, hx, y0, y1, zf):
    """Enxaimel da lateral: aparece na ponta da fileira e onde a vizinha é mais baixa; no resto some dentro dela."""
    for s in (-1, 1):
        g = B.Wall(k, (s * (hx - .03), 0, 0), (0, 0, -s), (s, 0, 0)); q = lambda z: -s * z; m = (zf - HZ) / 2; a, b = -HZ + .16, zf - .12
        for i, y in enumerate((y0 + .12, y1 - .1)): g.beam(q(-HZ), y, q(zf), y, .2, .14, .03 + .003 * i)
        for i, z in enumerate((a, m - .95, m + .95, b)): g.beam(q(z), y0 + .1, q(z), y1 - .1, .18, .14, .022 + .002 * i)
        for i, (u, v) in enumerate(((a + .1, m - 1.05), (b - .1, m + 1.05))): g.beam(q(u), y1 - .22, q(v), y0 + .24, .15, .14, .014 + .002 * i)
        g.beam(q(m - .9), y0 + .85, q(m + .9), y0 + .85, .14, .14, .012); g.window(*sorted((q(m - .36), q(m + .36))), y0 + .97, min(y0 + 1.9, y1 - .3), 'glow' if (s > 0) == (round(y0 * 10) % 2 == 0) else 'glass', .0)


def build(asset: str):
    v = CASAS[asset[-2:]]; k = Kit(asset, 900 + 37 * int(asset[-2:]) + (asset[-2:] == '06')); hx, cor = v['hx'], v['cor']; h0 = v['pisos'][0]; pedra = cor == 'pedra'; B.PLINTH = .22; k.reboco = 'plaster' if pedra else cor
    parede = 'plaster' if pedra else cor
    frente = lambda z: B.Wall(k, (0, 0, z), X, Z)
    # térreo
    k.part = 'Terreo'; w = frente(HZ); d = v.get('loja'); p0, p1 = (-hx + .4, -hx + 1.35) if d else (-.5, .5); vaos = [(p0, p1, .1, 2.2)]
    jan = [(p1 + .55, hx - .4, .9, 2.0)] if d else [(-hx + .55, -hx + 1.35, 1.0, 1.95), (hx - 1.35, hx - .55, 1.0, 1.95)]
    k.aabb('core', -hx + .3, hx - .3, -.3, h0, -HZ + .2, HZ - .45)
    if v['terreo'] == 'pedra':
        f = Face(k, (0, 0, HZ), X, Z); f.lay(lambda c: (-hx, hx) if c % 2 == 0 else (-hx, hx), -1.0, h0 - .05, holes=[(a - .14, b + .14, y0 - .14 if y0 > .5 else y0, y1 + .2) for a, b, y0, y1 in vaos + jan], depth=.45, lengths=(.6, .8, 1.05))
        for a, b, y0, y1 in vaos + jan:
            f.block('trim', a - .24, b + .24, y1, y1 + .24, -.42, .07)
            for s, t in ((-1, a), (1, b)):
                n = 3 if y0 < .5 else 2
                for i in range(n): f.block('trim', *sorted((t, t + s * (.15 + .06 * (i % 2)))), y0 + (y1 - y0) * i / n + .008, y0 + (y1 - y0) * (i + 1) / n - .008, -.42, .05)
            if y0 > .5: f.block('trim', a - .2, b + .2, y0 - .15, y0, -.42, .12)
        for a, b, y0, y1 in jan: w.window(a, b, y0, y1, 'glow', -.26, False)
        porta(w, p0, p1, 2.2)
    else:
        k.aabb('base', -hx, hx, -1.0, .22, HZ - .5, HZ + .08); B.floor_frame(w, -hx + .1, hx - .1, .33, h0 - .1, [(p0, p1, .24, 2.2, 'door')] + [(*j, 'glow') for j in jan]); w.block('trim', p0 - .2, p1 + .2, -.4, .14, -.3, .5)
        for s in (-1, 1): k.aabb('oak', *sorted((s * hx, s * (hx - .24))), .2, h0, HZ - .2, HZ + .1)
    if d: loja(k, w, *jan[0][:2], d)
    if d == 'placa': placa(w, p1 + .28, 2.72, 'red' if pedra else 'toldob')
    lanterna(w, p1 + (.27 if d != 'placa' else -1.2), 2.15 if d != 'placa' else 2.5)
    # laterais e fundo do térreo
    for s in (-1, 1): k.aabb('wall', *sorted((s * (hx - .006), s * (hx - .35))), -1.0, h0, -HZ, HZ - .44)
    t = B.Wall(k, (0, 0, -HZ), (-1, 0, 0), (0, 0, -1)); t.fill(-hx + .34, hx - .34, -1.0, h0, [(-.4, .4, 1.1, 1.95)], mat='wall', d0=-.35); t.window(-.4, .4, 1.1, 1.95, 'glow', -.26)
    # pisos de cima, cada um avançando sobre a rua
    y, z = h0, HZ
    for i, h in enumerate(v['pisos'][1:], 1):
        k.part = f'Piso{i}'; av = 0 if pedra else .38 if i == 1 else .28; z += av; w = frente(z); y1 = y + h
        k.aabb('core', -hx + .2, hx - .2, y, y1, -HZ + .2, z - .3)
        if pedra:
            f = Face(k, (0, 0, z), X, Z); f.lay(lambda c: (-hx, hx), y - .05 if i == 1 else y, y1, depth=.42, lengths=(.6, .8, 1.05)); f.block('trim', -hx, hx, y - .08, y + .12, -.3, .1)
            for x in ((-1.35, 1.35) if i == 1 else (-1.5, 0, 1.5)): janela(f, x, y + .7, .72 if i == 1 else .5, 1.7 if i == 1 else 1.4, not (i == 2 and x == 0))
        else:
            n = round(2 * hx / .62)      # cabeças das vigas sob o avanço
            for q in range(n + 1): x = -hx + .12 + q * (2 * hx - .24) / n; k.aabb('oak', x - .075, x + .075, y - .14, y + .06, z - av - .3, z + .13)
            k.aabb('oak', -hx, hx, y + .02, y + .2, z - .2, z + .1)
            for s in (-1, 1): k.aabb('oak', *sorted((s * hx, s * (hx - .22))), y + .1, y1 + .05, z - .15, z + .1); k.prism('oak', [(s * (hx - .02), y - .1, z - .02), (s * (hx - .02), y - .1, z - av), (s * (hx - .02), y - .75, z - av)], (-s * .16, 0, 0))
            J = fachada(k, v, w, hx, y + .1, y1, i, cor) if not (v.get('balcao') and i == 1) else None
            if J is None and v['balcao'] == 'sacada':
                B.floor_frame(w, -hx + .1, hx - .1, y + .21, y1 - .1, [(-1.9, -1.2, y + .95, y + 1.9, 'glow'), (-.5, .5, y + .22, y + 2.1, 'plank'), (1.2, 1.9, y + .95, y + 1.9, 'glow')]); k.aabb('oak', -1.1, 1.1, y + .06, y + .17, z, z + .95)
                for x in [-1.05 + .3 * q for q in range(8)]: k.aabb('oak', x - .03, x + .03, y + .17, y + .95, z + .85, z + .91)
                k.aabb('oak', -1.13, 1.13, y + .95, y + 1.04, z + .8, z + .96)
                for s in (-1, 1): k.aabb('oak', *sorted((s * 1.13, s * 1.04)), y + .95, y + 1.04, z, z + .9); k.aabb('oak', *sorted((s * 1.09, s * 1.03)), y + .17, y + .95, z + .4, z + .46); k.beam3('oak', (s * .95, y - .6, z - .3), (s * .95, y + .08, z + .8), X, .13, .13)
                for q in range(5): k.aabb('folha', -.95 + .42 * q, -.65 + .42 * q, y + .8, y + 1.0 + .05 * (q % 2), z + .92, z + 1.08); k.aabb('flor' if q % 2 else 'flora', -.87 + .42 * q, -.73 + .42 * q, y + .98, y + 1.12, z + .95, z + 1.06)
            elif J is None:
                B.floor_frame(w, -hx + .1, hx - .1, y + .21, y1 - .1, [(-1.0, 1.0, y + .6, y + 2.2, 'glass')], (-1.9, 1.9)); b = frente(z + .7)
                k.aabb('oak', -1.15, 1.15, y + .4, y + .58, z, z + .78); k.aabb('oak', -1.15, 1.15, y + 2.2, y + 2.36, z, z + .8)
                for s in (-1, 1): k.aabb('oak', *sorted((s * 1.08, s * .96)), y + .55, y + 2.2, z + .6, z + .73); k.aabb('glow', *sorted((s * 1.02, s * .98)), y + 1.1, y + 2.15, z + .05, z + .62); k.aabb(cor, *sorted((s * 1.03, s * .95)), y + .56, y + 1.1, z, z + .64); k.beam3('oak', (s * .85, y - .25, z - .02), (s * .85, y + .42, z + .55), X, .14, .14)
                b.block(cor, -.98, .98, y + .56, y + 1.06, -.12, -.03); b.window(-.96, .96, y + 1.1, y + 2.18, 'glow', -.1, False); b.beam(-.48, y + .58, -.48, y + 2.2, .09, .1, .0); b.beam(.48, y + .58, .48, y + 2.2, .09, .1, .0); floreira(b, -.9, .9, y + 1.1)
                k.prism('slate', [(-1.25, y + 2.36, z), (-1.25, y + 2.36, z + .92), (-1.25, y + 2.72, z)], (2.5, 0, 0))
        for s in (-1, 1): k.aabb('block' if pedra else parede, *sorted((s * (hx - .012), s * (hx - .3))), y, y1, -HZ, z - .1)
        if not pedra: lateral(k, hx, y, y1, z - .1)
        t = B.Wall(k, (0, 0, -HZ), (-1, 0, 0), (0, 0, -1)); J = [(-hx + .7, -hx + 1.4, y + .9, y + 1.8, 'glow'), (hx - 1.4, hx - .7, y + .9, y + 1.8, 'glass')]
        if pedra: t.fill(-hx + .28, hx - .28, y, y1, [j[:4] for j in J], mat='wall', d0=-.3); [t.window(*j, -.2) for j in J]
        else: B.floor_frame(t, -hx + .1, hx - .1, y + .1, y1 - .1, J)
        y = y1
    # telhado
    k.part = 'Telhado'; c, zc = v['caimento'], (z - HZ) / 2; P = (z + HZ) / 2; k.o = (0, 0, zc)
    if v['telhado'] == 'beiral':
        topo = duas_aguas(k, hx - .02, P, y, c, .42, .5, 0)
        for s in (-1, 1):
            f = Face(k, (s * (hx - .03), 0, 0), (0, 0, -s), (s, 0, 0)); f.poly(parede, [(-P + .05, y + .03), (P - .05, y + .03), (0, topo - .07)], -.12, .0)
            g = B.Wall(k, (s * (hx - .03), 0, 0), (0, 0, -s), (s, 0, 0)); g.beam(0, y, 0, topo - .15, .16, .14, .02)
            for q in (-1, 1): g.beam(q * (P - .15), y + .02, 0, topo - .16, .16, .14, .021)
        for x in v.get('mansardas', ()):
            zz = P - .9; k.o = (x, 0, zc + zz); b = frente(.55); yb = y + .15; k.aabb(parede, -.58, .58, yb, yb + 1.45, -1.3, .5); b.window(-.36, .36, yb + .45, yb + 1.25, 'glow', .47, True)
            for s in (-1, 1): k.aabb('oak', *sorted((s * .6, s * .44)), yb, yb + 1.45, .4, .58); a = norm((s, -1.1, 0)); k.obox('slate', (s * .39, yb + 1.76, -.45), (a, norm((s * 1.1, 1, 0)), Z), (.62, .04, 1.2))
            k.aabb('oak', -.62, .62, yb + 1.3, yb + 1.46, .42, .6); b.poly(parede, [(-.58, yb + 1.44), (.58, yb + 1.44), (0, yb + 2.06)], -.2, .0); k.o = (0, 0, zc)
    else:
        deg = v['telhado'] == 'degraus'; k.gira = True; R = P + (.32 if not deg else -.35)
        topo = duas_aguas(k, R, hx - .02, y, c, .14, .5, .5 if deg else 0, None if deg else P - .2); k.gira = False
        for s in ((1, -1) if not deg else ()):
            g = B.Wall(k, (0, 0, s * P), (s, 0, 0), (0, 0, s)); g.poly(parede, [(-hx + .1, y + .03), (hx - .1, y + .03), (0, topo - .1)], -.18, .0); g.beam(-hx, y + .05, hx, y + .05, .22, .25, .09)
            for q in (-1, 1): g.beam(q * (hx - .12), y + .1, 0, topo - .12, .2, .24, .08); m = B.Wall(k, (0, 0, s * (R - .06)), (s, 0, 0), (0, 0, s)); m.beam(q * (hx + .1), y - .1, 0, topo + .06, .24, .1, .07, 'oak')
            H = topo - y; g.beam(-hx * .52, y + H * .46, hx * .52, y + H * .46, .18, .2, .07); g.beam(0, y + H * .46, 0, topo - .3, .16, .2, .06)
            for q in (-1, 1): g.beam(q * .5, y + .1, q * .5, y + H * .46, .16, .2, .06); g.beam(q * hx * .74, y + .12, q * .55, y + H * .42, .14, .2, .055)
            g.window(-.4, .4, y + .32, y + H * .46 - .1, 'glow' if s > 0 else 'glass', .0)
        if deg: f = Face(k, (0, 0, P - .1), X, Z); janela(f, 0, y + .7, .5, 1.2)
    k.o = (0, 0, 0)
    if v['chamine']:
        k.part = 'Chamine'; x = v['chamine'] * (hx - .55); y = v['pisos'][0] + sum(v['pisos'][1:]) + .2; i = 0; zz = -1.6
        while y < topo + .7: q = .03 * (i % 2); k.aabb('trim' if i % 2 else 'block', x - .4 - q, x + .4 + q, y, y + .44, zz - .4 - q, zz + .4 + q); y += .45; i += 1
        k.aabb('trim', x - .52, x + .52, y, y + .16, zz - .52, zz + .52)
        for q in (-.2, .2): k.aabb('barro', x + q - .13, x + q + .13, y + .16, y + .6, zz - .13, zz + .13); k.aabb('void', x + q - .08, x + q + .08, y + .58, y + .62, zz - .08, zz + .08)
    return k.b


def uv(modelo):
    """Tudo a 16 px/m; miudezas a 32; luz à parte. Face que ninguém vê ganha um ponto só."""
    import json, math
    from Tools.uv_builder import UVBuilder
    from mr_lib.muralha_uv import face_area
    dados = json.load(open(modelo, encoding='utf-8')); u = UVBuilder(modelo, uv_scale=1, island_padding=1, packer='maxrects', max_size=512, require_integer_uvs=False).clear()
    miudo, luz, chapado = ('iron', 'brass', 'red', 'toldo', 'toldob', 'flor', 'flora', 'folha', 'barro'), ('glow', 'fire'), ('core', 'void', 'glass'); fundo = {'block': 'f4', 'base': 'f4', 'slate': 'f2'}; n, usado, tem = 1, 0.0, set()
    for e in dados['elements']:
        m = e['name'].split('_')[0]; tem.add(m)
        if m in miudo + luz + chapado: continue
        area = 0.0
        for f in e['faces'].values():
            if fundo.get(m) == f.get('model_as_code_source_face'): continue
            p = [e['vertices'][q] for q in f['vertices']]; area += face_area(p) + sum(math.dist(a, p[(i + 1) % len(p)]) for i, a in enumerate(p)) + 4
        if usado + area > 135_000: n, usado = n + 1, 0.0
        usado += area; u.rule(element=e['name'], texture='casa' if n == 1 else f'casa{n}')
    for m in miudo:
        if m in tem: u.rule(element=m + '_*', density=2, texture='details')
    for m in luz:
        if m in tem: u.rule(element=m + '_*', texture='glow')
    for m in chapado:
        if m in tem: u.rule(element=m + '_*', texture='casa', layout='flat', per='rule')
    for m, f in fundo.items():
        if m in tem: u.rule(element=m + '_*', face=f, layout='flat', per='rule')
    u.save(verbose=True)
