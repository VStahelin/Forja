"""Peças de interface das telas de dentro das casas (22/12/2026), no método do hud3d.py.
Painel, linha e botões são feitos para recorte em 9 partes: os cantos ficam inteiros e o miolo repete."""
from __future__ import annotations

from mr_lib.aldeoes import Kit
from mr_lib.cartas3d import RARIDADES, losango
from mr_lib.hud3d import Placa, _contador


def painel(k):
    p = Placa(k, 112, 112)
    for i in range(2):
        for j in range(2):
            p.b('ardo', 4 + 52 * i, 4 + 52 * j, 52, 52, -0.05 * ((i + j) % 2), 3)
    p.moldura(1.5, 1.5, 109, 109, 6, 2, 5, 'carvc')
    p.moldura(8, 8, 96, 96, 1.4, 4, 1.6, 'brass')
    p.cantos(0.6, 0.6, 110.8, 110.8, 6.8, 'iron', 17, 7)


def _linha(k, fundo, aro, t):
    p = Placa(k, 64, 40)
    p.b(fundo, 2, 2, 30, 36, 0, 3); p.b(fundo, 32, 2, 30, 36, 0.05, 3)
    p.moldura(1, 1, 62, 38, t, 2.4, 2.4, aro)
    for x in (2.2, 61.8):
        for y in (2.2, 37.8):
            p.b(aro, x - 2.4, y - 2.4, 4.8, 4.8, 4.4, 1.6)


def linha(k):
    _linha(k, 'ardoc', 'iron', 1.8)


def linha_ativa(k):
    _linha(k, 'navy', 'ouro', 2.4)


def _aba(k, ativa):
    p = Placa(k, 111, 25)
    m = 'carv' if ativa else 'carve'
    p.b(m, 3, 3, 52.5, 20, 0, 4); p.b(m, 55.5, 3, 52.5, 20, 0.1, 4)
    p.moldura(1.5, 1.5, 108, 22, 2.6, 2, 4, 'carvc' if ativa else 'carv')
    p.b('ouro' if ativa else 'iron', 8, 1, 95, 2 if ativa else 1.6, 6.4, 1.6)
    p.cantos(0.8, 0.8, 109.4, 23.4, 6.2, 'brass' if ativa else 'iron', 8, 4)


def aba(k):
    _aba(k, False)


def aba_ativa(k):
    _aba(k, True)


def _botao(k, miolo, aro, prego):
    p = Placa(k, 80, 27)
    for i in range(2):
        for j in range(2):
            p.b(miolo, 3 + 37 * i, 3 + 10.5 * j, 37, 10.2, 0.1 * i, 4)
    p.moldura(1.4, 1.4, 77.2, 24.2, 2.6, 3, 3.4, aro)
    for x in (3, 77):
        for y in (3, 24):
            p.b(aro, x - 3, y - 3, 6, 6, 5.6, 2)
            p.prego(x, y, 7.4, prego, 2.4)


def botao(k):
    _botao(k, 'carvc', 'iron', 'brass')


def botao_forte(k):
    _botao(k, 'red', 'brass', 'ouro')


def _celula(k, n, metal, claro, gema, fundo, raio):
    p = Placa(k, 44, 44)
    p.b(fundo, 2, 2, 40, 40, 0, 3)
    for g in (0, 45):
        p.b(raio, 11, 11, 22, 22, 1.2 + g / 200, 2, g)
    p.moldura(1.2, 1.2, 41.6, 41.6, 3, 2.6, 3, metal)
    for x in (3.2, 40.8):
        for y in (3.2, 40.8):
            p.b(metal, x - 3, y - 3, 6, 6, 5, 2)
            if n:
                losango(p, gema, x, y, 2.6, 7, None)
            else:
                p.prego(x, y, 7, 'brass', 2)


def vazia(k):
    p = Placa(k, 44, 44)
    p.b('carve', 2, 2, 40, 40, 0, 3)
    p.moldura(1.2, 1.2, 41.6, 41.6, 3, 2.6, 3, 'carvc')


def contador_curto(k):
    _contador(k, 85)


def ic_ferro(k):
    for i, (x, y, z) in enumerate(((-3.6, -3, 0), (3.6, -3, 0.4), (0, 2, 0.2))):
        k.box('steel' if i == 2 else 'iron', 'root', (x, y, z), (6.8, 4.2, 12), (0, 8 * (i - 1), 0))
        k.box('plate', 'root', (x, y + 1.9, z), (5.2, 0.9, 10.4), (0, 8 * (i - 1), 0))


def ic_selo(k):
    for s in (-1, 1):
        k.box('ouro', 'root', (s * 2.8, -6, -0.8), (3.6, 9, 0.9), (0, 0, s * 16))
    for g in (0, 30, 60):
        k.box('red', 'root', (0, 1.4, g / 300), (11.6, 11.6, 2), (0, 0, g))
    for g in (0, 45):
        k.box('rubi', 'root', (0, 1.4, 1.2 + g / 300), (7.6, 7.6, 1), (0, 0, g))
    k.box('ouro', 'root', (0, 0.6, 2), (4.6, 3.6, 1)); k.box('ouro', 'root', (0, 3.2, 2), (3, 2.2, 1))
    for s in (-1, 1):
        k.box('ouro', 'root', (s * 2.4, 3.6, 2), (1.2, 3, 0.9), (0, 0, s * -18))


PLACAS = dict(painel=(painel, 112, 112), linha=(linha, 64, 40), linhaativa=(linha_ativa, 64, 40), aba=(aba, 111, 25), abaativa=(aba_ativa, 111, 25),
              botao=(botao, 80, 27), botaoforte=(botao_forte, 80, 27), celulavazia=(vazia, 44, 44), contadorcurto=(contador_curto, 85, 30))
ICONES = dict(ferro=ic_ferro, selo=ic_selo)


def build(asset: str):
    k = Kit(asset)
    nome = asset[len('prop_loja_'):-3]
    if nome.startswith('celula_'):
        _celula(k, *RARIDADES[nome[7:]])
    elif nome in ICONES:
        ICONES[nome](k)
    else:
        PLACAS[nome][0](k)
    return k.b
