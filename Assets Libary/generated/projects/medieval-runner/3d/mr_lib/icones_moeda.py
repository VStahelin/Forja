"""Ferro e selo de chefe, refeitos em 29/12/2026 a pedido do Vitor (os de loja3d.py e a barra de 17x13 px do HUD eram pixelizados demais).

Metros, frente +Z. O ícone do jogo é a foto destes modelos (art-work/icones-moeda no jogo). Pintura do estandarte_desafio.py.
- prop_loja_ferro_02: três lingotes fundidos, com rebaixo de molde e marca de punção.
- prop_loja_selo_02: selo de lacre com coroa de ouro e duas fitas.
"""
from __future__ import annotations

import math

import numpy as np

from mr_lib import estandarte_desafio as est
from mr_lib.estandarte_desafio import Junta
from mr_lib.run_props import X, Y, Z

est.COR.update(ferro="6d7479", ferroc="8d959a", ferrot="a9b1b5", ferroe="4c545b", ferron="363d43", lacre="a82a22", lacrec="c43a2c", lacree="7c1c1a", ourop="f0bd4e", ouroe="b98330", fitae="9c6c28")
DENSIDADE = 8       # pixels por unidade da Forja: 128 px/m


def lingote(k, c, giro, L=0.40, W=0.170, H=0.150, cor=('ferro', 'ferroc', 'ferrot')):
    """Barra fundida: corpo em cunha, borda chanfrada, rebaixo do molde e a marca no meio."""
    a = math.radians(giro)
    u, w = np.array((math.sin(a), 0, math.cos(a))), np.array((math.cos(a), 0, -math.sin(a)))
    P = lambda x, y, z: tuple(np.array(c) + x * w + y * np.array(Y) + z * u)
    def anel(l, r, y):
        return [P(-r, y, -l), P(r, y, -l), P(r, y, l), P(-r, y, l)]
    quad = [(0, 1, 2, 3), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]
    k.limpo = False
    k.solid(cor[0], anel(L, W, 0) + anel(L * 0.925, W * 0.80, H * 0.86), quad)
    k.solid(cor[1], anel(L * 0.925, W * 0.80, H * 0.862) + anel(L * 0.875, W * 0.69, H), quad)
    # Borda do molde em volta do rebaixo.
    r, l, t, h = W * 0.69, L * 0.875, 0.026, 0.020
    for s in (-1, 1):
        k.solid(cor[2], [P(s * r, H, -l), P(s * (r - t), H, -l), P(s * (r - t), H, l), P(s * r, H, l), P(s * (r - 0.007), H + h, -l + 0.007), P(s * (r - t), H + h, -l + 0.007), P(s * (r - t), H + h, l - 0.007), P(s * (r - 0.007), H + h, l - 0.007)], quad)
        k.solid(cor[2], [P(-r + t, H, s * l), P(r - t, H, s * l), P(r - t, H, s * (l - t)), P(-r + t, H, s * (l - t)), P(-r + t, H + h, s * (l - 0.007)), P(r - t, H + h, s * (l - 0.007)), P(r - t, H + h, s * (l - t)), P(-r + t, H + h, s * (l - t))], quad)
    # Losango de punção.
    for q, y0, y1, m in ((0.066, H, H + 0.014, cor[2]), (0.036, H + 0.014, H + 0.024, 'ferroe')):
        k.solid(m, [P(x, y, z) for y in (y0, y1) for x, z in ((-q, 0), (0, -q * 1.5), (q, 0), (0, q * 1.5))], quad)


def ferro(k):
    lingote(k, (-0.205, 0, 0), 3, cor=('ferron', 'ferroe', 'ferro'))
    lingote(k, (0.205, 0, 0.02), -4, cor=('ferron', 'ferroe', 'ferro'))
    lingote(k, (0.0, 0.176, 0.03), 14)


def prato(k, mat, r, z0, z1, n, chanfro=0.0, onda=None):
    """Disco de frente para +Z com contorno irregular."""
    f = onda or (lambda a: 1.0)
    pts = [(math.cos(2 * math.pi * i / n) * f(2 * math.pi * i / n), math.sin(2 * math.pi * i / n) * f(2 * math.pi * i / n)) for i in range(n)]
    v = [(x * r, y * r, z0) for x, y in pts] + [(x * (r - chanfro), y * (r - chanfro), z1) for x, y in pts] + [(0, 0, z0), (0, 0, z1)]
    k.solid(mat, v, [(2 * n + t, t * n + i, t * n + (i + 1) % n) for t in (0, 1) for i in range(n)] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])


def selo(k):
    def onda(a):
        return 1 + 0.050 * math.sin(3 * a + 0.7) + 0.040 * math.sin(5 * a + 2.1) + 0.022 * math.sin(9 * a)
    # Fitas com ponta em rabo de andorinha, uma dobra e barra escura.
    for s, comp, g in ((-1, 0.60, 17), (1, 0.52, 14)):
        t = math.radians(g * s)
        P = lambda x, y, z: (s * 0.10 + x * math.cos(t) + y * math.sin(t) * 1.0, -0.12 - y * math.cos(t) + x * math.sin(t) * 1.0, z)
        def fita(x, v, L, P=P, s=s):
            return P(x, v * L, -0.07 + 0.030 * math.sin(6.5 * v + s))
        est.tecido(k, 'ourop', [(-0.105, comp), (-0.052, comp - 0.045), (0, comp - 0.105), (0.052, comp - 0.045), (0.105, comp)], [i / 8 for i in range(9)], fita, 0.022)
        for x in (-0.078, 0.078):
            def vivo(d, v, L, P=P, s=s, x=x):
                return P(x + d, v * L, -0.052 + 0.030 * math.sin(6.5 * v * (L / comp) + s))
            est.tecido(k, 'ouroe', [(-0.012, comp - 0.055), (0.012, comp - 0.055)], [i / 8 for i in range(9)], vivo, 0.016)
    prato(k, 'lacree', 0.405, -0.045, 0.020, 36, 0.000, onda)
    prato(k, 'lacre', 0.405, 0.020, 0.070, 36, 0.045, onda)
    # Borda prensada: anel alto e fundo rebaixado.
    n = 28
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        q = lambda r, g, z: (r * math.cos(g), r * math.sin(g), z)
        k.solid('lacrec', [q(0.262, a, 0.066), q(0.318, a, 0.066), q(0.318, b, 0.066), q(0.262, b, 0.066), q(0.270, a, 0.104), q(0.304, a, 0.104), q(0.304, b, 0.104), q(0.270, b, 0.104)],
                [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    prato(k, 'lacree', 0.262, 0.060, 0.074, 28)
    # Coroa de ouro em relevo.
    k.limpo = True
    z0, z1 = 0.074, 0.122
    def chapa(mat, pts, a=z0, b=z1):
        m = len(pts)
        k.solid(mat, [(x, y, a) for x, y in pts] + [(x * 0.97, y, b) for x, y in pts], [tuple(range(m)), tuple(range(m, 2 * m))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)])
    chapa('ouro', [(-0.150, -0.125), (0.150, -0.125), (0.158, -0.062), (-0.158, -0.062)], z0, z1 + 0.014)
    chapa('ourop', [(-0.152, -0.060), (0.152, -0.060), (0.156, -0.030), (-0.156, -0.030)])
    for x, topo, l in ((-0.115, 0.095, -0.050), (0, 0.150, 0), (0.115, 0.095, 0.050)):
        chapa('ourop', [(x - 0.052, -0.030), (x + 0.052, -0.030), (x + l, topo)])
        k.cone('ourop', (x + l, topo + 0.010, z0), (x + l, topo + 0.010, z1 + 0.012), 0.027, 0.019, 8)
    for x in (-0.090, 0, 0.090):
        k.solid('lacrec', [(x + a, -0.094 + b, z) for z in (z1 + 0.013, z1 + 0.026) for a, b in ((-0.022, 0), (0, -0.022), (0.022, 0), (0, 0.022))], [(0, 1, 2, 3), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)])
    k.limpo = False


def build(asset):
    k = Junta(asset, 2912)
    {'prop_loja_ferro_02': ferro, 'prop_loja_selo_02': selo}[asset](k)
    return k.fecha()


def tinta(rows):
    num, idx = (int(x.lstrip('s')) for x in rows.face_name.split('_')[:2])
    p = np.asarray(rows.model_position, float) / est.U
    nor = np.asarray(rows.model_normal, float)[0]
    s = est.SOLIDOS[num]
    a = np.cross(nor, (0, 1, 0) if abs(nor[1]) < 0.9 else (1, 0, 0)); a = a / np.linalg.norm(a); b = np.cross(nor, a)
    passos = (np.arange(3) - 1) / 3 / (16 * DENSIDADE)
    return np.mean([_cor(s, num, idx, p + i * a + j * b, nor) for i in passos for j in passos], axis=0)


def _cor(s, num, idx, p, nor):
    mat, poli = s['mat'], s['faces'][idx]
    borda = np.min([np.linalg.norm(p - (a + np.clip((p - a) @ (b - a) / max(1e-9, (b - a) @ (b - a)), 0, 1)[:, None] * (b - a)), axis=1) for a, b in zip(poli, np.roll(poli, -1, 0))], axis=0)
    cor = np.tile(est._rgb(mat), (len(p), 1))
    v = 0.66 * est.ruido(p * 11, 1) + 0.34 * est.ruido(p * 24 + 9, 2)
    if s['limpo']:
        tom = (est.ruido(p * 9, 1) - 0.5) * 0.10 + np.where(borda < 0.007, 0.10, 0)
    elif mat.startswith('ferro'):
        tom = est._manchas(v) * 0.85 + np.where((borda < 0.010) & (est.ruido(p * 15, 5) > 0.30), 0.20, 0)
        poro = est.ruido(p * 46, 8) > 0.86
        tom = np.where(poro, -0.22, tom)
        fer = est.ruido(p * 12 + 5, 7) > 0.86
        cor[fer] = 0.68 * cor[fer] + 0.32 * est._rgb('ferrugem')
    elif mat.startswith('lacre'):
        tom = est._manchas(v) * 0.55 + np.where((borda < 0.008) & (est.ruido(p * 13, 5) > 0.35), 0.10, 0)
    else:       # fita
        tom = est._manchas(v) * 0.6 + np.where(np.mod(np.round(p[:, 1] * 128), 4) < 1, -0.05, 0)
    return np.column_stack([np.clip((1 + tom[:, None]) * cor, 0, 255), np.full(len(p), 255)])


def pinta(modelo, saida):
    from Tools.TexturePainter import TexturePainter
    build(modelo.parent.name)
    t = TexturePainter.from_bbmodel(modelo)
    for e in t.all_elements():
        e.paint_surface_arrays(tinta)
    t.save(saida, edge_dilation=1)
