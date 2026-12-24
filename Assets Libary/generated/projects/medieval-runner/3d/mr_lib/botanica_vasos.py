"""Flores da casa da boticária (24/12/2026): vasos da estufa, tufos de floreira e barril e maços pendurados.

Trocam as ervas de quatro triângulos que vinham no modelo da casa. Mesmos sólidos e pintura de botanica.py,
com menos polígonos, porque aparecem repetidos. Medidas em metros, base em Y = 0, 64 px/m.
- botica_vaso_*: barro com terra e uma planta. Servem na estufa e no chão.
- botica_tufo_*: só a planta e um palmo de terra, para floreira, caixote e barril.
- botica_maco_*: maço de cabeça para baixo; o laço fica no topo da peça.
"""
from __future__ import annotations

import math

from mr_lib import botanica as P
from mr_lib.muralha import add, cross, dot, mul, norm, sub

UP = P.UP
direcao = P.direcao


def base_de(eixo):
    """Dois vetores perpendiculares a `eixo`."""
    ref = UP if abs(eixo[1]) < 0.9 else (0.0, 0.0, 1.0)
    a = norm(cross(ref, eixo))
    return a, cross(eixo, a)


def vaso(k, r=0.125, alt=0.19):
    """Vaso de barro torneado com aba e prato. Devolve a altura da terra."""
    k.part = 'Vaso'
    k.tubo('barro', [(0, 0, 0), (0, 0.022, 0)], [r * 0.92, r * 1.02], 8, 22.5)
    k.tubo('barro', [(0, 0.018, 0), (0, alt * 0.45, 0), (0, alt - 0.03, 0)], [r * 0.66, r * 0.86, r * 0.95], 8, 22.5)
    k.tubo('barro', [(0, alt - 0.042, 0), (0, alt, 0)], [r * 1.08, r * 1.12], 8, 22.5)
    k.tubo('terra', [(0, alt - 0.02, 0), (0, alt + 0.004, 0), (0, alt + 0.014, 0)], [r * 0.95, r * 0.94, r * 0.5], 8, 22.5)
    return alt + 0.008


def sino(k, mat, p, d, comp, r, lados=6, pontas=False):
    """Flor em sino, com a boca funda: `d` aponta para a abertura."""
    d = norm(d)
    a, b = base_de(d)
    aneis = ((0.0, 0.30, 0.0), (0.30, 0.74, 0.30), (0.74, 0.80, 0.68), (1.0, 1.12, 0.90))
    verts, st = [], []
    for f, q, s in aneis:
        for j in range(lados):
            t = math.tau * j / lados
            g = q * (0.80 if pontas and s > 0.8 and j % 2 else 1)
            h = f - (0.16 if pontas and s > 0.8 and j % 2 else 0)
            verts.append(add(add(p, mul(d, comp * h)), add(mul(a, r * g * math.cos(t)), mul(b, r * g * math.sin(t)))))
            st.append((s, j / lados, 1))
    topo, fundo = len(verts), len(verts) + 1
    verts += [add(p, mul(d, -0.06 * comp)), add(p, mul(d, comp * 0.42))]
    st += [(0.0, 0.0, 1), (1.6, 0.5, 1)]        # s acima de 1 é a garganta da flor
    faces = [((j + 1) % lados, j, topo) for j in range(lados)]
    for i in range(len(aneis) - 1):
        for j in range(lados):
            q = (j + 1) % lados
            quad = (i * lados + j, i * lados + q, (i + 1) * lados + q, (i + 1) * lados + j)
            faces += [quad[:3], (quad[0], quad[2], quad[3])]
    u = (len(aneis) - 1) * lados
    faces += [(u + j, u + (j + 1) % lados, fundo) for j in range(lados)]
    k.malha(mat, verts, k.para_fora(verts, faces), st, comp, math.tau * r)


def capim(k, mat, y, n, comp, meia, abre=(35, 75), raio=0.05, curva=-45, partes=3):
    """Folhas finas saindo da terra em volta da touceira."""
    r = k.rng
    for i in range(n):
        g = i * 137.5 + r.uniform(-15, 15)
        p = add((0, y - 0.006, 0), mul(direcao(g, 0), raio * math.sqrt((i + 0.5) / n)))
        L = comp * r.uniform(0.8, 1.1)
        pts = k.caminho(p, direcao(g, r.uniform(*abre)), L, partes, curva)
        k.lamina(mat, pts, [meia * w for w in (0.55, 1.0, 0.75)[:partes]], norm(add(UP, (0.02, 0, 0.03))), 0.005, 0.25)


def espiga(k, mat, p, d, comp, r, nos=5):
    """Espiga de lavanda: anéis que incham e apertam, com um tufo na ponta."""
    pts, raios = [], []
    for i in range(nos * 2):
        f = i / (nos * 2 - 1)
        pts.append(add(p, mul(d, comp * f)))
        raios.append(r * (1.0 if i % 2 else 0.52) * (1 - 0.45 * f))
    k.tubo(mat, pts, raios, 5, k.rng.uniform(0, 70))


def flor_aberta(k, c, eixo, petalas, miolo, r_miolo):
    """Pétalas em volta de um eixo. petalas: (material, ângulo em graus, comprimento, meia largura, abertura)."""
    eixo = norm(eixo)
    a, b = base_de(eixo)
    for mat, ang, comp, meia, abre in petalas:
        t = math.radians(ang)
        u = add(mul(b, math.cos(t)), mul(a, math.sin(t)))
        d = norm(add(u, mul(eixo, abre)))
        p0 = add(c, mul(u, r_miolo * 0.6))
        p1 = add(p0, mul(d, comp * 0.55))
        p2 = add(p1, mul(norm(add(d, mul(eixo, -0.35))), comp * 0.45))
        k.lamina(mat, [p0, p1, p2], [meia * 0.55, meia], eixo, max(0.005, meia * 0.14), 0.20)
    k.gota(miolo, add(c, mul(eixo, -0.004)), eixo, r_miolo * 1.5, r_miolo, 5)


# ---------------------------------------------------------------- vasos
def botica_vaso_lavanda(k):
    r, y = k.rng, vaso(k)
    k.part = 'Folhas'
    capim(k, 'prata', y, 15, 0.17, 0.011, (30, 78), 0.075)
    for i in range(11):
        g = i * 137.5
        q = math.sqrt((i + 0.5) / 11)
        p = add((0, y - 0.006, 0), mul(direcao(g, 0), 0.06 * q))
        pts = k.caminho(p, direcao(g, 88 - 27 * q), r.uniform(0.25, 0.31), 3, r.uniform(-8, 6))
        k.part = 'Hastes'
        k.tubo('haste', pts, [0.0055, 0.005, 0.0045, 0.004], 3)
        k.part = 'Espigas'
        espiga(k, 'lavanda', add(pts[-1], (0, -0.01, 0)), norm(sub(pts[-1], pts[-2])), r.uniform(0.115, 0.145), 0.0185)


def botica_vaso_dedaleira(k):
    r, y = k.rng, vaso(k, 0.13, 0.20)
    k.part = 'Folhas'
    for i in range(7):
        P.folha_larga(k, 'folha', (0, y, 0), i * 51.4 + r.uniform(-8, 8), r.uniform(28, 46), r.uniform(0.21, 0.26), 0.058, 4, -70, 0, 0.0)
    for giro, sobe, alt, sinos, x in ((20, 87, 0.56, 13, 0.0), (250, 76, 0.38, 8, 0.03)):
        k.part = 'Hastes'
        pts = k.caminho(mul(direcao(giro, 0), x), direcao(giro, sobe), alt, 5, -6)
        pts = [add(p, (0, y - 0.005, 0)) for p in pts]
        k.tubo('haste', pts, [0.011, 0.010, 0.009, 0.007, 0.005, 0.003], 5)
        k.part = 'Sinos'
        for i in range(sinos):
            f = 0.34 + 0.52 * i / sinos
            j = min(4, int(f * 5))
            p = add(pts[j], mul(sub(pts[j + 1], pts[j]), f * 5 - j))
            tam = 1.0 - 0.50 * i / sinos
            d = direcao(i * 137.5 + giro, -34 + 10 * i / sinos)
            sino(k, 'dedal', add(p, mul(d, 0.010)), d, 0.074 * tam, 0.026 * tam)
        for i in range(5):      # botões fechados na ponta
            f = 0.88 + 0.025 * i
            p = add(pts[4], mul(sub(pts[5], pts[4]), (f - 0.8) * 5))
            k.gota('botao', p, direcao(i * 137.5, 15 + 12 * i), 0.024, 0.0075, 4)


def botica_vaso_papoula(k):
    r, y = k.rng, vaso(k)
    k.part = 'Folhas'
    for i in range(8):
        P.folha_larga(k, 'folha', (0, y, 0), i * 45 + r.uniform(-10, 10), r.uniform(25, 52), r.uniform(0.17, 0.23), 0.036, 5, -70, r.uniform(-15, 15), 0.34)
    for giro, sobe, alt, tam in ((25, 80, 0.40, 1.0), (150, 72, 0.33, 0.86), (275, 70, 0.29, 0.92)):
        k.part = 'Hastes'
        pts = [add(p, (0, y - 0.005, 0)) for p in k.caminho(mul(direcao(giro, 0), 0.025), direcao(giro, sobe), alt, 4, 12)]
        k.tubo('haste', pts, [0.007, 0.006, 0.0055, 0.005, 0.006], 4)
        k.part = 'Flores'
        e = norm(add(norm(sub(pts[-1], pts[-2])), mul(direcao(giro * 0.4 + 5, 10), 0.85)))
        flor_aberta(k, pts[-1], e, [('papoula', 90 * i + 45 * c + r.uniform(-6, 6), 0.088 * tam * (1 - 0.12 * c), 0.048 * tam, 0.45 + 0.45 * c)
                                    for c in (0, 1) for i in range(4)], 'miolo', 0.017 * tam)
        a, b = base_de(e)
        for i in range(8):      # estames
            u = add(mul(a, math.cos(i * math.pi / 4)), mul(b, math.sin(i * math.pi / 4)))
            k.gota('semente', add(pts[-1], add(mul(u, 0.018 * tam), mul(e, 0.012))), add(e, mul(u, 0.5)), 0.020, 0.005, 3)
    k.part = 'Botao'
    pts = [add(p, (0, y - 0.005, 0)) for p in k.caminho((0, 0, 0), direcao(335, 82), 0.36, 6, -190)]
    k.tubo('haste', pts, [0.006, 0.0055, 0.005, 0.005, 0.0045, 0.0045, 0.005], 4)
    k.gota('botao', pts[-1], sub(pts[-1], pts[-2]), 0.055, 0.019, 6)


def botica_vaso_samambaia(k):
    r, y = k.rng, vaso(k, 0.13, 0.18)
    k.part = 'Frondes'
    for i in range(12):
        dentro = i >= 8
        L = r.uniform(0.27, 0.33) * (0.85 if dentro else 1)
        pts = k.caminho((0, y - 0.004, 0), direcao(i * (90 if dentro else 45) + (22 if dentro else 0) + r.uniform(-9, 9), 74 if dentro else 52), L, 9, -105 if not dentro else -80, r.uniform(-20, 20))
        k.lamina('renda', pts, [L * w for w in (0.03, 0.10, 0.155, 0.175, 0.17, 0.15, 0.12, 0.09, 0.055)], (0.01, 1, 0.02), 0.005, 0.18, 0.50)
    k.part = 'Brotos'           # báculos ainda enrolados
    for giro in (70, 200, 310):
        pts = k.caminho((0, y - 0.004, 0), direcao(giro, 86), 0.13, 3, 0)
        d, p = direcao(giro, 80), pts[-1]
        for passo in (0.028, 0.024, 0.019, 0.014, 0.010):
            lado = norm(cross(direcao(giro, 0), UP))
            d = P.gira_em(d, lado, -58)
            p = add(p, mul(d, passo))
            pts.append(p)
        k.tubo('haste', pts, [0.008, 0.007, 0.007, 0.007, 0.007, 0.006, 0.006, 0.005, 0.004], 4)


def botica_vaso_sino_da_noite(k):
    """Sinos azuis que acendem no escuro, uma flor de Aldramar."""
    r, y = k.rng, vaso(k, 0.12, 0.18)
    k.part = 'Folhas'
    for i in range(9):
        P.folha_larga(k, 'renda', (0, y, 0), i * 137.5, r.uniform(38, 66), r.uniform(0.17, 0.25), 0.030, 4, -75)
    for i, (giro, sobe, alt) in enumerate(((10, 80, 0.50), (95, 74, 0.42), (175, 76, 0.46), (250, 72, 0.40), (320, 75, 0.44))):
        k.part = 'Hastes'
        pts = [add(p, (0, y - 0.005, 0)) for p in k.caminho(mul(direcao(giro, 0), 0.02), direcao(giro, sobe), alt, 7, -125)]
        k.tubo('hasteb', pts, [0.008, 0.007, 0.006, 0.0055, 0.005, 0.0045, 0.004, 0.003], 4)
        k.part = 'Sinos'
        for j, tam in ((4, 1.0), (5, 0.90), (6, 0.80), (7, 0.70)):
            d = norm(add(direcao(giro + (55 if j % 2 else -55), 0), (0, -1.9, 0)))
            fio = add(pts[j], mul(d, 0.020))
            k.tubo('hasteb', [pts[j], fio], [0.003, 0.003], 3)
            sino(k, 'noite', fio, add(d, (0, -0.8, 0)), 0.062 * tam, 0.029 * tam, 8, True)


# ---------------------------------------------------------------- tufos
def chao(k, raio):
    k.part = 'Terra'
    k.tubo('terra', [(0, 0, 0), (0, 0.012, 0), (0, 0.020, 0)], [raio, raio * 0.92, raio * 0.5], 7)


def botica_tufo_violeta(k):
    r = k.rng
    chao(k, 0.085)
    k.part = 'Folhas'
    for i in range(10):
        P.folha_larga(k, 'folha', (0, 0.012, 0), i * 137.5, r.uniform(22, 60), r.uniform(0.12, 0.16), 0.034, 3, -65)
    for i, (giro, sobe, alt) in enumerate(((0, 72, 0.20), (62, 64, 0.17), (-58, 62, 0.18), (18, 50, 0.13), (150, 76, 0.22), (-140, 74, 0.20), (-22, 60, 0.235))):
        k.part = 'Hastes'
        pts = [add(p, (0, 0.012, 0)) for p in k.caminho((0, 0, 0), direcao(giro, sobe), alt, 3, 10)]
        k.tubo('haste', pts, [0.005, 0.0045, 0.004, 0.004], 3)
        k.part = 'Flores'
        e = direcao(giro * 0.5, 28)
        cor = ('violeta', 'violetb')[i % 3 == 1]
        flor_aberta(k, pts[-1], e, [(cor, 28, 0.046, 0.026, 0.05), (cor, -28, 0.046, 0.026, 0.05), ('violetc', 98, 0.040, 0.024, 0.16),
                                    ('violetc', -98, 0.040, 0.024, 0.16), ('violetc', 180, 0.046, 0.030, 0.22)], 'botao', 0.007)


def botica_tufo_malmequer(k):
    r = k.rng
    chao(k, 0.20)
    k.part = 'Folhas'
    for i in range(15):
        g = i * 137.5
        P.folha_larga(k, 'folha', mul(direcao(g, 0), 0.10 * math.sqrt(i / 15)), g, r.uniform(28, 66), r.uniform(0.17, 0.25), 0.032, 4, -70, 0, 0.28)
    for i in range(9):
        g, q = i * 137.5 + 20, math.sqrt((i + 0.4) / 9)
        k.part = 'Hastes'
        pts = [add(p, (0, 0.012, 0)) for p in k.caminho(mul(direcao(g, 0), 0.09 * q), direcao(g, 86 - 24 * q), r.uniform(0.33, 0.44) * (1 - 0.18 * q), 3, 10)]
        k.tubo('haste', pts, [0.0065, 0.006, 0.0055, 0.006], 3)
        k.part = 'Flores'
        e = norm(add(direcao(g, 35), add((0, 0.35, 0), (0, 0, 0.55))))
        n = 11
        flor_aberta(k, pts[-1], e, [('flor', 360 * j / n + r.uniform(-5, 5), 0.056 * r.uniform(0.9, 1.08), 0.0135, 0.10) for j in range(n)], 'semente', 0.006)
        k.tubo('gema', [add(pts[-1], mul(e, f)) for f in (-0.006, 0.010, 0.019)], [0.017, 0.023, 0.011], 7)


# ---------------------------------------------------------------- maços secando
def maco(k, n, comp, abre):
    """Cabos amarrados: devolve a ponta de baixo e a direção de cada um."""
    r, topo = k.rng, comp + 0.17
    k.part = 'Laco'
    k.tubo('corda', [(0, topo + 0.05, 0), (0, topo - 0.01, 0)], [0.006, 0.006], 4)
    k.tubo('corda', [(0, topo - 0.035, 0), (0, topo - 0.055, 0), (0, topo - 0.095, 0), (0, topo - 0.115, 0)], [0.024, 0.031, 0.031, 0.024], 7)
    saida = []
    for i in range(n):
        g, q = i * 137.5, math.sqrt((i + 0.4) / n)
        u = direcao(g, 0)
        a = add((0, topo - r.uniform(0.0, 0.02), 0), mul(u, 0.022 * q))
        b = add((0, topo - 0.075, 0), mul(u, 0.017 * q))
        d = norm(add((0, -1, 0), mul(u, abre * q)))
        c = add(b, mul(d, comp * r.uniform(0.45, 0.60)))
        k.part = 'Cabos'
        k.tubo('haste', [a, b, c], [0.004, 0.0045, 0.0035], 3)
        saida.append((c, d, g))
    return saida


def botica_maco_lavanda(k):
    for c, d, _ in maco(k, 13, 0.30, 0.42):
        k.part = 'Espigas'
        espiga(k, 'lavanda', c, d, 0.115 * k.rng.uniform(0.9, 1.1), 0.0175, 4)


def botica_maco_ervas(k):
    r = k.rng
    for i, (c, d, g) in enumerate(maco(k, 7, 0.30, 0.38)):
        k.part = 'Folhas'
        mat = ('seca', 'prata', 'seca')[i % 3]
        for j in range(4):
            p = add(c, mul(d, -0.045 * j))
            e = norm(add(d, mul(direcao(g + 95 * j + 40, 0), 0.10 + 0.24 * j)))
            pts = k.caminho(p, e, r.uniform(0.095, 0.125), 3, r.uniform(-18, 18))
            k.lamina(mat, pts, [0.008, 0.024, 0.019], norm(add(direcao(g + 95 * j + 40, 20), (0, 0.1, 0.02))), 0.005, 0.25)
