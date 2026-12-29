"""Plantas que se colhem na estrada (29/12/2026): as quatro da botânica em versão leve, para a pista.

Mesmas peças e pintura de botanica.py, com menos folhas e formas maiores, para ler de longe na câmera da run.
- run_planta_raiz_de_ferro: garras de raiz cor de ferro com ferrugem saindo da terra, e um tufo de folhas em cima.
- run_planta_musgo_da_lua: pedra coberta de musgo claro, com hastes finas que acabam em meia-lua acesa.
- run_planta_urtiga_brasa e run_planta_cicuta_mansa: as aprovadas, simplificadas.
"""
from __future__ import annotations

import math

from mr_lib.muralha import add, cross, mul, norm, sub


def _base():
    from mr_lib import botanica
    return botanica


def run_planta_raiz_de_ferro(k):
    B = _base()
    r = k.rng
    B.torrao(k, 0.20)
    k.part = 'Raizes'
    for i, (giro, alto, longe, grossa) in enumerate(((10, 0.30, 0.34, 0.046), (82, 0.22, 0.30, 0.038), (150, 0.34, 0.33, 0.044), (222, 0.24, 0.35, 0.040), (295, 0.31, 0.31, 0.043))):
        a = math.radians(giro)
        lado = (math.cos(a), 0, -math.sin(a))
        pts = []
        for j in range(7):                      # sobe do meio, faz o arco e volta a entrar na terra
            f = j / 6
            d = 0.03 + longe * f
            y = 0.05 + alto * math.sin(math.pi * min(1, f * 1.04 + 0.12)) ** 0.8 if f < 0.94 else -0.02
            t = 0.05 * math.sin(f * 7 + i)
            pts.append(add((math.sin(a) * d, y, math.cos(a) * d), mul(lado, t)))
        k.tubo('raizf', pts, [grossa * w for w in (1.15, 1.05, 0.98, 0.86, 0.72, 0.52, 0.30)], 5, r.uniform(0, 60))
        # espinho de ferro no alto do arco
        k.gota('raizf', pts[2], (math.sin(a) * .5, 1, math.cos(a) * .5), 0.10, 0.026, 4)
    k.part = 'Toco'
    k.tubo('raizf', [(0, 0, 0), (0.01, 0.16, 0), (-0.01, 0.30, 0.01), (0, 0.38, 0)], [0.085, 0.075, 0.062, 0.040], 6)
    k.part = 'Folhas'
    for i in range(5):
        B.folha_larga(k, 'folha', (0, 0.35, 0), 72 * i + 20, 48, 0.26, 0.062, 4, -75, 0, 0.0, 0.2)


def run_planta_musgo_da_lua(k):
    B = _base()
    r = k.rng
    k.part = 'Pedra'
    k.tubo('pedra', [(0, -0.01, 0), (0.01, 0.09, 0), (0, 0.18, 0.01), (0, 0.23, 0.01)], [0.25, 0.27, 0.20, 0.08], 7, 12)
    k.gota('pedra', (0.27, -0.01, 0.10), (0.1, 1, 0), 0.12, 0.085, 5)
    k.part = 'Musgo'
    tufos = [(0, 0.20, 0.0, 0.15)] + [(math.sin(a) * 0.17, 0.13, math.cos(a) * 0.17, 0.105) for a in (0.2, 1.35, 2.5, 3.7, 5.0)] + [(0.26, 0.08, 0.12, 0.075), (-0.24, 0.02, 0.12, 0.075)]
    for i, (x, y, z, w) in enumerate(tufos):     # cada tufo um pouco torto e em altura própria, para as faces não coincidirem
        y += 0.0071 * i
        dx, dz = x * 0.16 + 0.004 * i, z * 0.16 - 0.003 * i
        k.tubo('musgo', [(x, y - 0.02, z), (x + dx, y + w * 0.35, z + dz), (x + dx * 1.7, y + w * 0.75, z + dz * 1.7)], [w * 0.95, w, w * 0.45], 7, r.uniform(0, 50))
    k.part = 'Luas'
    for giro, sobe, comp, onde, tam in ((15, 80, 0.36, (0.02, 0.27, 0.02), 0.085), (130, 68, 0.26, (0.09, 0.24, -0.05), 0.068), (250, 66, 0.29, (-0.09, 0.24, -0.02), 0.072), (60, 58, 0.18, (0.13, 0.20, 0.10), 0.055)):
        haste = k.caminho(onde, B.direcao(giro, sobe), comp, 4, 25)
        k.tubo('haste', haste, [0.012, 0.010, 0.009, 0.009, 0.010], 4)
        c = add(haste[-1], (0, tam * 0.95, 0))
        lua = [add(c, (math.cos(t) * tam, math.sin(t) * tam, 0)) for t in (math.radians(g) for g in range(50, 311, 37))]
        k.tubo('lua', lua, [tam * w for w in (0.06, 0.20, 0.32, 0.38, 0.38, 0.32, 0.20, 0.06)][:len(lua)], 5)


def run_planta_urtiga_brasa(k):
    B = _base()
    B.torrao(k, 0.17)
    for x, z, giro, alto, nos in ((0.0, 0.0, 20, 0.66, 3), (-0.06, 0.04, 285, 0.46, 2)):
        k.part = 'Haste'
        pts = k.caminho((x, 0, z), B.direcao(giro, 82 if nos == 3 else 66), alto, 4, 12)
        k.tubo('hasteb', pts, [0.026, 0.023, 0.020, 0.015, 0.009], 4, 45)
        for i in range(nos):
            j = i + 1
            tam = (0.33 - 0.06 * i) * (1 if nos == 3 else 0.85)
            k.part = 'Folhas'
            for lado in (0, 180):
                B.folha_larga(k, 'urtiga', pts[j], giro + 90 * i + lado, 26 + 9 * i, tam, tam * 0.36, 4, -75, 0, 0.22, 0.18, 0.34)
            k.part = 'Cachos'
            for lado in (90, 270):
                d = B.direcao(giro + 90 * i + lado, 5)
                for q in range(3):
                    k.gota('brasa' if q != 1 else 'brasb', add(pts[j], add(mul(d, 0.035 + 0.034 * q), (0, -0.012 * q * q, 0))), add(d, (0, -0.8, 0)), 0.055, 0.024, 4)
        k.part = 'Topo'
        for q in range(4):
            k.gota('brasa', pts[-1], B.direcao(giro + 90 * q, 55), 0.070, 0.022, 4)


def run_planta_cicuta_mansa(k):
    B = _base()
    B.torrao(k, 0.17)
    k.part = 'Haste'
    haste = k.caminho((0, 0, 0), B.direcao(35, 86), 0.56, 4, -8)
    k.tubo('hasteroxa', haste, [0.034, 0.028, 0.025, 0.021, 0.016], 6)
    for giro, comp in ((20, 0.36), (140, 0.33), (258, 0.36)):
        B.folha_renda(k, (0, 0.04, 0), giro, 40, comp, 2)
    galhos = [(haste[-1], sub(haste[-1], haste[-2]), 0.150)]
    for giro, comp, i, tam in ((285, 0.27, 2, 0.115), (105, 0.22, 2, 0.105), (10, 0.18, 3, 0.085)):
        k.part = 'Haste'
        g = k.caminho(haste[i], B.direcao(giro, 48), comp, 3, 30)
        k.tubo('hasteroxa', g, [0.016, 0.013, 0.011, 0.010], 4)
        galhos.append((g[-1], sub(g[-1], g[-2]), tam))
    for p, eixo, raio in galhos:                # guarda-chuva de tufos brancos
        eixo = norm(eixo)
        a = norm(cross(eixo, (0.3, 0.1, 1.0)))
        b = cross(eixo, a)
        k.part = 'Umbelas'
        for q, t in [(0.0, 0.0)] + [(1.0, math.tau * i / 6) for i in range(6)]:
            u = add(mul(a, math.cos(t)), mul(b, math.sin(t)))
            topo = add(add(p, mul(eixo, raio * (0.75 - 0.28 * q))), mul(u, raio * q * 0.92))
            k.tubo('raio', [p, topo], [0.006, 0.006], 3)
            n = norm(add(eixo, mul(u, 0.5 * q)))
            w = raio * 0.46
            k.tubo('umbela', [add(topo, mul(n, f * raio)) for f in (-0.10, 0.06, 0.24)], [w * 0.55, w, w * 0.45], 6, 30 * q)
