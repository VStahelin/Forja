"""Pintura v2 dos personagens: manchas orgânicas (ruído suave, em 4 tons da mesma cor), veio que segue
a peça na madeira e no osso, borda gasta no metal e no couro, barra suja no pano. Sem luz pintada."""
import numpy as np

from mr_lib.aldeoes import PALETA

PANO = ('green', 'blue', 'red', 'purple', 'wool', 'linen', 'ochre', 'apron', 'navy', 'moss', 'mustard', 'roxo', 'white', 'burnt', 'carne', 'barro', 'corvo', 'fcom', 'fcomb', 'finc', 'fincb', 'frar', 'frarb', 'fepi', 'fepib', 'flen', 'flenb', 'luto', 'lutoc', 'forrov')
METAL = ('ouro', 'steel', 'iron', 'plate', 'brass', 'ferrugem', 'mverde', 'mazul', 'mroxo', 'gelo', 'geloe')
VEIO = ('wood', 'oak', 'carv', 'carvc', 'carve', 'osso', 'pena', 'hairb', 'hairg', 'hairr', 'hairk', 'cerda')
LISO = ('eye', 'iris', 'lente', 'glow', 'gem', 'olho', 'magia', 'rubi', 'fogo', 'veneno', 'alma', 'almae')


def _h(i, j, l, s):
    return np.mod(np.sin(i * 127.1 + j * 311.7 + l * 74.7 + s * 19.19) * 43758.5453, 1)


def ruido(p, s):
    i = np.floor(p); f = p - i; f = f * f * (3 - 2 * f)
    v = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
                v = v + w * _h(i[:, 0] + a, i[:, 1] + b, i[:, 2] + c, s)
    return v


def tinta(rows, name, arma=False):
    mat = name.split('_')[0]
    num = int(''.join(ch for ch in name.split('_')[1] if ch.isdigit()) or 0) if '_' in name else 0
    base = np.array(list(bytes.fromhex(PALETA[mat])), dtype=float)
    # As armas são modeladas em metros, bem menores que os itens vestidos: manchas menores e mais contraste.
    grao, forca = (2.4, 1.6) if arma else (1.0, 1.0)
    p = np.asarray(rows.model_position, dtype=float) * grao
    n = np.asarray(rows.normalized_position, dtype=float)
    nor = np.abs(np.asarray(rows.element_normal, dtype=float))
    if mat in LISO:
        return np.column_stack([np.tile(base, (len(p), 1)), np.full(len(p), 255)])
    e = np.asarray(rows.element_position, dtype=float) * grao
    esc = np.full(3, 0.52)
    if mat in VEIO:
        # estica a mancha no eixo mais comprido da caixa
        tam = e.max(0) - e.min(0)
        esc = np.where(np.arange(3) == int(np.argmax(tam)), 0.16, 0.95)
        q = e * esc + num * 3.7
    else:
        q = p * esc
    v = 0.68 * ruido(q, 1) + 0.32 * ruido(q * 2.1 + 9, 2)
    tom = np.select([v < 0.36, v < 0.52, v < 0.68], [-0.15, -0.05, 0.03], 0.12)
    tom = tom * forca
    if arma and mat == 'leather':
        # Tira de couro enrolada no cabo.
        volta = np.mod(p[:, 1] * 0.42 + (p[:, 0] + p[:, 2]) * 0.16, 1)
        tom = tom * 0.6 + np.where(volta < 0.3, -0.3, 0.05)
    # distância até a borda da face, nos dois eixos do plano dela
    livre = nor < 0.5
    d = np.where(livre, np.minimum(n, 1 - n), 1.0)
    borda = d.min(1)
    if mat in METAL:
        tom = tom * 0.8 + np.where((borda < 0.09) & (ruido(p * 0.9, 5) > 0.38), 0.17, 0)
    elif mat in ('leather', 'dark', 'pele', 'couroc'):
        tom = tom + np.where((borda < 0.08) & (ruido(p * 0.8, 6) > 0.52), 0.12, 0)
    elif mat in PANO:
        tom = tom - 0.13 * np.clip((3.2 - p[:, 1]) / 3.2, 0, 1)
    elif mat in ('ardo', 'ardoc'):
        tom = tom * 0.8 + np.where((borda < 0.03) & (ruido(p * 0.7, 6) > 0.5), 0.2, 0)
    elif mat in ('perg', 'pergs'):
        tom = tom * 0.6 - np.where((borda < 0.05) & (ruido(p * 0.6, 8) > 0.35), 0.16, 0)
    elif mat in ('folha', 'folhac', 'petala'):
        tom = tom * 0.9 + np.where(borda < 0.1, 0.13, 0) - np.where(ruido(p * 1.3, 4) > 0.7, 0.12, 0)
    elif mat in ('palha', 'palhae'):
        tom = tom * 0.6 + np.where(np.mod(np.floor(p[:, 0] * 1.4 + p[:, 2] * 1.4) + np.floor(p[:, 1]), 2) < 1, -0.16, 0.08)
    elif mat in ('skin', 'skinb', 'tez', 'palido'):
        tom = tom * 0.55
    # Cada caixa tem um leve desvio próprio, para volumes vizinhos da mesma cor não se fundirem.
    tom = tom + (((num * 7919) % 7) - 3) * 0.013
    return np.column_stack([np.clip((1 + tom[:, None]) * base, 0, 255), np.full(len(p), 255)])


def paint(model_path, texture_path, arma=False):
    from Tools.TexturePainter import TexturePainter
    t = TexturePainter.from_bbmodel(model_path)
    for e in t.all_elements():
        e.paint_surface_arrays(lambda rows, name=e.name: tinta(rows, name, arma))
    t.save(texture_path, edge_dilation=1)
