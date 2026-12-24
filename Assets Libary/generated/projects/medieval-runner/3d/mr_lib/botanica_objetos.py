"""Objetos da boticária (24/12/2026): caldeirão, alambique, frascos de poção, potes, pilão, livro e velas.

Sólidos torneados do kit de botanica.py, com a pintura de botanica_pinta.py. Metros, base em Y = 0, 64 px/m.
O que acende (líquidos, brasas e chamas) sai em emissao.png.
"""
from __future__ import annotations

import math

from mr_lib.muralha import add, mul, sub


def torno(k, mat, perfil, lados=10, x=0.0, z=0.0, giro=18.0):
    """Peça torneada em pé: perfil de (altura, raio)."""
    k.tubo(mat, [(x, y, z) for y, _ in perfil], [r for _, r in perfil], lados, giro)


def aro(k, mat, y, raio, r, x=0.0, z=0.0, n=6):
    """Aro deitado, fechado, de 2n gomos e seção quadrada."""
    n *= 2
    verts, st = [], []
    for i in range(n):
        a = math.tau * i / n
        for j, (dr, dy) in enumerate(((r, 0), (0, r), (-r, 0), (0, -r))):
            verts.append((x + (raio + dr) * math.cos(a), y + dy, z + (raio + dr) * math.sin(a)))
            st.append((i / n, j / 4, 0))
    faces = [(i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) % n * 4 + (j + 1) % 4, (i + 1) % n * 4 + j) for i in range(n) for j in range(4)]
    k.malha(mat, verts, k.para_fora(verts, faces), st, math.tau * raio, r * 5)


def botica_caldeirao(k):
    """Caldeirão de ferro no tripé, sobre um círculo de pedras com brasas."""
    r = k.rng
    k.part = 'Fogueira'
    for i in range(10):
        a = math.tau * i / 10
        w = r.uniform(0.075, 0.10)
        k.gota('pedra', (0.42 * math.cos(a), -0.012, 0.42 * math.sin(a)), (r.uniform(-.3, .3), 1, r.uniform(-.3, .3)), w * 1.7, w, 6)
    torno(k, 'terra', [(0.0, 0.36), (0.02, 0.35), (0.035, 0.2)], 10)
    for i in range(4):
        a = math.tau * i / 4 + 0.4
        p, q = (0.30 * math.cos(a), 0.055, 0.30 * math.sin(a)), (0.03 * math.cos(a + 1.2), 0.15 + 0.012 * i, 0.03 * math.sin(a + 1.2))
        k.tubo('hasteb', [p, mul(add(p, q), 0.5), q], [0.042, 0.045, 0.036], 6)
    for i in range(14):
        a = i * 2.4
        q = 0.24 * math.sqrt((i + 0.5) / 14)
        k.gota('brasa' if i % 3 else 'brasb', (q * math.cos(a), 0.025, q * math.sin(a)), (r.uniform(-.5, .5), 1, r.uniform(-.5, .5)), 0.06, 0.028, 5)
    k.part = 'Caldeirao'
    torno(k, 'ferrob', [(0.28, 0.12), (0.32, 0.23), (0.42, 0.31), (0.55, 0.325), (0.65, 0.28), (0.70, 0.265)], 12)
    torno(k, 'pocao', [(0.69, 0.245), (0.716, 0.245)], 12)
    aro(k, 'ferrob', 0.71, 0.272, 0.026)
    for i in range(7):
        a, q = i * 2.4, 0.19 * math.sqrt((i + 0.4) / 7)
        k.gota('pocao', (q * math.cos(a), 0.705, q * math.sin(a)), (0, 1, 0), (0.035, 0.055, 0.025)[i % 3], (0.022, 0.034, 0.016)[i % 3], 6)
    k.tubo('madeirab', [(0.05, 0.60, 0.05), (0.13, 0.86, 0.10), (0.20, 1.10, 0.15)], [0.016, 0.015, 0.018], 5)
    k.part = 'Tripe'
    topo = (0.0, 1.62, 0.0)
    for i in range(3):
        a = math.radians(90 + 120 * i + 60)
        pe = (0.60 * math.cos(a), 0.0, 0.60 * math.sin(a))
        k.tubo('ferrob', [pe, mul(add(pe, topo), 0.5), add(topo, mul((math.cos(a), 0, math.sin(a)), -0.03))], [0.020, 0.018, 0.015], 5)
    aro(k, 'ferrob', 1.56, 0.045, 0.012, n=4)
    k.tubo('ferrob', [(0, 1.56, 0), (0, 1.02, 0)], [0.009, 0.009], 4)
    for s in (-1, 1):
        k.tubo('ferrob', [(0, 1.02, 0), (s * 0.18, 0.92, 0), (s * 0.275, 0.70, 0)], [0.010, 0.010, 0.010], 4)


def botica_alambique(k):
    """Alambique de cobre: caldeira no fogareiro, pescoço de cisne e barrica de resfriar com bica."""
    k.part = 'Fogareiro'
    torno(k, 'barro', [(0.0, 0.145), (0.03, 0.15), (0.12, 0.135), (0.14, 0.15)], 8, -0.20)
    for i in range(3):
        a = math.radians(45 + 45 * i)
        k.gota('brasa', (-0.20 + 0.125 * math.cos(a), 0.055, 0.125 * math.sin(a)), (math.cos(a), 0.2, math.sin(a)), 0.04, 0.022, 5)
    k.part = 'Caldeira'
    torno(k, 'cobre', [(0.135, 0.09), (0.17, 0.145), (0.25, 0.165), (0.33, 0.14), (0.37, 0.075)], 12, -0.20)
    aro(k, 'cobre', 0.255, 0.166, 0.011, -0.20)
    torno(k, 'cobre', [(0.365, 0.066), (0.40, 0.064), (0.44, 0.092), (0.50, 0.084), (0.54, 0.035)], 10, -0.20)
    k.tubo('cobre', [(-0.20, 0.52, 0), (-0.19, 0.60, 0), (-0.12, 0.645, 0), (0.0, 0.62, 0), (0.12, 0.54, 0), (0.20, 0.44, 0)], [0.036, 0.033, 0.029, 0.025, 0.021, 0.018], 7)
    k.part = 'Barrica'
    torno(k, 'madeirab', [(0.0, 0.115), (0.16, 0.135), (0.32, 0.12)], 10, 0.22)
    for y, q in ((0.05, 0.121), (0.26, 0.127)):
        torno(k, 'ferrob', [(y, q + 0.007), (y + 0.028, q + 0.008)], 10, 0.22)
    torno(k, 'agua', [(0.31, 0.105), (0.326, 0.105)], 10, 0.22)
    torno(k, 'cobre', [(0.32, 0.02), (0.45, 0.02)], 7, 0.205)
    k.tubo('cobre', [(0.22, 0.09, 0.11), (0.22, 0.088, 0.17), (0.22, 0.062, 0.195)], [0.012, 0.011, 0.010], 5)


def rolha(k, y, r, x=0.0, z=0.0):
    torno(k, 'rolha', [(y - 0.006, r * 0.9), (y + 0.028, r * 1.08)], 7, x, z)


def frasco(k, mat, perfil, pescoco, lados=10):
    """Vidro com líquido (a pintura marca o nível), cordão no pescoço, rolha e etiqueta."""
    k.part = 'Frasco'
    torno(k, mat, perfil, lados)
    y, r = pescoco
    aro(k, 'corda', perfil[-3][0] + 0.012, perfil[-3][1] + 0.003, 0.005, n=4)
    torno(k, 'vidrob', [(y - 0.012, r * 1.22), (y, r * 1.22)], lados)
    rolha(k, y, r * 0.82)


def botica_frasco_brasa(k):
    frasco(k, 'liqbrasa', [(0.0, 0.045), (0.022, 0.078), (0.07, 0.092), (0.118, 0.076), (0.145, 0.036), (0.165, 0.026), (0.205, 0.026)], (0.208, 0.026))


def botica_frasco_verde(k):
    frasco(k, 'liqverde', [(0.0, 0.092), (0.018, 0.096), (0.09, 0.062), (0.155, 0.032), (0.175, 0.024), (0.225, 0.024)], (0.228, 0.024))


def botica_frasco_noite(k):
    frasco(k, 'liqnoite', [(0.0, 0.050), (0.012, 0.056), (0.13, 0.056), (0.175, 0.050), (0.198, 0.026), (0.21, 0.022), (0.25, 0.022)], (0.253, 0.022))


def botica_frasco_lavanda(k):
    frasco(k, 'liqlavanda', [(0.0, 0.040), (0.015, 0.060), (0.045, 0.070), (0.085, 0.060), (0.105, 0.040), (0.12, 0.024), (0.15, 0.024)], (0.153, 0.024))


def botica_pote(k):
    """Pote de barro vidrado com pano amarrado."""
    k.part = 'Pote'
    torno(k, 'louca', [(0.0, 0.070), (0.02, 0.088), (0.10, 0.098), (0.18, 0.084), (0.205, 0.070)], 10)
    k.part = 'Tampa'
    torno(k, 'linho', [(0.185, 0.092), (0.200, 0.078), (0.222, 0.078), (0.236, 0.045)], 10)
    aro(k, 'corda', 0.203, 0.081, 0.006, n=5)


def botica_pote_vidro(k):
    """Pote de vidro com ervas secas."""
    k.part = 'Pote'
    torno(k, 'conserva', [(0.0, 0.072), (0.012, 0.080), (0.17, 0.080), (0.20, 0.064), (0.212, 0.064)], 10)
    torno(k, 'rolha', [(0.206, 0.068), (0.246, 0.072)], 10)


def botica_pilao(k, cabo=True):
    k.part = 'Pilao'
    torno(k, 'pedra', [(0.0, 0.075), (0.02, 0.070), (0.035, 0.055), (0.06, 0.085), (0.13, 0.112), (0.15, 0.112)], 10)
    torno(k, 'folha', [(0.145, 0.088), (0.157, 0.085), (0.168, 0.045)], 9)
    aro(k, 'pedra', 0.152, 0.102, 0.013, n=5)
    if cabo:
        k.tubo('madeirab', [(-0.01, 0.13, 0.0), (0.05, 0.22, 0.02), (0.11, 0.31, 0.04)], [0.024, 0.014, 0.021], 7)


def botica_almofariz(k):
    """O pilão sem o socador, para quem soca com um na mão."""
    botica_pilao(k, cabo=False)


def botica_socador(k):
    """Socador do pilão, item de mão: pega em Y = 0 e a ponta para baixo."""
    k.part = 'Socador'
    torno(k, 'madeirab', [(-0.215, 0.022), (-0.20, 0.034), (-0.165, 0.032), (-0.12, 0.016), (0.03, 0.015), (0.05, 0.024), (0.075, 0.018)], 7)


def botica_livro(k):
    """Herbário aberto: uma página com a flor desenhada, outra com anotações."""
    def tabua(mat, pts, esp, dobra=None):
        """Folha grossa: pts são (x, z, y do topo) dos quatro cantos, em volta."""
        verts = [(x, y, z) for x, z, y in pts] + [(x, y - esp, z) for x, z, y in pts]
        st = [(0, -1, 1), (0, 1, 1), (1, 1, 1), (1, -1, 1)] * 2
        faces = [(0, 1, 2, 3), (7, 6, 5, 4)] + [(i, i + 4, (i + 1) % 4 + 4, (i + 1) % 4) for i in range(4)]
        k.malha(mat, verts, k.para_fora(verts, faces), st, 0.34, 0.25)
    k.part = 'Livro'
    for s in (-1, 1):
        a, b = (0.004 * s, 0.275 * s) if s > 0 else (0.275 * s, 0.004 * s)
        ya, yb = (0.012, 0.030) if s > 0 else (0.030, 0.012)
        tabua('couro', [(a, 0.185, ya), (b, 0.185, yb), (b, -0.185, yb), (a, -0.185, ya)], 0.012)
        a, b = (0.004, 0.255) if s > 0 else (-0.255, -0.004)
        ya, yb = (0.052, 0.050) if s > 0 else (0.050, 0.052)
        tabua('papelflor' if s < 0 else 'papel', [(a, 0.17, ya), (b, 0.17, yb), (b, -0.17, yb), (a, -0.17, ya)], 0.024)
    k.lamina('linho', [(0.01, 0.054, -0.15), (0.012, 0.056, 0.02), (0.015, 0.053, 0.17), (0.03, 0.004, 0.23)], [0.008, 0.008, 0.008], (0, 1, 0.05), 0.003, 0.0)


def botica_vela(k):
    """Três velas gastas num prato de latão."""
    k.part = 'Prato'
    torno(k, 'latao', [(0.0, 0.085), (0.008, 0.115), (0.020, 0.125)], 10)
    for x, z, h, r in ((-0.035, 0.0, 0.17, 0.027), (0.035, -0.025, 0.11, 0.029), (0.025, 0.045, 0.07, 0.026)):
        k.part = 'Velas'
        torno(k, 'cera', [(0.014, r * 1.35), (0.030, r * 1.05), (h - 0.01, r), (h, r * 0.86)], 7, x, z)
        k.part = 'Chamas'
        k.gota('chama', (x, h - 0.002, z), (0.05, 1, 0), 0.062, 0.0135, 5)
