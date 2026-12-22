"""Armas de classe dos heróis (21/12/2026), separadas do corpo e presas no Godot.

Origem no ponto de pegada da mão (ou no encaixe das costas, para aljava, escudo e alaúde),
cabo para +Y, frente em +Z, medidas em metros, 32 px/m. Mesmo kit de sólidos da muralha.

- SM_Weapon_HandAxe_01: machado de mão do guerreiro (0,6 m), barba curva e cabo com tiras.
- SM_Weapon_Staff_01: cajado da maga (1,8 m), raiz torta em cima abraçando o cristal roxo.
- SM_Weapon_Longbow_01: arco longo da patrulheira (1,5 m), em sete segmentos, com corda.
- SM_Prop_Quiver_01: aljava alta com penas brancas, nas costas da patrulheira.
- SM_Weapon_HolyHammer_01: martelo sagrado do paladino, cabeça com sol de latão.
- SM_Prop_TowerShield_01: escudo de torre do paladino, nas costas, com sol de latão.
- SM_Weapon_Lute_01: alaúde do bardo, caixa em gomos e braço com cravelhas dobradas.
"""
from __future__ import annotations

import math

from mr_lib.muralha import Kit
from mr_lib.itens_aldeoes import galho

Z = (0.0, 0.0, 1.0)
X = (1.0, 0.0, 0.0)
Y = (0.0, 1.0, 0.0)


def sol(k, c, r, eixo='z', mat='brass', t=0.012):
    """Sol estilizado: disco quadrado e oito raios, deitado no plano perpendicular ao eixo."""
    x, y, z = c
    if eixo == 'z':
        k.aabb(mat, x - r * 0.45, x + r * 0.45, y - r * 0.45, y + r * 0.45, z, z + t)
        for i in range(8):
            a = i * math.pi / 4
            k.obox(mat, (x + math.cos(a) * r * 0.75, y + math.sin(a) * r * 0.75, z + t / 2),
                   ((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), Z), (r * 0.25, r * 0.07, t / 2))
    else:
        k.aabb(mat, x, x + t, y - r * 0.45, y + r * 0.45, z - r * 0.45, z + r * 0.45)
        for i in range(8):
            a = i * math.pi / 4
            k.obox(mat, (x + t / 2, y + math.sin(a) * r * 0.75, z + math.cos(a) * r * 0.75),
                   ((0, math.sin(a), math.cos(a)), (0, math.cos(a), -math.sin(a)), X), (r * 0.25, r * 0.07, t / 2))


def machado(k):
    k.part = 'Machado'
    k.aabb('oak', -0.02, 0.02, -0.14, 0.46, -0.02, 0.02)
    for y in (-0.06, 0.0, 0.06):
        k.aabb('iron', -0.024, 0.024, y - 0.012, y + 0.012, -0.024, 0.024)
    k.aabb('iron', -0.026, 0.026, -0.18, -0.13, -0.026, 0.026)
    k.aabb('iron', -0.028, 0.028, 0.36, 0.47, -0.028, 0.028)
    # Lâmina de barba: curva descendo para a frente, gume claro.
    k.prism('steel', [(0.0, 0.46, 0.02), (0.0, 0.50, 0.13), (0.0, 0.47, 0.20), (0.0, 0.30, 0.21), (0.0, 0.26, 0.15),
                      (0.0, 0.36, 0.02)], (0.022, 0, 0))
    k.aabb('iron', -0.002, 0.024, 0.28, 0.49, 0.19, 0.215)
    k.prism('iron', [(0.0, 0.43, -0.02), (0.0, 0.42, -0.08), (0.0, 0.39, -0.08), (0.0, 0.38, -0.02)], (0.02, 0, 0))


def cajado(k):
    k.part = 'Cajado'
    base = [(0.0, -0.55, 0.0), (0.016, -0.2, 0.01), (-0.012, 0.18, -0.008), (0.02, 0.55, 0.01), (-0.01, 0.9, -0.012),
            (0.012, 1.1, 0.0)]
    galho(k, base, 0.052, 0.046)
    k.aabb('iron', -0.03, 0.03, -0.62, -0.54, -0.03, 0.03)
    k.aabb('leather', -0.032, 0.032, -0.07, 0.11, -0.032, 0.032)
    # Raiz torta em quatro dedos abraçando o cristal.
    topo = base[-1]
    for i in range(4):
        a = i * math.pi / 2 + 0.4
        dx, dz = math.cos(a), math.sin(a)
        pts = [topo, (topo[0] + dx * 0.07, topo[1] + 0.06, topo[2] + dz * 0.07),
               (topo[0] + dx * 0.10, topo[1] + 0.16, topo[2] + dz * 0.10),
               (topo[0] + dx * 0.06, topo[1] + 0.27, topo[2] + dz * 0.06),
               (topo[0] + dx * 0.02, topo[1] + 0.31, topo[2] + dz * 0.02)]
        galho(k, pts, 0.03, 0.018, nos=False)
    c = (topo[0], topo[1] + 0.16, topo[2])
    k.obox('magia', c, ((0.7071, 0.0, 0.7071), Y, (-0.7071, 0.0, 0.7071)), (0.045, 0.085, 0.045))
    k.obox('magia', (c[0], c[1] + 0.105, c[2]), ((0.7071, 0.0, 0.7071), Y, (-0.7071, 0.0, 0.7071)), (0.025, 0.03, 0.025))
    k.aabb('brass', -0.04, 0.05, topo[1] - 0.02, topo[1] + 0.02, -0.04, 0.05)


def arco(k):
    k.part = 'Arco'
    # Origem na empunhadura (meio da madeira). Arco no plano YZ: a madeira curva para +Z (para longe
    # do arqueiro) e a corda fica atrás, em z = -0,16, do lado de quem puxa.
    pts = []
    for i in range(9):
        u = -1 + 2 * i / 8
        pts.append((0.0, 0.75 * u, 0.16 * (1 - u * u) - 0.16))
    for i in range(8):
        w = 0.042 - 0.018 * abs(-1 + 2 * (i + 0.5) / 8)
        k.beam3('oak', pts[i], pts[i + 1], X, w, w * 0.8)
    for s in (-1, 1):
        k.beam3('oak', (0.0, s * 0.75, -0.16), (0.0, s * 0.80, -0.20), X, 0.02, 0.018)
        k.aabb('pena', -0.012, 0.012, s * 0.70 - 0.012, s * 0.70 + 0.012, -0.172, -0.148)
    k.aabb('leather', -0.03, 0.03, -0.08, 0.08, -0.03, 0.03)
    k.beam3('gut', (0.0, -0.75, -0.16), (0.0, 0.75, -0.16), X, 0.008, 0.008)


def aljava(k):
    k.part = 'Aljava'
    k.aabb('leather', -0.07, 0.07, -0.32, 0.30, -0.06, 0.06)
    k.aabb('dark' if False else 'leather', -0.075, 0.075, 0.24, 0.30, -0.065, 0.065)
    k.aabb('brass', -0.074, 0.074, -0.02, 0.01, -0.064, 0.064)
    k.aabb('iron', -0.072, 0.072, -0.34, -0.30, -0.062, 0.062)
    for i, (x, z) in enumerate(((-0.035, -0.02), (0.0, 0.025), (0.035, -0.015), (-0.015, 0.03), (0.03, 0.03), (0.0, -0.035))):
        h = 0.40 + 0.03 * (i % 3)
        k.aabb('oak', x - 0.006, x + 0.006, 0.28, h, z - 0.006, z + 0.006)
        k.aabb('pena', x - 0.004, x + 0.004, h - 0.08, h + 0.01, z - 0.022, z + 0.022)


def martelo(k):
    k.part = 'Martelo'
    k.aabb('oak', -0.022, 0.022, -0.35, 0.62, -0.022, 0.022)
    k.aabb('leather', -0.026, 0.026, -0.08, 0.14, -0.026, 0.026)
    k.aabb('brass', -0.03, 0.03, -0.40, -0.34, -0.03, 0.03)
    k.aabb('plate', -0.11, 0.11, 0.58, 0.78, -0.08, 0.08)
    for s in (-1, 1):
        k.aabb('plate', s * 0.11, s * 0.135, 0.56, 0.80, -0.095, 0.095)
    k.aabb('brass', -0.115, 0.115, 0.66, 0.70, -0.085, 0.085)
    sol(k, (0.0, 0.68, 0.081), 0.07)
    sol(k, (0.0, 0.68, -0.093), 0.07)
    k.aabb('brass', -0.02, 0.02, 0.78, 0.83, -0.02, 0.02)


def escudo(k):
    k.part = 'Escudo'
    # Escudo de torre: costas do escudo em -Z (encostadas no herói), face para +Z, 1,0 × 0,6 m.
    k.aabb('oak', -0.30, 0.30, -0.50, 0.50, -0.02, 0.03)
    k.aabb('navy', -0.27, 0.27, -0.47, 0.47, 0.03, 0.038)
    for y in (-0.49, 0.49):
        k.aabb('plate', -0.31, 0.31, y - 0.025, y + 0.025, -0.025, 0.045)
    for x in (-0.295, 0.295):
        k.aabb('plate', x - 0.02, x + 0.02, -0.50, 0.50, -0.025, 0.045)
    sol(k, (0.0, 0.06, 0.038), 0.17)
    for x in (-0.25, 0.25):
        for y in (-0.44, 0.44):
            k.aabb('brass', x - 0.015, x + 0.015, y - 0.015, y + 0.015, 0.045, 0.055)


def alaude(k):
    k.part = 'Alaude'
    # Caixa em gomos (frente para +Z), braço para +Y, cravelhas dobradas para trás.
    for i in range(5):
        y = -0.24 + 0.06 * i
        w = 0.17 * math.sqrt(max(0.05, 1 - ((y + 0.06) / 0.26) ** 2))
        k.aabb('oak', -w, w, y - 0.03, y + 0.03, -0.08, 0.0)
        k.aabb('wood' if False else 'plank', -w * 0.96, w * 0.96, y - 0.028, y + 0.028, 0.0, 0.012)
    k.aabb('dark' if False else 'void', -0.035, 0.035, -0.12, -0.05, 0.012, 0.016)
    k.aabb('oak', -0.03, 0.03, 0.04, 0.42, -0.04, 0.01)
    k.aabb('iron', -0.028, 0.028, 0.04, 0.42, 0.01, 0.016)
    k.obox('oak', (0.0, 0.47, -0.04), (X, (0, 0.7071, -0.7071), (0, 0.7071, 0.7071)), (0.032, 0.07, 0.018))
    for i in range(3):
        for s in (-1, 1):
            k.aabb('brass', s * 0.03, s * 0.055, 0.44 + 0.035 * i, 0.455 + 0.035 * i, -0.06 - 0.035 * i, -0.045 - 0.035 * i)
    for x in (-0.012, 0.0, 0.012):
        k.aabb('gut', x - 0.002, x + 0.002, -0.2, 0.44, 0.017, 0.02)
    k.aabb('brass', -0.06, 0.06, -0.21, -0.19, 0.012, 0.022)


ARMAS = dict(machado=machado, cajado=cajado, arco=arco, aljava=aljava, martelo=martelo, escudo=escudo, alaude=alaude)


def build(asset: str):
    k = Kit(asset, 8800)
    ARMAS[asset.replace('prop_heroi_', '')[:-3]](k)
    return k.b
