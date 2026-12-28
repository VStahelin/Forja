"""Castelo de Corvalto, no alto do morro (28/12/2026).

Mesma composição do castelo da cena 2 da abertura (mr_lib/castelo.py): torre principal com quatro torrinhas, telhado
de duas águas e agulha, torres redondas de telhado em cone e portaria entre meias torres. A pedra é a da muralha da vila
(mr_lib/muralha.py): mesmas fiadas de 0,5 m, juntas, atlas e pintura, para torre e muro emendarem sem troca de material.
A telha é a ardósia das casas.

Medidas em metros (16 unidades = 1 m), frente em +Z, chão em Y = 0. As peças de fora descem abaixo de Y = 0 (SAIA), para
o barranco não mostrar vão. O muro tem 6 m e entra nas torres; as fiadas caem na mesma altura em todas as peças.
"""
from __future__ import annotations

from math import atan, atan2, ceil, cos, hypot, pi, radians, sin, tan, tau

from mr_lib.muralha import Kit as KitBase, Face, GAP, COURSE, add, mul, sub, dot, cross, norm, arch, merlons, corbel, torch

SAIA = -4.0
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
FACES = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


class Kit(KitBase):
    """Kit da muralha com origem deslocável, para montar várias torres na mesma peça."""
    o = (0.0, 0.0, 0.0)

    def solid(self, mat, verts, faces):
        super().solid(mat, [add(v, self.o) for v in verts], faces)

    def cunha(self, mat, c, axes, half, abre=0.0, desce=0.0):
        """Caixa em cunha. `abre` alarga o eixo 0 na face +2; `desce` alarga o eixo 2 na ponta +0 (telha de cone)."""
        e = 0.0006 + 0.00004 * ((self.n * 7919) % 157); v = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    a = sx * (half[0] + e + (abre if sz > 0 else 0)); b = sy * (half[1] + e); d = sz * (half[2] + e + (desce if sx > 0 else 0))
                    v.append(tuple(c[k] + a * axes[0][k] + b * axes[1][k] + d * axes[2][k] for k in range(3)))
        self.solid(mat, v, FACES)


def raio(a, r, y=0.0):
    return (r * sin(a), y, r * cos(a))


def eixos(a):
    """Tangente, vertical e normal do ponto no ângulo a (0 = frente)."""
    return (cos(a), 0, -sin(a)), Y, (sin(a), 0, cos(a))


def pedra(k, mat, a0, a1, y0, y1, r0, r1):
    """Aduela de parede redonda entre dois ângulos e dois raios."""
    a, h = (a0 + a1) / 2, (a1 - a0) / 2; m = cos(h)
    li, le = r0 * sin(h) - GAP, r1 * sin(h) - GAP
    k.cunha(mat, raio(a, (r0 + r1) / 2 * m, (y0 + y1) / 2), eixos(a), (li, (y1 - y0) / 2 - GAP, (r1 - r0) / 2 * m), le - li)


def cilindro(k, r, y0, y1, comp=1.0, esp=.45, mat='block', sobra=.035, fiada=COURSE):
    """Parede redonda em fiadas travadas, na mesma altura das fiadas do muro. O núcleo fecha o fundo das juntas."""
    n = max(8, round(tau * r / comp)); c = round(y0 / fiada)
    while c * fiada < y1 - 1e-6:
        g = (c % 2) * pi / n
        ks = [0.0] + [k.rng.uniform(-.16, .16) * tau / n for _ in range(n - 1)]
        cortes = [g + tau * i / n + ks[i] for i in range(n)]; cortes.append(cortes[0] + tau)
        for a0, a1 in zip(cortes, cortes[1:]): pedra(k, mat, a0, a1, c * fiada, min(y1, (c + 1) * fiada), r - esp, r + k.rng.uniform(0, sobra))
        c += 1
    nucleo(k, r - .05, y0, y1, n)


def nucleo(k, r, y0, y1, n=12):
    n = min(n, 14); k.prism('core', [raio(tau * i / n, r * .985, y0) for i in range(n)], (0, y1 - y0, 0))


def faixa(k, r, y, h=.3, n=None, mat='trim', esp=.5):
    n = n or max(8, round(tau * r / 1.3))
    for i in range(n): pedra(k, mat, tau * i / n, tau * (i + 1) / n, y, y + h, r - esp, r)


def coroa(k, r, y, sai=.42):
    """Mísulas, parapeito em balanço e ameias em volta de uma torre redonda. Devolve o piso de cima."""
    n = max(8, round(tau * r / .95))
    for i in range(n):
        a = tau * i / n; f = face(k, a, r)
        for t in range(3): f.block('trim', -.15, .15, y - .51 + .17 * t + GAP, y - .34 + .17 * t, -.3, sai * (t + 1) / 3 - .02)
    R = r + sai; cilindro(k, R, y, y + 1.0, 1.1, .42)
    m = max(6, round(tau * R / 1.75))
    for i in range(m):
        a = tau * i / m; h = .56 * pi / m
        for q in range(2): pedra(k, 'block', a - h, a + h, y + 1.0 + .4 * q, y + 1.4 + .4 * q, R - .42, R + k.rng.uniform(0, .03))
        pedra(k, 'trim', a - h * 1.1, a + h * 1.1, y + 1.8, y + 1.92, R - .46, R + .05)
    return y + 1.0


def face(k, a, r, c=(0, 0, 0)):
    u, _, n = eixos(a); return Face(k, add(c, mul(n, r)), u, n)


def cone(k, r, y, alt, beiral=.45, passo=.55):
    """Telhado em ponta coberto de ardósia, em fiadas travadas, com a linha levemente arqueada e remate de ferro e latão."""
    n0 = max(10, round(tau * (r + beiral) / .72)); m = max(5, round(hypot(alt, r) / passo)); q = 1.14
    raio_em = lambda t: (r + beiral) * (1 - t) ** q + .05
    f = max(8, min(16, n0 // 2))
    for i in range(5):
        a, b = i / 5, (i + 1) / 5; A, B = raio_em(a) * .955, max(.02, raio_em(b) * .955)
        v = [raio(tau * j / f, A, y + alt * a) for j in range(f)] + [raio(tau * j / f, B, y + alt * b) for j in range(f)]
        k.solid('oak', v, [(0, j, j + 1) for j in range(1, f - 1)] + [(f, f + j, f + j + 1) for j in range(1, f - 1)] + [(j, (j + 1) % f, f + (j + 1) % f, f + j) for j in range(f)])
    for i in range(m):
        t0, t1 = i / m, min(1.0, (i + 1.35) / m); r0, r1 = raio_em(t0), raio_em(t1); y0, y1 = y + alt * t0, y + alt * t1
        n = max(6, round(n0 * r0 / (r + beiral))) if i < m - 1 else 6
        L = hypot(r0 - r1, y1 - y0); g = (i % 2) * pi / n
        for j in range(n):
            a = tau * j / n + g; h = pi / n; s = k.rng.uniform(-.02, .03)
            baixo, alto = raio(a, r0 * cos(h) + .05 + s, y0 - .03), raio(a, r1 * cos(h) + .01, y1)
            d = norm(sub(baixo, alto)); u = eixos(a)[0]; w = norm(cross(u, d)); w = w if w[1] > 0 else mul(w, -1)
            li, le = r1 * tan(h) * .98, r0 * tan(h) * .98
            k.cunha('slate', mul(add(baixo, alto), .5), (d, w, u), (L / 2, .035, max(.03, li)), desce=le - max(.03, li))
    nb = max(8, round(tau * r / .8))
    for i in range(nb): face(k, tau * i / nb, r).block('oak', -.07, .07, y - .16, y + .0, -.2, beiral * .8)
    t = y + alt
    k.obox('iron', (0, t + .1, 0), (X, Y, Z), (.12, .28, .12)); k.obox('brass', (0, t + .5, 0), (norm((1, 0, 1)), Y, norm((-1, 0, 1))), (.17, .17, .17)); k.obox('iron', (0, t + 1.0, 0), (X, Y, Z), (.035, .5, .035))
    return t + 1.4


def bandeira(k, y, comp=2.2, alt=1.0, mastro=2.4, a=.5, cor='red'):
    """Flâmula de gomos, ondulada, no alto da torre."""
    k.obox('oak', (0, y + mastro / 2 - .8, 0), (X, Y, Z), (.05, mastro / 2 + .4, .05)); top = y + mastro - .5; d = (cos(a), 0, sin(a)); n = (-sin(a), 0, cos(a)); N = 6
    for i in range(N):
        g = .5 * sin(i * 1.3 + .4); u = norm(add(d, mul(n, g * .7))); c = add(mul(d, .1 + comp / N * (i + .5)), mul(n, .16 * sin(i * 1.3))); h = alt * (1 - .1 * i) / 2
        k.obox(cor if i % 3 != 1 else 'brass' if cor == 'gold' else 'redd', add(c, (0, top - .04 * i, 0)), (u, Y, norm(cross(u, Y))), (comp / N * .56, h, .035))


def janela(f, t, y, w=.62, h=1.7, acesa=True, arco=True):
    """Janela alta aplicada na parede: moldura de cantaria com arco, vidraça recuada, pinázios e peitoril."""
    k = f.k; s = w / 2; ye = y + h - (s if arco else 0); m = 'glow' if acesa else 'glass'; e = .16; q = .20
    f.block(m, t - s, t + s, y, ye, -.05, .05)
    if arco:
        f.poly(m, [(t + (s + .035) * cos(a), ye - .012 + (s + .035) * sin(a)) for a in (pi, pi * .75, pi * .5, pi * .25, 0)], -.05, .05); na = 5
        for i in range(na):
            a0, a1 = pi * (1 - i / na), pi * (1 - (i + 1) / na); z = .05 if i == na // 2 else 0
            f.poly('trim', [(t + s * cos(a0), ye + s * sin(a0)), (t + s * cos(a1), ye + s * sin(a1)), (t + (s + e + z) * cos(a1), ye + (s + e + z) * sin(a1)), (t + (s + e + z) * cos(a0), ye + (s + e + z) * sin(a0))], -.1 - .012 * (i % 2) - z, q + z + .008 * (i % 2))
    else: f.block('trim', t - s - e, t + s + e, y + h, y + h + .22, -.1, q + .02)
    n = max(2, round((ye - y) / .5))
    for l in (-1, 1):
        for i in range(n): f.block('trim', t + l * s, t + l * (s + e + .05 * (i % 2)), y + (ye - y) * i / n + .008, y + (ye - y) * (i + 1) / n - .008, -.1, q - .02 * (i % 2))
    f.block('trim', t - s - e - .08, t + s + e + .08, y - .2, y, -.1, q + .1)
    if w > .4: f.block('iron', t - .025, t + .025, y, ye + s * .9, .04, .09)
    for i in range(1, max(2, round(h / .55))): f.block('iron', t - s, t + s, y + .55 * i - .02, y + .55 * i + .02, .04, .085)


def seteira(f, t, y, h=1.0): janela(f, t, y, .2, h, False, False)


def torre(k, r, alt, teto, base=SAIA, janelas=(), seteiras=(), flamula=0, faixas=(), tambor=1.6, comp=1.0, conico=True):
    """Torre redonda completa: embasamento, corpo, cordões, coroa de ameias, tambor recuado e telhado em cone."""
    k.part = 'Base'; cilindro(k, r + .28, base, .5, 1.3, .6, 'base'); cilindro(k, r + .14, .5, 1.0, 1.2, .5, 'base')
    k.part = 'Corpo'; cilindro(k, r, 1.0, alt, comp)
    for y in faixas: faixa(k, r + .11, y)
    for a, y, w, h, ac in janelas: janela(face(k, radians(a), r), 0, y, w, h, ac)
    for a, y in seteiras: seteira(face(k, radians(a), r), 0, y)
    k.part = 'Coroa'; y = coroa(k, r, alt)
    if not conico: k.part = 'Telhado'; nucleo(k, r, y - .3, y); bandeira(k, y, 2.4); return y
    k.part = 'Tambor'; cilindro(k, r - .25, y - .5, y + tambor, .9, .4); ri = r - .25
    for a in (-50, 0, 50): janela(face(k, radians(a), ri), 0, y + .55, .36, .8, True, False)
    k.part = 'Telhado'; t = cone(k, ri, y + tambor, teto)
    if flamula: k.part = 'Bandeira'; bandeira(k, t, flamula)
    return t


def parede(k, meia, z, a, y0, y1, cunhal=.45, furos=(), mats=('block',), comp=(.85, 1.05, 1.3, 1.6), sai=0.0):
    """Pano reto de um corpo retangular; fiadas alternadas entram no canto do pano vizinho."""
    u, _, n = eixos(a); f = Face(k, mul(n, z), u, n); par = round(a / (pi / 2)) % 2
    f.lay(lambda c: (-meia, meia) if (c + par) % 2 == 0 else (-meia + cunhal, meia - cunhal), y0, y1, holes=furos, mat=mats[0], depth=cunhal, out=sai, lengths=comp)
    return f


def caixa_pedra(k, W, P, y0, y1, **kw):
    k.aabb('core', -W + .06, W - .06, y0, y1, -P + .06, P - .06); return [parede(k, W if i % 2 == 0 else P, P if i % 2 == 0 else W, i * pi / 2, y0, y1, **kw) for i in range(4)]


def ameias(k, W, P, y, sai=.4):
    """Mata-cães e ameias em volta de um corpo retangular."""
    for i in range(4):
        m, z = (W, P) if i % 2 == 0 else (P, W); a = i * pi / 2; u, _, n = eixos(a); f = Face(k, mul(n, z), u, n); q = max(3, round(2 * m / .95))
        for j in range(q + 1): corbel(k, f, -m + .15 + j * (2 * m - .3) / q, y, .28, sai - .02)
        R = m + sai; g = Face(k, mul(n, z + sai), u, n); d = .42 if i % 2 else 0
        g.lay(lambda c: (-R + d, R - d), y, y + 1.0, depth=.42, lengths=(.9, 1.1, 1.4)); c = max(2, round(2 * R / 1.8)); L = 2 * R / c
        merlons(g, -R + L * .22 + (d if c < 4 else 0), R - L * .22 - (d if c < 4 else 0), y + 1.0, y + 1.9, c, L * .56, .42)
    k.aabb('core', -W - .1, W + .1, y - .1, y + .12, -P - .1, P + .1)
    return y + 1.0


def duas_aguas(k, W, P, y, caimento, beiral=.4, passo=.55, empena=.5, miolo=None):
    """Telhado de duas águas com cumeeira em X e empenas de pedra em degraus. Devolve a altura da cumeeira."""
    H = P * caimento; th = atan(caimento); L = (P + beiral) / cos(th); topo = (0, y + H, 0)
    M = miolo or W - .05      # meio comprimento do miolo de madeira; menor que W quando a empena fica recuada
    k.prism('oak', [(-M, y - .02, -P), (-M, y - .02, P), (-M, y + H - .02, 0)], (2 * M, 0, 0))
    for s in (-1, 1):
        d, n = (0, -sin(th), s * cos(th)), (0, cos(th), s * sin(th)); lo = L + .05
        while lo > .15:
            hi = max(0.0, lo - passo * 1.3); a = -W - .02; imp = round(lo / passo) % 2
            while a < W - .05:
                b = min(W + .02, a + (k.rng.choice((.8, 1.0, 1.25)) if a > -W or not imp else .5)); b = W + .02 if W - b < .35 else b
                p, q = add(add(topo, mul(d, hi)), mul(n, .05)), add(add(topo, mul(d, lo + k.rng.uniform(-.03, .03))), mul(n, .12 + k.rng.uniform(-.01, .02))); e = norm(sub(q, p)); w = norm(cross(X, e)); w = w if w[1] > 0 else mul(w, -1)
                c = mul(add(p, q), .5); k.obox('slate', ((a + b) / 2, c[1], c[2]), (e, w, X), (hypot(*sub(q, p)) / 2, .035, (b - a) / 2 - .006)); a = b
            lo -= passo
    r = .7071; k.obox('slate', (0, y + H + .12, 0), ((0, r, r), (0, r, -r), X), (.14, .14, W))
    if empena:
        for s in (-1, 1):
            yy = y - .47
            while yy < y + H + .3:
                z = max(.45, (y + H - yy) / caimento + .28); f = Face(k, (s * (W + empena / 2), 0, 0), (0, 0, -s), (s, 0, 0)); f.lay(lambda c: (-z, z), yy, yy + .5, depth=empena, out=empena / 2 - .06, lengths=(.8, 1.0, 1.3))
                f.block('trim', -z - .04, -z + .4, yy + .5, yy + .6, -empena / 2 - .04, empena / 2 + .06); f.block('trim', z - .4, z + .04, yy + .5, yy + .6, -empena / 2 - .04, empena / 2 + .06); yy += .5
    return y + H


def contraforte(k, f, t, alt, w=.55, sai=.85):
    y = -.0
    for y1, d in ((alt * .45, sai), (alt * .78, sai * .68), (alt, sai * .4)):
        i = 0
        while y < y1 - 1e-6: ye = min(y1, y + .5); f.block('block', t - w + GAP, t + w - GAP, y + GAP, ye - GAP, -.1, d + k.rng.uniform(0, .03)); y = ye
        k.prism('trim', [f.P(t - w - .04, y1, -.1), f.P(t - w - .04, y1, d + .06), f.P(t - w - .04, y1 + .45, d * .55), f.P(t - w - .04, y1 + .45, -.1)], mul(f.u, 2 * w + .08))


# -- peças ------------------------------------------------------------------------------------

def muro(k, tipo):
    """Lance de 6 m da muralha do castelo: 7 m até o passadiço e 9 m com as ameias."""
    k.part = 'Muro'; H = 7.0; T = 1.1; f = Face(k, (0, 0, T), X, Z); b = Face(k, (0, 0, -T), (-1, 0, 0), (0, 0, -1)); k.aabb('core', -3, 3, SAIA, H, -T + .05, T - .05)
    sp = lambda c: (-3, 3) if c % 2 == 0 else (-3 + .45, 3 + .45); bs = lambda c: tuple(sorted((-sp(c)[0], -sp(c)[1])))
    f.lay(sp, SAIA, .5, mat='base', depth=.7, out=.28, lengths=(1.0, 1.25, 1.5)); f.lay(sp, .5, 1.0, mat='base', depth=.55, out=.14, lengths=(.9, 1.1, 1.3)); f.lay(sp, 1.0, H - .25); b.lay(bs, SAIA + 3, H)
    k.part = 'Coroa'; f.block('trim', -3 + GAP, 3 - GAP, H - .25, H, -.4, .12)
    for i in range(7): corbel(k, f, -2.6 + i * 5.2 / 6, H + .4, .28, .36)
    k.aabb('trim', -3, 3, H - .05, H + .04, -T, T); g = Face(k, (0, 0, T + .38), X, Z); g.lay(lambda c: (-3, 3), H + .4 - .4, H + 1.0, depth=.42, lengths=(.8, 1.0, 1.3))
    for x in (-2, 0, 2): merlons(g, x - .56, x + .56, H + 1.0, H + 1.9, 1, 1.12, .42)
    for a in (-3, 1.5): b.block('trim', a, a + (1.5 if a > 0 else 4.5) - GAP, H, H + .4, -.3, .04)
    if tipo == 1:
        for x in (-1.5, 1.5): seteira(f, x, 3.4, 1.1)
    else: contraforte(k, f, 0, 5.6); janela(f, -1.75, 3.3, .42, 1.3); janela(f, 1.75, 3.3, .42, 1.3)


def portaria(k):
    """Portaria: arco com grade erguida entre duas meias torres de telhado em cone e o salão do porteiro por cima."""
    HW, SP, B, ZB, TOP = 2.1, 2.9, 3.7, 2.2, 9.5
    k.part = 'Corpo'
    for s in (-1, 1): k.aabb('core', *sorted((s * (HW + .25), s * B)), -1.0, TOP, -ZB + .05, ZB - .05)
    k.aabb('core', -HW - .3, HW + .3, SP + HW + .3, TOP, -ZB + .05, ZB - .05)
    for z in (1, -1):
        f = Face(k, (0, 0, z * ZB), (z, 0, 0), (0, 0, z)); f.lay(lambda c: (-B, B), 0, TOP, holes=[(-HW - .65, HW + .65, -.1, 6.0)]); arch(k, f, HW, SP, .65, 11, .6, y_top=6.0)
        for s in (-1, 1):
            for i in range(6): f.block('trim', *sorted((s * HW, s * (HW + .65 - .16 * (i % 2)))), SP * i / 6 + GAP, SP * (i + 1) / 6 - GAP, -.6, .06 + .02 * (i % 2)); f.block('block', *sorted((s * (HW + .47), s * (HW + .65))), SP * i / 6 + GAP, SP * (i + 1) / 6 - GAP, -.4, .02)
            f.block('trim', *sorted((s * (HW - .1), s * (HW + .75))), SP - .2, SP, -.6, .14)
        f.block('trim', -B, B, 6.3, 6.55, -.3, .12)
        for x in (-1.5, 1.5): janela(f, x, 7.0, .7, 1.7)
    for s in (-1, 1): Face(k, (s * HW, 0, 0), (0, 0, -s), (-s, 0, 0)).lay(lambda c: (-1.65, 1.65), 0, SP, depth=.35)
    for q, (z0, z1, n) in enumerate(((-1.55, 0.0, 9), (0.0, 1.55, 10))):
        for i in range(n):
            a0, a1 = pi * i / n, pi * (i + 1) / n; R = HW + .32; k.prism('block', [(HW * cos(a0), SP + HW * sin(a0), z0 + GAP), (HW * cos(a1), SP + HW * sin(a1), z0 + GAP), (R * cos(a1), SP + R * sin(a1), z0 + GAP), (R * cos(a0), SP + R * sin(a0), z0 + GAP)], (0, 0, z1 - z0 - 2 * GAP))
    k.part = 'Grade'
    for i in range(9): x = -1.84 + .46 * i; k.aabb('iron', x - .045, x + .045, 3.7, 5.3, .75, .84); k.prism('iron', [(x - .045, 3.7, .75), (x + .045, 3.7, .75), (x, 3.45, .75)], (0, 0, .09))
    for y in (3.95, 4.45, 4.9): k.aabb('iron', -2.0, 2.0, y - .045, y + .045, .73, .86)
    k.part = 'Coroa'; g = Face(k, (0, 0, ZB + .3), X, Z); f = Face(k, (0, 0, ZB), X, Z)
    for i in range(9): corbel(k, f, -B + .3 + i * (2 * B - .6) / 8, TOP, .28, .3)
    for z, h in ((ZB + .3, g), (-ZB, Face(k, (0, 0, -ZB), (-1, 0, 0), (0, 0, -1)))): h.lay(lambda c: (-B, B), TOP, TOP + 1.0, depth=.42, lengths=(.8, 1.1)); merlons(h, -B + 1.0, B - 1.0, TOP + 1.0, TOP + 1.9, 3, 1.0, .42)
    k.part = 'Estandarte'; f.block('oak', -.8, .8, 9.02, 9.12, .1, .3)
    for i in range(3): f.block(('red', 'redd', 'red')[i], -.72 + .48 * i, -.24 + .48 * i, 6.75 - (.0 if i == 1 else -.2), 9.05, .14 + .01 * (i % 2), .2 + .012 * (i % 2))
    f.poly('brass', [(0, 7.45), (.28, 7.9), (0, 8.35), (-.28, 7.9)], .18, .25)
    for s in (-1, 1): torch(k, f, s * 3.05, 2.0)
    for s in (-1, 1):
        k.o = (s * 5.6, 0, 0)
        torre(k, 2.8, 11.0, 6.4, -1.5, janelas=((s * -22, 4.6, .42, 1.3, True), (s * 26, 7.6, .42, 1.3, True)), seteiras=((s * 14, 2.0), (s * -30, 8.6)), faixas=(6.25,), flamula=1.6)
    k.o = (0, 0, 0)


def principal(k):
    """Torre principal: corpo de 18 × 14 m com torrinhas nos cantos, salão de janelas altas e telhado de duas águas. Torrinhas e agulha são peças à parte."""
    W, P, H = 9.0, 7.0, 17.0
    k.part = 'Base'; caixa_pedra(k, W + .28, P + .28, -1.0, .5, mats=('base',), comp=(1.1, 1.4, 1.7), cunhal=.6); caixa_pedra(k, W + .14, P + .14, .5, 1.0, mats=('base',), comp=(1.0, 1.3, 1.6), cunhal=.5)
    k.part = 'Corpo'; fr, di, tr, es = caixa_pedra(k, W, P, 1.0, H, comp=(1.0, 1.3, 1.6, 1.9))
    for f, m in ((fr, W), (di, P), (tr, W), (es, P)):
        for y in (5.6, 10.6): f.block('trim', -m - .1, m + .1, y, y + .3, -.3, .14)
    k.part = 'Fachada'
    for s in (-1, 1): contraforte(k, fr, s * 3.35, 14.5)
    for x in (-5.4, 0, 5.4): janela(fr, x, 11.6, 1.5, 4.0)
    for x in (-6.1, -4.7, 4.7, 6.1): janela(fr, x, 6.8, .62, 2.2, x != -4.7)
    for x in (-1.0, 1.0): janela(fr, x, 7.0, .8, 2.6)
    for f in (di, es):
        for x in (-3.0, 0, 3.0): janela(f, x, 11.8, .9, 3.2, x != 0)
        for x in (-2.8, 2.8): janela(f, x, 6.8, .62, 2.0)
    for x in (-5, 0, 5): janela(tr, x, 11.8, .9, 3.0)
    # portal: arco fundo, porta de duas folhas e escada
    arco = [(1.45 * cos(a), 3.1 + 1.45 * sin(a)) for a in [pi * i / 8 for i in range(9)]]
    fr.block('plank', -1.45, 1.45, .6, 3.1, .02, .08); fr.poly('plank', arco, .02, .08); fr.block('iron', -.03, .03, .6, 4.5, .07, .12)
    for y in (1.3, 2.7): fr.block('iron', -1.4, 1.4, y - .06, y + .06, .07, .13)
    for i in range(9):
        a0, a1 = pi * i / 9, pi * (i + 1) / 9; R = 2.0 + (.12 if i == 4 else 0); fr.poly('trim', [(1.45 * cos(a0), 3.1 + 1.45 * sin(a0)), (1.45 * cos(a1), 3.1 + 1.45 * sin(a1)), (R * cos(a1), 3.1 + R * sin(a1)), (R * cos(a0), 3.1 + R * sin(a0))], -.1, .42 + .03 * (i % 2))
    for s in (-1, 1):
        for i in range(5): fr.block('trim', *sorted((s * 1.45, s * (2.0 + .1 * (i % 2)))), .5 * i + .6 + GAP, .5 * i + 1.1 - GAP, -.1, .42 + .02 * (i % 2))
    for i in range(4): k.aabb('trim', -2.6 - .3 * i, 2.6 + .3 * i, -.2, .6 - .15 * i, P + .2, P + 1.3 + .38 * i)
    for s in (-1, 1): torch(k, fr, s * 2.45, 2.6)
    k.part = 'Estandartes'
    for s in (-1, 1):
        fr.block('oak', s * 3.35 - .6, s * 3.35 + .6, 10.2, 10.3, .75, .95)
        for i in range(3): fr.block(('red', 'redd', 'red')[i], s * 3.35 - .54 + .36 * i, s * 3.35 - .18 + .36 * i, 6.3 + (.25 if i != 1 else 0), 10.22, .80 + .01 * (i % 2), .86 + .012 * (i % 2))
        fr.poly('brass', [(s * 3.35, 7.9), (s * 3.35 + .26, 8.4), (s * 3.35, 8.9), (s * 3.35 - .26, 8.4)], .84, .91)


def principal_telhado(k):
    """Alto da torre principal: mata-cães, ameias, telhado de duas águas e mansardas. Assenta no corpo, com o mesmo pivô."""
    W, P, H = 9.0, 7.0, 17.0
    k.part = 'Coroa'; y = ameias(k, W, P, H)
    k.part = 'Telhado'; duas_aguas(k, W - 1.3, P - .9, y - .4, 1.12)
    for x in (-4.6, 4.6):       # mansardas
        k.o = (x, 0, P - 3.0); f = Face(k, (0, 0, 1.0), X, Z); k.aabb('core', -.8, .8, y + .2, y + 2.6, -1.5, .9); f.lay(lambda c: (-.9, .9), y, y + 2.6, depth=.3, lengths=(.6, .9)); janela(f, 0, y + .8, .6, 1.4)
        f.poly('block', [(-.9, y + 2.6), (.9, y + 2.6), (0, y + 3.7)], -.3, .02)
        for s in (-1, 1): a = norm((s, -1.2, 0)); k.obox('slate', (s * .53, y + 3.17, -.3), (a, norm((s * 1.2, 1, 0)), Z), (.88, .05, 1.55))
        k.o = (0, 0, 0)


def torrinha(k, h, teto, frente):
    """Torrinha de canto da torre principal; as fiadas descem até o chão junto com as do corpo."""
    k.part = 'Corpo'; cilindro(k, 1.98, -1.0, .5, 1.1, .5, 'base'); cilindro(k, 1.8, .5, h, .95)
    for y in (5.6, 10.6, 17.5): faixa(k, 1.9, y, .28)
    for y in frente: janela(face(k, 0, 1.8), 0, y, .4, 1.4)
    k.part = 'Telhado'; faixa(k, 2.05, h - .3, .34); cone(k, 1.95, h, teto, .35)


def agulha(k):
    """Torre fina do meio do telhado, a mais alta do castelo. Y = 0 é o piso do telhado da torre principal (17 m)."""
    k.part = 'Corpo'; cilindro(k, 2.5, 2, 10.5, .95)
    for a in (-90, -45, 0, 45, 90): janela(face(k, radians(a), 2.5), 0, 7.2, .55, 2.0)
    y = coroa(k, 2.5, 10.5); cilindro(k, 2.2, y - .4, y + 1.2, .9); k.part = 'Telhado'; t = cone(k, 2.2, y + 1.2, 8.2, .4); k.part = 'Bandeira'; bandeira(k, t, 3.0, 1.2, 2.8)


def palacio(k):
    """Ala do palácio: salão comprido de dois pisos com contrafortes, janelas altas e telhado de duas águas."""
    W, P, H = 6.0, 4.4, 9.5
    k.part = 'Base'; caixa_pedra(k, W + .25, P + .25, -1.0, .5, mats=('base',), comp=(1.1, 1.4), cunhal=.5); k.part = 'Corpo'; fr, di, tr, es = caixa_pedra(k, W, P, .5, H)
    for f, m in ((fr, W), (tr, W), (di, P), (es, P)): f.block('trim', -m - .08, m + .08, 4.2, 4.45, -.3, .12); f.block('trim', -m - .1, m + .1, H - .3, H, -.3, .2)
    k.part = 'Fachada'
    for x in (-4.0, 0, 4.0): janela(fr, x, 5.1, 1.15, 3.3); janela(fr, x, 1.6, .6, 1.5, x != 0); janela(tr, x, 5.1, .9, 3.0)
    for x in (-2.0, 2.0, -5.7, 5.7): contraforte(k, fr, x, 7.6, .4, .7)
    for f in (di, es):
        for x in (-1.9, 1.9): janela(f, x, 5.1, .9, 2.8)
    k.part = 'Telhado'; t = duas_aguas(k, W - .3, P + .1, H, 1.15); k.part = 'Mansarda'
    for x in (-3.2, 0, 3.2):
        k.o = (x, 0, P - 1.6); f = Face(k, (0, 0, 1.0), X, Z); k.aabb('core', -.6, .6, H, H + 1.9, -1.4, .95); f.lay(lambda c: (-.7, .7), H, H + 2.0, depth=.3, lengths=(.5, .8)); janela(f, 0, H + .6, .5, 1.1); f.poly('block', [(-.7, H + 2), (.7, H + 2), (0, H + 2.9)], -.3, .02)
        for s in (-1, 1): k.obox('slate', (s * .43, H + 2.47, -.3), (norm((s, -1.2, 0)), norm((s * 1.2, 1, 0)), Z), (.74, .05, 1.5))
        k.o = (0, 0, 0)
    k.part = 'Chamine'; k.o = (3.6, 0, -1.8); y = H + 1; i = 0
    while y < t + 1.2: k.aabb('trim' if i % 2 else 'block', -.6 - .02 * (i % 2), .6 + .02 * (i % 2), y, y + .5 - GAP, -.45, .45); y += .5; i += 1
    k.aabb('trim', -.72, .72, y, y + .2, -.57, .57); k.aabb('void', -.4, .4, y + .2, y + .24, -.28, .28); k.o = (0, 0, 0)


def torre_canto(k): torre(k, 3.4, 11.5, 6.8, janelas=((-24, 7.6, .55, 1.6, True), (22, 4.6, .45, 1.4, True), (0, 8.6, .55, 1.6, True), (90, 7.8, .5, 1.5, True), (-90, 7.8, .5, 1.5, True)), seteiras=((-6, 2.4), (46, 7.9), (-50, 4.2)), faixas=(6.75,), flamula=2.0)


def torre_alta(k): torre(k, 3.2, 21.5, 8.4, janelas=((-20, 9.0, .5, 1.6, True), (18, 13.2, .55, 1.7, True), (-32, 17.6, .6, 1.9, True), (0, 18.0, .6, 1.9, True), (32, 17.6, .6, 1.9, True), (90, 14, .5, 1.6, True), (-90, 14, .5, 1.6, True)), seteiras=((4, 5.4), (-44, 13.0)), faixas=(7.75, 15.75), flamula=2.4)


def torre_esguia(k):
    torre(k, 2.5, 25.5, 8.8, janelas=((14, 10.0, .45, 1.5, True), (-18, 15.4, .5, 1.6, True), (-26, 21.8, .55, 1.9, True), (6, 22.0, .55, 1.9, True), (-90, 20, .5, 1.6, True)), seteiras=((-8, 6), (30, 13)), faixas=(7.75, 19.25), flamula=1.8)
    a = radians(58); k.o = add(raio(a, 2.75), (0, .06, 0)); k.part = 'Guarita'       # torrinha pendurada
    for i in range(4): cilindro(k, .35 + .26 * i, 15.2 + .5 * i, 15.7 + .5 * i, .7, .3 + .22 * i, 'trim')
    cilindro(k, 1.25, 17.2, 21.0, .8, .35); faixa(k, 1.38, 17.2, .25)
    for g in (15, 80): janela(face(k, radians(g), 1.25), 0, 18.4, .36, 1.2)
    faixa(k, 1.42, 20.7, .3); cone(k, 1.35, 21.0, 3.8, .3); k.o = (0, 0, 0)


PECAS = {'env_castelo_corvalto_principal_telhado_01': (principal_telhado, 89), 'env_castelo_corvalto_torrinha_01': (lambda k: torrinha(k, 23.0, 6.0, (3.0, 8.0, 13.4, 20.4)), 73), 'env_castelo_corvalto_torrinha_02': (lambda k: torrinha(k, 20.5, 6.4, (3.0, 8.0, 13.4, 18.2)), 79), 'env_castelo_corvalto_agulha_01': (agulha, 83),
         'env_castelo_corvalto_principal_01': (principal, 41), 'env_castelo_corvalto_palacio_01': (palacio, 43), 'env_castelo_corvalto_portaria_01': (portaria, 47), 'env_castelo_corvalto_muro_01': (lambda k: muro(k, 1), 53),
         'env_castelo_corvalto_muro_02': (lambda k: muro(k, 2), 59), 'env_castelo_corvalto_torre_canto_01': (torre_canto, 61), 'env_castelo_corvalto_torre_alta_01': (torre_alta, 67), 'env_castelo_corvalto_torre_esguia_01': (torre_esguia, 71)}


def build(asset: str):
    f, semente = PECAS[asset]; k = Kit(asset, semente); f(k); return k.b


def uv(modelo):
    """Mesma regra da muralha: pedra em atlas de 512 cheios a 16 px/m, ferro e madeira miúda a 32, luz à parte. Telha entra nos atlas de pedra."""
    import json, math
    from Tools.uv_builder import UVBuilder
    from mr_lib.muralha_uv import face_area, CAPACITY
    dados = json.load(open(modelo, encoding='utf-8')); u = UVBuilder(modelo, uv_scale=1, island_padding=1, packer='maxrects', max_size=512, require_integer_uvs=False).clear()
    miudo, luz, chapado = ('iron', 'brass', 'red', 'redd', 'plank'), ('glow', 'fire'), ('core', 'oak', 'void'); fundo = {'block': 'f4', 'base': 'f4', 'slate': 'f2'}; n, usado, tem = 1, 0.0, set()
    for e in dados['elements']:
        m = e['name'].split('_')[0]; tem.add(m)
        if m in miudo + luz + chapado: continue
        area = 0.0
        for f in e['faces'].values():
            if fundo.get(m) == f.get('model_as_code_source_face'): continue
            p = [e['vertices'][q] for q in f['vertices']]; area += face_area(p) + sum(math.dist(a, p[(i + 1) % len(p)]) for i, a in enumerate(p)) + 4
        if usado + area > CAPACITY * .74: n, usado = n + 1, 0.0
        usado += area; u.rule(element=e['name'], texture='pedra' if n == 1 else f'pedra{n}')
    for m in miudo:
        if m in tem: u.rule(element=m + '_*', density=2, texture='details')
    for m in luz:
        if m in tem: u.rule(element=m + '_*', texture='glow')
    for m in chapado:
        if m in tem: u.rule(element=m + '_*', texture='pedra', layout='flat', per='rule')
    for m, f in fundo.items():
        if m in tem: u.rule(element=m + '_*', face=f, layout='flat', per='rule')
    u.save(verbose=True)
