"""Braseiro de ferro das escadarias de Corvalto (28/12/2026): pé torneado de três garras, cesto de barras e brasa.

Fica sobre os pilares do arrimo (topo de 1,2 m de lado), por isso o pé cabe em 0,8 m. 1,35 m até a ponta das barras; a brasa
fica em Y = 1,02 e a chama entra por cima, no Godot (scenes/braseiro.tscn). Medidas em metros, chão em Y = 0.
"""
from math import cos, pi, radians, sin, tau

from mr_lib.castelo_corvalto import Kit, X, Y, Z, eixos, raio
from mr_lib.muralha import add, cross, mul, norm, sub


def aro(k, mat, r, y, alto, grosso, n=12):
    for i in range(n):
        a = tau * (i + .5) / n; u, v, w = eixos(a); k.obox(mat, raio(a, r, y), (u, v, w), (r * sin(pi / n) + .008, alto / 2 + .001 * (i % 2), grosso / 2 + .001 * (i % 2)))


def barra(k, mat, a, pontos, w, d):
    """Barra dobrada num plano que passa pelo eixo: pontos (raio, y)."""
    u = eixos(a)[0]
    for (r0, y0), (r1, y1) in zip(pontos, pontos[1:]):
        p, q = raio(a, r0, y0), raio(a, r1, y1); e = norm(sub(q, p)); L = sum((s - t) ** 2 for s, t in zip(p, q)) ** .5
        k.obox(mat, mul(add(p, q), .5), (u, e, norm(cross(u, e))), (w / 2, L / 2 + d * .3, d / 2))


def build(asset):
    k = Kit(asset, 131); k.part = 'Pe'
    for i in range(3):
        a = tau * i / 3
        barra(k, 'ferro', a, ((.05, .50), (.16, .36), (.27, .13), (.37, .05)), .075, .07)
        c = raio(a, .39, .045); u, v, w = eixos(a); k.obox('ferrob', c, (u, v, w), (.065, .045, .075))
        barra(k, 'ferrob', a + pi / 3, ((.045, .24), (.13, .20)), .04, .04)
    aro(k, 'ferrob', .235, .2, .045, .04, 9)
    for r, y0, y1, m in ((.06, .34, .74, 'ferro'), (.105, .44, .52, 'ferrob'), (.085, .58, .63, 'brass'), (.12, .70, .76, 'ferrob')):
        k.prism(m, [raio(tau * i / 8, r, y0) for i in range(8)], (0, y1 - y0, 0))
    k.part = 'Cesto'
    n = 10      # prato fundo que segura a brasa
    for i in range(n):
        a0, a1 = tau * i / n, tau * (i + 1) / n; v = [raio(a, r, y) for r, y in ((.10, .74), (.31, .90), (.285, .92), (.09, .77)) for a in (a0, a1)]
        k.solid('ferrob' if i % 2 else 'ferro', v, [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6), (6, 7, 1, 0), (0, 2, 4, 6), (1, 7, 5, 3)])
    for i in range(10):
        a = tau * (i + .5) / 10; alto = i % 2 == 0
        barra(k, 'ferro', a, ((.27, .86), (.345, .98), (.375, 1.18)) + (((.40, 1.30),) if alto else ()), .042, .032)
        if alto:
            p = raio(a, .405, 1.31); q = raio(a, .425, 1.42); u, _, w = eixos(a); b = [add(p, add(mul(u, s * .034), mul(w, t * .026))) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            k.solid('ferrob', b + [q], [(0, 1, 2, 3), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
    aro(k, 'ferro', .355, 1.0, .05, .036); aro(k, 'ferrugem', .388, 1.19, .06, .04)
    for i in range(5): a = tau * (i + .5) * .2; k.obox('brass', raio(a, .412, 1.19), eixos(a), (.028, .028, .016))
    k.part = 'Brasa'; r = k.rng
    for i in range(26):
        a, d = r.uniform(0, tau), .215 * r.random() ** .5; t = r.uniform(.035, .06); g = r.uniform(0, pi); h = .95 + .10 * (1 - (d / .215) ** 2)
        k.obox('fire' if i % 5 in (0, 2) else 'coal', raio(a, d, h + r.uniform(-.02, .03)), ((cos(g), 0, sin(g)), norm((sin(g) * .3, 1, -cos(g) * .3)), norm(cross((cos(g), 0, sin(g)), norm((sin(g) * .3, 1, -cos(g) * .3))))), (t, t * .7, t * .8))
    for i in range(4):
        a = tau * i / 4 + .5; p, q = raio(a, .25, 1.0), raio(a + pi * .85, .09, 1.24); e = norm(sub(q, p)); s = norm(cross(Y, e)); L = sum((m - o) ** 2 for m, o in zip(p, q)) ** .5
        k.obox('coal' if i % 2 else 'plank', mul(add(p, q), .5), (s, e, norm(cross(s, e))), (.035, L / 2, .035))
    return k.b


def uv(modelo):
    """Tudo a 32 px/m, brasa no atlas de luz."""
    import json
    from Tools.uv_builder import UVBuilder
    dados = json.load(open(modelo, encoding='utf-8')); u = UVBuilder(modelo, uv_scale=1, island_padding=1, packer='maxrects', max_size=256, require_integer_uvs=False).clear()
    for m in sorted({e['name'].split('_')[0] for e in dados['elements']}):
        if m == 'fire': u.rule(element='fire_*', texture='glow')
        else: u.rule(element=m + '_*', density=2, texture='details')
    u.save(verbose=True)
