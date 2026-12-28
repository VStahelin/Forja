"""Armas de classe dos heróis (21/12/2026), separadas do corpo e presas no Godot.

Origem no ponto de pegada da mão (ou no encaixe das costas, para aljava, escudo e alaúde),
cabo para +Y, frente em +Z, medidas em metros, 32 px/m. Mesmo kit de sólidos da muralha.

- SM_Weapon_HandAxe_01: machado de mão do guerreiro (0,6 m), barba curva e cabo com tiras.
- SM_Weapon_Staff_01: cajado da maga (1,8 m), raiz torta em cima abraçando o cristal roxo.
- SM_Weapon_Longbow_01: arco longo da patrulheira (1,5 m), em sete segmentos, com corda.
- SM_Prop_Quiver_01: aljava alta com penas brancas, nas costas da patrulheira.
- SM_Weapon_HolyHammer_01: martelo sagrado do paladino, cabeça com sol de latão.
- SM_Prop_TowerShield_01: escudo de torre do paladino, nas costas, com sol de latão.
- SM_Weapon_RachaCancela_01: machado de duas mãos do guerreiro (1,3 m).
- SM_Weapon_MachadoCorrente_01: machado de gancho do guerreiro, com corrente (0,8 m).
- SM_Weapon_Dagger_01: Corta-Coleira, a adaga curva da patrulheira (0,45 m).
- SM_Weapon_ArcoVigilia_01, SM_Weapon_ArcoGalhada_01 e SM_Weapon_BestaPatrulha_01: armas próprias da patrulheira.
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
        k.aabb('linen', -0.028, 0.028, s * 0.095 - 0.012, s * 0.095 + 0.012, -0.028, 0.028)
        k.aabb('iron', -0.02, 0.02, s * 0.46 - 0.014, s * 0.46 + 0.014, -0.082, -0.036)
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


def racha_cancela(k):
    """Machado de duas mãos: lâmina larga de um lado, cunha de rachar do outro, presa com ferragem de cancela."""
    k.part = 'Racha'
    k.aabb('oak', -0.026, 0.026, -0.42, 0.72, -0.026, 0.026)
    for y0, y1 in ((-0.10, 0.10), (0.24, 0.38)):
        k.aabb('leather', -0.031, 0.031, y0, y1, -0.031, 0.031)
    k.aabb('iron', -0.036, 0.036, -0.48, -0.40, -0.036, 0.036)
    k.aabb('iron', -0.04, 0.04, 0.50, 0.74, -0.045, 0.045)
    k.prism('iron', [(-0.03, 0.74, -0.03), (-0.03, 0.74, 0.03), (-0.03, 0.84, 0.0)], (0.06, 0, 0))
    # Lâmina em meia-lua, com o gume claro por fora.
    k.prism('steel', [(-0.018, 0.54, 0.04), (-0.018, 0.70, 0.04), (-0.018, 0.84, 0.21), (-0.018, 0.75, 0.29),
                      (-0.018, 0.62, 0.32), (-0.018, 0.47, 0.29), (-0.018, 0.36, 0.19)], (0.036, 0, 0))
    gume = [(0.0, 0.85, 0.21), (0.0, 0.76, 0.30), (0.0, 0.62, 0.33), (0.0, 0.46, 0.30), (0.0, 0.35, 0.19)]
    for a, b in zip(gume, gume[1:]):
        k.beam3('plate', a, b, X, 0.035, 0.022)
    # Cunha atrás e a dobradiça da cancela como reforço.
    k.prism('iron', [(-0.026, 0.55, -0.04), (-0.026, 0.69, -0.04), (-0.026, 0.65, -0.19), (-0.026, 0.59, -0.19)], (0.052, 0, 0))
    for s in (-1, 1):
        k.aabb('brass', s * 0.022, s * 0.032, 0.59, 0.65, 0.04, 0.20)
        for z in (0.07, 0.17):
            k.aabb('iron', s * 0.030, s * 0.040, 0.606, 0.634, z - 0.014, z + 0.014)


def machado_corrente(k):
    """Machado de gancho: a barba comprida puxa, e a corrente sai do pomo e dá a volta no cabo."""
    k.part = 'Corrente'
    k.aabb('oak', -0.02, 0.02, -0.14, 0.44, -0.02, 0.02)
    k.aabb('leather', -0.025, 0.025, -0.07, 0.08, -0.025, 0.025)
    k.aabb('iron', -0.028, 0.028, 0.32, 0.47, -0.03, 0.03)
    k.prism('steel', [(-0.012, 0.35, 0.02), (-0.012, 0.46, 0.02), (-0.012, 0.51, 0.13), (-0.012, 0.47, 0.22), (-0.012, 0.36, 0.20)],
            (0.024, 0, 0))
    # O gancho: a ponta de baixo volta para o cabo.
    for a, b, w in (((0, 0.37, 0.19), (0, 0.25, 0.20), 0.05), ((0, 0.26, 0.205), (0, 0.18, 0.15), 0.042), ((0, 0.19, 0.155), (0, 0.19, 0.09), 0.03)):
        k.beam3('steel', a, b, X, w, 0.024)
    k.beam3('plate', (0, 0.50, 0.15), (0, 0.46, 0.235), X, 0.03, 0.016)
    k.beam3('plate', (0, 0.46, 0.235), (0, 0.27, 0.228), X, 0.028, 0.016)
    k.prism('iron', [(-0.014, 0.44, -0.03), (-0.014, 0.42, -0.12), (-0.014, 0.36, -0.03)], (0.028, 0, 0))
    k.aabb('iron', -0.03, 0.03, -0.20, -0.13, -0.03, 0.03)
    # Elos: alternam o plano e sobem em espiral do pomo até a cabeça.
    for i in range(11):
        a = i * 1.15
        r = 0.045
        c = (math.cos(a) * r, -0.13 + 0.045 * i, math.sin(a) * r)
        if -0.08 < c[1] < 0.09:
            continue
        k.obox('iron' if i % 2 else 'plate', c, ((math.cos(a), 0, math.sin(a)), Y, (-math.sin(a), 0, math.cos(a))), (0.010, 0.027, 0.018))
    for i in range(4):
        k.obox('iron' if i % 2 else 'plate', (0.0, -0.215 - 0.045 * i, 0.004 * i), (X, Y, Z) if i % 2 else (Z, Y, (-1, 0, 0)), (0.018, 0.027, 0.009))


def adaga(k):
    """Corta-Coleira: lâmina curta e curva, gume para +Z, com o gancho na ponta que abre o fecho da coleira."""
    k.part = 'Adaga'
    k.aabb('leather', -0.017, 0.017, -0.06, 0.06, -0.02, 0.02)
    for y in (-0.036, 0.0, 0.036):
        k.aabb('oak', -0.0195, 0.0195, y - 0.006, y + 0.006, -0.0225, 0.0225)
    k.aabb('iron', -0.022, 0.022, -0.09, -0.06, -0.026, 0.026)
    k.aabb('osso', -0.015, 0.015, -0.108, -0.09, -0.018, 0.018)
    k.aabb('iron', -0.022, 0.022, 0.06, 0.08, -0.042, 0.046)
    # Lâmina em quatro gomos que viram para a frente; costas escuras e gume claro.
    meio = [(0.08, -0.004), (0.155, -0.012), (0.23, -0.006), (0.295, 0.018), (0.345, 0.056)]
    larg = [0.052, 0.056, 0.05, 0.036, 0.012]
    for i in range(4):
        (y0, z0), (y1, z1) = meio[i], meio[i + 1]
        a, b = larg[i] / 2, larg[i + 1] / 2
        k.prism('steel', [(-0.008, y0, z0 - a), (-0.008, y1, z1 - b), (-0.008, y1, z1 + b), (-0.008, y0, z0 + a)], (0.016, 0, 0))
        k.beam3('iron', (0, y0, z0 - a), (0, y1, z1 - b), X, 0.010, 0.021)
        k.beam3('plate', (0, y0, z0 + a), (0, y1, z1 + b), X, 0.012, 0.009)


def _membros(k, mat, pts, w0, w1, chato=0.8):
    """Os dois braços do arco: pts em (altura, z), da pega para a ponta."""
    for s in (-1, 1):
        n = len(pts) - 1
        for i in range(n):
            w = w0 + (w1 - w0) * i / max(1, n - 1)
            k.beam3(mat, (0, s * pts[i][0], pts[i][1]), (0, s * pts[i + 1][0], pts[i + 1][1]), X, w, w * chato)


def _pena(k, x, y, z, s=1.0):
    """Pena branca presa por um fio, caída."""
    k.beam3('linen', (x, y, z), (x + 0.01, y - 0.05 * s, z - 0.012), X, 0.007, 0.007)
    k.beam3('osso', (x + 0.01, y - 0.04 * s, z - 0.01), (x + 0.016, y - 0.19 * s, z - 0.03), X, 0.008, 0.012)
    k.beam3('pena', (x + 0.01, y - 0.06 * s, z - 0.014), (x + 0.015, y - 0.16 * s, z - 0.028), X, 0.044, 0.008)
    k.beam3('dark', (x + 0.015, y - 0.155 * s, z - 0.026), (x + 0.017, y - 0.18 * s, z - 0.03), X, 0.03, 0.009)


def arco_vigilia(k):
    """Arco da Vigília: teixo escuro com as pontas viradas, punho gasto e uma pena branca na ponta."""
    k.part = 'Arco'
    _membros(k, 'carv', [(0.05, 0.0), (0.26, 0.012), (0.46, -0.03), (0.63, -0.105), (0.75, -0.15), (0.85, -0.125)], 0.05, 0.026)
    _membros(k, 'carvc', [(0.07, 0.022), (0.27, 0.033), (0.45, -0.006)], 0.026, 0.02, 0.5)
    k.aabb('leather', -0.03, 0.03, -0.09, 0.09, -0.032, 0.032)
    k.aabb('pele', -0.032, 0.032, -0.02, 0.05, -0.034, 0.034)
    for s in (-1, 1):
        k.aabb('linen', -0.031, 0.031, s * 0.10 - 0.012, s * 0.10 + 0.012, -0.031, 0.034)
        k.aabb('iron', -0.022, 0.022, s * 0.44 - 0.015, s * 0.44 + 0.015, -0.05, 0.004)
        k.beam3('osso', (0, s * 0.84, -0.13), (0, s * 0.90, -0.10), X, 0.024, 0.022)
        k.aabb('linen', -0.017, 0.017, s * 0.765 - 0.016, s * 0.765 + 0.016, -0.168, -0.13)
    k.beam3('gut', (0, -0.76, -0.165), (0, 0.76, -0.165), X, 0.008, 0.008)
    _pena(k, 0.02, 0.80, -0.14)
    _pena(k, -0.03, 0.78, -0.14, 0.7)


def arco_galhada(k):
    """Arco de Galhada: dois ramos de chifre presos num punho de madeira, com três cordas de tendão."""
    k.part = 'Arco'
    _membros(k, 'osso', [(0.06, 0.0), (0.22, 0.03), (0.40, 0.0), (0.56, -0.07), (0.69, -0.145), (0.80, -0.16)], 0.056, 0.026, 0.95)
    for s in (-1, 1):
        # Galhos do chifre, todos para a frente e um pouco para o lado, com a ponta gasta mais escura.
        for y, z, dy, dz, x in ((0.20, 0.03, 0.09, 0.13, 0.03), (0.38, 0.0, 0.10, 0.12, -0.035), (0.55, -0.065, 0.11, 0.09, 0.025)):
            m = (x * 0.6, s * (y + dy * 0.55), z + dz * 0.65)
            k.beam3('osso', (0, s * y, z), m, X, 0.034, 0.032)
            k.beam3('pele', m, (x, s * (y + dy), z + dz), X, 0.02, 0.02)
        k.aabb('iron', -0.034, 0.034, s * 0.085 - 0.018, s * 0.085 + 0.018, -0.036, 0.036)
        k.obox('osso', (0, s * 0.71, -0.15), (X, Y, Z), (0.034, 0.014, 0.016))
        k.aabb('leather', -0.03, 0.03, s * 0.30 - 0.03, s * 0.30 + 0.03, -0.012, 0.046)
    k.aabb('oak', -0.03, 0.03, -0.075, 0.075, -0.032, 0.032)
    k.aabb('leather', -0.033, 0.033, -0.05, 0.05, -0.035, 0.035)
    for x in (-0.026, 0.0, 0.026):
        k.beam3('gut', (x, -0.71, -0.166), (x, 0.71, -0.166), X, 0.007, 0.007)
    _pena(k, 0.036, -0.08, 0.0, 0.8)


def besta(k):
    """Besta de patrulha: a pega é o cabo de baixo, a coronha vai para -Z e o arco de aço fica na ponta, em +Z."""
    k.part = 'Besta'
    k.aabb('leather', -0.02, 0.02, -0.07, 0.05, -0.026, 0.026)
    k.aabb('iron', -0.022, 0.022, -0.085, -0.07, -0.028, 0.028)
    k.aabb('wood', -0.032, 0.032, 0.05, 0.115, -0.20, 0.40)
    k.aabb('oak', -0.03, 0.03, 0.02, 0.11, -0.34, -0.20)
    k.aabb('leather', -0.034, 0.034, 0.005, 0.12, -0.37, -0.33)
    k.aabb('iron', -0.036, 0.036, 0.045, 0.12, 0.29, 0.35)
    k.aabb('brass', -0.034, 0.034, 0.045, 0.12, 0.04, 0.07)
    k.beam3('iron', (0, 0.05, 0.045), (0, -0.01, 0.075), X, 0.012, 0.012)
    for s in (-1, 1):
        k.beam3('steel', (0, 0.085, 0.36), (s * 0.17, 0.085, 0.345), Y, 0.034, 0.03)
        k.beam3('steel', (s * 0.16, 0.085, 0.347), (s * 0.31, 0.085, 0.275), Y, 0.028, 0.026)
        k.aabb('plate', s * 0.325 - 0.016, s * 0.325 + 0.016, 0.066, 0.104, 0.245, 0.285)
        k.beam3('gut', (s * 0.315, 0.128, 0.262), (0, 0.128, 0.075), Y, 0.009, 0.009)
        k.aabb('linen', s * 0.055 - 0.014, s * 0.055 + 0.014, 0.05, 0.12, 0.335, 0.385)
    k.aabb('iron', -0.012, 0.012, 0.115, 0.14, 0.05, 0.08)
    # Virote armado no trilho, com a ponta de ferro e as penas brancas.
    k.aabb('oak', -0.007, 0.007, 0.119, 0.133, 0.07, 0.43)
    k.prism('plate', [(-0.018, 0.126, 0.42), (0.018, 0.126, 0.42), (0.0, 0.126, 0.49)], (0, 0.012, 0))
    k.aabb('pena', -0.024, 0.024, 0.124, 0.129, 0.085, 0.15)
    # Estribo na frente, para armar com o pé.
    for s in (-1, 1):
        k.beam3('iron', (s * 0.02, 0.085, 0.37), (s * 0.045, 0.085, 0.45), Y, 0.012, 0.012)
    k.aabb('iron', -0.05, 0.05, 0.079, 0.091, 0.445, 0.458)


ARMAS = dict(machado=machado, cajado=cajado, arco=arco, aljava=aljava, martelo=martelo, escudo=escudo, alaude=alaude, racha_cancela=racha_cancela,
             machado_corrente=machado_corrente, adaga=adaga, arco_vigilia=arco_vigilia, arco_galhada=arco_galhada, besta=besta)


def build(asset: str):
    k = Kit(asset, 8800)
    ARMAS[asset.replace('prop_heroi_', '')[:-3]](k)
    return k.b
