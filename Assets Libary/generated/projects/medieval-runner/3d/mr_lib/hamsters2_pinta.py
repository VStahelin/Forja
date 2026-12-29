"""Pintura dos hamsters v2: pelo em mechas agrupadas que descem pelo corpo, com o desenho de cada pelagem
(risca do dorso, máscara, pontas escuras, faixa, manchas) em borda serrilhada. Roupa e ferragem usam pinta2."""
from types import SimpleNamespace

import numpy as np

from mr_lib.aldeoes import PALETA
from mr_lib.hamsters2 import PELAGEM, montar
from mr_lib import pinta2
from mr_lib.pinta2 import ruido, tinta

pinta2.PANO += ('vinho',)          # vermelho escuro da crista e da barra do cavaleiro

PELO = ('pc', 'pk', 'po', 'pp', 'cl')
rgb = lambda m: np.array(list(bytes.fromhex(PALETA[m])), dtype=float)


def pelo(rows, mat, num, k):
    base, esc, med, cla, desenho = PELAGEM[k.pelagem]
    q = np.asarray(rows.model_position, dtype=float) / k.e          # cotas da receita
    n = np.asarray(rows.normalized_position, dtype=float)
    nor = np.asarray(rows.element_normal, dtype=float)
    x, y, z = q.T
    hx, hy, hz = ((q - np.array(k.cab)) / k.t).T                    # cotas da cabeça
    quatro = k.cab[2] > 4
    m1 = ruido(q * (0.62, 0.26, 0.62) + 3, 11)                      # mechas compridas
    m2 = ruido(q * (1.25, 0.5, 1.25) + 17, 12)
    serra = (ruido(q * (1.1, 0.5, 1.1) + 31, 13) - 0.5) * 2         # borda serrilhada das marcas
    v = 0.6 * m1 + 0.4 * m2
    tom = np.select([v < 0.34, v < 0.47, v < 0.62], [-0.17, -0.06, 0.02], 0.12)
    cor = np.tile(rgb(cla if mat == 'cl' else base), (len(q), 1))

    def marca(onde, nome):
        cor[onde] = rgb(nome)

    dorso = (z < -1.5) & (np.abs(x) < 1.7 + 0.9 * serra) if not quatro else (y > 7.2) & (np.abs(x) < 1.7 + 0.9 * serra)
    topo = (hy > 1.2) & (np.abs(hx) < 1.25 + 0.6 * serra)
    if mat == 'cl':
        tom = tom * 0.62
    elif mat == 'pc':
        # Flanco mais claro perto da barriga.
        perto = (z + 1.8 * serra > 3.5) if not quatro else (y + 1.8 * serra < 3.6)
        if desenho != 'faixa':
            marca(perto, med)
        if desenho in ('risca', 'fuligem'):
            marca(dorso, esc)
        elif desenho == 'pontas':
            marca(y + serra < 1.7, med)
            marca((z < -4.2) & (y + serra < 3.2), esc)
        elif desenho == 'faixa':
            marca((z + 1.0 * serra > -2.4) & (z + 1.0 * serra < 2.6), cla)
        elif desenho == 'manchas':
            marca(ruido(q * 0.23 + 5, 21) + 0.07 * serra > 0.53, cla)
        else:
            tom = tom - 0.06 * dorso
    elif mat == 'pk':
        if desenho == 'pontas':
            # Máscara escura em volta dos olhos e do focinho.
            r = np.sqrt((hx / 4.3) ** 2 + ((hy + 0.4) / 2.5) ** 2) + 0.14 * serra
            marca((hz > 2.4) & (r < 1), esc)
        else:
            marca((hy + 0.7 * serra < -0.9) & (hz > -2.6), med)
            if desenho in ('risca', 'fuligem', 'manchas'):
                marca(topo & (hz < 3.0 + serra), esc)
        # Contorno mais escuro do pelo em volta do olho.
        olho = (hz > 2.6) & (((np.abs(hx) - 2.7) / 1.75) ** 2 + ((hy - 0.85) / 1.85) ** 2 < 1)
        marca(olho, 'hnevee' if desenho == 'liso' and k.pelagem == 'branco' else esc)
        if desenho == 'manchas':
            marca((hx + 0.5 * serra > 0.9) & (hy > -3) & (hz < 3.9), cla)
        if desenho == 'fuligem':
            marca((hz > 2) & (ruido(q * 0.7 + 8, 23) > 0.66), 'hchoce')
    elif mat == 'po':
        marca(np.ones(len(q), bool), esc)
        if desenho == 'liso':
            marca(np.ones(len(q), bool), base)
    elif mat == 'pp':
        marca(np.ones(len(q), bool), esc if desenho == 'pontas' else (cla if desenho == 'faixa' else base))
    # Quina levemente mais clara: separa um bloco do outro sem pintar luz.
    livre = np.abs(nor) < 0.5
    borda = np.where(livre, np.minimum(n, 1 - n), 1.0).min(1)
    tom = tom + np.where((borda < 0.07) & (m2 > 0.42), 0.075, 0)
    tom = tom + (((num * 7919) % 7) - 3) * 0.011
    if quatro is False:
        tom = tom - 0.07 * np.clip((1.8 - y) / 1.8, 0, 1)
    return np.column_stack([np.clip((1 + tom[:, None]) * cor, 0, 255), np.full(len(q), 255)])


def cor(rows, name, k):
    mat, num = name.split('_')[0], int(name.split('_')[1])
    if mat in PELO:
        return pelo(rows, mat, num, k)
    # Peças pequenas: mancha menor que a das pessoas.
    r = SimpleNamespace(model_position=np.asarray(rows.model_position, dtype=float) * 1.7, element_position=np.asarray(rows.element_position, dtype=float) * 1.7,
                        normalized_position=rows.normalized_position, element_normal=rows.element_normal)
    return tinta(r, name)


def paint(model_path, texture_path):
    from Tools.TexturePainter import TexturePainter
    k = montar(model_path.parent.name)
    t = TexturePainter.from_bbmodel(model_path)
    for e in t.all_elements():
        e.paint_surface_arrays(lambda rows, name=e.name: cor(rows, name, k))
    t.save(texture_path, edge_dilation=1)
