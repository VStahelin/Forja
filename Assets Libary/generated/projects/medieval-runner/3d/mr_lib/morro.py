"""Kit do morro de Corvalto: arrimos, pilar, escadaria e mureta (23/12/2026).

Mesma pedra, fiada e encaixe da muralha (mr_lib/muralha.py). Metros, frente em +Z, chão em Y = 0.
O patamar fica 3 m acima da rua. A face do arrimo está em z = 0 e o corpo entra 0,95 m no morro.

- env_vila_arrimo_01/02/03: fatias de 4 m (x de -2 a 2). 01 lisa, 02 com contraforte, 03 com nicho e archote.
- env_vila_arrimo_pilar_01: pilar de 1,2 m que fecha as emendas e as quinas, com topo plano para braseiro.
- env_vila_escadaria_01: 12 degraus, 3 m de subida em 4,8 m, da face do arrimo (z = 0) até z = 4,8.
- env_vila_mureta_01: mureta baixa de 3 m, com acabamento dos dois lados, para beira de calçada.
"""
from __future__ import annotations

from .muralha import Kit, Face, GAP, HALF, SHIFT, corbel, module_spans, torch

H = 3.0          # altura do patamar
TOPO = 3.5       # topo da pedra do parapeito
FUNDO = 0.95


def capa(k, face, a, b, y, d0, d1, h=0.15):
    """Capa de cantaria em peças de comprimento desigual."""
    t = a
    while t < b - 1e-6:
        t1 = min(b, t + k.rng.choice((0.8, 1.0, 1.2, 1.35)))
        if b - t1 < 0.45:
            t1 = b
        face.block('trim', t + GAP, t1 - GAP, y, y + h + k.rng.uniform(0, .02), d0, d1 + k.rng.uniform(0, .02))
        t = t1


def arrimo(k: Kit, v: int):
    fr = Face(k, (0, 0, 0), (1, 0, 0), (0, 0, 1))
    bk = Face(k, (0, 0, -0.5), (-1, 0, 0), (0, 0, -1))
    back = lambda c: tuple(sorted((-module_spans(c)[1], -module_spans(c)[0])))
    furo = []
    k.part = 'Muro'
    if v == 3:
        furo = [(-0.62, 0.62, 1.0, 2.5)]
        k.aabb('core', -HALF, HALF, 0, 1.0, -FUNDO, -0.03)
        for s in (-1, 1):
            k.aabb('core', s * .62, s * HALF, 1.0, 2.5, -FUNDO, -0.03)
        k.aabb('core', -HALF, HALF, 2.5, H, -FUNDO, -0.03)
        k.aabb('core', -.62, .62, 1.0, 2.5, -FUNDO, -.5)
    else:
        k.aabb('core', -HALF, HALF, 0, H, -FUNDO, -0.03)
    k.aabb('core', -HALF, HALF, H, TOPO, -0.47, -0.03)
    fr.lay(module_spans, 0.0, 0.5, mat='base', depth=0.55, out=0.14, lengths=(0.9, 1.1, 1.4, 1.7), bulge=0.05)
    fr.lay(module_spans, 0.5, TOPO, holes=furo, depth=0.24, bulge=0.06, lengths=(0.55, 0.7, 0.9, 1.1, 1.3))
    bk.lay(back, H, TOPO, depth=0.2, bulge=0.04)
    k.part = 'Capa'
    capa(k, fr, -HALF, HALF, TOPO, -0.58, 0.08)
    # Uma ou duas pedras de travamento saem da parede, como em muro seco.
    k.part = 'Muro'
    if v == 1:
        for t, y in ((-1.1, 1.62), (0.75, 2.12)):
            fr.block('trim', t - .2, t + .2, y, y + .26, -.1, .17)
    if v == 2:
        k.part = 'Contraforte'
        for y0, y1, w, d in ((0, .5, .62, .82), (.5, 1.0, .5, .66), (1.0, 1.5, .5, .62), (1.5, 2.0, .46, .46), (2.0, 2.5, .46, .42)):
            m = 'base' if y0 == 0 else 'block'
            if int(y0 * 2) % 2:
                c = k.rng.uniform(-.12, .12)
                fr.block(m, -w, c - GAP, y0 + GAP, y1 - GAP, -.1, d)
                fr.block(m, c + GAP, w, y0 + GAP, y1 - GAP, -.1, d - .03)
            else:
                fr.block(m, -w, w, y0 + GAP, y1 - GAP, -.1, d)
        base = [(-.5, 2.5, .02), (-.5, 2.5, .5), (-.5, 2.95, .02)]
        k.prism('trim', base, (1.0, 0, 0))
    if v == 3:
        k.part = 'Nicho'
        ni = Face(k, (0, 0, -.42), (1, 0, 0), (0, 0, 1))
        ni.lay(lambda c: (-.62, .62), 1.0, 2.5, depth=.1, bulge=.03, lengths=(.4, .6))
        for s in (-1, 1):
            for y0, y1, w in ((1.0, 1.5, .2), (1.5, 2.0, .15), (2.0, 2.5, .2)):
                fr.block('trim', s * .62, s * (.62 - w), y0 + GAP, y1 - GAP, -.45, .08)
        fr.block('trim', -.72, .72, .92, 1.05, -.45, .16)
        for a, b, d in ((-.72, -.2, .09), (-.2, .2, .15), (.2, .72, .09)):
            fr.block('trim', a + GAP, b - GAP, 2.2 if a != -.2 else 2.14, 2.56, -.45, d)
        torch(k, ni, 0, 1.5)


def pilar(k: Kit):
    """Pilar centrado no eixo do muro (z = -0,45), com base, cunhais e tampa em dois degraus."""
    cz, hw, topo = -0.45, 0.6, 3.95
    k.part = 'Pilar'
    k.aabb('core', -hw + .03, hw - .03, 0, topo, cz - hw + .03, cz + hw - .03)
    lados = (Face(k, (0, 0, cz + hw), (1, 0, 0), (0, 0, 1)), Face(k, (0, 0, cz - hw), (-1, 0, 0), (0, 0, -1)),
             Face(k, (hw, 0, cz), (0, 0, -1), (1, 0, 0)), Face(k, (-hw, 0, cz), (0, 0, 1), (-1, 0, 0)))
    for i, f in enumerate(lados):
        z = i > 1
        sp = lambda c, z=z: (-hw, hw) if (c % 2 == 0) != z else (-hw + .3, hw - .3)
        f.lay(sp, 0, .5, mat='base', depth=.3, out=.12, bulge=.03)
        f.lay(sp, .5, topo, depth=.3, bulge=.045, lengths=(.5, .7, .9))
    k.part = 'Capa'
    k.aabb('trim', -.72, .72, topo, topo + .14, cz - .72, cz + .72)
    k.aabb('trim', -.62, .62, topo + .14, topo + .25, cz - .62, cz + .62)


def escadaria(k: Kit):
    n, run, sobe, meia = 12, .4, H / 12, 2.6
    k.part = 'Degraus'
    for i in range(n):
        y1, z0 = H - i * sobe, i * run          # i = 0 é o degrau do topo
        k.aabb('core', -meia, meia, 0, y1 - .1, z0, z0 + run - .04)
        t = -meia
        while t < meia - 1e-6:
            t1 = min(meia, t + k.rng.choice((.9, 1.15, 1.4, 1.7)))
            if meia - t1 < .6:
                t1 = meia
            k.aabb('trim', t + GAP, t1 - GAP, y1 - sobe - .02, y1 + k.rng.uniform(-.018, .012), z0 - .1, z0 + run + k.rng.uniform(.0, .035))
            t = t1
    k.part = 'Guarda'
    for s in (-1, 1):
        fora = Face(k, (s * 3.2, 0, 2.4), (0, 0, -s), (s, 0, 0))
        dentro = Face(k, (s * 2.6, 0, 2.4), (0, 0, s), (-s, 0, 0))
        for i in range(4):                      # quatro lances de 1,2 m, cada um 0,75 m mais baixo
            z0, z1, topo = i * 1.2, (i + 1) * 1.2, TOPO - .75 * i
            k.aabb('core', s * 2.63, s * 3.17, 0, topo - .02, z0, z1 - .02)
            for f in (fora, dentro):
                d = f.u[2]
                a, b = sorted(((z0 - 2.4) * d, (z1 - 2.4) * d))
                f.lay(lambda c, a=a, b=b: (a, b), 0, topo, depth=.22, bulge=.04, lengths=(.5, .6, .7), clip=(a, b))
            for y in (topo - .75, topo - .5, topo - .25):   # testa do degrau da guarda
                k.aabb('block', s * 2.6, s * 3.2, y + GAP, y + .25 - GAP, z1 - .3, z1 + k.rng.uniform(0, .03))
            k.aabb('trim', s * 2.54, s * 3.27, topo + .004, topo + .15, z0 + GAP, z1 + .06)
        # Pé da escada: pilarete com tampa.
        for y0, y1, m in ((0, .5, 'base'), (.5, 1.0, 'block'), (1.0, 1.55, 'block')):
            w = .46 if m == 'base' else .4
            k.aabb(m, s * 2.9 - w, s * 2.9 + w, y0 + GAP, y1 - GAP, 4.8 + .3 - w, 4.8 + .3 + w)
        k.aabb('trim', s * 2.9 - .5, s * 2.9 + .5, 1.55, 1.7, 5.1 - .5, 5.1 + .5)


def mureta(k: Kit):
    k.part = 'Muro'
    k.aabb('core', -1.47, 1.47, 0, .6, -.17, .17)
    for n in ((0, 0, 1), (0, 0, -1)):
        f = Face(k, (0, 0, .2 * n[2]), (n[2], 0, 0), n)
        f.lay(lambda c: (-1.5, 1.5), 0, .6, depth=.18, course=.3, bulge=.05, lengths=(.4, .55, .7, .9))
    k.part = 'Capa'
    capa(k, Face(k, (0, 0, 0), (1, 0, 0), (0, 0, 1)), -1.52, 1.52, .6, -.28, .28, .12)


def build(asset: str):
    seeds = {'env_vila_arrimo_01': 311, 'env_vila_arrimo_02': 322, 'env_vila_arrimo_03': 333,
             'env_vila_arrimo_pilar_01': 344, 'env_vila_escadaria_01': 355, 'env_vila_mureta_01': 366}
    k = Kit(asset, seeds[asset])
    if 'pilar' in asset:
        pilar(k)
    elif 'escadaria' in asset:
        escadaria(k)
    elif 'mureta' in asset:
        mureta(k)
    else:
        arrimo(k, int(asset[-1]))
    return k.b
