"""Projéteis das classes na run piloto (22/12/2026): seta arcana da Maga, flecha da Patrulheira e
notas e onda de som do Bardo.

Mesmo kit, escala (metros, 32 px/m) e nomes de run_props.py: centrados na origem, ponta para -Z (lado
para onde o herói atira). As notas ficam de frente para a câmera, no plano XY. O Godot monta com
PecaRun.criar("SetaArcana") e acende magia, runa e fire. A parte Rastro da seta fica atrás (+Z).
"""
from __future__ import annotations

import math

from mr_lib.muralha import Kit
from mr_lib.run_props import gira, X, Y, Z


def cristal(k, mat, c, frente, tras, r, giro=0.0, achata=1.0):
    """Bipirâmide de quatro lados ao longo de Z: ponta comprida em -Z e cauda curta em +Z."""
    x, y, z = c
    v = [(x, y, z - frente), (x, y, z + tras)]
    for i in range(4):
        a = math.radians(giro + 90 * i)
        v.append((x + r * math.cos(a), y + r * achata * math.sin(a), z))
    f = []
    for i in range(4):
        a, b = 2 + i, 2 + (i + 1) % 4
        f += [(0, a, b), (1, b, a)]
    k.solid(mat, v, f)


def seta_arcana(k):
    k.part = 'Seta'
    cristal(k, 'magia', (0, 0, 0), 0.40, 0.16, 0.088, 45)
    # Garras escuras que seguram o cristal: dão leitura de objeto, não de luz solta.
    for i in range(4):
        a = math.radians(90 * i)
        u, n = (math.cos(a), math.sin(a), 0.0), (-math.sin(a), math.cos(a), 0.0)
        def p(r, z):
            return (u[0] * r, u[1] * r, z)
        k.prism('navy', [tuple(q[j] - n[j] * 0.014 for j in range(3)) for q in (p(0.055, 0.17), p(0.15, 0.10), p(0.088, -0.17))],
                tuple(n[j] * 0.028 for j in range(3)))
        k.prism('runa', [tuple(q[j] - n[j] * 0.009 for j in range(3)) for q in (p(0.158, 0.13), p(0.172, 0.05), p(0.118, -0.10))],
                tuple(n[j] * 0.018 for j in range(3)))
    # Colar de runa e coroa escura na cauda: prendem as garras e trazem o azul das runas para o corpo.
    cristal(k, 'runa', (0, 0, 0.02), 0.045, 0.045, 0.122, 0)
    cristal(k, 'navy', (0, 0, 0.15), 0.05, 0.10, 0.075, 0)
    # Rastro: lascas que diminuem e giram para trás.
    k.part = 'Rastro'
    for i, (r, z) in enumerate(((0.052, 0.34), (0.040, 0.50), (0.030, 0.64), (0.020, 0.76))):
        a = math.radians(110 * i)
        cristal(k, 'runa', (0.035 * math.cos(a), 0.035 * math.sin(a), z), 0.09 - 0.012 * i, 0.09 - 0.012 * i, r, 45 + 20 * i)


def flecha_patrulheira(k):
    k.part = 'Flecha'
    k.aabb('plank', -0.015, 0.015, -0.015, 0.015, -0.34, 0.46)
    # Ponta de caça em folha comprida, com nervura e amarração de couro.
    k.prism('steel', [(-0.052, 0.0, -0.40), (0.0, 0.0, -0.60), (0.052, 0.0, -0.40), (0.018, 0.0, -0.33), (-0.018, 0.0, -0.33)], (0, 0.014, 0))
    k.obox('steel', (0, 0.007, -0.43), (X, Y, Z), (0.010, 0.018, 0.12))
    k.aabb('leather', -0.022, 0.022, -0.022, 0.022, -0.335, -0.27)
    k.aabb('brass', -0.021, 0.021, -0.021, 0.021, 0.105, 0.128)
    # Três penas: duas verdes e a pena-guia clara, com ponta chanfrada.
    for i, mat in enumerate(('pena', 'folha', 'folha')):
        a = math.radians(90 + 120 * i)
        u, n = (math.cos(a), math.sin(a), 0.0), (-math.sin(a), math.cos(a), 0.0)
        for m, z0, z1, h in ((mat, 0.14, 0.33, 0.070), ('ochre' if mat == 'folha' else 'folha', 0.335, 0.425, 0.066)):
            corte = 0.05 if z0 < 0.3 else 0.0
            pts = [(0.012, z0), (h, z0 + corte), (h, z1), (0.012, z1 - 0.012)]
            k.prism(m, [(u[0] * r - n[0] * 0.005, u[1] * r - n[1] * 0.005, z) for r, z in pts], tuple(v * 0.010 for v in n))
    k.aabb('red', -0.017, 0.017, -0.017, 0.017, 0.43, 0.462)


def cabeca_nota(k, x, y, mat='ouro'):
    """Cabeça oval inclinada, de frente para a câmera, com miolo aceso."""
    a = math.radians(24)
    def oval(rx, ry):
        pts = []
        for i in range(8):
            t = math.radians(22.5 + 45 * i)
            px, py = rx * math.cos(t), ry * math.sin(t)
            pts.append((x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)))
        return pts
    k.prism(mat, [(px, py, -0.045) for px, py in oval(0.112, 0.082)], (0, 0, 0.09))
    k.prism('fire', [(px, py, -0.056) for px, py in oval(0.070, 0.046)], (0, 0, 0.112))


def seminima(k):
    k.part = 'Nota'
    cabeca_nota(k, -0.05, -0.17)
    k.aabb('ouro', 0.030, 0.066, -0.15, 0.27, -0.022, 0.022)
    k.obox('brass', (0.048, 0.28, 0), gira('z', 45), (0.028, 0.028, 0.028))


def colcheia(k):
    k.part = 'Nota'
    cabeca_nota(k, -0.08, -0.17)
    k.aabb('ouro', 0.0, 0.036, -0.15, 0.27, -0.022, 0.022)
    # Bandeirola em três degraus que caem e afinam.
    for a, b, e in (((0.018, 0.25), (0.10, 0.14), 0.085), ((0.09, 0.155), (0.155, 0.055), 0.062), ((0.15, 0.07), (0.145, -0.045), 0.040)):
        k.beam3('ouro', (a[0], a[1], 0), (b[0], b[1], 0), Z, e, 0.036)
    k.obox('fire', (0.018, 0.285, 0), gira('z', 45), (0.022, 0.022, 0.022))


def dupla(k):
    k.part = 'Nota'
    cabeca_nota(k, -0.20, -0.19)
    cabeca_nota(k, 0.12, -0.13)
    k.aabb('ouro', -0.120, -0.084, -0.17, 0.20, -0.022, 0.022)
    k.aabb('ouro', 0.200, 0.236, -0.11, 0.26, -0.022, 0.022)
    k.beam3('ouro', (-0.125, 0.205, 0), (0.241, 0.265, 0), Z, 0.072, 0.052)
    k.beam3('brass', (-0.110, 0.118, 0), (0.226, 0.173, 0), Z, 0.036, 0.040)


def onda_som(k):
    """Frente de som em arco, aberta para +Z: três arcos em degraus, o da frente mais alto e aceso."""
    k.part = 'Onda'
    for raio, alt, esp, abre, n, mat, z in ((0.62, 0.115, 0.034, 66, 9, 'fire', 0.0), (0.62, 0.070, 0.030, 58, 8, 'ouro', 0.085),
                                            (0.60, 0.040, 0.026, 46, 6, 'brass', 0.165)):
        passo = 2 * abre / n
        for i in range(n):
            g = -abre + passo * (i + 0.5)
            t = math.radians(g)
            f = 1 - 0.62 * (abs(g) / abre) ** 1.6      # some nas pontas
            meia = raio * math.radians(passo) * 0.5 * 1.03
            eixo = ((math.cos(t), 0, math.sin(t)), Y, (-math.sin(t), 0, math.cos(t)))
            k.obox(mat, (raio * math.sin(t), 0, 0.36 - raio * math.cos(t) + z), eixo, (meia, alt * f, esp * (0.6 + 0.4 * f)))


def estrelas(k):
    """Coroa de quatro estrelas para girar sobre a cabeça de quem está tonto (gire o nó no eixo Y)."""
    k.part = 'Estrelas'
    for i in range(4):
        g = 90 * i
        t = math.radians(g)
        cx, cz, cy = 0.36 * math.sin(t), 0.36 * math.cos(t), 0.045 * (-1) ** i
        u, n = (math.cos(t), 0.0, -math.sin(t)), (math.sin(t), 0.0, math.cos(t))
        R = 0.105 if i % 2 == 0 else 0.082
        # estrela facetada: dez pontas no contorno e um cume de cada lado; miolo aceso atravessando
        for m, f, e in (('ouro', 1.0, 0.030), ('fire', 0.50, 0.040)):
            v = [(cx + n[0] * e, cy, cz + n[2] * e), (cx - n[0] * e, cy, cz - n[2] * e)]
            for j in range(10):
                a = math.radians(90 + 36 * j)
                r = R * f * (1.0 if j % 2 == 0 else 0.46)
                v.append((cx + u[0] * r * math.cos(a), cy + r * math.sin(a), cz + u[2] * r * math.cos(a)))
            k.solid(m, v, [(c, 2 + j, 2 + (j + 1) % 10) for c in (0, 1) for j in range(10)])


def lascas(k):
    """Três lascas de pedra para a batida no muro: use a malha como partícula ou o conjunto inteiro."""
    k.part = 'Lasca'
    for (x, y, z), t, g in (((-0.10, 0.0, 0.02), 0.085, 20), ((0.09, 0.03, -0.03), 0.065, 75), ((0.01, -0.05, 0.10), 0.050, 130)):
        a, b = math.radians(g), math.radians(g + 100)
        v = [(x + t * math.cos(a), y - t * 0.4, z + t * math.sin(a)), (x + t * math.cos(b), y - t * 0.5, z + t * math.sin(b)),
             (x - t * math.cos((a + b) / 2), y - t * 0.35, z - t * math.sin((a + b) / 2)), (x + t * 0.15, y + t * 0.75, z)]
        k.solid('trim', v, [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)])


PECAS = dict(estrelas_tontura=estrelas, lascas_pedra=lascas, seta_arcana=seta_arcana, flecha_patrulheira=flecha_patrulheira, nota_seminima=seminima,
             nota_colcheia=colcheia, nota_dupla=dupla, onda_som=onda_som)


def build(asset: str):
    k = Kit(asset, 9950)
    PECAS[asset.replace('prop_run_', '')[:-3]](k)
    return k.b
