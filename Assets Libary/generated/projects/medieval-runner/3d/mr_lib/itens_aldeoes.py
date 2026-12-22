"""Itens de mão dos aldeões (21/12/2026). Separados do corpo, presos ao punho no Godot.

Origem no ponto de pegada da mão, cabo para +Y, frente em +Z, medidas em metros.
Usa os sólidos do kit da muralha (mr_lib/muralha.py). Peças de perto: 32 px/m.

- prop_aldeao_cajado_mago_01: cajado torto de madeira retorcida, com uma espiral aberta de três
  voltas no alto, como um pirulito vazado.
- prop_aldeao_cajado_viajante_01: bordão torto com gancho, do viajante encapuzado.
- prop_aldeao_lanterna_01: lanterna de mão do viajante, chama em material emissivo.
- prop_aldeao_martelo_01, prop_aldeao_lanca_01, prop_aldeao_escudo_01, prop_aldeao_machado_01,
  prop_aldeao_cesto_01: ferramentas e armas dos outros aldeões.
"""
from __future__ import annotations

import math

from mr_lib.muralha import Kit

Z = (0.0, 0.0, 1.0)
X = (1.0, 0.0, 0.0)


def galho(k: Kit, pts, w0, w1, mat='oak', nos=True, n=Z):
    """Madeira em segmentos retos entre pontos, afinando de w0 para w1, com nós nas dobras."""
    for i in range(len(pts) - 1):
        f = i / max(1, len(pts) - 2)
        w = w0 + (w1 - w0) * f
        k.beam3(mat, pts[i], pts[i + 1], n, w, w * 0.92)
        if nos and 0 < i and i % 2 == 0:
            k.obox(mat, pts[i], (X, (0, 1, 0), Z), (w * 0.68, w * 0.55, w * 0.66))


def cajado_mago(k: Kit):
    k.part = 'Cajado'
    base = [(0.0, -0.40, 0.0), (0.014, -0.12, 0.010), (-0.012, 0.18, -0.008), (0.020, 0.47, 0.012),
            (-0.010, 0.78, -0.010), (0.024, 1.04, 0.006), (0.0, 1.22, 0.0)]
    galho(k, base, 0.050, 0.044)
    # Espiral de três voltas no plano XY, de fora para dentro, começando embaixo onde o cabo chega.
    R0, R1, voltas, passos = 0.25, 0.035, 3.0, 66
    topo = base[-1]
    centro = (topo[0], topo[1] + R0, topo[2])
    pts = []
    for i in range(passos + 1):
        u = i / passos
        ang = -math.pi / 2 + u * voltas * 2 * math.pi
        r = R0 + (R1 - R0) * u
        # A madeira ondula um pouco para a frente e para trás, como torcida.
        pts.append((centro[0] + r * math.cos(ang), centro[1] + r * math.sin(ang), 0.012 * math.sin(i * 1.3)))
    for i in range(passos):
        u = i / passos
        w = 0.044 - 0.018 * u
        k.beam3('oak', pts[i], pts[i + 1], Z, w, w * 0.9)
        if i % 9 == 4:
            k.obox('oak', pts[i], (X, (0, 1, 0), Z), (w * 0.62, w * 0.62, w * 0.62))
    k.obox('oak', pts[-1], (X, (0, 1, 0), Z), (0.026, 0.026, 0.026))
    # Ponteira de ferro embaixo e uma amarra de couro na pegada.
    k.aabb('iron', -0.03, 0.03, -0.46, -0.38, -0.03, 0.03)
    k.aabb('plank', -0.035, 0.035, -0.06, 0.08, -0.035, 0.035)


def cajado_viajante(k: Kit):
    k.part = 'Bordao'
    pts = [(0.0, -0.46, 0.0), (0.012, -0.15, 0.008), (-0.010, 0.18, -0.006), (0.016, 0.50, 0.008),
           (-0.006, 0.82, -0.006), (0.010, 1.02, 0.0), (0.04, 1.12, 0.0), (0.10, 1.15, 0.0), (0.15, 1.10, 0.0),
           (0.16, 1.02, 0.0)]
    galho(k, pts, 0.046, 0.034)
    k.aabb('iron', -0.028, 0.028, -0.52, -0.44, -0.028, 0.028)
    k.aabb('plank', -0.034, 0.034, -0.05, 0.09, -0.034, 0.034)


def lanterna(k: Kit):
    k.part = 'Lanterna'
    # Alça no ponto de pegada, corpo pendurado logo abaixo.
    k.aabb('iron', -0.06, 0.06, -0.012, 0.012, -0.012, 0.012)
    for s in (-1, 1):
        k.aabb('iron', s * 0.06 - 0.01, s * 0.06 + 0.01, -0.09, 0.0, -0.01, 0.01)
    k.aabb('iron', -0.09, 0.09, -0.12, -0.09, -0.09, 0.09)
    k.aabb('iron', -0.06, 0.06, -0.09, -0.06, -0.06, 0.06)
    k.aabb('iron', -0.09, 0.09, -0.36, -0.33, -0.09, 0.09)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.aabb('iron', sx * 0.075 - 0.012, sx * 0.075 + 0.012, -0.33, -0.12, sz * 0.075 - 0.012, sz * 0.075 + 0.012)
    k.aabb('fire', -0.05, 0.05, -0.31, -0.15, -0.05, 0.05)


def martelo(k: Kit):
    k.part = 'Martelo'
    # Cabo saindo do punho para a frente; cabeça de ferro de pé, para bater de cima.
    k.aabb('oak', -0.022, 0.022, -0.022, 0.022, -0.10, 0.36)
    k.aabb('iron', -0.045, 0.045, -0.06, 0.10, 0.31, 0.41)
    k.aabb('iron', -0.05, 0.05, 0.10, 0.12, 0.30, 0.42)
    k.aabb('iron', -0.03, 0.03, -0.09, -0.06, 0.32, 0.40)


def lanca(k: Kit):
    k.part = 'Lanca'
    k.aabb('oak', -0.02, 0.02, -0.60, 1.42, -0.02, 0.02)
    k.prism('steel', [(0.0, 1.62, 0.0), (0.045, 1.44, 0.0), (0.0, 1.40, 0.0), (-0.045, 1.44, 0.0)], (0, 0, 0.02))
    k.aabb('iron', -0.028, 0.028, 1.38, 1.44, -0.028, 0.028)
    k.aabb('red', 0.02, 0.16, 1.18, 1.34, -0.006, 0.006)
    k.aabb('red', 0.02, 0.11, 1.08, 1.18, -0.006, 0.006)
    k.aabb('iron', -0.026, 0.026, -0.66, -0.58, -0.026, 0.026)


def escudo(k: Kit):
    k.part = 'Escudo'
    # Escudo de ponta, face voltada para +X (lado de fora do braço esquerdo).
    perfil = [(0.0, 0.24, -0.19), (0.0, 0.24, 0.19), (0.0, -0.06, 0.19), (0.0, -0.20, 0.10), (0.0, -0.27, 0.0),
              (0.0, -0.20, -0.10), (0.0, -0.06, -0.19)]
    k.prism('oak', perfil, (0.035, 0, 0))
    face = [(0.036, y * 0.88 + 0.01, z * 0.88) for _, y, z in perfil]
    k.prism('red', face, (0.008, 0, 0))
    k.aabb('brass', 0.044, 0.064, -0.03, 0.07, -0.05, 0.05)
    k.aabb('iron', 0.036, 0.05, 0.21, 0.25, -0.20, 0.20)
    k.aabb('oak', -0.03, 0.0, -0.08, 0.10, -0.025, 0.025)


def machado(k: Kit):
    k.part = 'Machado'
    k.aabb('oak', -0.024, 0.024, -0.16, 0.72, -0.024, 0.024)
    k.aabb('iron', -0.032, 0.032, 0.52, 0.64, -0.032, 0.032)
    for s in (-1, 1):
        k.prism('steel', [(0.0, 0.66, s * 0.03), (0.0, 0.74, s * 0.18), (0.0, 0.42, s * 0.18), (0.0, 0.50, s * 0.03)],
                (0.018, 0, 0))
    k.aabb('iron', -0.028, 0.028, -0.20, -0.15, -0.028, 0.028)


def cesto(k: Kit):
    k.part = 'Cesto'
    # Alça no punho, cesto pendurado abaixo, com pão e um pano vermelho.
    for s in (-1, 1):
        k.aabb('oak', -0.012, 0.012, -0.16, 0.0, s * 0.10 - 0.012, s * 0.10 + 0.012)
    k.aabb('oak', -0.012, 0.012, -0.012, 0.012, -0.11, 0.11)
    k.aabb('plank', -0.13, 0.13, -0.36, -0.30, -0.17, 0.17)
    k.aabb('plank', -0.15, 0.15, -0.30, -0.18, -0.19, 0.19)
    k.aabb('plank', -0.16, 0.16, -0.18, -0.15, -0.20, 0.20)
    k.aabb('red', -0.11, 0.11, -0.17, -0.13, -0.15, 0.15)
    k.aabb('ochre', -0.05, 0.07, -0.16, -0.10, -0.08, 0.06)


ITENS = dict(cajado_mago=cajado_mago, cajado_viajante=cajado_viajante, lanterna=lanterna, martelo=martelo,
             lanca=lanca, escudo=escudo, machado=machado, cesto=cesto)


def build(asset: str):
    k = Kit(asset, 7700)
    ITENS[asset.replace('prop_aldeao_', '')[:-3]](k)
    return k.b
