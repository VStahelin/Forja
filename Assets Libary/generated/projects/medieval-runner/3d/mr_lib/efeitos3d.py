"""Ícones de efeito e peças do HUD da run (25/12/2026), no método das cartas (cartas3d.py): modelados em caixas com a
pintura dos personagens e fotografados em pixel (Medieval Runner Battle/art-work/hud-run).

- prop_efeito_<id>_01: um desenho por efeito, com fundo transparente. Formas grandes: aparecem com 28 px.
- prop_hudrun_<peça>_01: trilho, carga, marco e marcador da rota até o chefe, e o aro do retrato.
Os efeitos que vêm de uma carta (ímã, lâminas e fio da navalha) usam o modelo da própria carta.
"""
from __future__ import annotations

import math

from mr_lib.aldeoes import Kit
from mr_lib.cartas3d import chama, coracao, cristal, faisca, loc, _b
from mr_lib.hud3d import Placa


class KitEfeito(Kit):
    """Escala em que o texel da pintura fica do tamanho do pixel da foto (28 px por ícone)."""
    S = 0.7

    def box(self, mat, group, center, size, rot=(0, 0, 0)):
        super().box(mat, group, tuple(c * self.S for c in center), tuple(d * self.S for d in size), rot)


def cranio(b, osso, olho, x=0.0, y=0.0, s=1.0, z=0.0):
    b(osso, x, y + 2.4 * s, z, 17 * s, 12 * s, 8 * s)
    b(osso, x, y + 2.6 * s, z - 0.2, 20 * s, 7.6 * s, 7.4 * s)
    b(osso, x, y - 6.4 * s, z, 11 * s, 6.4 * s, 7 * s)
    for d in (-1, 1):
        b('dark', x + d * 4.6 * s, y + 1.2 * s, z + 4 * s, 5.6 * s, 5.6 * s, 1.0)
        b(olho, x + d * 4.6 * s, y + 1.0 * s, z + 4.8 * s, 2.8 * s, 2.8 * s, 0.8)
    b('dark', x, y - 3.4 * s, z + 3.9 * s, 2.4 * s, 2.6 * s, 0.9)
    for d in (-2.6, 0, 2.6):
        b('dark', x + d * s, y - 7.6 * s, z + 3.5 * s, 1.1 * s, 3.6 * s, 0.8)


def gota(b, mat, luz, x, y, t, z=0.0):
    for r in (0, 45):
        b(mat, x, y, z, t, t, t * 0.6, r)
    b(mat, x, y + t * 0.56, z, t * 0.62, t * 0.62, t * 0.5, 45)
    b(mat, x, y + t * 0.94, z, t * 0.3, t * 0.36, t * 0.4)
    b(luz, x - t * 0.24, y + t * 0.1, z + t * 0.36, t * 0.2, t * 0.42, 0.8)


def estrela(b, mat, x, y, t, z=0.0, giro=0.0):
    for i in range(5):
        a = math.radians(72 * i + giro)
        b(mat, x + math.sin(a) * t * 0.3, y + math.cos(a) * t * 0.3, z + 0.08 * i, t * 0.36, t * 0.5, 2.6, -math.degrees(a))
        b(mat, x + math.sin(a) * t * 0.58, y + math.cos(a) * t * 0.58, z + 0.08 * i, t * 0.17, t * 0.4, 2.4, -math.degrees(a))
    b('white', x, y, z + 1.5, t * 0.26, t * 0.26, 0.8, giro)


def setas(b, mat, borda, r, z=0.0):
    """Duas divisas uma atrás da outra, apontando para o giro `r`."""
    q = math.radians(r)
    for i, d in enumerate((-5.4, 4.6)):
        for s in (-1, 1):
            x, y = s * 5.0, d
            b(borda, math.cos(q) * x - math.sin(q) * y, math.sin(q) * x + math.cos(q) * y, z + i, 6.4, 14.6, 2.4, r + s * 48)
            b(mat, math.cos(q) * x - math.sin(q) * y, math.sin(q) * x + math.cos(q) * y, z + i + 1.4, 3.8, 12.4, 1.6, r + s * 48)


def bota(b, couro, gola, x=0.0, y=0.0):
    b(couro, x - 2.4, y + 3.4, 0, 9.6, 14, 7.4)
    b(gola, x - 2.4, y + 10.6, 0.1, 11.6, 4.2, 8.4)
    b(couro, x + 2.6, y - 5.4, 0, 17.6, 7.0, 7.6)
    b('steel', x + 10.4, y - 5.8, 0.1, 4.0, 5.6, 7.8)
    b('wood', x + 2.6, y - 9.8, 0, 19.4, 2.4, 8.0)
    b('brass', x - 2.4, y + 0.4, 0.2, 10.6, 2.0, 7.8)


# ---------------------------------------------------------------- efeitos do herói
def ef_furia(k):
    """Força: punho de manopla erguido."""
    b = loc(k)
    b('red', 0, -10.6, 0, 13.6, 4.4, 9.0)
    b('ouro', 0, -7.8, 0.1, 14.4, 1.8, 9.4)
    b('steel', 0, -4.6, 0, 10.6, 5.4, 7.6)
    b('plate', 0, 2.6, 0, 17.6, 10.4, 8.4)
    for i in range(4):
        b('plate', -6.6 + 4.4 * i, 7.8, 0.8, 4.4, 7.0, 8.8)
        if i < 3:
            b('dark', -4.4 + 4.4 * i, 7.6, 5.0, 1.0, 7.0, 0.8)
    b('white', -1.6, 1.6, 4.8, 13.0, 4.0, 2.4, 10)
    b('dark', -1.4, 4.2, 4.4, 14.0, 1.0, 1.0, 10)
    b('ouro', 4.6, -2.0, 4.4, 3.0, 3.0, 1.2, 45)


def ef_furia_viva(k):
    """Fúria: chama com cara brava."""
    b = loc(k, 0, -4.6)
    chama(b, 0, 0, 15.6, 0)
    for s in (-1, 1):
        b('dark', s * 3.8, 1.0, 3.0, 4.4, 3.4, 1.0, s * 22)
        b('white', s * 3.4, 0.4, 3.8, 1.9, 1.6, 0.6)
    b('dark', 0, -4.4, 3.0, 6.6, 1.8, 1.0)
    for x, y, t in ((-9.6, 11.0, 3.4), (9.4, 13.4, 2.8)):
        b('fogo', x, y, 0, t, t, 1.6, 45)


def ef_pressa(k):
    """Pressa: raio dourado."""
    b = loc(k)
    for m, w, z in (('ouro', 7.4, 0), ('glow', 4.0, 2.2)):
        b(m, 1.6, 7.2, z, w, 14.4, 3.4, -26)
        b(m, 0.2, 0.6, z + 0.2, w * 2.0, w * 0.72, 3.4, 8)
        b(m, -1.8, -6.6, z, w * 0.8, 13.6, 3.4, -26)
        b(m, -5.0, -12.6, z + 0.1, w * 0.45, 4.6, 3.0, -26)


def ef_agilidade(k):
    """Agilidade: bota com asa."""
    b = loc(k)
    bota(b, 'leather', 'ouro', 1.6, -2.0)
    for i in range(4):
        b('white' if i % 2 == 0 else 'pena', -7.6 - 0.8 * i, 7.8 - 3.7 * i, 4.6 + 0.3 * i, 13.4 - 2.2 * i, 3.4, 2.0, -32 + 7 * i)


def ef_regeneracao(k):
    """Regeneração: cruz verde com brilho."""
    b = loc(k)
    b('folha', 0, 0, 0, 10.4, 23, 5.0)
    b('folha', 0, 0, 0.1, 23, 10.4, 5.0)
    b('veneno', 0, 0, 2.6, 6.4, 19, 1.6)
    b('veneno', 0, 0, 2.7, 19, 6.4, 1.6)
    b('white', -1.6, 5.4, 3.7, 1.8, 5.6, 0.8)
    b('white', -6.2, 1.4, 3.7, 4.6, 1.8, 0.8)


def ef_lerdeza(k):
    """Lerdeza: caracol."""
    b = loc(k)
    b('ochre', 1.6, -8.4, 0, 24, 5.0, 6.4)
    b('ochre', 10.6, -3.4, 0, 5.6, 9.6, 5.6, -8)
    for s in (-1, 1):
        b('ochre', 10.8 + s * 2.6, 3.6, s * 0.6, 1.5, 6.4, 1.5, -s * 16)
        b('white', 11.0 + s * 3.4, 7.0, s * 0.6, 2.8, 2.8, 2.4)
    for r in (0, 30, 60):
        b('carvc', -2.6, 1.4, 0.4, 14.6, 14.6, 8.6, r)
    for r in (0, 45):
        b('perg', -2.6, 1.2, 4.6, 8.8, 8.8, 1.6, r)
        b('carvc', -2.2, 0.8, 5.8, 5.2, 5.2, 1.4, r)
    b('perg', -1.8, 0.6, 6.8, 2.2, 2.2, 1.0)


def ef_maldicao(k):
    """Maldição: crânio roxo de olhos acesos."""
    cranio(loc(k), 'magia', 'glow')


def ef_veneno_h(k):
    """Veneno no herói: gota verde grande."""
    b = loc(k, 0, -4.6)
    gota(b, 'veneno', 'white', 0, 0, 15.6)
    b('moss', 3.4, -4.4, 4.8, 6.0, 2.4, 0.9, 30)
    b('veneno', 10.6, 9.6, 0, 3.6, 3.6, 2.4, 45)


def ef_mao_furada(k):
    """Mão furada: luva com um buraco e a moeda escapando."""
    b = loc(k, -1.4, 2.4)
    b('leather', 0, -1.4, 0, 14.6, 11.6, 5.0)
    for i in range(4):
        b('leather', -5.7 + 3.8 * i, 7.0 + 0.9 * (i in (1, 2)), 0, 3.2, 8.4, 4.4)
    b('leather', 9.0, 0.6, 0, 3.6, 9.4, 4.4, -34)
    b('red', 0, -8.6, 0.1, 15.6, 3.4, 5.8)
    for r in (0, 45):
        b('dark', -0.6, -1.2, 2.6, 7.0, 7.0, 0.8, r)
    for r in (0, 45):
        b('ouro', 7.0, -12.4, 3.0, 7.4, 7.4, 2.0, r)
    b('brass', 7.0, -12.4, 4.4, 3.4, 3.4, 0.8)


def ef_pesado(k):
    """Peso: peso de ferro com argola."""
    b = loc(k)
    b('iron', 0, -7.6, 0, 23, 8.6, 9.6)
    b('iron', 0, -1.6, 0, 18.6, 6.0, 9.0)
    b('steel', 0, 2.4, 0, 14.4, 3.4, 8.4)
    b('plate', -7.2, -5.4, 5.0, 2.6, 8.6, 0.8, 8)
    for s in (-1, 1):
        b('steel', s * 4.8, 7.6, 0, 2.8, 8.4, 3.0, s * 8)
    b('steel', 0, 11.8, 0, 9.4, 2.8, 3.0)


def ef_oleo(k):
    """Óleo: frasco com óleo dourado."""
    b = _b(k)
    for r in (0, 45):
        b('ouro', 0, -4.0, 0, 15.4, 13.0, 15.4, ry=r)
        b('mustard', 0, -10.6, 0, 13.4, 1.8, 13.4, ry=r)
    b('perg', 0, 3.8, 0, 9.4, 3.2, 9.4, ry=22)
    b('ardoc', 0, 7.4, 0, 6.4, 5.0, 6.4, ry=22)
    b('wood', 0, 11.4, 0, 5.4, 4.0, 5.4, ry=22)
    b('white', -4.4, -2.4, 9.0, 2.2, 6.4, 0.8)


def escudo(b, borda, campo):
    for z, f, m in ((0, 1.0, borda), (1.9, 0.76, campo)):
        b(m, 0, 4.2, z, 21 * f, 13 * f, 3.4)
        b(m, 0, -3.4 * f + 0.4, z, 17.4 * f, 8 * f, 3.4)
        b(m, 0, -5.6 * f, z + 0.05, 12.4 * f, 12.4 * f, 3.3, 45)


def ef_protecao(k):
    """Proteção: escudo azul de borda dourada com cruz."""
    b = loc(k)
    escudo(b, 'ouro', 'mazul')
    b('white', 0, 0.6, 4.2, 3.0, 14.4, 1.2)
    b('white', 0, 3.6, 4.3, 11.4, 3.0, 1.2)


def ef_correndo(k):
    """Correndo: alma de experiência em disparada."""
    b = loc(k, 3.0, 0)
    b('mazul', 0, 0, 0, 12.6, 12.6, 6.0, 45)
    b('gem', 0, 0, 3.0, 8.4, 8.4, 2.4, 45)
    b('white', -1.6, 2.0, 4.6, 2.6, 2.6, 0.8, 45)
    for y, L in ((6.4, 7.0), (0, 5.0), (-6.4, 7.0)):
        b('gem', -10.8 + 0.2 * abs(y), y, 0, L, 2.2, 1.6)


def ef_mald_horda(k):
    """Horda maior: três goblins juntos."""
    b = loc(k)
    for x, y, z, s in ((-8.6, 6.4, -2.4, 0.74), (8.6, 6.4, -2.2, 0.74), (0, -5.4, 1.6, 0.92)):
        b('gob', x, y, z, 11.4 * s, 10.4 * s, 7 * s)
        for d in (-1, 1):
            b('gob', x + d * 7.6 * s, y + 1.4 * s, z - 0.4, 7.0 * s, 3.4 * s, 2.4, d * 20)
            b('glow', x + d * 2.7 * s, y + 0.8 * s, z + 3.7 * s, 2.7 * s, 2.4 * s, 0.8)
        b('dark', x, y - 3.2 * s, z + 3.6 * s, 6.0 * s, 1.7 * s, 0.7)


def ef_mald_jejum(k):
    """Sem cura: coração apagado com um risco."""
    b = loc(k, 0, 0.6, 0, 0, 1.18)
    coracao(b, 'iron', None)
    f = loc(k)
    f('rubi', 0, 0, 4.6, 3.6, 27, 1.8, 45)


def ef_mald_pressa(k):
    """Inimigos velozes: divisas vermelhas para a frente."""
    setas(loc(k), 'olho', 'red', -90)


# ---------------------------------------------------------------- condições dos inimigos
def ef_queimadura(k):
    chama(loc(k, 0, -4.4), 0, 0, 15.6, 0)


def ef_lentidao(k):
    """Lentidão: floco de gelo."""
    b = loc(k)
    for i in range(3):
        b('gelo', 0, 0, 0.1 * i, 3.4, 25, 2.8, 60 * i)
    for i in range(6):
        a = math.radians(60 * i)
        for s in (-1, 1):
            c = a + s * 0.24
            b('gelo', math.sin(c) * 9.4, math.cos(c) * 9.4, 0.5, 2.4, 5.6, 2.2, -math.degrees(a) - s * 46)
    b('white', 0, 0, 1.8, 5.4, 5.4, 1.4, 45)


def ef_congelado(k):
    """Congelado: cubo de gelo."""
    b = _b(k)
    b('geloe', 0, 0, 0, 16, 16, 16, ry=30)
    b('gelo', 0, 8.4, 0, 16.4, 1.6, 16.4, ry=30)
    f = loc(k)
    f('white', -5.0, 2.6, 11.2, 2.2, 7.4, 0.8, -28)
    f('white', -1.4, 0.4, 11.4, 1.8, 4.6, 0.8, -28)
    f('gelo', 6.4, -3.4, 9.4, 2.0, 6.0, 0.8, 24)


def ef_veneno(k):
    """Envenenado: três bolhas verdes."""
    b = loc(k)
    for x, y, t in ((-3.6, -4.4, 13.4), (7.6, 3.4, 8.4), (-2.4, 9.6, 6.0)):
        for r in (0, 45):
            b('moss', x, y, 0, t, t, t * 0.6, r)
            b('veneno', x, y, t * 0.32, t * 0.74, t * 0.74, 1.4, r)
        b('white', x - t * 0.18, y + t * 0.2, t * 0.32 + 1.2, t * 0.22, t * 0.22, 0.7)


def ef_marcado(k):
    """Marcado: alvo vermelho."""
    b = loc(k)
    for i in range(12):
        a = math.tau * i / 12
        b('rubi', math.sin(a) * 8.8, math.cos(a) * 8.8, 0, 5.2, 3.2, 2.6, -math.degrees(a))
    for i in range(4):
        a = math.tau * i / 4
        b('white', math.sin(a) * 9.6, math.cos(a) * 9.6, 1.6, 2.6, 7.4, 2.0, -math.degrees(a))
    b('olho', 0, 0, 0.4, 5.2, 5.2, 2.4, 45)


def ef_atordoado(k):
    """Atordoado: estrelas."""
    b = loc(k)
    estrela(b, 'ouro', -1.0, -1.6, 15.0)
    estrela(b, 'glow', 9.6, 8.6, 6.8, 1.6, 20)


def ef_encantado(k):
    """Encantado: coração rosa."""
    b = loc(k, 0, 0.6, 0, 0, 1.18)
    coracao(b, 'petala', None)
    b('white', -4.6, 5.2, 2.6, 3.4, 2.4, 0.8)
    b('white', -6.0, 2.8, 2.6, 1.8, 2.2, 0.8)


def ef_frenesi_inimigo(k):
    """Frenesi: cara vermelha rosnando."""
    b = loc(k)
    b('red', 0, 0, 0, 19, 17, 7)
    b('red', 0, 1.0, -0.2, 23, 11, 6)
    for s in (-1, 1):
        b('glow', s * 5.0, 2.6, 3.8, 5.8, 3.2, 1.0, s * 20)
        b('dark', s * 5.2, 5.4, 4.0, 8.4, 2.4, 1.2, s * 20)
        b('red', s * 9.0, 10.4, 0, 3.6, 7.4, 4.0, -s * 20)
    b('dark', 0, -4.6, 3.7, 12.6, 5.0, 0.8)
    for x in (-4.4, -1.5, 1.5, 4.4):
        b('white', x, -3.6, 4.3, 1.9, 2.6, 0.7)


def ef_blindado(k):
    """Blindado: escudo de ferro com rebites."""
    b = loc(k)
    escudo(b, 'plate', 'iron')
    b('plate', 0, 0, 4.2, 2.8, 16.6, 1.0)
    for x, y in ((-5.4, 6.0), (5.4, 6.0), (-4.6, -0.6), (4.6, -0.6)):
        b('white', x, y, 4.0, 2.2, 2.2, 1.2)


EFEITOS = {n[3:]: f for n, f in list(globals().items()) if n.startswith('ef_')}


# ---------------------------------------------------------------- peças do HUD (medidas em pixels da foto)
def osso(p, x, y, h, t=4.0, z=4.0):
    """Osso em pé, em trechos para caber no atlas, com as pontas em nó."""
    n = max(1, math.ceil(h / 60))
    for i in range(n):
        p.b('osso', x - t / 2 + 0.3 * (i % 2), y + h * i / n, t, h / n, z - 0.1 * (i % 2), 4)


def corda(p, x, y, w, z=8.0):
    for i in range(3):
        p.b('leather' if i % 2 else 'wood', x, y + 2.2 * i, w, 2.0, z + 0.2 * (i % 2), 2.6, -5)


TRILHO = (40, 256)


def hud_trilho(k):
    """Trilho em pé entre dois ossos, com o crânio do Ogro no alto e o marco de pedra embaixo."""
    p = Placa(k, *TRILHO)
    for i in range(4):
        p.b('carve', 14, 34 + 52 * i, 12, 52, 0.1 * (i % 2), 2)
    for x in (12.4, 27.6):
        osso(p, x, 32, 210)
    for y in (38, 230):
        corda(p, 9, y, 22)
    # pedra da largada
    p.b('iron', 6, 241, 28, 9, 6, 6)
    p.b('steel', 9, 238, 22, 6, 7, 6)
    p.b('iron', 3, 249, 34, 6, 5, 7)
    # crânio com presas e chifres
    for s in (-1, 1):
        p.b('perg', 20 + s * 13 - 4.5, 13, 9, 6, 6, 5, s * 24)
        p.b('perg', 20 + s * 17 - 2.6, 4.5, 5.2, 12, 6.2, 4, s * -8)
        p.b('white', 20 + s * 17.4 - 1.5, 1.2, 3, 5.4, 6.4, 3, s * -8)
    p.b('osso', 9.4, 10, 21.2, 14, 8, 7)
    p.b('osso', 11.4, 7.4, 17.2, 5, 7.8, 6)
    p.b('osso', 12.4, 23, 15.2, 9, 7.6, 7)
    for s in (-1, 1):
        p.b('dark', 20 + s * 5 - 3, 15.4, 6, 5.4, 15, 1.4, s * -14)
        p.b('olho', 20 + s * 4.6 - 1.4, 17, 2.8, 2.6, 16.4, 1)
        p.b('white', 20 + s * 6.2 - 1.3, 22.6, 2.6, 7.4, 15.2, 2, s * 6)
    p.b('dark', 18.8, 21, 2.4, 3, 15, 1.2)
    for x in (-2.4, 0, 2.4):
        p.b('dark', 20 + x - 0.6, 27, 1.2, 4.4, 14.4, 1)


CARGA = (10, 200)


def hud_carga(k):
    """O que já foi percorrido: brasas empilhadas, reveladas de baixo para cima."""
    p = Placa(k, *CARGA)
    for i in range(20):
        p.b('ouro' if i % 2 else 'mustard', 0.6, 10 * i + 0.4, 8.8, 9.2, 0.15 * (i % 3), 3)
        p.b('glow', 2.6, 10 * i + 2.4, 2.4, 4.6, 3.4, 0.8)


def hud_marco(k):
    """Marca de fim de ato: osso atravessado."""
    p = Placa(k, 26, 8)
    p.b('osso', 4, 2.6, 18, 3, 2, 3)
    for x in (2, 21):
        for y in (1, 4.2):
            p.b('osso', x, y, 3.2, 3, 2.2, 3.2)


def hud_marcador(k):
    """Ponta de lança que aponta onde a run está."""
    p = Placa(k, 26, 18)
    p.b('wood', 0.6, 7.6, 9, 3, 1, 3)
    p.b('ouro', 7.6, 5.6, 3, 7, 2, 4)
    p.b('steel', 10.6, 5.2, 7, 7.6, 2, 3)
    p.b('steel', 13.4, 4.6, 8.8, 8.8, 2.1, 3, 45)
    p.b('plate', 11, 8.2, 11.4, 1.8, 4.6, 1.4)


def hud_aro(k):
    """Aro de osso amarrado em volta do retrato."""
    p = Placa(k, 60, 60)
    n = 20
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        p.b('osso', 30 + math.sin(a) * 26.4 - 4.6, 30 - math.cos(a) * 26.4 - 2.2, 9.2, 4.4, 2 + 0.2 * (i % 2), 4, -math.degrees(a))
    for g in (45, 135, 225, 315):
        a = math.radians(g)
        for d in (-4.2, 0, 4.2):
            c = a + d / 26.4
            p.b('leather' if d else 'wood', 30 + math.sin(c) * 26.4 - 1.7, 30 - math.cos(c) * 26.4 - 3.4, 3.4, 6.8, 5 + 0.2 * abs(d), 3, -math.degrees(c))


HUD = {n[4:]: f for n, f in list(globals().items()) if n.startswith('hud_')}


def build(asset: str):
    nome = asset.split('_', 2)[2][:-3]
    if asset.startswith('prop_efeito_'):
        k = KitEfeito(asset)
        EFEITOS[nome](k)
    else:
        k = Kit(asset)
        HUD[nome](k)
    return k.b
