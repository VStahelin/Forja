"""Castelo do rei Theodrak, visto de longe nas cenas 2 e 3 da abertura (27/12/2026).

Peças soltas, em um quarto do tamanho: no Godot entram com escala 4 (4 unidades = 1 m). Frente em +Z, chão em Y = 0.
Torre partida em duas juntas: `Base` fica de pé, `Topo` racha no corte irregular, inclina e cai. As janelas acesas ficam nas
juntas `LuzBase` e `LuzTopo`, para a cena apagar cada uma. Bandeira na junta `Bandeira`.
"""
from __future__ import annotations

from math import atan2, cos, degrees, pi, radians, sin, sqrt, tau
import random

from mr_lib import aldeoes
from mr_lib.carroca_guerra import Em
from mr_lib.cavalo import Kit

aldeoes.PALETA.update(muro="9c9384", muroc="b9ae98", muroe="6f695f", miolo="3b3733", rocha="5f5a52", rochac="7c7567", rochae="403d3a", musgo="55633a",
                      telha="33485a", telhac="47637a", telhae="243441", laje="8a806f", lajee="6b6356", estand="8c2c26", estandc="b0402f", vidro="1c1f27")
MURO = ('muro', 'muro', 'muro', 'muroc', 'muroe', 'muro', 'muroc')
TELHA = ('telha', 'telha', 'telhac', 'telhae')


def gira(x, z, a):
    """Ponto da frente (+Z) levado para o ângulo a, em graus, em volta de Y."""
    s, c = sin(radians(a)), cos(radians(a)); return x * c + z * s, z * c - x * s


def anel(alvo, r, raio, y0, y1, n, esp=5.0, fiada=8.0, mats=MURO, falta=None):
    """Parede redonda em fiadas travadas. alvo(angulo, y) diz em que junta cada pedra entra, ou None."""
    i = 0; y = y0
    while y < y1 - .1:
        h = min(fiada, y1 - y)
        for k in range(n):
            a = 360 * (k + .5 * (i % 2)) / n; b = alvo(a, y + h / 2)
            if b is None: continue
            f = r.uniform(-.35, .45); x, z = gira(0, raio - esp / 2 + f, a)
            b(r.choice(mats), (x, y + h / 2, z), (2 * raio * sin(pi / n) * 1.07, h * .985, esp), (0, a, 0))
        y += h; i += 1


def janela(b, luz, raio, a, y, w=3.2, h=9.0, acesa=True):
    """Seteira alta com moldura clara, peitoril e arco de duas aduelas."""
    def p(x, yy, d): q = gira(x, raio + d, a); return q[0], yy, q[1]
    b('vidro', p(0, y, -.1), (w, h, 1.0), (0, a, 0))
    if acesa: luz('glow', p(0, y - .2, .35), (w * .72, h * .86, .6), (0, a, 0))
    for s in (-1, 1): b('muroc', p(s * (w / 2 + .7), y, .3), (1.5, h + 1, 1.8), (0, a, 0)); b('muroc', p(s * w * .3, y + h / 2 + .9, .4), (w * .78, 1.8, 1.9), (0, a, -s * 24))
    b('muroe', p(0, y - h / 2 - .8, .7), (w + 4, 1.5, 2.6), (0, a, 0))


def coroa(b, r, raio, y, n):
    """Mata-cães: mísulas, piso saliente e ameias."""
    R = raio + 4.2
    for k in range(n * 2):
        a = 180 * k / n; x, z = gira(0, raio + 1.6, a); b('muroe', (x, y - 2.2, z), (2.0, 5.0, 4.6), (18, a, 0))
    anel(lambda a, yy: b, r, R, y, y + 6, n, esp=6, fiada=6, mats=('muro', 'muroc'))
    for k in range(n):
        a = 360 * k / n; x, z = gira(0, R - 1.8, a); b(r.choice(('muro', 'muroc')), (x, y + 9.2, z), (2 * R * sin(pi / n) * .56, 7.0, 3.4), (0, a, 0))
        b('muroc', (x, y + 13.0, z), (2 * R * sin(pi / n) * .64, 1.2, 4.2), (0, a, 0))
    b('miolo', (0, y + 3, 0), (R * 1.35, 5, R * 1.35)); b('miolo', (0, y + 3, 0), (R * 1.35, 5, R * 1.35), (0, 45, 0))
    return y + 6


def cone(b, r, raio, y, alt, n, niveis=6):
    """Telhado em ponta: escamas grandes por fiada, com beiral e um leve arco na linha."""
    perfil = [(raio * (1 - t) ** 1.16 + .6, y + alt * t) for t in (i / niveis for i in range(niveis + 1))]
    for i in range(niveis):
        (r0, y0), (r1, y1) = perfil[i], perfil[i + 1]; L = sqrt((r0 - r1) ** 2 + (y1 - y0) ** 2); inc = degrees(atan2(r0 - r1, y1 - y0)); m = max(6, n - i)
        for k in range(m):
            a = 360 * (k + .5 * (i % 2)) / m; x, z = gira(0, (r0 + r1) / 2, a)
            b(r.choice(TELHA), (x, (y0 + y1) / 2, z), (2 * r0 * sin(pi / m) * 1.1, L * 1.12, 1.7), (-inc, a, r.uniform(-1.5, 1.5)))
        b('telhae', (0, (y0 + y1) / 2, 0), (r0 * 1.2, y1 - y0, r0 * 1.2), (0, 22, 0))
    for k in range(n): a = 360 * k / n; x, z = gira(0, raio + .4, a); b('muroe', (x, y - .3, z), (2 * raio * sin(pi / n) * 1.12, 1.6, 2.4), (0, a, 0))
    t = y + alt
    b('ouro', (0, t + 1.5, 0), (2.2, 4, 2.2), (0, 45, 0)); b('ouro', (0, t + 4.4, 0), (3.2, 2.4, 3.2), (0, 20, 0))
    return t + 5


def bandeira(k, pai, x, y, z, alt=18, comp=15, cor=('estand', 'estandc')):
    m = Em(k, pai); m('oak', (x, y + alt / 2, z), (1.1, alt, 1.1)); m('ouro', (x, y + alt + .8, z), (1.9, 1.9, 1.9), (0, 45, 0))
    f = Em(k, k.joint('Bandeira', pai, (x, y + alt - 5, z)))
    for i in range(5):       # ondula: cada gomo vira um pouco
        g = 16 * sin(i * 1.25 + .4); f(cor[i % 2], (x + 1.4 + comp / 5 * (i + .5), y + alt - 5 - .35 * i, z + 1.3 * sin(i * 1.25)), (comp / 5 * 1.12, 8.4 - 1.0 * i, .8), (0, g, -3 * i))


def torre(raio, alt, corte, teto, n=10, janelas=(), semente=1, flamula=16, telhado=True, anexo=None):
    def faz(k):
        r = random.Random(semente); base = Em(k, k.joint('Base', 'root', (0, 0, 0))); jt = k.joint('Topo', 'root', (0, corte, 0)); topo = Em(k, jt)
        lb, lt = Em(k, k.joint('LuzBase', 'root', (0, corte / 2, 0))), Em(k, k.joint('LuzTopo', jt, (0, corte, 0)))
        dente = [r.uniform(-9, 9) for _ in range(12)]; borda = lambda a: corte + dente[int(a / 30) % 12]
        anel(lambda a, y: base if y < borda(a) else topo, r, raio, 0, alt, n)
        anel(lambda a, y: base, r, raio + 2.6, 0, 16, n, mats=('muroe', 'rocha', 'muro'))                  # embasamento
        for y in (alt * .36, alt * .7): anel(lambda a, yy: base if yy < borda(a) else topo, r, raio + 1.1, y, y + 2.4, n, esp=3, fiada=2.4, mats=('muroc',))      # cordões
        for g in (0, 45):
            base('miolo', (0, (corte - 9) / 2, 0), (raio * 1.28, corte - 9, raio * 1.28), (0, g, 0)); topo('miolo', (0, (corte + 9 + alt) / 2, 0), (raio * 1.28, alt - corte - 9, raio * 1.28), (0, g, 0))
        for i in range(5): a = r.uniform(0, 360); x, z = gira(0, raio * .5, a); base('muroe', (x, corte - 6 + r.uniform(-3, 3), z), (6, 9, 5), (r.uniform(-20, 20), a, r.uniform(-20, 20)))      # entulho no corte
        for a, y, acesa in janelas: em = y > corte; janela(topo if em else base, lt if em else lb, raio, a, y, acesa=acesa)
        y = coroa(topo, r, raio, alt, n)
        if anexo: anexo(k, r, base, topo, lb, lt, corte)
        if telhado:
            anel(lambda a, yy: topo, r, raio - .5, y, y + 9, n, fiada=4.5)
            for a in (-36, 0, 36): janela(topo, lt, raio - .5, a, y + 5, 2.4, 4.6)
            y = cone(topo, r, raio + 2.4, y + 9, teto, n)
        else: y += 1
        bandeira(k, jt, 0, y - 1, 0, 16, flamula)
    return faz


def guarita(k, r, base, topo, lb, lt, corte):
    """Torrinha pendurada na lateral, com telhado próprio."""
    x0, z0 = gira(0, 21, 62)
    for i in range(6):
        for q in range(6):
            a = 60 * q + 30 * (i % 2); x, z = gira(0, 5.2, a); topo(r.choice(MURO), (x0 + x, 92 + 6 * i, z0 + z), (6.4, 5.9, 3), (0, a, 0))
    for i in range(3): topo('muroe', (x0 * (.92 - .07 * i), 86 - 4 * i, z0 * (.92 - .07 * i)), (10 - 2.6 * i, 4.4, 10 - 2.6 * i), (0, 62, 0))
    topo('miolo', (x0, 107, z0), (7, 34, 7), (0, 30, 0)); janela(Desloca(topo, x0, z0), Desloca(lt, x0, z0), 6.4, 20, 112, 2.2, 6)
    cone(Desloca(topo, x0, z0), r, 8.4, 127, 24, 8, 4)


class Desloca:
    def __init__(self, b, x, z): self.b, self.x, self.z = b, x, z
    def __call__(self, m, c, t, rot=(0, 0, 0)): self.b(m, (c[0] + self.x, c[1], c[2] + self.z), t, rot)


def parede(alvo, r, x0, x1, y0, y1, z, eixo=0, larg=13.0, fiada=8.0, esp=5.0, mats=MURO):
    """Pano de parede reto; eixo em graus gira o pano em volta de Y (0 = de frente)."""
    i = 0; y = y0
    while y < y1 - .1:
        h = min(fiada, y1 - y); x = x0 - (larg / 2 if i % 2 else 0)
        while x < x1 - .1:
            a, b = max(x, x0), min(x + larg, x1)
            if b - a > 1: p = gira((a + b) / 2, z + r.uniform(-.3, .4), eixo); alvo((a + b) / 2, y + h / 2)(r.choice(mats), (p[0], y + h / 2, p[1]), (b - a - .2, h * .985, esp), (0, eixo, 0))
            x += larg
        y += h; i += 1


def principal(k):
    """Torre principal: corpo quadrado com quatro torrinhas, salão de janelas altas, telhado de duas águas e a agulha no meio."""
    r = random.Random(41); W, P, H, C = 34, 27, 104, 58
    base = Em(k, k.joint('Base', 'root', (0, 0, 0))); jt = k.joint('Topo', 'root', (0, C, 0)); topo = Em(k, jt); ja = k.joint('Agulha', jt, (0, 118, 0)); ag = Em(k, ja)
    lb, lt, la = Em(k, k.joint('LuzBase', 'root', (0, 30, 0))), Em(k, k.joint('LuzTopo', jt, (0, C, 0))), Em(k, k.joint('LuzAgulha', ja, (0, 118, 0)))
    dente = [r.uniform(-8, 8) for _ in range(16)]; onde = lambda x, y: base if y < C + dente[int(x / 9) % 16] else topo
    for e, meia, z in ((0, W, P), (180, W, P), (90, P, W), (-90, P, W)): parede(onde, r, -meia, meia, 0, H, z - 2.5, e); parede(lambda x, y: base, r, -meia - 2, meia + 2, 0, 14, z, e, mats=('muroe', 'rocha')); parede(onde, r, -meia, meia, 74, 77, z - 1, e, larg=20, fiada=3, mats=('muroc',))
    base('miolo', (0, (C - 8) / 2, 0), (2 * W - 9, C - 8, 2 * P - 9)); topo('miolo', (0, (C + 8 + H) / 2, 0), (2 * W - 9, H - C - 8, 2 * P - 9))
    for s in (-1, 1):       # contrafortes da frente
        for x in (11.5,): base('muroc', (s * x, 26, P + 1.5), (4.6, 52, 6)); base('muroe', (s * x, 53, P + .8), (5.4, 6, 5), (24, 0, 0)); topo('muro', (s * x, 80, P + .2), (3.8, 40, 3.4))
    for x in (-21, 0, 21): janela(Desloca(topo, x, 0), Desloca(lt, x, 0), P, 0, 90, 6.4, 19)
    for x in (-21, 0, 21): janela(Desloca(base, x, 0), Desloca(lb, x, 0), P, 0, 38, 4.4, 13, acesa=x != -21)
    for a, z in ((90, W), (-90, W)):
        for y, q in ((38, base), (90, topo)): janela(q, lb if q is base else lt, z, a, y, 4.4, 14)
    # ameias e telhado de duas águas, com empenas e mansardas
    for e, meia, z in ((0, W, P), (180, W, P), (90, P, W), (-90, P, W)):
        for i in range(-3, 4): x, zz = gira(i * meia / 3.4, z, e); topo('muroc' if i % 2 else 'muro', (x, H + 4, zz), (meia / 3.4 * .58, 9, 4), (0, e, 0))
        for i in range(-5, 6): x, zz = gira(i * meia / 5.4, z + 1.2, e); topo('muroe', (x, H - 2, zz), (2.4, 4, 4), (14, e, 0))
    for i in range(6):
        t = i / 6; zz, y = (P - 5) * (1 - t), H + 2 + 34 * t
        for s in (-1, 1):
            for j in range(7): topo(r.choice(TELHA), (-25.5 + 8.5 * j, y + 3, s * (zz - 1.9)), (8.9, 7.8, 1.8), (-s * 33, 0, r.uniform(-1, 1)))
        for s in (-1, 1): topo('muro' if i % 2 else 'muroc', (s * 29, y + 2.6, 0), (3.6, 6, 2 * zz + 2))
        topo('telhae', (0, y + 2, 0), (56, 6.4, max(3, 2 * zz - 5)))
    for x in (-17, 17):
        topo('muroc', (x, H + 13, P - 9), (9, 13, 9)); janela(Desloca(topo, x, 0), Desloca(lt, x, 0), P - 4.4, 0, H + 13, 3.4, 7)
        for s in (-1, 1): topo('telhac', (x + s * 2.9, H + 22, P - 8.6), (7.4, 1.6, 12), (0, 0, -s * 42))
    # torrinhas dos cantos
    for i, (sx, sz) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
        x0, z0 = sx * W, sz * P; h = H + (30, 18, 40, 26)[i]
        anel(lambda a, y: Desloca(base if y < C + dente[int(a / 30) % 12] else topo, x0, z0), r, 9.5, 0, h, 8, esp=4)
        Desloca(base, x0, z0)('miolo', (0, C / 2 - 5.3 - .17 * i, 0), (12, C - 10, 12), (0, 7 + 5 * i, 0)); Desloca(topo, x0, z0)('miolo', (0, (h + C) / 2 + 4.3, 0), (12, h - C - 8, 12), (0, 7 + 5 * i, 0))
        if sz > 0:
            for y in (40, 84, h - 8): em = y > C; janela(Desloca(topo if em else base, x0, z0), Desloca(lt if em else lb, x0, z0), 9.4, sx * 14, y, 2.6, 7)
        cone(Desloca(topo, x0, z0), r, 12, h, 34 + 4 * (i % 2), 8, 5)
    # agulha: a torre mais alta do castelo
    anel(lambda a, y: ag, r, 13, H + 14, H + 64, 8, esp=4.5); ag('miolo', (0, H + 38, 0), (17, 50, 17), (0, 22, 0))
    for a in (-45, 0, 45): janela(ag, la, 12.8, a, H + 50, 3.4, 11)
    y = coroa(ag, r, 13, H + 64, 8); y = cone(ag, r, 15, y + 1, 50, 8, 7); bandeira(k, ja, 0, y - 1, 0, 14, 20, ('estandc', 'ouro'))


def muro(semente, contraforte):
    """Lance da muralha do castelo: 48 de frente (12 m), com ameias, seteiras e mata-cães."""
    def faz(k):
        r = random.Random(semente); b = Em(k, k.joint('Base', 'root', (0, 0, 0))); l = Em(k, k.joint('LuzBase', 'root', (0, 20, 0)))
        parede(lambda x, y: b, r, -24, 24, -6, 44, 3, larg=12); parede(lambda x, y: b, r, -24, 24, 28, 44, 3, 180); parede(lambda x, y: b, r, -24, 24, -6, 10, 5.4, mats=('muroe', 'rocha', 'muroe'))
        b('miolo', (0, 19, 0), (47, 48, 4)); parede(lambda x, y: b, r, -24, 24, 41, 44, 6.4, larg=16, fiada=3, mats=('muroc',))
        for i in range(8): b('muroe', (-21 + 6 * i, 38.4, 6.4), (2.2, 5, 4), (18, 0, 0))
        for i in range(4): b(r.choice(('muro', 'muroc')), (-18 + 12 * i, 48.4, 7), (6.8, 9, 3.6)); b('muroc', (-18 + 12 * i, 53.4, 7), (7.6, 1.3, 4.4))
        for x in (-12, 12): janela(Desloca(b, x, 0), Desloca(l, x, 0), 5.6, 0, 24, 2.2, 8, acesa=contraforte)
        if contraforte: b('muroc', (0, 14, 8), (7, 40, 6)); b('muroe', (0, 35.5, 7), (8, 7, 6), (28, 0, 0))
        for i in range(3): b('musgo', (r.uniform(-20, 20), r.uniform(-2, 7), 8.1), (r.uniform(4, 9), r.uniform(1.5, 4), .8))
    return faz


def portaria(k):
    """Duas meias torres, arco com grade e o salão do porteiro por cima, com o estandarte do rei."""
    r = random.Random(9); b = Em(k, k.joint('Base', 'root', (0, 0, 0))); l = Em(k, k.joint('LuzBase', 'root', (0, 40, 0)))
    for s in (-1, 1):
        d, dl = Desloca(b, s * 27, 0), Desloca(l, s * 27, 0)
        anel(lambda a, y: d, r, 14, -6, 66, 10); anel(lambda a, y: d, r, 16.4, -6, 10, 10, mats=('muroe', 'rocha')); d('miolo', (0, 30, 0), (18, 70, 18)); d('miolo', (0, 30, 0), (18, 70, 18), (0, 45, 0))
        for a, y in ((s * -20, 26), (s * 24, 44), (s * -12, 56)): janela(d, dl, 14, a, y, 2.8, 8)
        y = coroa(d, r, 14, 66, 10); cone(d, r, 14.5, y + 1, 34, 10, 5)
    parede(lambda x, y: b, r, -14, 14, 36, 62, 6); b('miolo', (0, 48, 0), (30, 26, 8)); b('vidro', (0, 15, -1), (20, 42, 2)); b('miolo', (0, 14, -6), (34, 44, 3))
    for i in range(9):      # arco
        a = radians(180 * i / 8); b('muroc' if i % 2 else 'muro', (11.5 * cos(a), 25 + 11.5 * sin(a), 7.4), (5.4, 5.6, 6), (0, 0, degrees(a)))
    for s in (-1, 1):
        for i in range(4): b('muroc' if i % 2 else 'muro', (s * 11.5, -2 + 7.4 * i, 7.4), (5.4, 7.2, 6))
    for i in range(6): b('iron', (-7.5 + 3 * i, 26, 3), (.9, 22, .9))
    for i in range(3): b('iron', (0, 18 + 6 * i, 3), (18, .9, 1.1))
    for i in range(3): b('muroc', (-10 + 10 * i, 66, 7.5), (6, 8, 4))
    b('oak', (0, 57, 9.8), (15, 1.2, 1.2))
    for i in range(3): b(('estand', 'estandc', 'estand')[i], (-4 + 4 * i, 47 - (1.6 if i == 1 else 0), 9.7), (4.1, 19, .7))
    b('ouro', (0, 48, 10.3), (4.4, 4.4, .6), (0, 0, 45))
    for s in (-1, 1): l('glow', (s * 13.6, 20, 14), (1.8, 2.8, 1.8), (0, 45, 0)); b('iron', (s * 13.6, 17, 13.6), (2.6, 1.6, 2.6)); b('iron', (s * 13.6, 15.4, 11), (1, 1, 5))


def rocha(k):
    """Penhasco do castelo, com o platô em Y = 44 e a rampa que recebe a Estrada Régia de frente."""
    r = random.Random(77); b = Em(k, k.joint('Base', 'root', (0, 0, 0))); RX, RZ = 178, 108
    def penha(a, q, y, t, tom): x, z = RX * q * sin(a), RZ * q * cos(a); b(tom, (x, y, z), t, (r.uniform(-14, 14), degrees(a) + r.uniform(-24, 24), r.uniform(-12, 12)))
    for nivel, (q, y, h, n) in enumerate(((1.16, 2, 26, 34), (1.06, 14, 30, 32), (.97, 26, 30, 30), (.89, 35, 20, 28))):
        for i in range(n):
            a = tau * (i + .5 * (nivel % 2)) / n
            if abs(RX * q * sin(a)) < 25 and cos(a) > 0 and nivel < 3: continue      # vão da rampa
            penha(a, q * r.uniform(.96, 1.05), y + r.uniform(-4, 4), (r.uniform(30, 44), h * r.uniform(.8, 1.25), r.uniform(22, 34)), r.choice(('rocha', 'rocha', 'rochae', 'rochac')))
            if r.random() < .5: penha(a, q * 1.06, y + h * .5, (r.uniform(12, 24), 4, r.uniform(10, 16)), 'musgo')
    b('miolo', (0, 18, 0), (RX * 1.5, 48, RZ * 1.3)); b('miolo', (0, 17, 0), (RX * 1.1, 47, RZ * 1.62)); b('laje', (0, 41.5, 0), (RX * 1.45, 5, RZ * 1.34)); b('laje', (0, 41.2, 0), (RX * 1.06, 5, RZ * 1.66))
    # rampa: lajes em degraus largos, com guarda-corpo e aterro de pedra
    N = 18; z0, z1 = 236, 88
    for i in range(N):
        t = (i + .5) / N; z, y = z0 + (z1 - z0) * t, 44 * (t ** 1.1); L = (z0 - z1) / N; inc = -degrees(atan2(44 / N, L)) * -1
        for j in range(4): b(('laje', 'lajee', 'laje', 'muroe')[(i + j) % 4], (-10.8 + 7.2 * j, y - 1.6 + .2 * ((i + j) % 2), z), (7.1, 4, L * 1.06), (inc, 0, 0))
        b('miolo', (0, y / 2 - 5, z), (34 + 5 * r.random(), y + 5, L * 1.1), (0, r.uniform(-3, 3), 0))
        for s in (-1, 1):
            b(r.choice(MURO), (s * 16.4, y + 3, z), (3.4, 8, L * .98), (inc, 0, 0))
            if i % 3 == 0: b('muroc', (s * 16.4, y + 6, z), (5, 14, 5)); b('muroe', (s * 16.4, y + 13.6, z), (6.2, 1.6, 6.2))
            if y > 8: penha_x = s * (22 + 5 * r.random()); b(r.choice(('rocha', 'rochac', 'rochae')), (penha_x, y * .42, z), (16, y * .9, 14), (r.uniform(-10, 10), r.uniform(-30, 30), s * -14))


def pedra(semente, n):
    """Pedaço de parede que cai: pedras ainda presas umas às outras."""
    def faz(k):
        r = random.Random(semente); b = Em(k, k.joint('Base', 'root', (0, 0, 0)))
        for i in range(n): b(r.choice(MURO), (6.4 * (i % 3 - 1) + r.uniform(-1, 1) + 3 * (i // 3 % 2), 5.6 * (i // 3) - 4, r.uniform(-1, 1)), (r.uniform(6, 8), 5.6, 5.4), (r.uniform(-5, 5), r.uniform(-8, 8), r.uniform(-5, 5)))
        b('miolo', (0, 0, -2), (10, 6, 3), (0, 0, 20))
    return faz


PECAS = dict(
    prop_abertura_castelo_rocha_01=rocha, prop_abertura_castelo_portaria_01=portaria, prop_abertura_castelo_principal_01=principal,
    prop_abertura_castelo_muro_01=muro(5, False), prop_abertura_castelo_muro_02=muro(6, True),
    prop_abertura_castelo_torre_01=torre(19, 128, 74, 52, 10, ((-8, 40, True), (24, 62, True), (-30, 92, True), (6, 108, True)), 21, 18),                       # alta e redonda
    prop_abertura_castelo_torre_02=torre(16, 152, 92, 60, 9, ((10, 34, False), (-14, 66, True), (18, 104, True), (-10, 132, True)), 22, 16, anexo=guarita),    # esguia, com guarita
    prop_abertura_castelo_torre_03=torre(24, 88, 50, 0, 12, ((-22, 34, True), (12, 36, True), (-6, 68, True), (28, 70, True)), 23, 20, telhado=False),          # baixa e larga, sem telhado
    prop_abertura_castelo_pedra_01=pedra(31, 7), prop_abertura_castelo_pedra_02=pedra(32, 4))


def build(asset: str):
    k = Kit(asset); PECAS[asset](k); return k.b
