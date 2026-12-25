"""HUD da vila modelado em 3D (22/12/2026). Placas, barras, botões e ícones são peças de verdade, com
os materiais e a pintura dos personagens (pinta2); o Godot fotografa cada uma de frente a 32 px por
metro, sem suavização, e o resultado é a imagem que a tela usa (art-work/hud3d/fotografar.gd).

Placas: coordenadas em pixels nativos a partir do canto de cima à esquerda (1 px = 1/32 m), com `z` para
fora da tela. Ícones: unidades da Forja (1/16 m), vistos em três quartos.
"""
from __future__ import annotations

import math

from mr_lib.aldeoes import Kit


class Placa:
    def __init__(self, k, w, h):
        self.k, self.w, self.h = k, w, h

    def b(self, mat, x, y, w, h, z=0, d=3, r=0):
        self.k.box(mat, 'root', ((x + w / 2 - self.w / 2) / 2, (self.h / 2 - y - h / 2) / 2, (z + d / 2) / 2), (w / 2, h / 2, d / 2), (0, 0, r))

    def prego(self, x, y, z, mat='brass', t=2.4):
        self.b(mat, x - t / 2, y - t / 2, t, t, z, 1.6)

    def tabua(self, mat, x, y, w, h, z, d, trecho=120):
        """Tábua comprida em trechos emendados (a ilha de UV cabe no atlas) com quina de baixo escura."""
        n = max(1, math.ceil(w / trecho))
        for i in range(n):
            self.b(mat, x + w * i / n, y, w / n, h, z - 0.12 * (i % 2), d)

    def moldura(self, x, y, w, h, t, z, d, mat='iron'):
        self.tabua(mat, x, y, w, t, z, d)
        self.tabua(mat, x, y + h - t, w, t, z - 0.05, d)
        self.b(mat, x, y + t, t, h - 2 * t, z - 0.1, d)
        self.b(mat, x + w - t, y + t, t, h - 2 * t, z - 0.15, d)

    def canto(self, x, y, sx, sy, z, mat='iron', L=9, t=4):
        """Cantoneira em L com prego; (x, y) é o canto externo."""
        self.b(mat, x if sx > 0 else x - L, y if sy > 0 else y - t, L, t, z, 2.4)
        self.b(mat, x if sx > 0 else x - t, y if sy > 0 else y - L, t, L, z + 0.2, 2.4)
        self.prego(x + sx * t * 0.62, y + sy * t * 0.62, z + 2.2, 'brass', 2.2)

    def cantos(self, x, y, w, h, z, mat='iron', L=9, t=4):
        for sx in (1, -1):
            for sy in (1, -1):
                self.canto(x if sx > 0 else x + w, y if sy > 0 else y + h, sx, sy, z, mat, L, t)


def tabuleta(p, x, y, w, h, rica=False):
    """Tabuleta de taverna: três tábuas de pontas desiguais, miolo entalhado escuro (onde vai o texto),
    duas cintas de ferro com pregos e régua de latão em cima."""
    a = h / 3
    pontas = ((5, 3), (0, 1), (4, 6))
    for i, (e, d) in enumerate(pontas):
        p.tabua('carvc', x + e, y + a * i + 0.3, w - e - d, a - 0.6, 2 - 0.3 * (i % 2), 5)
        for lado, corte in ((x + e, 1), (x + w - d, -1)):
            p.b('carve', lado + (0 if corte > 0 else -2.2), y + a * i + 1.4, 2.2, a - 2.8, 5.4, 2)
    p.b('carve', x + 12.5, y + 4.5, (w - 25) / 2, h - 9, 5.8, 2)
    p.b('carve', x + w / 2, y + 4.5, (w - 25) / 2, h - 9, 5.7, 2)
    for i in range(3):
        for m in range(2):
            p.b('carv', x + 13.5 + m * (w - 27) / 2, y + 6 + (h - 12) / 3 * i, (w - 27) / 2, (h - 12) / 3 - 0.7, 6.4 - 0.1 * m, 2)
    metal = 'brass' if rica else 'iron'
    for cx in (x + 6.5, x + w - 12.5):
        p.b(metal, cx, y - 1.4, 6, h + 2.8, 6.2, 3)
        p.b(metal, cx - 2, y + h / 2 - 3.5, 10, 7, 6.4, 3)
        for cy in (y + 3, y + h - 3):
            p.prego(cx + 3, cy, 9, 'steel' if rica else 'brass')
        p.prego(cx + 3, y + h / 2, 9.2, 'steel' if rica else 'brass', 3)
    for s in (-1, 1):
        p.tabua('brass', x + w / 2 + (s - 1) * (w / 2 - 20) / 2, y - 1.6, (w / 2 - 20) , 2.4, 4.4, 4.5)
    for cx in (x + w / 2 - 30, x + w / 2 + 28):
        p.b('steel', cx, y - 2, 2.4, 3.6, 8, 2)


def placa_local(k):
    p = Placa(k, 170, 37)
    tabuleta(p, 2, 3.5, 166, 31)


def placa_destaque(k):
    p = Placa(k, 205, 52)
    # Estandarte vermelho atrás, com pontas em rabo de andorinha, e coroa de folhas de latão no topo.
    for s in (-1, 1):
        cx = 102.5 + s * 87
        for i in range(3):
            p.b('red', cx - 9 + s * i * 3.5, 17 + i * 1.5, 14, 22, -5 - i, 2, s * (4 + 2 * i))
        for dy, r in ((17, 22), (35, -22)):
            p.b('red', cx + s * 5.5 - 4.5, dy, 9, 6, -6.5, 2, s * r)
        p.b('ouro', cx - 5, 18, 10, 2.2, -3, 1.5, s * 4)
        p.b('ouro', cx - 5, 36, 10, 2.2, -3, 1.5, s * 4)
    tabuleta(p, 19.5, 11, 166, 32, True)
    for i in range(9):
        u = (i - 4) / 4
        p.b('ouro' if i % 2 else 'brass', 102.5 + u * 34 - 4.6, 7.6 - 3.8 * (1 - u * u), 9.2, 5.4, 6, 2, -u * 34 + (12 if i % 2 else -12))
    p.b('red', 98.5, 1.2, 8, 8, 8.2, 2.5, 45)
    p.b('ouro', 100.2, 2.9, 4.6, 4.6, 10.4, 1.5, 45)
    for i in range(7):
        u = (i - 3) / 3
        p.b('brass', 102.5 + u * 40 - 7.4, 42.2 + 2.8 * (1 - u * u), 14.8, 3.4, 5, 2, u * 9)


def botao_menu(k):
    p = Placa(k, 110, 28)
    for i in range(2):
        p.b('carvc', 4 + 2 * i, 3 + 11 * i, 101 - 3 * i, 10.6, 1, 5)
    p.moldura(2, 1.5, 106, 25, 3, 4, 4)
    p.b('carv', 7, 5.6, 48, 16.8, 5.4, 1.4)
    p.b('carv', 55, 5.6, 48, 16.8, 5.3, 1.4)
    p.cantos(1, 0.8, 108, 26.4, 7.4, 'iron', 11, 5)
    p.b('steel', 34, 1.2, 42, 1.5, 7.8, 1)


def _contador(k, w):
    p = Placa(k, w, 30)
    p.b('carvc', 14, 2.5, (w - 16) / 2, 25, 0, 4)
    p.b('carvc', 14 + (w - 16) / 2, 2.5, (w - 16) / 2, 25, 0.1, 4)
    p.b('ardo', 16, 5.5, (w - 21) / 2, 19, 3.4, 2)
    p.b('ardo', 16 + (w - 21) / 2, 5.5, (w - 21) / 2, 19, 3.3, 2)
    p.moldura(13, 2, w - 15, 26, 2.8, 4, 3, 'iron')
    p.canto(w - 1.5, 1.5, -1, 1, 6.6, 'brass', 8, 4)
    p.canto(w - 1.5, 28.5, -1, -1, 6.6, 'brass', 8, 4)
    # Encaixe redondo do ícone.
    for i in range(12):
        a = math.tau * i / 12
        p.b('brass' if i % 3 == 0 else 'iron', 15 + math.sin(a) * 12.2 - 3.6, 15 - math.cos(a) * 12.2 - 1.8, 7.2, 3.6, 6.6 + 0.1 * (i % 2), 3.2, -math.degrees(a))
    for r in (0, 45):
        p.b('ardoc', 5.4, 5.4, 19.2, 19.2, 4.6 + r / 90, 2, r)


def contador_ouro(k):
    _contador(k, 125)


def contador_carga(k):
    _contador(k, 115)


def halo(k):
    """Meia-lua de ardósia com aro de latão: o ícone do local fica sempre sobre fundo escuro."""
    p = Placa(k, 80, 46)
    n = 13
    for i in range(n):
        x = 6 + i * 68 / n
        u = (x + 34 / n - 40) / 34
        h = 40 * math.sqrt(max(0.02, 1 - u * u))
        p.b('ardo', x, 45 - h, 68 / n + 0.5, h, -2 - 0.08 * (i % 2), 3)
    for i in range(15):
        a = math.pi * (i / 14 - 0.5)
        m = 'ouro' if i in (0, 7, 14) else 'brass'
        p.b(m, 40 + math.sin(a) * 36.5 - 5, 44.5 - math.cos(a) * 41 - 1.9, 10, 3.8, 0.5 + 0.12 * (i % 2), 3.4, -math.degrees(a))
        if i % 2 == 0 and 0 < i < 14:
            p.prego(40 + math.sin(a) * 36.5, 44.5 - math.cos(a) * 41, 3.8, 'steel', 2)
    p.b('ouro', 36.4, 0.4, 7.2, 7.2, 4, 2.4, 45)
    p.b('red', 38, 2, 4, 4, 6.2, 1.6, 45)


def barra_superior(k):
    p = Placa(k, 960, 48)
    # Viga de carvalho com almofadas de ardósia, régua de latão e grampos de ferro a cada vão.
    p.tabua('carvc', 0, 0, 960, 7, 0, 6)
    p.tabua('ardo', 0, 7, 960, 30, -1, 3)
    p.tabua('carvc', 0, 36, 960, 9, 1, 7)
    p.tabua('carve', 0, 44, 960, 3, 0, 5)
    p.tabua('brass', 0, 36.4, 960, 2, 7, 2)
    for i in range(9):
        x = 4 + i * 119
        if 300 < x < 640:
            continue
        p.b('iron', x - 4, -1, 8, 48, 4, 4.4)
        p.b('iron', x - 7, 34.5, 14, 11.5, 7, 2.4)
        p.prego(x, 5, 8.2, 'brass', 3)
        p.prego(x, 40.2, 9.2, 'brass', 3.4)
    for s in (0, 1):
        x = 0 if s == 0 else 949
        p.b('iron', x, 0, 11, 47, 5, 4)
        for y in (5, 23, 41):
            p.prego(x + 5.5, y, 9, 'brass', 3.4)


def barra_inferior(k):
    p = Placa(k, 450, 46)
    p.tabua('carvc', 9, 3, 432, 7, 1, 6)
    p.tabua('ardo', 9, 9, 432, 29, -1, 3)
    p.tabua('carvc', 9, 37, 432, 7, 1, 6)
    p.tabua('brass', 9, 8.6, 432, 1.6, 6.4, 1.6)
    p.tabua('brass', 9, 36.8, 432, 1.6, 6.4, 1.6)
    for i in range(1, 6):
        x = 75 * i
        p.b('carvc', x - 2.4, 9, 4.8, 28, 2, 4)
        p.b('iron', x - 4.5, 2, 9, 8.5, 6.6, 2.4)
        p.b('iron', x - 4.5, 36, 9, 8.5, 6.6, 2.4)
        p.prego(x, 6, 8.8)
        p.prego(x, 40.4, 8.8)
    # Pontas em ferro forjado, em seta com argola.
    for s in (-1, 1):
        cx = 225 + s * 217
        p.b("iron", cx - 7, 1, 14, 44, 3, 5.3)
        for dy, r in ((-1, 32), (1, -32)):
            p.b('iron', cx + s * 3 - 6, 23 + dy * 11 - 9, 12, 18, 3.4, 4.9, s * r)
        p.b('steel', cx - 4.5, 18.5, 9, 9, 8, 2.4, 45)
        p.prego(cx, 23, 10.2, 'brass', 3.6)
        p.prego(cx - s * 1, 6, 8, 'brass', 3)
        p.prego(cx - s * 1, 40, 8, 'brass', 3)


def medalhao(k):
    p = Placa(k, 46, 46)
    for i in range(16):
        a = math.tau * i / 16
        p.b('brass', 23 + math.sin(a) * 19.6 - 4.7, 23 - math.cos(a) * 19.6 - 2.5, 9.4, 5, 0.1 * (i % 2), 4.4, -math.degrees(a))
        p.b('ouro' if i % 4 else 'iron', 23 + math.sin(a) * 17.4 - 3.7, 23 - math.cos(a) * 17.4 - 0.9, 7.4, 1.8, 4, 1.6, -math.degrees(a))
    for i in range(4):
        a = math.tau * (i / 4 + 0.125)
        p.b('steel', 23 + math.sin(a) * 19.8 - 2.6, 23 - math.cos(a) * 19.8 - 2.6, 5.2, 5.2, 4.6, 2.2, 45 - math.degrees(a))
    p.b('red', 20, 0.2, 6, 6, 5, 2.4, 45)


def faixa_titulo(k):
    p = Placa(k, 280, 46)
    # Pergaminho esticado entre dois rolos de madeira, com barra gasta e fita vermelha.
    p.b('perg', 14, 6.5, 252, 33, 0, 2)
    for i in range(18):
        x = 15 + i * 13.9
        p.b('pergs', x, 5.2 + 1.1 * ((i * 5) % 3), 12.6, 2.8, 1.2, 1.2)
        p.b('pergs', x + 1.5, 37.0 + 1.1 * ((i * 7) % 3), 12, 2.8, 1.2, 1.2)
    for s in (-1, 1):
        cx = 140 + s * 131
        p.b('carvc', cx - 6.5, 3, 13, 40, 1, 9)
        p.b('carvc', cx - 4, 4, 8, 38, 8, 3.4)
        for y in (2, 37.4):
            p.b('brass', cx - 7.6, y, 15.2, 6.6, 1, 12)
        p.b('ouro', cx - 3, -0.4, 6, 4, 4, 5)
        p.b('ouro', cx - 3, 42.4, 6, 4, 4, 5)
        p.b('pergs', cx - s * 12 - 4, 6.8, 8, 32.4, 1, 3.4)
        p.b('red', cx - s * 20 - 1.8, 5.4, 3.6, 35.2, 2, 1.4)


def botao_ajustes(k):
    p = Placa(k, 32, 32)
    p.b('ardo', 3, 3, 26, 26, 0, 3)
    p.moldura(1, 1, 30, 30, 4, 2, 4, 'carvc')
    p.cantos(0.4, 0.4, 31.2, 31.2, 5.6, 'iron', 9, 4.6)


def painel_missao(k):
    p = Placa(k, 170, 66)
    # Quadro de ardósia em moldura de carvalho, pendurado por pregos, com fita vermelha no canto.
    p.b('ardo', 4, 5, 162, 56, 0, 3)
    p.moldura(1.5, 2, 167, 62, 5, 2, 5, 'carvc')
    p.tabua('brass', 7, 6.6, 156, 1.3, 4.4, 1.4)
    p.tabua('brass', 7, 58.2, 156, 1.3, 4.4, 1.4)
    p.cantos(0.6, 1, 168.8, 64, 6.8, 'iron', 13, 6)
    p.b('red', 146, 0, 9, 17, 9, 2, 0)
    p.b('red', 145.4, 15, 4.8, 6, 9, 2, 16)
    p.b('red', 150.8, 15, 4.8, 6, 9, 2, -16)
    p.prego(150.5, 5, 11, 'ouro', 4)


def botao_acao(k):
    p = Placa(k, 58, 15)
    p.b('ardo', 3, 2, 52, 11, 0, 3)
    p.moldura(1.5, 0.8, 55, 13.4, 1.8, 2, 2.4, 'brass')
    for x in (0.4, 54.2):
        p.b('iron', x, 3.4, 3.4, 8.2, 3, 2.4)


def tecla(k):
    p = Placa(k, 15, 15)
    p.b('iron', 0.8, 1.4, 13.4, 13, 0, 3)
    p.b('steel', 0.8, 0.8, 13.4, 11.8, 2, 2)
    p.b('ardo', 2.4, 2.2, 10.2, 9, 3.4, 1.4)


def tecla_larga(k):
    p = Placa(k, 26, 15)
    p.b('iron', 0.8, 1.4, 24.4, 13, 0, 3)
    p.b('steel', 0.8, 0.8, 24.4, 11.8, 2, 2)
    p.b('ardo', 2.4, 2.2, 21.2, 9, 3.4, 1.4)


# ---------------------------------------------------------------- ícones (três quartos)
def _b(k, mat, x, y, z, w, h, d, rx=0, ry=0, rz=0):
    k.box(mat, 'root', (x, y, z), (w, h, d), (rx, ry, rz))


def ic_portao(k):
    b = lambda *a, **q: _b(k, *a, **q)
    for s in (-1, 1):
        b('plate', s * 6.6, 6.5, 0, 6.4, 15, 6.4)
        b('steel', s * 6.6, 0.2, 0, 7.4, 2.4, 7.4)
        b('steel', s * 6.6, 13.6, 0, 7.8, 1.8, 7.8)
        for dx in (-2.8, 0, 2.8):
            for dz in (-2.8, 2.8):
                b('plate', s * 6.6 + dx, 15.6, dz, 1.9, 2.6, 1.9)
        b('dark', s * 6.6, 9.4, 3.3, 1.1, 3.2, 0.6)
        b('red', s * 6.6, 5.4, 3.5, 2.8, 4.6, 0.4)
        b('ouro', s * 6.6, 6.0, 3.8, 1.3, 1.3, 0.3, rz=45)
    b('plate', 0, 10.4, 0, 7.4, 4.0, 4.6)
    for dx in (-2.2, 0, 2.2):
        b('plate', dx, 13.2, 1.4, 1.5, 1.8, 1.5)
    b('dark', 0, 4.4, -0.6, 7.0, 9.4, 2.4)
    for i in range(5):
        b('steel', (i - 2) * 1.35, 9.2, 2.6, 2.1, 1.7, 1.4, rz=-(i - 2) * 22)
    for i in range(4):
        b('iron', (i - 1.5) * 1.5, 5.4, 1.5, 0.55, 6.2, 0.55)
    for y in (3.6, 6.2):
        b('iron', 0, y, 1.6, 6.4, 0.55, 0.55)
    b('carvc', 0, -0.6, 4.2, 6.6, 0.8, 5.4)


def ic_ferreiro(k):
    b = lambda *a, **q: _b(k, *a, **q)
    b('wood', 0, 1.6, 0, 8.0, 4.4, 6.6)
    b('wood', 0, 1.6, 0, 7.0, 4.2, 5.8, ry=45)
    b('iron', 0, 3.0, 0, 8.6, 0.9, 7.2)
    b('iron', 0, 5.0, 0, 8.4, 1.8, 5.2)
    b('iron', 0, 7.0, 0, 4.6, 2.6, 3.6)
    b('steel', 0.6, 9.6, 0, 11.0, 3.0, 5.4)
    b('plate', 0.6, 11.0, 0, 11.2, 0.6, 5.6)
    for i, (x, t) in enumerate(((-6.0, 3.8), (-7.8, 2.8), (-9.2, 1.7))):
        b('steel', x, 9.9 + 0.25 * i, 0, 2.2, t * 0.68, t)
    b('glow', 2.2, 11.8, 0.6, 7.2, 0.9, 1.7, ry=14)
    b('glow', -1.9, 11.8, 1.6, 1.5, 0.9, 1.1, ry=14)
    b('wood', 1.0, 16.6, 0.2, 1.1, 10.0, 1.1, rz=38)
    b('leather', 3.2, 13.8, 0.2, 1.4, 3.0, 1.4, rz=38)
    b('plate', -2.6, 20.4, 0.2, 7.0, 3.2, 3.2, rz=38)
    b('iron', -4.8, 18.7, 0.2, 1.1, 3.7, 3.7, rz=38)
    b('iron', -0.3, 22.2, 0.2, 1.1, 3.7, 3.7, rz=38)


def ic_guildas(k):
    b = lambda *a, **q: _b(k, *a, **q)
    b('carvc', 0, 10.4, -0.9, 1.3, 18.4, 1.3)
    b('ouro', 0, 20.6, -0.9, 2.4, 2.4, 1.9, rz=45)
    b('carvc', 0, 18.2, 0, 17.4, 1.6, 1.6)
    for s in (-1, 1):
        b('ouro', s * 9.2, 18.2, 0, 1.8, 2.6, 2.4)
        b('ouro', s * 8.2, 12.0, 0.4, 0.9, 11.0, 0.9)
        b('red', s * 8.2, 5.6, 0.4, 1.7, 2.8, 1.5)
    for i in range(5):
        u = i - 2
        L = 16.4 - 2.0 * abs(u)
        b('red', u * 2.9, 17.4 - L / 2, 0.8 + 0.3 * (i % 2), 2.95, L, 0.7)
        b('ouro', u * 2.9, 17.6 - L, 0.95 + 0.3 * (i % 2), 2.95, 1.2, 0.8)
    # coroa das guildas: aro, três pontas e pedras
    b('ouro', 0, 8.2, 1.9, 9.4, 2.2, 1.2)
    b('brass', 0, 6.8, 2.0, 9.8, 0.9, 1.3)
    for x, h in ((-3.9, 4.2), (0, 5.4), (3.9, 4.2)):
        b('ouro', x, 9.0 + h / 2, 1.8, 1.9, h, 1.1)
        b('ouro', x, 9.6 + h, 1.8, 1.9, 1.9, 1.05, rz=45)
    for x in (-2.0, 2.0):
        b('ouro', x, 9.9, 1.75, 2.4, 2.4, 1.0, rz=45)
    b('gem', 0, 8.2, 2.7, 1.7, 1.7, 0.5, rz=45)


def ic_taverna(k):
    b = lambda *a, **q: _b(k, *a, **q)
    for i in range(10):
        a = math.tau * i / 10
        b('wood' if i % 2 else 'carvc', math.sin(a) * 4.4, 7, math.cos(a) * 4.4, 3.1, 13.4, 1.4, ry=math.degrees(a))
        for y in (2.4, 11.0):
            b('steel', math.sin(a) * 4.8, y, math.cos(a) * 4.8, 3.35, 1.7, 1.3, ry=math.degrees(a))
    b('carve', 0, 6.4, 0, 7.4, 12, 7.4, ry=20)
    # alça grossa em três peças
    b('carvc', 7.0, 11.0, 0, 4.4, 2.0, 2.2, rz=-8)
    b('carvc', 8.9, 7.4, 0, 2.0, 7.2, 2.3)
    b('carvc', 7.0, 3.8, 0, 4.4, 2.0, 2.2, rz=8)
    # espuma transbordando
    for x, y, z, t in ((0, 14.6, 0, 7.6), (-2.6, 16.0, 1.6, 4.2), (2.4, 16.2, 0.4, 4.6), (0.2, 17.6, -0.6, 4.0), (-3.0, 15.4, -2.0, 3.6), (2.6, 15.2, 2.6, 3.4)):
        b('white', x, y, z, t, 2.8, t, ry=20 + 14 * x)
    b('white', -2.6, 11.8, 4.7, 2.2, 5.0, 1.6)
    b('white', -0.4, 13.0, 5.1, 2.0, 2.8, 1.4)
    b('white', -2.6, 9.0, 4.9, 1.4, 1.8, 1.2)


def ic_mercado(k):
    """Barraca de feira: toldo listrado, balcão com caixotes de fruta, queijo e pão."""
    b = lambda *a, **q: _b(k, *a, **q)
    # balcão de tábuas com pano na frente
    for i in range(5):
        b('wood' if i % 2 else 'carvc', -6.4 + i * 3.2, 3.0, 3.0, 3.1, 5.6, 1.2)
    b('carvc', 0, 6.4, 1.2, 17.4, 1.3, 6.2)
    b('carve', 0, 3.0, -1.6, 15.6, 5.6, 1.2)
    for x in (-7.8, 7.8):
        b('wood', x, 7.6, 3.4, 1.3, 15.2, 1.3)
        b('wood', x, 8.4, -3.4, 1.3, 16.8, 1.3)
    b('carvc', 0, 14.6, 3.5, 17.2, 1.1, 1.0)
    # toldo inclinado em faixas, com a barra recortada
    for i in range(7):
        m = 'red' if i % 2 == 0 else 'linen'; x = -8.7 + i * 2.9
        b(m, x, 16.9 - 0.04 * (i % 2), 0.6, 2.9, 1.0, 10.8, rx=22)
        b(m, x, 13.5, 5.75 + 0.05 * (i % 2), 2.9, 2.6, 0.8)
        b(m, x, 11.9, 5.7 + 0.05 * (i % 2), 1.7, 1.1, 0.75)
    # caixote de maçãs, queijo, pães e abóbora em cima do balcão
    b('leather', -4.7, 7.9, 2.0, 5.2, 1.9, 4.2)
    for x, y, z in ((-6.2, 9.3, 3.0), (-4.6, 9.5, 3.2), (-3.1, 9.3, 3.0), (-5.4, 9.5, 1.3), (-3.8, 9.6, 1.4)):
        b('red', x, y, z, 1.7, 1.7, 1.7, ry=20 + 30 * x)
        b('green', x + 0.1, y + 1.0, z, 0.5, 0.6, 0.5)
    b('ouro', 0.6, 8.0, 2.4, 3.4, 1.9, 3.4, ry=18)
    b('ouro', 0.6, 8.0, 2.4, 3.3, 1.8, 3.3, ry=63)
    b('mustard', 5.0, 8.0, 2.2, 4.0, 1.8, 2.0, ry=14)
    b('mustard', 4.8, 9.4, 2.0, 3.6, 1.5, 1.9, ry=-12)


def ic_botanica(k):
    """Frasco bojudo de poção verde com rolha, folhas em volta e uma flor-do-sol encostada."""
    b = lambda *a, **q: _b(k, *a, **q)
    # bojo em camadas oitavadas: vidro escuro embaixo, poção no meio, vidro claro em cima
    for mat, y, raio, alt in (('folha', 0.9, 4.4, 1.6), ('mverde', 2.7, 6.2, 2.2), ('folhac', 5.4, 7.1, 3.6),
                              ('mverde', 8.3, 6.4, 2.4), ('plate', 10.2, 4.8, 1.7), ('plate', 11.6, 2.7, 1.8)):
        lado = raio * 2 * math.tan(math.pi / 8)
        for i in range(4):
            b(mat, 0, y, 0, raio * 2, alt - 0.02 * i, lado, ry=45 * i)
    # gargalo, aro de latão e rolha
    for i in range(2):
        b('plate', 0, 13.8, 0, 3.4, 3.4, 3.4, ry=45 * i)
        b('brass', 0, 12.7, 0, 4.2, 1.1, 4.2, ry=45 * i)
        b('plate', 0, 15.6, 0, 4.4, 1.0, 4.4, ry=45 * i)
        b('wood', 0, 17.2, 0, 2.9, 2.6, 2.9, ry=45 * i)
    # brilho no vidro e bolhas
    b('white', -3.6, 6.6, 6.2, 1.2, 3.4, 0.8, ry=-30)
    b('white', -3.2, 9.2, 5.6, 1.1, 1.0, 0.7, ry=-30)
    # ramo de folhas largas saindo de trás, dos dois lados
    for s, y, comp, incl, z in ((-1, 7.4, 8.6, 58, -2.4), (1, 7.4, 8.6, -58, -2.4), (-1, 10.6, 10.0, 26, -3.4), (1, 10.6, 10.0, -26, -3.4)):
        r = math.radians(incl); x0 = s * 3.6
        for n, (u, larg) in enumerate(((0.12, 2.6), (0.34, 4.6), (0.56, 5.2), (0.78, 3.8), (0.96, 1.9))):
            b('green' if n % 2 else 'folha', x0 - math.sin(r) * comp * u, y + math.cos(r) * comp * u, z - 0.04 * n, larg, comp * 0.24, 1.0, rz=incl)
        b('folhac', x0 - math.sin(r) * comp * 0.5, y + math.cos(r) * comp * 0.5, z + 0.5, 0.8, comp * 0.92, 0.6, rz=incl)
    # flor-do-sol na frente, embaixo à direita
    fx, fy, fz = 5.2, 3.4, 7.4
    for i in range(8):
        a = math.tau * i / 8
        m = 'ouro' if i % 2 else 'mustard'
        b(m, fx - math.sin(a) * 3.0, fy + math.cos(a) * 3.0, fz - 0.25 * (i % 2), 2.2, 3.2, 0.9, rz=math.degrees(a))
    for i in range(2):
        b('carvc', fx, fy, fz + 0.5, 3.0, 3.0, 1.4, rz=45 * i)
    b('leather', fx, fy, fz + 1.1, 1.6, 1.6, 1.0)


def ic_arsenal(k):
    b = lambda *a, **q: _b(k, *a, **q)
    for s in (-1, 1):
        r = s * 42
        b('steel', s * -1.0, 10.8, -1.4 - 0.4 * s, 2.5, 28.0, 0.8, rz=r)
        b('plate', s * -1.0, 10.8, -1.1 - 0.4 * s, 0.8, 27.6, 0.8, rz=r)
        c, q = math.cos(math.radians(r)), math.sin(math.radians(r))
        px = lambda u: (s * -1.0 - q * u, 10.8 + c * u)
        x, y = px(14.2); b('steel', x, y, -1.4 - 0.4 * s, 1.75, 1.75, 0.7, rz=r + 45)
        x, y = px(-12.4); b('ouro', x, y, -1.3 - 0.4 * s, 6.0, 1.3, 1.5, rz=r)
        x, y = px(-14.6); b('leather', x, y, -1.3 - 0.4 * s, 1.2, 3.2, 1.2, rz=r)
        x, y = px(-16.8); b('ouro', x, y, -1.3 - 0.4 * s, 1.9, 1.7, 1.9, rz=r)
    for i in range(5):
        u = i - 2
        h = 14.4 - 2.2 * abs(u) * abs(u) * 0.55
        b('red' if i % 2 == 0 else 'navy', u * 2.5, 16.4 - h / 2, 1.4 - 0.4 * abs(u), 2.5, h, 1.6)
    for u, y, L, r in ((-6.6, 12.2, 9.0, 0), (6.6, 12.2, 9.0, 0), (-5.0, 5.2, 7.4, 36), (5.0, 5.2, 7.4, -36), (-1.9, 1.8, 5.0, 58), (1.9, 1.8, 5.0, -58)):
        b('steel', u, y, 1.4 - 0.05 * abs(u), 1.4, L, 2.2, rz=r)
    b('steel', 0, 17.0, 1.2, 14.4, 1.4, 2.2)
    b('ouro', 0, 9.8, 2.8, 4.2, 4.2, 1.2, rz=45)
    b('plate', 0, 9.8, 3.6, 2.2, 2.2, 1.0, rz=45)
    for s in (-1, 1):
        b('ouro', s * 5.6, 15.4, 2.5, 1.1, 1.1, 0.7)


def ic_quadro(k):
    b = lambda *a, **q: _b(k, *a, **q)
    for i in range(3):
        b('perg', (i - 1) * 5.4, 8.4, 0.5 * (i % 2), 5.5, 13.4, 0.8, ry=(-7, 0, 7)[i])
    for y in (1.4, 15.4):
        b('perg', 0, y, 0.8, 17.4, 2.2, 2.2)
        b('pergs', 0, y, 0.8, 17.0, 2.0, 2.0, rx=45)
        for s in (-1, 1):
            b('ouro', s * 9.4, y, 0.8, 1.6, 1.6, 1.6)
            b('carvc', s * 8.7, y, 0.8, 0.8, 2.7, 2.7)
    # rota pontilhada, montanhas, rio e alfinete
    for x, y in ((-5.8, 4.6), (-4.0, 5.8), (-2.2, 5.4), (-0.6, 6.8), (1.2, 8.0), (2.8, 9.2)):
        b('red', x, y, 1.3, 1.1, 0.7, 0.4, rz=24)
    for x, y, t in ((-5.0, 11.2, 2.4), (-3.0, 11.8, 3.0), (-1.2, 11.0, 2.0)):
        b('pergs', x, y, 1.0, t, t, 0.5, rz=45)
    b('ardoc', 5.4, 5.0, 1.1, 1.0, 5.4, 0.4, rz=-24)
    b('ardoc', 6.4, 8.6, 1.1, 1.0, 3.4, 0.4, rz=12)
    b('steel', 4.0, 11.2, 2.4, 0.7, 4.0, 0.7)
    b('rubi', 4.0, 15.0, 2.8, 4.4, 4.4, 3.2)
    b('rubi', 4.0, 15.0, 2.8, 3.6, 3.6, 3.4, rz=45)
    b('rubi', 4.0, 12.4, 2.7, 2.2, 2.2, 1.8, rz=45)
    b('white', 4.0, 15.2, 4.6, 1.7, 1.7, 0.5)


def ic_inventario(k):
    b = lambda *a, **q: _b(k, *a, **q)
    b('leather', 0, 6.6, 0, 11.6, 11.4, 6.6)
    b('leather', 0, 13.0, -0.2, 10.4, 2.6, 6.2)
    b('carve', 0, 10.8, 3.5, 10.8, 5.0, 0.9, rx=4)
    b('carve', 0, 13.2, 1.6, 11.0, 1.4, 4.4, rx=24)
    for s in (-1, 1):
        b('carvc', s * 3.2, 7.4, 3.9, 1.5, 9.4, 0.8)
        b('ouro', s * 3.2, 6.6, 4.4, 2.3, 2.1, 0.6)
        b('leather', s * 6.8, 4.6, 0.4, 2.8, 6.2, 4.6)
        b('carve', s * 7.0, 7.4, 0.5, 3.0, 1.4, 4.9)
        b('ouro', s * 7.0, 6.0, 3.0, 1.0, 1.0, 0.4)
    b('leather', 0, 3.4, 4.2, 6.6, 4.2, 1.8)
    b('carve', 0, 5.2, 4.4, 6.9, 1.2, 1.9)
    b('ouro', 0, 4.2, 5.4, 1.4, 1.5, 0.4)
    b('red', 0, 16.0, -0.4, 13.8, 3.6, 3.6)
    b('red', 0, 16.0, -0.4, 13.6, 3.4, 3.4, rx=45)
    for s in (-1, 1):
        b('carvc', s * 3.6, 16.0, -0.4, 1.1, 4.3, 4.3)
        b('mustard', s * 7.0, 16.0, -0.4, 0.5, 2.0, 2.0, rx=45)


def _elmo(k, y0=0.0):
    b = lambda m, x, y, z, w, h, d, **q: _b(k, m, x, y + y0, z, w, h, d, **q)
    b('steel', 0, 8.6, 0, 11.0, 6.4, 11.0)
    b('steel', 0, 12.4, -0.1, 8.8, 2.0, 9.0)
    b('steel', 0, 13.8, -0.2, 5.4, 1.4, 5.6)
    b('ouro', 0, 6.2, 0.1, 11.8, 1.7, 11.8)
    b('iron', 0, 10.6, 0, 1.8, 6.6, 11.8)
    b('iron', 0, 10.6, 0, 11.8, 6.0, 1.8)
    b('dark', 0, 3.4, 3.6, 8.6, 4.8, 3.0)
    b('ouro', 0, 3.4, 5.7, 1.7, 5.4, 1.0)
    for s in (-1, 1):
        b('olho', s * 2.3, 4.3, 5.3, 1.9, 1.0, 0.5, rz=s * 12)
        b('steel', s * 5.0, 2.4, 2.0, 1.4, 6.6, 6.6, rz=s * -4)
        b('steel', s * 3.7, 0.6, 5.2, 2.8, 3.2, 1.4, ry=s * 24)
        b('ouro', s * 6.0, 8.4, 0, 1.4, 3.4, 3.4)
        for x, y, t, L, r in ((7.6, 8.8, 2.6, 3.6, -76), (10.2, 10.4, 2.1, 3.8, -42), (11.6, 13.6, 1.5, 3.8, -8), (11.2, 16.6, 0.9, 3.0, 14)):
            b('osso', s * x, y, 0, t, L, t, rz=s * r)
    b('steel', 0, 3.0, -4.9, 10.0, 6.0, 1.2, rx=10)


def ic_personagem(k):
    _elmo(k)


def ic_mapa(k):
    b = lambda *a, **q: _b(k, *a, **q)
    for i in range(4):
        x = (i - 1.5) * 4.5
        r = 24 * (-1) ** i
        z = 0
        b('perg', x, 7.4, z, 4.9, 14.0 - 0.5 * (i % 2), 0.7, ry=r)
        b('pergs', x, 14.0, z + 0.1, 4.8, 0.7, 0.9, ry=r)
        b('pergs', x, 0.9, z + 0.1, 4.8, 0.7, 0.9, ry=r)
        b('moss' if i % 2 else 'ardoc', x, 9.8 - i, z + 0.5, 3.0, 3.2, 0.5, ry=r, rz=12 * i)
    for i, (x, y) in enumerate(((-6.6, 4.0), (-4.6, 5.6), (-2.6, 5.0), (-0.6, 6.8), (1.6, 6.2))):
        b('red', x, y, 1.0 + 0.4 * (i % 2), 1.2, 0.8, 0.5, ry=24 * (-1) ** (i // 2), rz=20)
    for r in (45, -45):
        b('rubi', 5.2, 8.4, 1.6, 1.4, 5.8, 0.8, rz=r)
    # bússola apoiada
    for i in range(8):
        a = math.tau * i / 8
        b('ouro', 7.6 + math.sin(a) * 2.6, 1.6 + math.cos(a) * 2.6, 3.0, 2.4, 1.3, 1.6, rz=-math.degrees(a))
    b('white', 7.6, 1.6, 2.9, 3.8, 3.8, 1.0)
    b('rubi', 7.9, 2.3, 3.7, 0.8, 2.2, 0.4, rz=-28)


def ic_missoes(k):
    b = lambda *a, **q: _b(k, *a, **q)
    b('perg', 0, 8.0, 0, 10.6, 14.6, 0.8)
    b('perg', 0, 15.6, 0.7, 12.4, 2.6, 2.6)
    b('pergs', 0, 15.6, 0.7, 12.2, 2.4, 2.4, rx=45)
    b('perg', 0, 0.8, 0.9, 12.4, 2.8, 2.8)
    b('pergs', 0, 0.8, 0.9, 12.2, 2.6, 2.6, rx=45)
    for i, L in enumerate((7.6, 6.2, 7.2, 4.6)):
        b('carve', -4.0 + L / 2, 12.4 - 2.0 * i, 0.6, L, 0.75, 0.3)
    b('ouro', 0, 14.0, 0.6, 8.4, 0.5, 0.3)
    b('rubi', 2.6, 4.0, 1.0, 4.0, 4.0, 1.2)
    b('rubi', 2.6, 4.0, 1.0, 3.6, 3.6, 1.3, rz=45)
    b('red', 2.6, 4.0, 1.9, 1.9, 1.9, 0.5, rz=45)
    for d in (-1, 1):
        b('red', 2.6 + d * 0.9, 1.0, 1.9, 1.3, 3.8, 0.4, rz=d * 10)
    # pena de escrever
    for i in range(6):
        w = (0.8, 2.0, 3.0, 3.2, 2.6, 1.4)[i]
        b('pena', 5.4 + 1.0 * i, 8.0 + 2.1 * i, 2.4, w, 2.7, 0.5, rz=-26)
    b('carve', 4.4, 5.6, 2.4, 0.6, 4.2, 0.5, rz=-26)


def ic_guilda(k):
    b = lambda *a, **q: _b(k, *a, **q)
    for i in range(6):
        u = i - 2.5
        h = 16.2 - 0.95 * u * u
        b('navy' if (i < 3) else 'red', u * 2.2, 17.4 - h / 2, 0.5 - 0.35 * abs(u), 2.25, h, 1.8)
    for x, y, L, r in ((-6.8, 12.6, 9.6, 0), (6.8, 12.6, 9.6, 0), (-5.3, 5.4, 6.8, 30), (5.3, 5.4, 6.8, -30), (-2.0, 1.6, 5.6, 56), (2.0, 1.6, 5.6, -56)):
        b('ouro', x, y, 0.6, 1.5, L, 2.3, rz=r)
    b('ouro', 0, 17.9, 0.6, 15.0, 1.5, 2.3)
    # flor-de-lis em relevo
    b('ouro', 0, 10.6, 2.0, 2.0, 8.6, 1.2)
    b('ouro', 0, 13.8, 2.0, 2.3, 2.3, 1.3, rz=45)
    for s in (-1, 1):
        b('ouro', s * 2.4, 11.4, 2.0, 1.5, 4.8, 1.1, rz=s * -26)
        b('ouro', s * 3.7, 12.4, 2.0, 1.8, 1.7, 1.1, rz=s * 20)
        b('ouro', s * 1.5, 6.9, 2.0, 1.2, 2.8, 1.1, rz=s * 30)
    b('brass', 0, 8.8, 2.3, 5.6, 1.2, 1.2)
    for dx, h in ((-5.0, 2.6), (-2.5, 3.2), (0, 4.0), (2.5, 3.2), (5.0, 2.6)):
        b('ouro', dx, 19.0 + h / 2, 0.6, 1.4, h, 1.6)
        b('rubi' if dx == 0 else 'gem', dx, 19.4 + h, 0.6, 1.2, 1.2, 1.2, rz=45)


def ic_sair(k):
    b = lambda *a, **q: _b(k, *a, **q)
    for s in (-1, 1):
        for i in range(4):
            b('plate' if (i + (s > 0)) % 2 else 'steel', s * 5.8, 1.9 + 3.6 * i, 0, 3.0, 3.5, 3.8)
    for i in range(5):
        u = i - 2
        b('plate' if i % 2 else 'steel', u * 2.5, 16.6 - 0.55 * u * u, 0, 3.0, 3.4, 3.8, rz=-u * 20)
    b('glow', 0, 7.4, -0.9, 8.8, 15.0, 0.6)
    b('plate', 0, -0.4, 1.6, 14.6, 1.2, 6.0)
    # porta entreaberta para fora
    for i in range(3):
        b('wood' if i % 2 else 'carvc', -3.4 - 0.75 * i + 0.4, 7.2, 1.2 + 2.0 * i, 2.5, 13.6 - 0.8 * i, 1.1, ry=70)
    for y in (3.4, 11.0):
        b('iron', -3.9, y, 3.6, 6.6, 1.2, 1.4, ry=70)
    b('ouro', -4.0, 7.0, 6.0, 1.3, 1.3, 1.3)
    # seta de saída em ouro
    b('ouro', 5.4, 7.0, 4.4, 7.6, 2.2, 1.4)
    for d in (-1, 1):
        b('ouro', 9.6, 7.0 + d * 1.7, 4.4, 5.6, 2.2, 1.4, rz=d * -42)


def ic_menu(k):
    b = lambda *a, **q: _b(k, *a, **q)
    b('red', 0, 6, 0, 10.4, 13.0, 3.8)
    b('perg', 0.7, 6, 0, 10.0, 11.6, 2.8)
    b('red', 0, 6, 1.7, 10.6, 13.2, 0.8)
    b('leather', -5.0, 6, 0, 1.6, 13.4, 4.4)
    for sy in (-1, 1):
        b('ouro', 4.2, 6 + sy * 5.4, 2.0, 2.6, 2.6, 0.9)
        b('ouro', -5.0, 6 + sy * 3.6, 0, 1.9, 1.2, 4.7)
    b('ouro', -0.2, 6, 2.2, 4.4, 4.4, 0.7, rz=45)
    b('red', -0.2, 6, 2.6, 2.2, 2.2, 0.5, rz=45)


def ic_ouro(k):
    b = lambda *a, **q: _b(k, *a, **q)
    for i in range(12):
        a = math.tau * i / 12
        b('ouro', math.sin(a) * 5.2, 6 + math.cos(a) * 5.2, 0, 3.3, 2.4, 1.9, rz=-math.degrees(a))
    for r in (0, 45):
        b('brass', 0, 6, -0.1, 8.6, 8.6, 1.2, rz=r)
    b('ouro', 0, 6, 0.8, 2.0, 6.0, 0.8)
    b('ouro', 0, 8.6, 0.8, 4.4, 1.6, 0.8)
    b('ouro', 0, 3.4, 0.8, 4.4, 1.6, 0.8)


def ic_carga(k):
    b = lambda *a, **q: _b(k, *a, **q)
    b('leather', 0, 3.8, 0, 11.4, 8.0, 8.0)
    b('leather', 0, 3.4, 0, 9.8, 7.0, 9.8, ry=45)
    b('leather', 0, 8.6, 0, 8.6, 2.6, 6.4)
    b('mustard', 0, 10.4, 0, 6.0, 1.4, 5.0)
    b('leather', 0, 12.4, 0, 7.6, 2.8, 5.6)
    b('leather', 1.2, 14.0, 0, 4.0, 1.6, 4.0, rz=12)
    b('mustard', 2.4, 8.2, 3.4, 0.9, 3.6, 0.8, rz=14)
    b('linen', -2.0, 3.8, 5.0, 4.0, 4.0, 0.5, rz=8)


def ic_ajustes(k):
    b = lambda *a, **q: _b(k, *a, **q)
    for i in range(8):
        a = math.tau * i / 8
        b('plate', math.sin(a) * 5.7, 6 + math.cos(a) * 5.7, 0, 3.0, 3.0, 2.8, rz=-math.degrees(a))
        b('steel', math.sin(a + 0.39) * 3.7, 6 + math.cos(a + 0.39) * 3.7, 0, 3.6, 2.6, 2.2, rz=-math.degrees(a + 0.39))
    for r in (0, 45):
        b('ouro', 0, 6, 0.4, 4.2, 4.2, 2.4, rz=r)
    b('dark', 0, 6, 1.5, 1.9, 1.9, 0.6)


def ic_missao(k):
    b = lambda *a, **q: _b(k, *a, **q)
    b('ouro', 0, 9.6, 0, 4.4, 5.4, 3.2)
    b('ouro', 0, 5.6, 0, 3.2, 4.4, 2.8)
    b('ouro', 0, 12.6, 0, 5.2, 1.6, 3.6)
    b('ouro', 0, 0.8, 0, 3.8, 3.4, 3.2)
    b('rubi', 0, 9.6, 1.7, 1.9, 4.0, 0.5)


PLACAS = dict(PlacaLocal=(placa_local, 170, 37), PlacaLocalDestaque=(placa_destaque, 205, 52), BotaoMenu=(botao_menu, 110, 28),
              ContadorOuro=(contador_ouro, 125, 30), ContadorCarga=(contador_carga, 115, 30), HaloIcone=(halo, 80, 46),
              BarraSuperior=(barra_superior, 960, 48), BarraInferior=(barra_inferior, 450, 46), MedalhaoRetrato=(medalhao, 46, 46),
              FaixaTitulo=(faixa_titulo, 280, 46), BotaoAjustes=(botao_ajustes, 32, 32), PainelMissao=(painel_missao, 170, 66),
              BotaoAcao=(botao_acao, 58, 15), EtiquetaTecla=(tecla, 15, 15), EtiquetaTeclaLarga=(tecla_larga, 26, 15))
ICONES = dict(Portao=ic_portao, Ferreiro=ic_ferreiro, Guildas=ic_guildas, Taverna=ic_taverna, Mercado=ic_mercado, Botanica=ic_botanica, Arsenal=ic_arsenal, QuadroRotas=ic_quadro,
              Inventario=ic_inventario, Personagem=ic_personagem, Mapa=ic_mapa, Missoes=ic_missoes, Guilda=ic_guilda, Sair=ic_sair,
              Menu=ic_menu, Ouro=ic_ouro, Carga=ic_carga, Ajustes=ic_ajustes, MissaoAtiva=ic_missao)


def build(asset: str):
    k = Kit(asset)
    nome = asset.replace('prop_ui_', '')[:-3]
    for n, f in ICONES.items():
        if 'icone_' + n.lower() == nome:
            f(k)
            return k.b
    for n, (f, _, _) in PLACAS.items():
        if n.lower() == nome:
            f(k)
            return k.b
    raise KeyError(asset)
