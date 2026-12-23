"""Cartas de habilidade modeladas em 3D (22/12/2026), no método do HUD da vila (hud3d.py): peças com a
pintura dos personagens, fotografadas em pixel (Medieval Runner Battle/art-work/cartas3d).

Camadas separadas, para trocar a raridade sem refazer o desenho:
- painel_<r> (148 x 214) e fundo_<r> (72 x 72, raios atrás do ícone): cor da raridade;
- moldura_<r> (148 x 214): metal, cantos e enfeite do topo da raridade;
- ic_<habilidade>: só o objeto, com fundo transparente.
"""
from __future__ import annotations

import math

from mr_lib.aldeoes import Kit
from mr_lib.hud3d import Placa, tabuleta

RARIDADES = dict(comum=(0, 'iron', 'steel', 'steel', 'fcom', 'fcomb'), incomum=(1, 'mverde', 'brass', 'veneno', 'finc', 'fincb'),
                 raro=(2, 'mazul', 'plate', 'gem', 'frar', 'frarb'), epico=(3, 'mroxo', 'steel', 'magia', 'fepi', 'fepib'),
                 lendario=(4, 'ouro', 'brass', 'rubi', 'flen', 'flenb'))


# ---------------------------------------------------------------- peças da carta
def painel(k, n, metal, claro, gema, fundo, raio):
    p = Placa(k, 148, 214)
    for i in range(4):
        for j in range(2):
            p.b(fundo, 9 + 32.5 * i, 14 + 94.5 * j, 32.5, 94.5, -0.12 * ((i + j) % 2), 3)


def fundo_icone(k, n, metal, claro, gema, fundo, raio):
    p = Placa(k, 72, 72)
    p.b(fundo, -4, -4, 80, 80, 0, 2)
    raios = 8 + 2 * n
    for i in range(raios):
        a = 360 * i / raios + 9
        r = math.radians(a)
        for d0, L, w in ((12, 16, 4.4), (28, 30, 8.4)):
            d = d0 + L / 2
            p.b(raio, 36 + math.sin(r) * d - w / 2, 36 - math.cos(r) * d - L / 2, w, L, 2 + 0.05 * (i % 3), 1, -a)
    for g in (0, 45):
        p.b(raio, 22, 22, 28, 28, 2.4 + g / 200, 1.2, g)


def losango(p, mat, x, y, t, z, aro=None):
    if aro:
        p.b(aro, x - t / 2 - 1.6, y - t / 2 - 1.6, t + 3.2, t + 3.2, z - 1.4, 2, 45)
    p.b(mat, x - t / 2, y - t / 2, t, t, z, 2, 45)


def moldura(k, n, metal, claro, gema, fundo, raio):
    p = Placa(k, 148, 214)
    x, y, w, h = 6, 11, 136, 195
    p.moldura(x, y, w, h, 7, 0, 5, 'carvc' if n < 3 else 'carve')
    p.moldura(x + 6, y + 6, w - 12, h - 12, 2, 3.4, 3, metal)
    if n >= 2:
        p.moldura(x - 1, y - 1, w + 2, h + 2, 2.4, 3.2, 3.4, metal)
    L = 20 + 3 * n
    p.cantos(x - 2.4, y - 2.4, w + 4.8, h + 4.8, 6.6, metal, L, 8)
    for sx in (0, 1):
        for sy in (0, 1):
            cx, cy = x + 2 + sx * (w - 4), y + 2 + sy * (h - 4)
            dx, dy = 1 - 2 * sx, 1 - 2 * sy
            if n >= 1:
                losango(p, gema, cx + dx * 1.5, cy + dy * 1.5, 4.6 + 0.5 * n, 10.6, claro)
            for u in range(min(n, 3)):
                p.prego(cx + dx * (11 + 5 * u), cy + dy * 0.6, 9, claro, 2.2)
                p.prego(cx + dx * 0.6, cy + dy * (11 + 5 * u), 9, claro, 2.2)
            if n >= 3:      # garra para fora do canto
                p.b(metal, cx - dx * 4 - 2, cy - dy * 4 - 4.5, 4, 9, 5, 3, -45 * dx * dy)
    # janela do ícone (72 x 72 em 38, 24)
    p.moldura(33, 19, 82, 82, 5.4, 4, 4.4, metal)
    p.moldura(37.4, 23.4, 73.2, 73.2, 1.4, 7, 1.6, claro)
    for sx in (0, 1):
        for sy in (0, 1):
            cx, cy = 35.6 + sx * 76.8, 21.6 + sy * 76.8
            p.b(claro if n else metal, cx - 4, cy - 4, 8, 8, 8, 2)
            p.prego(cx, cy, 9.8, gema if n >= 2 else 'brass', 3)
    # filete entre o nome e o texto
    for s in (-1, 1):
        p.b(metal, 74 + s * 27 - 21, 124, 42, 1.8, 3, 2)
        p.prego(74 + s * 49, 124.9, 3.4, claro, 3.4)
    losango(p, gema if n else claro, 74, 124.9, 4.4, 5, metal)
    # chapa da tecla, embaixo
    p.b(metal, 58, 195, 32, 17, 6, 4)
    p.b('ardo', 60.5, 197.4, 27, 12.2, 9.4, 1.4)
    for s in (-1, 1):
        p.b(metal, 74 + s * 18 - 5, 199.5, 10, 8, 5.6, 3)
        p.prego(74 + s * 19.5, 203.5, 8.4, claro, 2.4)
    # enfeite do topo, que cresce com a raridade
    p.b(metal, 74 - 13 - 2 * n, 7.4, 26 + 4 * n, 9, 5.4, 4)
    if n == 0:
        p.prego(66, 12, 9.2, 'brass', 3); p.prego(82, 12, 9.2, 'brass', 3)
    elif n < 4:
        losango(p, gema, 74, 11.4, 6 + n, 11.4, claro)
        for s in (-1, 1):
            for i in range(n):
                p.b(metal, 74 + s * (12 + 7.5 * i) - 5.5, 7.6 - 1.2 * (n - i), 11, 4, 8.4 - 0.3 * i, 2.4, s * (-24 + 7 * i))
    else:
        for i in range(5):
            u = i - 2
            alt = 9.6 - 1.5 * abs(u)
            p.b('ouro', 74 + u * 8 - 2.4, 9.6 - alt, 4.8, alt + 2, 8.4 - 0.2 * abs(u), 2.8, u * 7)
            losango(p, 'rubi' if u % 2 == 0 else 'gem', 74 + u * 8.9, 10.2 - alt, 3.2, 10.4)
        p.b('brass', 53, 10, 42, 4, 9.2, 2.6)
        losango(p, 'rubi', 74, 12, 6.4, 12, 'ouro')


def titulo(k):
    p = Placa(k, 432, 58)
    tabuleta(p, 8, 14, 416, 38, True)
    for i in range(9):
        u = (i - 4) / 4
        p.b('ouro' if i % 2 else 'brass', 216 + u * 38 - 5, 10.4 - 4.4 * (1 - u * u), 10, 5.6, 7, 2, -u * 34 + (12 if i % 2 else -12))
    losango(p, 'rubi', 216, 7.4, 7, 10, 'ouro')


def dica(k):
    p = Placa(k, 232, 26)
    p.tabua('ardo', 5, 3.5, 222, 19, 0, 3)
    p.moldura(3, 2, 226, 22, 2.4, 2, 3, 'carvc')
    p.cantos(1.6, 0.8, 228.8, 24.4, 5.4, 'iron', 9, 4.6)


# ---------------------------------------------------------------- ícones
class KitIcone(Kit):
    """Ampliado para o texel da pintura ficar do tamanho do pixel da foto (64 px por ícone)."""
    S = 1.5

    def box(self, mat, group, center, size, rot=(0, 0, 0)):
        super().box(mat, group, tuple(c * self.S for c in center), tuple(d * self.S for d in size), rot)


def loc(k, ox=0, oy=0, oz=0, r=0, s=1.0):
    """Caixas num plano girado de r graus, com origem e escala próprias."""
    c, q = math.cos(math.radians(r)), math.sin(math.radians(r))

    def b(mat, x, y, z, w, h, d, rz=0):
        k.box(mat, 'root', (ox + s * (c * x - q * y), oy + s * (q * x + c * y), oz + s * z), (w * s, h * s, d * s), (0, 0, r + rz))
    return b


def _b(k):
    return lambda m, x, y, z, w, h, d, rx=0, ry=0, rz=0: k.box(m, 'root', (x, y, z), (w, h, d), (rx, ry, rz))


def machado(b, lado=1, fio='plate', dobro=False):
    b('wood', 0, -1, 0, 1.6, 20, 1.6)
    b('leather', 0, -8, 0, 2.1, 5, 2.1)
    b('brass', 0, -11.2, 0, 2.3, 1.4, 2.3)
    b('iron', 0, 6, 0, 2.6, 5, 2.6)
    b('ouro', 0, 9.2, 0, 2.0, 1.4, 2.0)
    for d in ((lado, -lado) if dobro else (lado,)):
        b('steel', d * 2.6, 6, 0, 3.4, 4.6, 1.8)
        b('steel', d * 4.9, 6, 0, 2.6, 8.4, 1.5)
        b(fio, d * 6.7, 6, 0, 1.7, 9.6, 1.0)
        b(fio, d * 6.0, 10.6, 0, 1.6, 3.4, 1.0, d * -34)
        b(fio, d * 6.0, 1.4, 0, 1.6, 3.4, 1.0, d * 34)
    if not dobro:
        b('iron', -lado * 2.2, 6, 0, 2.6, 2.6, 1.6)


def espada(b, lam='steel', meio='plate', w=3.2):
    b(lam, 0, 5.5, 0, w, 17, 1.2)
    b(meio, 0, 5, 0.3, w * 0.34, 16, 1.2)
    b(lam, 0, 14, 0, w * 0.72, w * 0.72, 1.15, 45)
    b('ouro', 0, -3.6, 0, 9, 1.8, 2.2)
    for s in (-1, 1):
        b('ouro', s * 4.6, -3.0, 0, 1.9, 2.6, 2.0)
    b('leather', 0, -7, 0, 1.8, 5.4, 1.8)
    b('ouro', 0, -10.4, 0, 2.8, 2.8, 2.4, 45)


def chama(b, x, y, t, z=0):
    for m, f, dy, dz in (('olho', 1.0, 0, 0), ('fogo', 0.7, -0.12, 0.7), ('glow', 0.38, -0.24, 1.3)):
        b(m, x, y + dy * t, z + dz, t * f, t * f, 1.2, 45)
        b(m, x + 0.08 * t, y + (0.62 + dy) * t * f + dy * t * 0.5, z + dz, t * f * 0.56, t * f * 0.56, 1.1, 45)


def cristal(b, x, y, L, w, r, z=0):
    a = math.radians(r)
    f = loc_de(b, x, y, z, r)
    f('geloe', 0, L * 0.42, 0, w, L * 0.84, w * 0.8)
    f('gelo', -w * 0.18, L * 0.42, w * 0.3, w * 0.42, L * 0.8, w * 0.4)
    f('gelo', 0, L * 0.86, 0, w * 0.71, w * 0.71, w * 0.7, 45)


def loc_de(b, ox, oy, oz, r):
    c, q = math.cos(math.radians(r)), math.sin(math.radians(r))
    return lambda m, x, y, z, w, h, d, rz=0: b(m, ox + c * x - q * y, oy + q * x + c * y, oz + z, w, h, d, r + rz)


def faisca(b, x, y, t, z=2, mat='glow'):
    b(mat, x, y, z, t * 0.36, t, 0.8)
    b(mat, x, y, z + 0.1, t, t * 0.36, 0.8)


def ic_power(k):
    """Fio de aço: lâmina passando na pedra de amolar, com faíscas."""
    espada(loc(k, -0.5, 1.5, 0, -45, 1.0))
    b = _b(k)
    b('ardoc', 4.4, -4.6, 2.6, 13, 4.6, 4.4, rz=12)
    b('plate', 4.2, -2.2, 2.8, 12.6, 1.0, 4.2, rz=12)
    b('carvc', 4.6, -7.4, 2.4, 14.4, 2.2, 5.4, rz=12)
    f = loc(k)
    for x, y, t in ((-1.4, 3.6, 4.6), (-5.6, 6.6, 3.2), (1.0, 9.4, 2.8), (-5.0, 1.0, 2.2)):
        faisca(f, x, y, t, 4)


def ic_heal(k):
    b = loc(k)
    b('rubi', 0, 0, 0, 9.4, 9.4, 4.4, 45)
    for s in (-1, 1):
        b('rubi', s * 3.7, 3.6, 0.1 * s, 3.8, 9.4, 4.2)
        b('rubi', s * 3.7, 3.2, 0, 6.6, 7.6, 4.0)
        b('rubi', s * 4.4, 2.6, 0.1, 7.6, 5.0, 4.1)
        b('red', s * 5.2, -1.0, 1.2, 2.0, 7.6, 3.4, s * -45)
    b('white', -4.6, 5.4, 2.4, 2.8, 2.0, 0.8, 0)
    b('white', -5.8, 3.6, 2.4, 1.4, 1.8, 0.8, 0)
    # cinta de ouro com cruz de cura
    b('ouro', 0.6, 0.2, 2.6, 2.4, 7.6, 1.0)
    b('ouro', 0.6, 0.8, 2.7, 7.0, 2.4, 1.0)


def ic_haste(k):
    machado(loc(k, 1.6, 0, -1.4, -32), 1)
    machado(loc(k, -1.6, 0, 1.4, 32), -1)
    b = loc(k)
    for s in (-1, 1):
        for i, L in enumerate((5.4, 3.8, 2.4)):
            b('glow', s * (11.6 - 0.4 * i), -1.6 - 3.0 * i, 0, 3.0 - 0.5 * i, 1.2, 0.8, s * 24)


def ic_reach(k):
    machado(loc(k, 0, 0, 0, -24, 1.25), 1, 'plate', True)


def ic_split(k):
    for i, r in enumerate((29, 0, -29)):
        q = math.radians(r)
        machado(loc(k, -math.sin(q) * 9, math.cos(q) * 9 - 5, (-1.6, 1.8, -1.6)[i] - 0.2 * i, r, 0.86), -1 if r > 0 else 1, 'plate')


def ic_pierce(k):
    f = loc(k, 0, 0, 0, -45)
    f('wood', 0, -6.5, 0, 1.7, 18, 1.7)
    f('leather', 0, 1.6, 0, 2.3, 3.0, 2.3)
    f('ouro', 0, 3.6, 0, 3.0, 1.4, 2.8)
    f('steel', 0, 9.2, 0, 4.6, 9.4, 1.4)
    f('steel', 0, 5.6, 0, 4.6, 4.6, 1.35, 45)
    f('plate', 0, 9.8, 0.3, 1.4, 12, 1.4)
    f('steel', 0, 13.8, 0, 3.3, 3.3, 1.3, 45)
    f('red', 1.6, 0.6, 1.0, 1.6, 5.4, 0.7, 14)
    f('red', -1.4, 0.2, 1.1, 1.5, 4.6, 0.7, -10)
    # escudo atravessado
    for i in range(4):
        u = i - 1.5
        f('carvc' if i % 2 else 'wood', u * 3.4, -3.4 - 0.6 * (i % 2), 0.6 + 0.2 * (i % 2), 3.5, 3.6, 2.6)
    f('iron', 0, -3.6, 1.6, 14.6, 1.2, 2.2)
    for x, y, t in ((-6.4, 1.6, 2.4), (6.6, 0.6, 2.8), (-8.4, -1.6, 1.6), (8.6, -2.4, 1.6)):
        f('wood', x, y, 1.6, t, t * 0.6, 1.0, 30 * x)


def ic_seek(k):
    b = loc(k)
    for i in range(6):
        r = 60 * i
        cristal(b, 0, 0, 13 if i % 2 == 0 else 10.5, 3.6, r, 0.12 * i)
    for i in range(6):
        a = math.radians(60 * i + 30)
        b('gelo', math.sin(a) * 6.2, math.cos(a) * 6.2, 0.2, 2.0, 2.0, 1.6, 45 - math.degrees(a))
    b('white', 0, 0, 2.2, 4.0, 4.0, 1.4, 45)
    b('gem', 0, 0, 2.9, 2.4, 2.4, 1.2)


def ic_nova(k):
    f = loc(k)
    for x, y, t in ((-6.4, 6.6, 6.4), (6.4, 6.6, 6.4), (0, 9.4, 8.2), (-3.4, 7.2, 5.4), (3.4, 7.2, 5.4)):
        chama(f, x, y, t, -2.6)
    b = _b(k)
    for i in range(10):
        a = math.tau * i / 10
        b('ouro', math.sin(a) * 7.6, -1.6, math.cos(a) * 5.4, 5.2, 5.0, 1.6, ry=math.degrees(a))
        b('brass', math.sin(a) * 7.9, -4.4, math.cos(a) * 5.7, 5.5, 1.6, 1.8, ry=math.degrees(a))
        if i % 2 == 0:
            b('ouro', math.sin(a) * 7.7, 2.8, math.cos(a) * 5.5, 2.6, 5.6, 1.4, ry=math.degrees(a))
    for x, m in ((0, 'rubi'), (-4.6, 'gem'), (4.6, 'gem')):
        b(m, x, -1.4, 6.4 - 0.12 * abs(x) * 2, 2.4, 2.4, 1.2, rz=45)


def ic_pedra_runica(k):
    b = _b(k)
    b('steel', 0, 0, 0, 12, 13, 7.6)
    b('steel', 0, 0, 0, 14.6, 8.6, 7.0)
    b('plate', -0.8, 1, 0, 9.0, 15.6, 6.4)
    b('iron', 1.4, -1.6, -0.4, 11.4, 13.6, 7.0, rz=20)
    f = loc(k)
    f('gem', 0, 0, 4.2, 1.5, 11, 0.7)
    for s in (-1, 1):
        f('gem', s * 2.1, 3.4, 4.25, 1.4, 5.6, 0.7, s * 38)
        f('gem', s * 2.1, -2.4, 4.3, 1.4, 5.0, 0.7, s * -38)
    for x, y, t in ((-9.4, 6.0, 3.0), (9.6, 4.4, 2.4), (8.6, -7.4, 2.8)):
        f('iron', x, y, 0, t, t, t, 24 * x)


def ic_bomba_piche(k):
    b = _b(k)
    for r in (0, 45):
        b('barro', 0, 0, 0, 10.8, 10.4, 10.8, ry=r)
        b('barro', 0, 0, 0, 12.8, 6.0, 12.8, ry=r + 22)
    b('carve', 0, 0.6, 0, 13.2, 1.4, 13.2, ry=22)
    b('barro', 0, 6.4, 0, 6.6, 2.8, 6.6, ry=22)
    b('carvc', 0, 8.2, 0, 7.8, 1.4, 7.8, ry=22)
    b('piche', 0, 9.2, 0, 5.8, 1.2, 5.8, ry=22)
    for x, z, y, L in ((-3.0, 5.4, 5.0, 7.4), (1.0, 6.3, 4.6, 9.4), (4.0, 4.8, 5.6, 5.4)):
        b('piche', x, y, z + 1.6, 2.2, L, 1.6)
        b('piche', x, y - L / 2, z + 1.7, 2.8, 2.4, 1.8)
    b('perg', 1.4, 12.0, 0, 1.2, 5.4, 1.2, rz=-22)
    f = loc(k)
    chama(f, 2.8, 15.6, 5.0, 0)


def ic_mangual(k):
    b = _b(k)
    for r in (0, 45):
        b('iron', 3.6, -4.4, 0, 9.6, 9.6, 9.0, rz=r)
        b('iron', 3.6, -4.4, 0, 9.0, 9.0, 9.6, ry=45, rz=0)
    f = loc(k)
    for i in range(8):
        a = math.tau * i / 8
        f('plate', 3.6 + math.sin(a) * 7.0, -4.4 + math.cos(a) * 7.0, 0, 2.0, 3.8, 2.0, -math.degrees(a))
    for x, y in ((3.6, -4.4), (0.8, -2.0), (6.6, -6.8)):
        f('plate', x, y, 5.0, 2.0, 2.0, 2.4, 45)
    for i, (x, y) in enumerate(((3.0, 4.4), (2.0, 7.4), (0.0, 9.8), (-2.8, 11.2))):
        f('steel', x, y, 0.2 * (i % 2), 1.4 + 1.2 * (i % 2), 3.6, 2.6 - 1.2 * (i % 2), 14 + 22 * i)
    g = loc(k, -7.4, 3.0, 0, -12)
    g('wood', 0, 0, 0, 2.2, 16, 2.2)
    g('leather', 0, -4.6, 0, 2.7, 6.4, 2.7)
    g('iron', 0, 7.6, 0, 3.2, 3.0, 3.2)
    g('brass', 0, -8.4, 0, 3.0, 1.6, 3.0)


def ic_lancas_ceu(k):
    for i, (x, y, z, s) in enumerate(((-7.0, 2.6, -1.5, 0.82), (7.0, 3.6, -1.7, 0.82), (0, 0, 1.4, 1.08))):
        f = loc(k, x, y, z, 180, s)
        f('wood', 0, -6, 0, 1.7, 15, 1.7)
        f('ouro', 0, 2.4, 0, 3.0, 1.6, 2.8)
        f('steel', 0, 6.6, 0, 4.6, 7.0, 1.4)
        f('steel', 0, 10.2, 0, 3.3, 3.3, 1.3, 45)
        f('plate', 0, 6.8, 0.3, 1.3, 9.0, 1.4)
        f('glow', 0, -14.6, 0, 2.4, 3.4, 1.6)
        for s2 in (-1, 1):
            f('glow', s2 * 2.8, -9.6, -0.4, 0.9, 7.6, 0.8)
    b = loc(k)
    for i in range(5):
        u = i - 2
        b('fogo' if i % 2 else 'glow', u * 4.6, -13.4 + 0.5 * abs(u), 0.6, 3.4, 1.4, 2.0, u * 12)


def ic_corvos(k):
    b = loc(k)
    b('corvo', 0, -1.0, 0, 6.2, 11, 5.0, 24)
    b('corvo', 3.4, 5.4, 0.4, 6.4, 5.8, 5.2, 14)
    b('mustard', 8.2, 5.0, 0.4, 4.8, 2.0, 2.2, -14)
    b('brass', 7.6, 3.6, 0.4, 3.4, 1.2, 1.8, -14)
    b('magia', 4.8, 6.4, 3.2, 1.7, 1.7, 0.6)
    for i in range(5):      # asa aberta para trás
        b('ardoc' if i % 2 else 'corvo', -5.4 - 1.5 * i, 5.8 - 2.4 * i + 0.4 * i * i * 0.4, 1.8 - 0.35 * i, 3.2, 13.4 - 1.5 * i, 1.4, 38 + 9 * i)
    for i in range(3):
        b('corvo', -4.4 - 1.4 * i, -8.6 + 1.2 * i, -0.6 - 0.3 * i, 2.6, 8.4, 1.4, -30 - 14 * i)
    for i in range(4):      # asa da frente
        b('ardoc' if i % 2 == 0 else 'corvo', 6.0 + 1.7 * i, -1.6 - 1.5 * i, -1.8 - 0.3 * i, 2.8, 10 - 1.4 * i, 1.2, -52 - 9 * i)
    for x in (0.6, 3.2):
        b('mustard', x, -8.4, 1.0, 1.0, 4.4, 1.0, 10)


def ic_frasco_veneno(k):
    b = _b(k)
    for r in (0, 45):
        b('veneno', 0, -3.0, 0, 9.6, 8.6, 9.6, ry=r)
        b('veneno', 0, -3.0, 0, 11.4, 5.0, 11.4, ry=r + 22)
        b('ardoc', 0, -7.8, 0, 9.0, 1.4, 9.0, ry=r)
    b('moss', 0, 2.2, 0, 7.4, 2.2, 7.4, ry=22)
    b('ardoc', 0, 5.4, 0, 4.4, 5.0, 4.4, ry=22)
    b('brass', 0, 4.0, 0, 5.4, 1.4, 5.4, ry=22)
    b('ardoc', 0, 8.0, 0, 5.8, 1.4, 5.8, ry=22)
    b('wood', 0, 10.0, 0, 3.8, 3.4, 3.8, ry=22)
    f = loc(k)
    # caveira no rótulo
    f('osso', 0, -2.0, 7.4, 5.8, 4.8, 1.0)
    f('osso', 0, -5.0, 7.4, 3.6, 2.4, 1.0)
    for s in (-1, 1):
        f('dark', s * 1.3, -2.2, 8.0, 1.6, 1.8, 0.6)
    for x, y, t in ((-5.4, 6.0, 2.6), (5.8, 8.4, 3.2), (-4.0, 11.4, 1.9), (7.0, 13.0, 1.7)):
        f('veneno', x, y, 0, t, t, t, 45)


def ic_vigor(k):
    """Pernil assado: mais vida máxima."""
    f = loc(k, -1, 1, 0, 42)
    for r in (0, 45):
        f('carne', 0, 3.2, 0, 10.6, 10.6, 9.0, r)
    f('carne', 0, -2.8, 0, 7.8, 6.0, 7.2)
    f('leather', 0, -5.8, 0, 5.4, 2.6, 5.4)
    f('osso', 0, -9.8, 0, 2.6, 7.4, 2.6)
    for s in (-1, 1):
        f('osso', s * 1.6, -13.2, 0, 3.2, 3.0, 3.0, 20 * s)
    f('mustard', -3.2, 5.6, 4.4, 2.0, 4.6, 1.0, 20)
    f('mustard', 0.4, 7.4, 4.4, 1.6, 2.6, 1.0, 50)
    for x, y in ((2.6, 3.0), (0.6, 0.0), (3.6, 6.4)):
        f('hairr', x, y, 4.5, 1.2, 3.4, 0.8, 34)


def ic_volume(k):
    """Três flechas iguais saindo juntas."""
    for i, (r, z) in enumerate(((19, -1.4), (-19, -1.1), (0, 1.4))):
        q = math.radians(r)
        f = loc(k, -math.sin(q) * 5, math.cos(q) * 5 - 5, z, r)
        f('wood', 0, 0, 0, 1.5, 19, 1.5)
        f('steel', 0, 10.4, 0, 4.0, 4.0, 1.5, 45)
        f('plate', 0, 12.0, 0.1, 2.4, 2.4, 1.6, 45)
        for s in (-1, 1):
            f('steel', s * 2.1, 8.6, 0, 1.4, 3.6, 1.3, s * -32)
            for j in range(3):
                f('red' if j != 1 else 'pena', s * 1.9, -5.4 - 2.0 * j, 0, 3.0, 1.9, 0.9, s * 26)
    b = loc(k)
    b('leather', 0, -4.4, 2.6, 8.4, 2.4, 1.8)
    b('ouro', 0, -4.4, 3.6, 2.4, 3.0, 1.0)


def ic_ricochete(k):
    """Pedra que bate na parede e volta, com o rastro em ouro."""
    b = loc(k)
    for i in range(4):
        b('plate' if i % 2 else 'steel', 10.6 + 0.5 * (i % 2), -8.4 + 5.6 * i, 0, 5.0, 5.4, 6.0)
    pts = ((-10.6, 9.6), (6.6, 1.2), (-6.4, -7.8))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        b('ouro', (x0 + x1) / 2, (y0 + y1) / 2, 0.2, 2.0, L, 1.6, math.degrees(math.atan2(-(x1 - x0), y1 - y0)))
    (x0, y0), (x1, y1) = pts[1:]
    for d in (-1, 1):
        a = math.atan2(y0 - y1, x0 - x1) + d * math.radians(42)
        b('ouro', x1 + math.cos(a) * 2.6, y1 + math.sin(a) * 2.6, 0.5, 2.0, 7.0, 1.6, math.degrees(a) - 90)
    for r in (0, 45):
        b('ardoc', -10.6, 9.6, 1.4, 6.4, 6.4, 5.0, r)
    b('gem', -10.6, 9.6, 4.0, 2.4, 2.4, 0.8, 45)
    for x, y, t in ((6.4, 5.4, 3.6), (4.0, -2.4, 2.6)):
        faisca(b, x, y, t, 3.4)


def ic_elementalista(k):
    b = loc(k)
    for i in range(12):
        a = math.tau * i / 12
        b('ouro' if i % 2 else 'brass', math.sin(a) * 7.6, math.cos(a) * 7.6, 0, 4.4, 1.6, 1.6, -math.degrees(a))
    chama(b, 0, 7.4, 6.4, 1.4)
    for s, m, m2 in ((-1, 'geloe', 'gelo'), (1, 'moss', 'veneno')):
        x, y = s * 7.0, -4.6
        for r in (0, 45):
            b(m, x, y, 1.6, 6.2, 6.2, 3.8, r)
        b(m2, x, y, 3.6, 4.0, 4.0, 1.4, 45)
    cristal(b, -7.0, -4.8, 6.4, 2.4, 0, 4.6)
    b('white', 7.0, -4.0, 4.6, 1.5, 1.5, 0.6)
    b('magia', 0, -0.6, 0.6, 5.4, 5.4, 3.0, 45)
    b('white', -0.8, 0.4, 2.2, 1.4, 1.4, 0.6)


def ic_carrasco(k):
    b = _b(k)
    for r in (0, 45):
        b('wood', 0, -7.4, 0, 12.0, 6.4, 10.0, ry=r)
    b('mustard', 0, -4.0, 0, 11.0, 0.8, 9.6, ry=22)
    for r in (0, 45):
        b('iron', 0, -8.4, 0, 12.6, 1.4, 10.6, ry=r)
    # machado largo cravado no cepo
    f = loc(k, 0.6, 3.6, 0.6, 156, 1.0)
    f('carvc', 0, -2.4, 0, 1.9, 18, 1.9)
    f('leather', 0, -9.4, 0, 2.5, 4.4, 2.5)
    f('iron', 0, 6.0, 0, 3.0, 5.4, 3.0)
    f('steel', 3.4, 6.2, 0, 4.4, 6.4, 1.8)
    f('steel', 6.4, 6.6, 0, 3.0, 10.4, 1.5)
    f('rubi', 8.4, 6.8, 0, 1.6, 11.4, 1.1)
    # capuz do carrasco pendurado no cabo
    for r in (0, 45):
        b('dark', 6.6, -1.2, 4.0, 5.6, 6.2, 5.2, ry=r)
    b('dark', 6.6, 3.0, 4.0, 3.8, 3.8, 3.6, rz=45)
    for s in (-1, 1):
        b('olho', 6.6 + s * 1.3, -0.8, 7.0, 1.5, 0.9, 0.6)


def ic_ima(k):
    f = loc(k, 0, 1, 0, 0)
    for i in range(7):
        a = math.pi * (i / 6 - 0.5)
        f('red', math.sin(a) * 6.6, 3.0 + math.cos(a) * 6.6, 0.1 * (i % 2), 4.6, 5.0, 4.4, -math.degrees(a))
    for s in (-1, 1):
        f('red', s * 6.6, -0.6, 0, 5.0, 7.2, 4.4)
        f('plate', s * 6.6, -5.6, 0, 5.2, 3.6, 4.6)
        f('ouro', s * 6.6, -3.6, 0, 5.4, 0.9, 4.8)
    for x, y, r in ((0, -4.0, 20), (-3.0, -11.4, -24), (4.6, -10.8, 34)):
        for q in (0, 45):
            f('ouro', x, y, 1.0, 4.0, 4.0, 1.5, r + q)
        f('brass', x, y, 1.9, 1.9, 1.9, 0.6, r)
    for x in (-6.6, 6.6):
        f('glow', x, -9.0, 0.6, 0.9, 2.4, 0.8)


def ic_lamina_fogo(k):
    f = loc(k, -1.5, -1.5, 0, -45, 1.05)
    espada(f, 'fogo', 'glow', 3.0)
    for x, y, t in ((-3.0, 1.0, 5.0), (3.0, 4.0, 5.4), (-3.0, 7.4, 5.4), (2.8, 10.4, 4.8), (0, 14.6, 5.4)):
        chama(f, x, y, t, -2.4)


def ic_lamina_gelo(k):
    f = loc(k, -1.5, -1.5, 0, -45, 1.05)
    espada(f, 'geloe', 'gelo', 3.4)
    for x, y, L, r in ((-1.0, 0.4, 7.0, 40), (1.0, 2.0, 7.6, -42), (-1.0, 6.6, 6.2, 38), (1.0, 8.4, 6.0, -40)):
        cristal(f, x, y, L, 2.2, r, -0.8)
    b = loc(k)
    for x, y, t in ((-6.6, 8.6, 3.6), (9.0, -4.6, 3.0), (-10.4, 2.4, 2.2)):
        faisca(b, x, y, t, 2, 'white')


def ic_estopim(k):
    """Crânio com pavio aceso, rachado de brasa: quem morre queimando explode."""
    b = loc(k)
    b('osso', 0, 1.0, 0, 13.0, 10.0, 8.0)
    b('osso', 0, 1.6, 0, 15.0, 6.4, 7.2)
    b('osso', 0, -5.6, 0.4, 8.6, 5.0, 6.8)
    for s in (-1, 1):
        b('dark', s * 3.4, 0.6, 4.0, 4.2, 4.2, 0.8)
        b('fogo', s * 3.4, 0.4, 4.6, 2.6, 2.6, 0.6, 45)
    b('dark', 0, -2.6, 3.9, 1.8, 2.0, 0.8, 45)
    for x in (-2.7, -0.9, 0.9, 2.7):
        b('dark', x, -6.4, 3.8, 0.7, 2.8, 0.6)
    for x, y, L, r in ((-3.6, 4.8, 3.6, 30), (-5.0, 3.6, 2.6, -40), (4.6, 4.8, 3.2, -26)):
        b('fogo', x, y, 4.1, 1.0, L, 0.7, r)
    for x, y, r in ((0.4, 7.4, -8), (1.6, 9.6, -36)):
        b('perg', x, y, 0, 1.7, 3.4, 1.7, r)
    chama(b, 3.8, 12.0, 6.4, 0.6)
    for x, y, t in ((-8.6, 9.0, 2.4), (-9.6, -5.6, 2.0), (9.2, -5.0, 2.4)):
        b('fogo', x, y, 0, t, t, 1.4, 45)


def ic_quebra_gelo(k):
    """Cristal partido por uma bota de ferro em disparada."""
    b = loc(k)
    for x, y, L, w, r in ((5.6, -8.0, 17.0, 5.0, 4), (9.6, -8.0, 11.0, 4.0, -24), (2.4, -8.4, 9.0, 3.6, 26)):
        cristal(b, x, y, L, w, r, -1.0)
    for x, y, L, r in ((3.6, 6.4, 5.0, 58), (12.0, 6.6, 4.4, -50), (9.0, 10.4, 3.6, 12)):
        cristal(b, x, y, L, 2.2, r, 1.6)
    f = loc(k, -4.6, -0.6, 2.4, 14)
    f('steel', 0, 3.4, 0, 5.4, 9.0, 5.0)
    f('plate', 0, 8.0, 0.1, 6.6, 2.0, 5.8)
    f('ouro', 0, 6.4, 0.1, 6.0, 0.9, 5.4)
    f('iron', 0, -1.4, 0, 6.0, 1.6, 5.6)
    f('steel', 1.6, -3.8, 0, 8.6, 3.8, 5.2)
    f('plate', 6.0, -4.2, 0.1, 3.2, 2.8, 4.6)
    f('leather', 1.8, -6.2, 0, 10.4, 1.3, 5.4)
    for y, L in ((5.0, 4.6), (0.6, 6.0), (-4.0, 4.0)):
        b('white', -11.6 + 0.3 * L, y, 0, L, 1.1, 0.8, 0)


def ic_rastro_brasas(k):
    """Bota que deixa chamas no chão atrás do dash."""
    b = loc(k)
    for i, (x, t) in enumerate(((-11.4, 3.6), (-6.4, 5.0), (-0.6, 6.6))):
        b('piche', x, -9.6, 0, t * 1.15, 1.8, 5.0)
        chama(b, x, -7.0 + 0.24 * t, t, 0.4 * i)
    f = loc(k, 5.8, 1.6, 2.6, -14)
    f('leather', 0, 4.2, 0, 5.6, 10.0, 5.0)
    f('red', 0, 9.0, 0.1, 7.0, 2.6, 5.8)
    f('brass', 0, 2.0, 0.1, 6.2, 1.3, 5.4)
    f('ouro', 0.4, 2.0, 2.9, 2.0, 2.0, 0.8, 45)
    f('leather', 1.8, -2.4, 0, 9.0, 4.2, 5.2)
    f('steel', 6.0, -2.8, 0.1, 2.8, 3.4, 5.4)
    f('wood', 1.8, -5.1, 0, 10.6, 1.4, 5.6)
    f('fogo', -3.4, -4.4, 0.4, 2.4, 2.4, 4.0, 45)


def ic_troco(k):
    """Broquel que devolve um leque de machados."""
    for i, r in enumerate((52, 0, -52)):
        q = math.radians(r)
        machado(loc(k, -math.sin(q) * 11, math.cos(q) * 9.4 - 1.6, -2.4 - 0.4 * i, r, 0.66), -1 if r > 0 else 1, 'plate')
    b = loc(k, 0, -4.4)
    for r in (0, 30, 60):
        b('iron', 0, 0, 0, 13.4, 13.4, 2.4, r)
        b('wood', 0, 0, 0.5, 11.0, 11.0, 2.4, r)
    for r in (0, 45):
        b('brass', 0, 0, 1.8, 6.2, 6.2, 1.6, r)
        b('ouro', 0, 0, 3.0, 3.6, 3.6, 1.6, r)
    for i in range(6):
        a = math.tau * i / 6 + 0.26
        b('plate', math.sin(a) * 6.4, math.cos(a) * 6.4, 1.6, 1.5, 1.5, 1.0)
    faisca(b, 5.4, 6.2, 5.0, 4.4)


def ic_mao_cobrador(k):
    """Manopla de ferro que atira a moeda do pedágio."""
    f = loc(k, -3.2, -3.8, 0, -30)
    f('red', 0, -8.2, 0, 8.6, 3.6, 6.0)
    f('ouro', 0, -6.0, 0.1, 9.2, 1.3, 6.4)
    f('steel', 0, -3.6, 0, 7.4, 4.0, 5.4)
    f('steel', 0, 1.4, 0, 9.0, 7.0, 5.0)
    f('plate', 0, 1.6, 2.4, 6.6, 4.4, 1.0)
    for i in range(4):
        x = -3.5 + 2.35 * i
        f('iron', x, 5.6, 0.6, 2.1, 2.2, 4.4)
        f('steel', x, 7.6 + 0.3 * (i in (1, 2)), 1.3, 2.0, 3.0, 3.4)
    f('steel', 5.6, 1.6, 1.4, 2.4, 5.6, 3.0, -28)
    b = loc(k)
    for r in (0, 30, 60):
        b('ouro', 7.2, 8.6, 2.0, 7.0, 7.0, 1.8, r)
    b('brass', 7.2, 8.6, 3.2, 3.6, 3.6, 0.8, 45)
    for x, y, L in ((1.6, 3.4, 4.6), (4.6, 1.2, 4.0), (0.0, 7.6, 3.6)):
        b('glow', x + 1.2, y + 0.4, 3.2, 1.1, L, 0.8, -42)
    for r in (0, 45):
        b('ouro', 9.6, -6.4, 1.0, 4.2, 4.2, 1.5, r)
    b('brass', 9.6, -6.4, 2.0, 1.9, 1.9, 0.6)


def coracao(b, mat, borda, f=1.0, z=0.0):
    """Coração do ícone de vida, em outra cor e escala."""
    b(mat, 0, 0, z, 9.4 * f, 9.4 * f, 4.4, 45)
    for s in (-1, 1):
        b(mat, s * 3.7 * f, 3.6 * f, z + 0.1 * s, 3.8 * f, 9.4 * f, 4.2)
        b(mat, s * 3.7 * f, 3.2 * f, z, 6.6 * f, 7.6 * f, 4.0)
        b(mat, s * 4.4 * f, 2.6 * f, z + 0.1, 7.6 * f, 5.0 * f, 4.1)
        if borda:
            b(borda, s * 5.2 * f, -1.0 * f, z + 1.2, 2.0 * f, 7.6 * f, 3.4, s * -45)


def ic_fio_navalha(k):
    """Coração atravessado por uma lâmina, sangrando: poder com a vida no fim."""
    b = loc(k, 0, 1.6, 0, 0, 1.08)
    coracao(b, 'rubi', 'red')
    b('white', -5.2, 5.4, 2.4, 2.8, 2.0, 0.8)
    b('white', -6.4, 3.6, 2.4, 1.4, 1.8, 0.8)
    for x, y, L, r in ((3.2, 3.4, 4.0, -40), (4.2, 0.6, 3.6, 34), (-0.4, -3.0, 3.6, -30)):
        b('dark', x, y, 3.0, 1.0, L, 0.8, r)
    espada(loc(k, -0.6, 2.0, 5.0, 124, 1.0), 'steel', 'plate', 3.2)
    f = loc(k)
    for x, y, t in ((-6.4, -9.0, 2.6), (-1.6, -12.4, 2.2)):
        f('rubi', x, y, 1.0, t, t, 1.4, 45)
        f('rubi', x, y + 0.75 * t, 1.0, t * 0.5, t, 1.2)


def ic_pacto_vidro(k):
    """Coração de vidro rachado sobre um aro de ferro com pedra de pacto."""
    b = loc(k, 0, 1.4, 0, 0, 1.12)
    coracao(b, 'gelo', 'geloe')
    for s in (-1, 1):
        b('geloe', s * 7.6, 2.2, 0.6, 1.6, 4.6, 4.0)
    b('white', -4.4, 5.6, 2.4, 3.0, 1.8, 0.8)
    b('white', -5.8, 3.8, 2.4, 1.4, 1.8, 0.8)
    for x, y, L, r in ((0.8, 3.0, 4.4, 26), (0.9, -0.4, 3.8, -30), (0.7, -3.8, 4.4, 24), (3.0, 1.2, 4.0, -66), (-1.6, -2.0, 3.4, 62)):
        b('dark', x, y, 3.0, 0.9, L, 0.8, r)
    f = loc(k)
    for s in (-1, 1):
        f('iron', s * 5.4, -8.0, 1.0, 2.4, 9.4, 5.4, s * -52)
        f('plate', s * 9.2, -4.6, 1.2, 2.2, 3.4, 5.0, s * -24)
    f('iron', 0, -10.8, 1.2, 4.8, 4.8, 5.4, 45)
    f('magia', 0, -10.8, 4.2, 2.6, 2.6, 0.8, 45)
    for x, y, t in ((9.8, 11.4, 2.8), (0.4, 11.6, 2.2), (12.2, 7.4, 1.8)):
        f('gelo', x, y, 0, t, t, 1.4, 30)


def ic_caca_marcado(k):
    """Mira de ferro em volta de um crânio inimigo, com a pena do corvo."""
    b = loc(k)
    for i in range(16):
        a = math.tau * i / 16
        b('rubi' if i % 4 else 'red', math.sin(a) * 9.4, math.cos(a) * 9.4, 0, 4.0, 1.9, 1.8, -math.degrees(a))
    for i in range(4):
        a = math.tau * i / 4
        b('plate', math.sin(a) * 10.2, math.cos(a) * 10.2, 0.8, 1.7, 5.6, 1.8, -math.degrees(a))
    b('osso', 0, 1.0, 0, 8.6, 6.8, 5.4)
    b('osso', 0, -3.4, 0.2, 5.6, 3.4, 4.6)
    for s in (-1, 1):
        b('dark', s * 2.2, 0.8, 2.6, 2.7, 2.7, 0.8)
        b('olho', s * 2.2, 0.8, 3.2, 1.3, 1.3, 0.6)
        b('osso', s * 5.0, 4.2, 0, 1.9, 4.6, 2.4, s * -34)
    for x in (-1.4, 0, 1.4):
        b('dark', x, -4.0, 2.5, 0.6, 2.0, 0.6)
    f = loc(k, 7.6, -7.4, 3.0, 38)
    f('mazul', 0, 1.6, 0, 3.6, 9.0, 1.0)
    f('dark', 0, 6.0, 0.1, 2.4, 2.4, 0.9, 45)
    f('perg', 0, -0.8, 0.5, 0.8, 13.0, 1.0)


ICONES = {n[3:]: f for n, f in list(globals().items()) if n.startswith('ic_')}


def build(asset: str):
    nome = asset.replace('prop_carta_', '')[:-3]
    if nome in ICONES:
        k = KitIcone(asset)
        ICONES[nome](k)
        return k.b
    k = Kit(asset)
    if nome in ('titulo', 'dica'):
        {'titulo': titulo, 'dica': dica}[nome](k)
        return k.b
    peca, r = nome.split('_')
    {'painel': painel, 'fundo': fundo_icone, 'moldura': moldura}[peca](k, *RARIDADES[r])
    return k.b
