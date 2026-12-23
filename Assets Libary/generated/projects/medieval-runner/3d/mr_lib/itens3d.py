"""Equipamento do herói em 3D (22/12/2026), no método dos ícones das cartas. Cada base de item de
godot/scripts/meta/dados.gd tem um modelo: vira ícone (foto em pixel) e pousa na bigorna do Ferreiro."""
from __future__ import annotations

import math

from mr_lib.cartas3d import KitIcone, _b, cristal, loc


def capuz(k):
    b = _b(k)
    b('moss', 0, 7.6, -0.5, 11, 3.4, 11); b('moss', 0, 9.6, -2.6, 7, 2, 7, -12)
    b('moss', 0, 0.4, -5.6, 12, 13, 3)
    for s in (-1, 1):
        b('moss', s * 5.6, 1, 0, 2.6, 12.6, 11.4); b('green', s * 4.7, 1.4, 5.9, 1.8, 11, 1.2, 0, 0, s * -4)
        b('moss', s * 7.4, -7.2, 0, 6, 3.4, 12, 0, 0, s * -20)
    b('green', 0, 7.2, 6, 9.6, 1.8, 1.2); b('dark', 0, 1, -3.6, 9, 12, 1)
    b('moss', 0, -7, 0, 12, 4, 13); b('green', 0, -8.8, 0, 13, 1.2, 14)
    b('brass', 0, -5.4, 6.8, 2.6, 2.6, 1.2, 0, 0, 45)


def _elmo(b, m, banda, pino):
    b(m, 0, 3.6, 0, 12.4, 6.4, 12.4); b(m, 0, 7.8, 0, 9.4, 2.6, 9.4); b(banda, 0, 7, 0, 2, 6.2, 12.8)
    b(banda, 0, 0.6, 0, 13.4, 2.2, 13.4)
    for s in (-1, 1):
        b(m, s * 5.8, -4.2, 0.6, 1.8, 7.6, 9); b(banda, s * 6.6, -4.2, 4.4, 0.8, 7, 1)
        for z in (-3.6, 0, 3.6):
            b(pino, s * 6.9, 0.6, z, 0.9, 1.1, 1.1)
    b(m, 0, -4, -5.8, 11, 7, 1.8)
    for x in (-4.4, 4.4):
        b(pino, x, 0.6, 6.9, 1.1, 1.1, 0.9)


def elmo_ferro(k):
    b = _b(k)
    _elmo(b, 'iron', 'steel', 'brass'); b('steel', 0, -2.4, 6.6, 2, 7.4, 1.6); b('dark', 0, -4, -3.6, 9, 6, 1)


def visor(k):
    b = _b(k)
    b('leather', 0, 4.6, -0.4, 11.6, 5.6, 11.6); b('leather', 0, 7.8, -0.4, 8.4, 1.8, 8.4)
    b('burnt', 0, 0.8, 0, 12.8, 3.2, 12.6); b('leather', 0, -3.6, -5.4, 11, 7, 1.8)
    for s in (-1, 1):
        b('leather', s * 5.6, -3.8, -1.4, 1.6, 7.4, 7)
        b('brass', s * 3.3, 0.4, 7, 5.8, 5.8, 2.2); b('dark', s * 3.3, 0.4, 8, 4.4, 4.4, 1.2); b('gem', s * 3.3, 0.4, 8.6, 3.4, 3.4, 0.8)
    b('brass', 0, 0.8, 7.2, 2, 1.4, 1.6); b('brass', 5.4, 3.8, 7.4, 1.4, 3, 1.4, 0, 0, -30)


def chapeu_mago(k):
    b = _b(k)
    for r in (0, 45):
        b('navy', 0, -7.4 + r / 200, 0, 17, 1.3, 17, 0, r, 0)
    b('blue', 0, -5.6, 0, 11.4, 2.6, 11.4); b('ouro', 0, -4.6, 5.9, 3, 3, 0.8, 0, 0, 45)
    for y, t, x, r in ((-2.4, 10, 0, 0), (1.2, 7.8, 0.4, -5), (4.6, 5.8, 1.2, -12), (7.6, 4, 2.7, -26), (9.6, 2.4, 4.9, -48)):
        b('navy', x, y, 0, t, 4.4 if t > 3 else 3.4, t, 0, 0, r)
    for x, y, z, t in ((-2.8, -1.6, 5.1, 1.7), (1.8, 1.6, 4.1, 1.4), (0.2, 4.6, 3, 1.1)):
        b('ouro', x, y, z, t, t, 0.5, 0, 0, 45)


def _torso(b, m, ombro, barra=None):
    b(m, 0, 2.6, 0, 12.6, 10, 6.4); b(m, 0, -5.4, 0, 11.4, 7.4, 6)
    for s in (-1, 1):
        b(m, s * 4.4, 8.2, 0, 4.4, 2.6, 5.8); b(ombro, s * 7.4, 6.2, 0, 4.4, 4.6, 6.8, 0, 0, s * -16)
    b('dark', 0, 7.6, -0.4, 4.6, 1.4, 5)
    if barra:
        b(barra, 0, -9.4, 0, 12.4, 1.8, 6.8)


def colete(k):
    b = _b(k)
    _torso(b, 'leather', 'burnt', 'burnt')
    b('linen', 0, 3.4, 3.1, 3.2, 8.6, 0.7)
    for y in (5.4, 2.6, -0.2):
        b('ochre', 0, y, 3.7, 4.6, 0.7, 0.6, 0, 0, 14); b('ochre', 0, y, 3.75, 4.6, 0.7, 0.6, 0, 0, -14)
    b('dark', 0, -3.4, 0, 12.2, 2, 6.9); b('brass', 0, -3.4, 3.6, 3, 2.8, 0.8)
    b('brass', -4, 4.4, 3.4, 2.4, 2.4, 0.7, 0, 0, 45)


def cota(k):
    b = _b(k)
    _torso(b, 'steel', 'iron', 'iron')
    for i in range(7):
        b('plate' if i % 2 else 'iron', 0, 6 - 2.1 * i, 3.25 + 0.02 * i, 10.6, 0.8, 0.5)
    for s in (-1, 1):
        b('plate', s * 7.6, 7.4, 0, 5, 2, 7.4, 0, 0, s * -16); b('brass', s * 6.4, 7.6, 3.8, 1.2, 1.2, 0.8)
    b('leather', 0, -3.2, 0, 12.8, 2.2, 7.2); b('brass', 0, -3.2, 3.8, 3.2, 3, 0.8)


def gibao(k):
    b = _b(k)
    _torso(b, 'burnt', 'ochre', 'ochre')
    for x in (-4.6, -2.3, 2.3, 4.6):
        b('ochre', x, 0.4, 3.2, 0.7, 14, 0.6)
    for y in (5.6, 3, 0.4, -2.2, -4.8):
        b('brass', 0, y, 3.5, 1.2, 1.2, 0.8)
    b('ochre', 0, 8.4, 0, 6.6, 1.4, 6.4)


def peitoral_runa(k):
    b = _b(k)
    _torso(b, 'steel', 'plate', 'iron')
    b('plate', 0, 3.4, 3.3, 9.6, 7.4, 1); b('steel', 0, -3.6, 3.2, 8.4, 5, 0.8)
    b('ouro', 0, 3.2, 4, 6.4, 6.4, 0.8, 0, 0, 45); b('dark', 0, 3.2, 4.4, 5, 5, 0.7, 0, 0, 45); b('magia', 0, 3.2, 4.8, 3, 3, 0.7, 0, 0, 45)
    for s in (-1, 1):
        b('ouro', s * 7.6, 8, 0, 4.8, 1, 7, 0, 0, s * -16); b('magia', s * 3.6, -4, 3.7, 0.9, 3.6, 0.6, 0, 0, s * 20)


def _luvas(k, m, punho, dedo, extra=None):
    for s in (-1, 1):
        f = loc(k, s * 5, 0, -1.2 * (s < 0), s * -10)
        f(punho, 0, -6, 0, 6.6, 6, 5.4); f(punho, 0, -8.6, 0, 7.4, 1.4, 6)
        f(m, 0, 0, 0, 6.2, 6.6, 3.8)
        for i in range(4):
            f(dedo, -2.35 + 1.57 * i, 5.4 + (0.6 if i in (1, 2) else 0), 0.2, 1.35, 5.4, 2.6)
        f(dedo, s * -3.9, 0.8, 0.8, 1.7, 4.8, 2.4, s * 28)
        if extra:
            extra(f, s)


def luvas(k):
    _luvas(k, 'leather', 'burnt', 'leather', lambda f, s: (f('ochre', 0, -3.4, 0, 6.9, 0.9, 5.7), f('brass', 0, -6, 2.9, 1.5, 1.5, 0.6)))


def manoplas(k):
    def e(f, s):
        f('plate', 0, 1.4, 2.1, 5.6, 2.2, 0.9); f('plate', 0, -1.2, 2.0, 5.6, 2, 0.8)
        for i in range(4):
            f('plate', -2.35 + 1.57 * i, 4.4, 1.6, 1.3, 1.6, 0.8)
        f('brass', 0, -4, 2.9, 6.8, 0.8, 0.6)
    _luvas(k, 'steel', 'iron', 'iron', e)


def luvas_socorro(k):
    def e(f, s):
        f('red', 0, 0.2, 2.1, 1.5, 4.6, 0.7); f('red', 0, 0.2, 2.15, 4.6, 1.5, 0.7); f('red', 0, -5.8, 2.85, 6.8, 1.4, 0.5)
    _luvas(k, 'linen', 'white', 'linen', e)


def manoplas_pulso(k):
    def e(f, s):
        f('ouro', 0, 0.2, 2.1, 4.4, 4.4, 0.9, 45); f('gem', 0, 0.2, 2.7, 2.9, 2.9, 0.8, 45)
        for y in (-4.8, -7):
            f('gem', 0, y, 2.85, 5.2, 0.7, 0.5)
    _luvas(k, 'iron', 'mazul', 'steel', e)


def besta(k):
    f = loc(k, 0, -0.4, 0, -32)
    f('wood', 0, -2.4, 0, 2.6, 19, 2.6); f('leather', 0, -8.4, 0, 3.2, 4.4, 3.2); f('wood', 0.6, -11.4, 0, 4, 3, 2.6)
    f('iron', 0, 5.6, 0.4, 3.4, 3, 3.4)
    for s in (-1, 1):
        f('steel', s * 3.4, 6.2, 0.4, 5, 1.8, 1.8, s * -8); f('steel', s * 7.4, 4.8, 0.4, 4.6, 1.5, 1.5, s * -30); f('plate', s * 9.4, 2.8, 0.4, 1.6, 2, 1.6)
        f('linen', s * 4.7, 0.4, 1.5, 10.4, 0.5, 0.5, s * 26)
    f('brass', 0, -2, 1.7, 1.8, 2, 0.8); f('wood', 0, 3.4, 1.9, 0.9, 13, 0.9); f('plate', 0, 10.6, 1.9, 1.7, 2.6, 1); f('iron', 1.9, -4.6, 0, 1, 3.4, 1)


def cajado_gelo(k):
    f = loc(k, -1, -1, 0, -28)
    f('wood', 0, -3, 0, 1.8, 20, 1.8); f('leather', 0, -5, 0, 2.3, 5, 2.3); f('steel', 0, -12.6, 0, 2.4, 1.8, 2.4); f('steel', 0, 6, 0, 3, 1.6, 3)
    for s in (-1, 1):
        f('wood', s * 2.2, 8, 0, 1.4, 4.4, 1.4, s * -26); f('wood', s * 2.7, 11, 0, 1.2, 3, 1.2, s * 16)
    cristal(f, 0, 6.8, 7.4, 3.2, 0); cristal(f, -1, 7, 4.6, 1.8, 24, 0.8); cristal(f, 1, 7, 4.6, 1.8, -24, 0.8)


def marca_brasa(k):
    f = loc(k, -0.6, -0.6, 0, -34)
    f('wood', 0, -8.4, 0, 2.6, 7, 2.6); f('leather', 0, -8, 0, 3, 3, 3); f('brass', 0, -4.6, 0, 3, 1.2, 3)
    f('iron', 0, 0.8, 0, 1.4, 10, 1.4); f('iron', 0, 6, 0, 2.4, 1.4, 2.4)
    for m, t, d, z in (('olho', 8.4, 2, 0), ('fogo', 6.6, 2.2, 0.3), ('dark', 3.6, 2.3, 0.45), ('glow', 1.8, 2.4, 0.7)):
        f(m, 0, 10.4, z, t, t, d, 45)


def _colar(b, m, y0=1.0):
    for s in (-1, 1):
        for i in range(7):
            a = math.radians(24 * i + 12)
            b(m, s * math.sin(a) * 6.6, y0 + 4 - math.cos(a) * -6.4 * 1.0 + 0.0, 0, 1.1, 3, 1.1, 0, 0, -s * (90 - 24 * i - 12) + 90)


def amuleto_osso(k):
    b = _b(k)
    _colar(b, 'leather', -3)
    b('brass', 0, -5.6, 0.4, 3, 2, 2.2)
    for y, w, x, r in ((-7.4, 3.4, 0, 0), (-9.4, 2.7, 0.4, 14), (-11.2, 1.8, 1.2, 30)):
        b('osso', x, y, 0.4, w, 3, w * 0.8, 0, 0, r)
    for s in (-1, 1):
        b('osso', s * 3.4, -4.4, 0.4, 1.6, 3.4, 1.4, 0, 0, s * 14); b('red', s * 5.2, -2.6, 0.3, 1.7, 1.7, 1.7)


def trevo(k):
    b = _b(k)
    for a in (0, 120, 240):
        f = loc(k, 0, 1.6, 0, a)
        f('mverde', 0, 4, 0, 4.6, 5, 1.8)
        for s in (-1, 1):
            f('mverde', s * 1.8, 5.6, 0.1, 3.4, 3.4, 1.8, 45)
        f('steel', 0, 3.8, 1, 0.7, 5, 0.6)
    b('steel', 0, 1.6, 1.1, 2.6, 2.6, 1, 0, 0, 45); b('mverde', 1, -6.4, 0, 1.4, 9, 1.4, 0, 0, 12); b('steel', 0, 12, -0.4, 3, 1, 1)


def medalha_ouro(k):
    b = _b(k)
    for s in (-1, 1):
        b('red', s * 2.2, 7, -0.6, 3.4, 11, 0.9, 0, 0, s * 14)
    b('ouro', 0, 1.8, 0, 3.6, 2, 1.8)
    for r in (0, 30, 60):
        b('ouro', 0, -5, 0.01 * r / 10, 11.4, 11.4, 1.8, 0, 0, r)
    for r in (0, 45):
        b('brass', 0, -5, 0.8 + r / 300, 8, 8, 1.2, 0, 0, r)
    b('ouro', 0, -5, 1.6, 1.5, 5.4, 1); b('ouro', 0, -5, 1.65, 4, 1.5, 1)


def elmo_meia_legua(k):
    """Elmo de vigia de marco: um chifre inteiro, o outro serrado, e a placa com o meio traço da légua."""
    b = _b(k)
    _elmo(b, 'steel', 'iron', 'brass')
    b('dark', 0, -4, -3.6, 9, 6, 1)
    b('iron', 0, -2.2, 6.7, 2.2, 7, 1.8)
    for s in (-1, 1):
        b('iron', s * 3.6, -1.0, 6.4, 5.4, 1.8, 1.6, 0, 0, s * 10)
    # Crista baixa de crina vermelha, da testa à nuca.
    for i, (y, z, h) in enumerate(((9.6, 5.2, 3.6), (11, 2.6, 4.4), (11.6, 0, 4.8), (11, -2.8, 4.4), (9.4, -5.4, 4.2), (6.4, -7.2, 4.6))):
        b('red', 0, y, z, 2.2 - 0.1 * (i % 2), h, 3.2, -14 * (i - 2))
    b('brass', 0, 3.4, 6.9, 4.6, 4.6, 1, 0, 0, 45); b('dark', 0, 3.4, 7.4, 3.2, 3.2, 0.8, 0, 0, 45); b('ouro', -0.8, 3.4, 7.8, 1.8, 0.9, 0.7)
    # Chifre inteiro de um lado, toco serrado com anel do outro.
    for x, y, w, h, r in ((7.6, 3, 3.4, 3.2, 0), (9.8, 4.2, 3.0, 3.0, 24), (11.4, 6.6, 2.6, 4.0, 4), (11.6, 9.8, 1.9, 3.8, -10), (11, 12.6, 1.2, 3.0, -16)):
        b('osso', x, y, 0, w, h, w * 0.94, 0, 0, r)
    b('brass', 7.2, 3, 0, 1.4, 4, 4)
    b('brass', -7.2, 3, 0, 1.4, 4, 4); b('osso', -8.4, 3.2, 0, 2.6, 3.2, 3.2, 0, 0, -8); b('iron', -9.8, 3.4, 0, 1, 3.4, 3.4, 0, 0, -8)


def peitoral_sargento(k):
    """Placa de peito com faixa vermelha e três divisas de latão."""
    b = _b(k)
    _torso(b, 'leather', 'steel', 'iron')
    b('steel', 0, 3.6, 3.3, 11, 8, 1.2); b('plate', 0, 7.2, 3.6, 9.4, 1, 1); b('steel', 0, -3, 3.2, 9.6, 4.4, 0.9); b('iron', 0, -0.8, 3.7, 10.6, 0.9, 0.9)
    b('red', 0, 1.4, 4.1, 2.8, 15.6, 0.7, 0, 0, 38); b('brass', -4.4, -4.2, 4.5, 2.6, 2.6, 0.8, 0, 0, 38)
    for i in range(3):
        for s in (-1, 1):
            b('brass', 3 + s * 1.05, 5.8 - 1.7 * i, 4.3, 2.6, 0.8, 0.7, 0, 0, s * -32)
    for s in (-1, 1):
        for y, w in ((8.6, 5.4), (6.8, 6), (5, 5.2)):
            b('steel' if y != 6.8 else 'plate', s * 7.9, y, 0, w, 1.7, {8.6: 7.3, 6.8: 8.3, 5: 6.7}[y], 0, 0, s * -18)
        b('brass', s * 8, 8.6, 4, 1.2, 1.2, 0.8)
    b('leather', 0, -7, 0, 12.8, 2.2, 7.2); b('brass', 0, -7, 3.8, 3.4, 3, 0.8)


def manoplas_pancada(k):
    """Punho fechado de ferro, com chapa e pregos nos nós dos dedos."""
    for s in (-1, 1):
        f = loc(k, s * 5.6, 0, -1.2 * (s < 0), s * -10)
        f('leather', 0, -6.4, 0, 6.4, 6, 5.6); f('iron', 0, -8.8, 0, 7.8, 1.8, 6.6); f('iron', 0, -4.2, 0, 7.4, 1.4, 6.4)
        f('red', 0, -6.5, 3, 6.6, 1.6, 0.5)
        f('steel', 0, 0.8, 0, 8.2, 7.6, 6); f('iron', 0, 5, 0.6, 8.8, 3.2, 6.6)
        for i in range(4):
            f('plate', -3.2 + 2.15 * i, 7.4, 1.0, 1.5, 2.2, 3.2); f('brass', -3.2 + 2.15 * i, 5.0, 4.2, 1.1, 1.1, 0.8)
        f('iron', s * -4.4, 0.4, 1.6, 2.2, 5.6, 3, s * 22)
        f('plate', 0, 1, 3.3, 5.6, 4.2, 0.9); f('brass', 0, 1, 3.9, 2.2, 2.2, 0.7, 45)


ITENS = [capuz, elmo_ferro, visor, chapeu_mago, colete, cota, gibao, peitoral_runa, luvas, manoplas, luvas_socorro, manoplas_pulso,
         besta, cajado_gelo, marca_brasa, amuleto_osso, trevo, medalha_ouro, elmo_meia_legua, peitoral_sargento, manoplas_pancada]
POR_NOME = {f.__name__: f for f in ITENS}


def build(asset: str):
    k = KitIcone(asset)
    POR_NOME[asset[len('prop_item_'):-3]](k)
    return k.b
