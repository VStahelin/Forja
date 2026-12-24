"""Interior da botânica (24/12/2026): térreo de pedra da casa da boticária, com a estufa aberta ao fundo.

Metros, chão em Y = 0, câmera em +Z olhando para -Z, sem parede da frente. A estufa fica à direita, como na
fachada. Móveis são peças soltas, com a origem no centro da base e as costas em z = 0 quando encostam na parede.
Os objetos de bancada e as plantas estão em botanica_objetos.py e botanica_vasos.py.
"""
from __future__ import annotations

from mr_lib.interiores import X, Z, alvenaria, gira, lajes
from mr_lib.interior_taverna import tabuas
from mr_lib.muralha import Kit

L, FUNDO, FRENTE, TOPO = 4.6, -3.4, 3.4, 3.3
V0, V1, VT = 0.75, 4.05, 2.62        # vão da estufa
EF, EB, ET = -5.3, 0.78, 2.3         # fundo da estufa, mureta e altura do vidro no fundo


def chao(k):
    k.part = 'Piso'
    k.aabb('core', -L, L, -0.16, -0.08, FUNDO, FRENTE)
    tabuas(k, -L, L, FUNDO, FRENTE, 0.0)


def paredes(k):
    k.part = 'Fundo'
    alvenaria(k, 'x', FUNDO, 1, -L, V0 - 0.02, TOPO)
    alvenaria(k, 'x', FUNDO, 1, V1 + 0.02, L, TOPO)
    k.part = 'Oeste'
    alvenaria(k, 'z', -L, 1, FUNDO - 0.02, FRENTE, TOPO)
    k.part = 'Leste'
    alvenaria(k, 'z', L, -1, FUNDO - 0.02, FRENTE, TOPO, [(-1.5, -0.4, 1.15, 2.2)])
    # Pórtico de carvalho da estufa, com painel de reboco em cima.
    k.part = 'Portico'
    for x in (V0, V1):
        k.aabb('base', x - 0.17, x + 0.17, 0.0, 0.34, FUNDO - 0.17, FUNDO + 0.17)
        k.aabb('oak', x - 0.12, x + 0.12, 0.34, TOPO, FUNDO - 0.13, FUNDO + 0.13)
    k.aabb('oak', V0 - 0.25, V1 + 0.25, VT, VT + 0.24, FUNDO - 0.15, FUNDO + 0.16)
    for x, s in ((V0, 1), (V1, -1)):
        k.beam3('oak', (x + s * 0.08, VT - 0.72, FUNDO), (x + s * 0.70, VT + 0.04, FUNDO), Z, 0.14, 0.14)
    k.aabb('paper', V0, V1, VT + 0.24, TOPO, FUNDO - 0.1, FUNDO + 0.02)
    for i in range(1, 4):
        x = V0 + (V1 - V0) * i / 4
        k.aabb('oak', x - 0.06, x + 0.06, VT + 0.22, TOPO, FUNDO - 0.08, FUNDO + 0.06)


def estufa(k):
    """Puxado de vidro atrás do pórtico: mureta, montantes de carvalho, vidro azul-noite e água inclinada."""
    lajes(k, V0 - 0.2, V1 + 0.2, EF, FUNDO)
    k.part = 'Mureta'
    alvenaria(k, 'x', EF, 1, V0 - 0.2, V1 + 0.2, EB)
    alvenaria(k, 'z', V0 - 0.2, 1, EF + 0.1, FUNDO - 0.16, EB)
    alvenaria(k, 'z', V1 + 0.2, -1, EF + 0.1, FUNDO - 0.16, EB)
    k.aabb('oak', V0 - 0.3, V1 + 0.3, EB, EB + 0.08, EF - 0.1, EF + 0.12)
    k.part = 'Vidro'
    n = 5
    k.aabb('navy', V0 - 0.2, V1 + 0.2, EB, ET, EF - 0.1, EF - 0.06)
    for i in range(n + 1):
        x = V0 - 0.15 + (V1 - V0 + 0.3) * i / n
        w = 0.06 if i in (0, n) else 0.035
        k.aabb('oak', x - w, x + w, EB + 0.06, ET, EF - 0.05, EF + 0.05)
        k.beam3('oak', (x, ET + 0.05, EF), (x, TOPO - 0.22, FUNDO - 0.1), X, 0.08, 0.07)
    k.aabb('iron', V0 - 0.2, V1 + 0.2, 1.52, 1.56, EF - 0.04, EF + 0.03)
    k.aabb('oak', V0 - 0.3, V1 + 0.3, ET, ET + 0.12, EF - 0.09, EF + 0.09)
    k.prism('navy', [(V0 - 0.2, ET + 0.12, EF), (V0 - 0.2, TOPO - 0.12, FUNDO - 0.12), (V0 - 0.2, TOPO - 0.08, FUNDO - 0.12), (V0 - 0.2, ET + 0.16, EF)], (V1 - V0 + 0.4, 0, 0))
    k.beam3('iron', (V0 - 0.2, (ET + TOPO) / 2 - 0.09, (EF + FUNDO) / 2), (V1 + 0.2, (ET + TOPO) / 2 - 0.09, (EF + FUNDO) / 2), Z, 0.03, 0.04)
    for x, s in ((V0 - 0.2, -1), (V1 + 0.2, 1)):        # laterais
        a, b = sorted((x + s * 0.06, x + s * 0.10))
        k.aabb('navy', a, b, EB, TOPO - 0.1, EF, FUNDO)
        k.aabb('oak', x - 0.05, x + 0.05, EB, EB + 0.08, EF, FUNDO - 0.1)
        for z in (EF + 0.62, EF + 1.25):
            k.aabb('oak', x - 0.03, x + 0.03, EB + 0.06, TOPO - 0.5, z - 0.03, z + 0.03)
    # Lanternas de cultivo: calha de ferro com a chapa acesa.
    k.part = 'Cultivo'
    for x in (V0 + 0.85, V1 - 0.85):
        z = EF + 0.95
        k.aabb('iron', x - 0.012, x + 0.012, 2.30, 2.85, z - 0.012, z + 0.012)
        k.prism('iron', [(x - 0.42, 2.18, z - 0.17), (x - 0.42, 2.18, z + 0.17), (x - 0.42, 2.31, z + 0.06), (x - 0.42, 2.31, z - 0.06)], (0.84, 0, 0))
        k.aabb('fire', x - 0.36, x + 0.36, 2.13, 2.18, z - 0.11, z + 0.11)


def teto(k):
    k.part = 'Teto'
    for z in (-3.1, -1.5, 0.1, 1.7):
        k.aabb('oak', -L, L, TOPO - 0.30, TOPO - 0.04, z - 0.12, z + 0.12)
        for s in (-1, 1):
            k.beam3('oak', (s * (L - 0.1), TOPO - 0.95, z), (s * (L - 0.75), TOPO - 0.28, z), Z, 0.13, 0.13)
    tabuas(k, -L, L, FUNDO, FRENTE, TOPO + 0.04, 0.07, 0.34)


# ---------------------------------------------------------------- móveis
def gaveteiro(k):
    """Balcão de boticário: 28 gavetinhas com puxador e etiqueta. 2,6 m; tampo a 0,98 m."""
    k.part = 'Corpo'
    w, d, h = 1.3, 0.52, 0.98
    k.aabb('oak', -w, w, 0.0, 0.10, 0.03, d - 0.05)
    k.aabb('core', -w + 0.05, w - 0.05, 0.10, h - 0.07, 0.02, d - 0.07)
    for s in (-1, 1):
        k.aabb('oak', s * w, s * (w - 0.07), 0.06, h - 0.06, 0.0, d)
    k.aabb('oak', -w - 0.05, w + 0.05, h - 0.07, h, -0.0, d + 0.05)
    nx, ny = 7, 4
    gw, gh = (2 * w - 0.14) / nx, (h - 0.19) / ny
    for i in range(nx + 1):
        x = -w + 0.07 + gw * i
        k.aabb('oak', x - 0.014, x + 0.014, 0.10, h - 0.07, d - 0.08, d - 0.012)
    k.part = 'Gavetas'
    for j in range(ny):
        for i in range(nx):
            x, y = -w + 0.07 + gw * (i + 0.5), 0.11 + gh * (j + 0.5)
            fora = 0.09 if (i, j) in ((2, 2), (5, 1)) else k.rng.uniform(0.0, 0.012)
            k.aabb('plank' if (i + j) % 3 else 'oak', x - gw / 2 + 0.018, x + gw / 2 - 0.018, y - gh / 2 + 0.012, y + gh / 2 - 0.012, d - 0.1, d + fora)
            k.aabb('paper', x - 0.055, x + 0.055, y + 0.012, y + 0.058, d + fora, d + fora + 0.005)
            k.obox('brass', (x, y - 0.03, d + fora + 0.014), gira('z', 45), (0.016, 0.016, 0.014))
            if fora > 0.05:
                k.aabb('folha', x - gw / 2 + 0.03, x + gw / 2 - 0.03, y + gh / 2 - 0.03, y + gh / 2 + 0.008, d, d + fora - 0.02)


def estante(k):
    """Estante de parede para potes: três prateleiras, 2,6 m por 1,35 m."""
    k.part = 'Estante'
    w, h = 1.3, 1.35
    for i in range(9):
        a = -w + 0.05 + (2 * w - 0.1) * i / 9
        k.aabb('plank' if i % 3 else 'oak', a + 0.004, a + (2 * w - 0.1) / 9 - 0.004, 0.0, h - 0.04, 0.0, 0.025)
    for x in (-w, 0.0, w):
        k.aabb('oak', x - 0.035, x + 0.035, -0.02, h, 0.02, 0.29)
    for y in (0.0, 0.45, 0.88):
        k.aabb('oak', -w, w, y, y + 0.045, 0.02, 0.30)
        if y:
            k.aabb('brass', -w + 0.04, w - 0.04, y + 0.085, y + 0.097, 0.285, 0.297)
    k.aabb('oak', -w - 0.07, w + 0.07, h - 0.03, h + 0.05, 0.0, 0.34)
    k.aabb('oak', -w - 0.03, w + 0.03, h - 0.09, h - 0.03, 0.0, 0.315)


def bancada(k):
    """Mesa de preparo da frente. Tampo a 0,86 m, com prateleira embaixo."""
    k.part = 'Bancada'
    w = 1.75
    for i in range(4):
        z = -0.46 + 0.23 * i
        k.aabb('plank' if i % 2 else 'oak', -w - 0.02 * (i % 2), w + 0.012 * i, 0.77, 0.86 + 0.002 * (i % 2), z + 0.004, z + 0.226)
    for s in (-1, 1):
        for z in (-0.36, 0.36):
            k.aabb('oak', s * (w - 0.18) - 0.06, s * (w - 0.18) + 0.06, 0.0, 0.77, z - 0.06, z + 0.06)
        k.aabb('oak', s * (w - 0.18) - 0.04, s * (w - 0.18) + 0.04, 0.60, 0.72, -0.3, 0.3)
    for z in (-0.40, 0.40):
        k.aabb('oak', -w + 0.24, w - 0.24, 0.66, 0.77, z - 0.025, z + 0.025)
    for i in range(3):
        k.aabb('plank', -w + 0.1, w - 0.1, 0.20, 0.235, -0.33 + 0.22 * i + 0.005, -0.11 + 0.22 * i - 0.005)


def degraus(k):
    """Escadinha de três andares para vasos, 2,7 m de largura."""
    k.part = 'Degraus'
    w = 1.35
    for j, (y, z) in enumerate(((1.00, 0.17), (0.66, 0.47), (0.32, 0.77))):
        for i in range(2):
            k.aabb('plank' if (i + j) % 2 else 'oak', -w, w, y - 0.045, y, z - 0.15 + 0.15 * i + 0.003, z + 0.15 * i - 0.003)
        for x in (-w + 0.08, 0.0, w - 0.08):
            k.aabb('oak', x - 0.035, x + 0.035, 0.0, y - 0.04, z - 0.11, z - 0.04)
            k.aabb('oak', x - 0.03, x + 0.03, y - 0.11, y - 0.045, z - 0.14, z + 0.14)


def escadinha(k):
    """Escada de mão que encosta na estante: 1,9 m, já inclinada para trás."""
    k.part = 'Escadinha'
    for s in (-1, 1):
        k.beam3('oak', (s * 0.21, 0.0, 0.46), (s * 0.18, 1.95, 0.0), X, 0.07, 0.045)
    for i in range(6):
        t = (i + 0.7) / 6.4
        k.aabb('plank', -0.2, 0.2, 1.95 * t - 0.018, 1.95 * t + 0.018, 0.46 * (1 - t) - 0.04, 0.46 * (1 - t) + 0.04)


def varal(k):
    """Vara de secagem presa por cordas. A vara fica em y = 0; 2,2 m de largura."""
    k.part = 'Varal'
    k.obox('oak', (0, 0, 0), gira('x', 45), (1.1, 0.022, 0.022))
    for x in (-0.9, 0.9):
        k.aabb('ochre', x - 0.011, x + 0.011, 0.0, 0.42, -0.011, 0.011)
        k.aabb('ochre', x - 0.02, x + 0.02, -0.036, 0.036, -0.036, 0.036)
    for i in range(6):
        k.aabb('iron', -0.752 + 0.3 * i, -0.744 + 0.3 * i, -0.06, 0.0, -0.005, 0.005)


PECAS = {f'env_vila_int_botanica_{f.__name__}_01': f for f in (chao, paredes, estufa, teto)}
PECAS.update({f'prop_int_botanica_{f.__name__}_01': f for f in (gaveteiro, estante, bancada, degraus, escadinha, varal)})


def build(asset):
    k = Kit(asset, 2424 + len(asset))
    PECAS[asset](k)
    return k.b
