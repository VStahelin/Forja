"""Espantalho das lavouras de Corvalto (28/12/2026): estaca em cruz, túnica velha com remendo, palha saindo das mangas e chapéu.

2,1 m, chão em Y = 0, frente +Z. A estaca desce 0,3 m abaixo do chão, para assentar em terreno inclinado.
"""
from math import cos, pi, sin, tau

from mr_lib.castelo_corvalto import Kit, X, Y, Z, eixos, raio
from mr_lib.muralha import add, cross, mul, norm, sub


def vara(k, mat, p, q, w, d):
    e = norm(sub(q, p)); s = norm(cross(e, (0.12, .05, 1))); L = sum((a - b) ** 2 for a, b in zip(p, q)) ** .5
    k.obox(mat, mul(add(p, q), .5), (s, e, norm(cross(s, e))), (w / 2, L / 2, d / 2))


def build(asset):
    k = Kit(asset, 47); r = k.rng
    k.part = 'Estaca'
    vara(k, 'oak', (0, -.3, -.02), (.03, 1.72, 0), .085, .08)
    vara(k, 'plank', (-.80, 1.30, .015), (.78, 1.37, .015), .065, .07)
    k.part = 'Tunica'
    k.obox('redd', (.012, 1.17, .02), (X, Y, Z), (.215, .235, .135))
    k.obox('redd', (.012, .86, .02), (X, Y, Z), (.255, .10, .165))
    for i in range(7):        # barra rasgada
        x = -.21 + i * .072; h = r.uniform(.05, .15)
        for z in (.165, -.125): k.obox('redd', (x, .765 - h / 2, z), (X, Y, Z), (.03, h / 2 + .02, .014))
    k.obox('brim', (.012, .955, .02), (X, Y, Z), (.262, .028, .172))
    k.obox('saco', (.10, 1.20, .163), (norm((1, .12, 0)), norm((-.12, 1, 0)), Z), (.07, .08, .012))
    for s in (-1, 1):
        e = norm((s, .045 * s, 0)); u = norm(cross(Z, e))
        c = (.03 + s * .40, 1.335 + s * .015, .02); k.obox('redd', c, (e, u, Z), (.20, .085, .095))
        for i in range(9):
            a = tau * i / 9; p = (s * .60, 1.335 + s * .03 + .05 * cos(a), .02 + .05 * sin(a)); q = (s * (.73 + r.uniform(0, .10)), p[1] + .10 * cos(a) - .05, p[2] + .11 * sin(a)); vara(k, 'palha', p, q, .022, .02)
    for i in range(10):
        a = tau * i / 10; vara(k, 'palha', (.012 + .12 * sin(a), .80, .02 + .09 * cos(a)), (.012 + .2 * sin(a), .56 + r.uniform(0, .1), .02 + .15 * cos(a)), .024, .02)
    k.part = 'Cabeca'
    k.obox('saco', (.02, 1.62, .03), (norm((1, -.07, 0)), norm((.07, 1, 0)), Z), (.145, .155, .14))
    k.obox('brim', (.02, 1.455, .03), (X, Y, Z), (.10, .022, .10))
    for s in (-1, 1): k.obox('coal', (.02 + s * .06, 1.645 - s * .004, .172), (X, Y, Z), (.024, .024, .008))
    for i in range(5): k.obox('coal', (-.05 + i * .035, 1.553 + abs(i - 2) * .009, .1715), (X, Y, Z), (.011, .022, .007))
    for i in range(9): a = tau * i / 9 + .2; vara(k, 'palha', (.02 + .11 * sin(a), 1.735, .03 + .11 * cos(a)), (.02 + .20 * sin(a), 1.60 + r.uniform(-.03, .05), .03 + .19 * cos(a)), .022, .018)
    n = 9; t = norm((-.10, 1, .06))
    def anel(raio_, y): return [(.02 + raio_ * sin(tau * i / n) - .10 * (y - 1.76), y + .10 * raio_ * sin(tau * i / n) - .06 * raio_ * cos(tau * i / n), .03 + raio_ * cos(tau * i / n)) for i in range(n)]
    k.prism('palha', anel(.30, 1.755), (0, .035, 0)); k.prism('brim', anel(.168, 1.785), (0, .05, 0))
    k.prism('palha', anel(.155, 1.79), (-.02, .16, 0)); k.prism('palha', anel(.095, 1.945), (-.02, .07, 0))
    return k.b
