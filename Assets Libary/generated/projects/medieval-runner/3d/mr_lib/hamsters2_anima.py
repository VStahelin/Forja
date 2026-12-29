"""Ciclos dos hamsters v2. Todo clipe começa e termina na pose de descanso e serve em laço.

De pé, todos: Idle, Walk, Look (estica e espia), Cheer (comemora), Scare (susto), Sleep (cochila).
De pé, sem ofício: também Eat, Dig e Groom (limpa o focinho).
De pé, com ofício: também Work, o gesto da profissão.
De quatro: Idle, Look, Walk, Cheer, Scare, Sleep.

Idle, Eat, Dig, Cheer dos armados e os passos vêm de hamsters_anima.py. Aqui o braço é guiado pela mão: diga para onde
ela vai e em que giro fica o item, e `Pose.mao` acha o ombro e o punho. Todas as juntas têm trilha em todos os clipes,
para um clipe nunca deixar resto de pose no outro.
"""
from math import cos, pi, sin, tau

import numpy as np

from mr_lib.hamsters import ESCALA as E
from mr_lib.hamsters_anima import _janela as J, _s as S, de_quatro, em_pe, trote
from mr_lib.hamsters2 import ESCALAS

SEM_ITEM = ('dourado', 'branco', 'siames', 'gordinho', 'filhote')
PISCA = 2.55     # avanço da pálpebra fechada, em cotas da cabeça
LADOS = (('L', 1), ('R', -1))


# ---- giros ---------------------------------------------------------------------------------------

def _mat(g):
    """Euler em graus, na ordem do Blockbench: X, depois Y, depois Z."""
    x, y, z = np.radians(g)
    cx, sx, cy, sy, cz, sz = cos(x), sin(x), cos(y), sin(y), cos(z), sin(z)
    return (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
            @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))


def _euler(m):
    y = np.arcsin(np.clip(-m[2, 0], -1, 1))
    return tuple(float(v) for v in np.degrees([np.arctan2(m[2, 1], m[2, 2]), y, np.arctan2(m[1, 0], m[0, 0])]))


def _entre(a, b):
    """Menor giro que leva a direção a para b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v, c = np.cross(a, b), float(a @ b)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def mistura(x, *quadros):
    """Valor suave entre quadros (instante, tupla)."""
    if x <= quadros[0][0]:
        return np.array(quadros[0][1], float)
    for (a, va), (b, vb) in zip(quadros, quadros[1:]):
        if x <= b:
            return np.array(va, float) + (np.array(vb, float) - np.array(va, float)) * S(a, b, x)
    return np.array(quadros[-1][1], float)


class Pose:
    """Pose de um instante: junta -> giro e posição. O que não for dito fica em descanso."""

    def __init__(self, ed, e):
        self.ed, self.e, self.g, self.p = ed, e, {}, {}

    def gira(self, junta, x=0, y=0, z=0):
        self.g[junta] = (float(x), float(y), float(z))

    def move(self, junta, x=0, y=0, z=0):
        self.p[junta] = tuple(float(v) * self.e for v in (x, y, z))

    def mao(self, lado, desvio, item=(0, 0, 0), estica=0):
        """Leva a mão ao descanso + `desvio` (cotas da receita, no espaço do corpo), com o item no giro `item`.
        `estica` afasta a mão do ombro nessa medida."""
        o, m = (np.array(self.ed.rest_point(j + lado)) / self.e for j in ('Shoulder_', 'Wrist_'))
        r = _entre(m - o, m + np.array(desvio, float) - o)
        self.g['Shoulder_' + lado] = _euler(r)
        self.g['Wrist_' + lado] = _euler(r.T @ _mat(item))
        if estica:
            self.move('Wrist_' + lado, *((m - o) / np.linalg.norm(m - o) * estica))

    def olhos(self, fecha):
        for l, _ in LADOS:
            self.move('Lid_' + l, z=PISCA * fecha)

    def orelhas(self, x, abre=0):
        for l, s in LADOS:
            self.gira('Ear_' + l, x, 0, s * -abre)


def faz(ed, e, nome, D, funcao):
    N = max(12, round(D * 30))
    c = ed.animation(nome, duration=D, loop=True)
    juntas = set()
    poses = []
    for f in range(N + 1):
        q = Pose(ed, e)
        funcao(q, f / N)
        poses.append(q)
        juntas |= {(j, 'rotation') for j in q.g} | {(j, 'position') for j in q.p}
    for f, q in enumerate(poses):
        for j, canal in sorted(juntas):
            c.group(j).key(min(D, D * f / N), **{canal: (q.g if canal == 'rotation' else q.p).get(j, (0.0, 0.0, 0.0))})
    return c


# ---- todos, de pé --------------------------------------------------------------------------------

def bamboleio(ed):
    """Walk em pé: passinho curto, gingando de um lado para o outro."""
    D, N = 0.44, 19
    c = ed.animation('Walk', duration=D, loop=True)
    for f in range(N + 1):
        x, t = f / N, D * f / N
        c.group('Pelvis').key(t, position=(0, 0.5 * E * abs(sin(tau * x)), 0))
        c.group('Pelvis').key(t, rotation=(3, 5 * sin(tau * x), 6 * sin(tau * x)))
        c.group('Head').key(t, rotation=(-3 - 2 * sin(tau * 2 * x), -4 * sin(tau * x), -5 * sin(tau * x)))
        for l, s in LADOS:
            c.group('Ankle_' + l).key(t, rotation=(20 * s * cos(tau * x), 0, 0))
            c.group('Ankle_' + l).key(t, position=(0, 0.7 * E * max(0.0, -s * sin(tau * x)), 0.9 * E * s * cos(tau * x)))
            c.group('Shoulder_' + l).key(t, rotation=(5 * s * sin(tau * x), 0, 0))
            c.group('Ear_' + l).key(t, rotation=(-7 * abs(sin(tau * x - 0.5)), 0, 0))


def espia(q, x):
    """Look: estica o corpo, empina o focinho e olha para os dois lados."""
    alto = J(x, 0.12, 0.84, 0.1)
    lado = mistura(x, (0.18, (0,)), (0.3, (1,)), (0.46, (1,)), (0.58, (-1,)), (0.76, (-1,)), (0.88, (0,)))[0]
    q.move('Body', y=0.55 * alto)
    q.gira('Body', -7 * alto, 8 * lado, 0)
    q.gira('Head', -7 * alto + 2.5 * alto * sin(tau * 14 * x), 30 * lado, -5 * lado)
    q.orelhas(8 * alto, 6 * alto)
    q.olhos(J(x, 0.51, 0.53, 0.012))


def pulinho(q, x):
    """Cheer de mãos vazias: dois pulos de alegria com as patas para cima."""
    vai = J(x, 0.16, 0.8, 0.1)
    p = abs(sin(tau * 1.5 * (x - 0.2) / 0.6)) if 0.2 < x < 0.8 else 0.0
    agacha = J(x, 0.08, 0.15, 0.06) + J(x, 0.84, 0.87, 0.05)
    q.move('Pelvis', y=2.4 * p)
    q.gira('Pelvis', 0, 0, 5 * vai * sin(tau * 1.67 * (x - 0.2)))
    q.move('Body', y=-0.5 * agacha)
    q.gira('Body', 8 * agacha - 6 * vai)
    q.gira('Head', 4 * agacha - 9 * vai)
    for l, s in LADOS:
        q.mao(l, (s * 4.6 * vai, (3.6 + 1.1 * p) * vai, -2.4 * vai))
        q.gira('Ankle_' + l, 26 * p)
    q.orelhas(-14 * p, 8 * vai)
    q.olhos(J(x, 0.3, 0.7, 0.03))


def susto(q, x):
    """Scare: salta para trás, encolhe tremendo e volta devagar."""
    salto = sin(pi * (x - 0.06) / 0.16) if 0.06 < x < 0.22 else 0.0
    medo = J(x, 0.1, 0.7, 0.05)
    treme = medo * (x > 0.2) * sin(tau * 26 * x)
    q.move('Pelvis', 0.12 * treme, 2.6 * salto, -1.2 * medo)
    q.gira('Pelvis', -7 * salto)
    q.gira('Body', -9 * medo, 1.6 * treme, 0)
    q.gira('Head', 7 * medo, -1.8 * treme, 2 * treme)
    for l, s in LADOS:
        q.mao(l, (0, 1.1 * medo + 0.8 * salto, -0.5 * medo))
        q.gira('Ankle_' + l, -24 * salto)
    q.orelhas(-34 * medo, 10 * medo)
    q.olhos(J(x, 0.28, 0.5, 0.03))


def cochilo(q, x):
    """Sleep: pesca de sono, a cabeça cai devagar, dá um pulinho e cai de novo. Olho fechado do começo ao fim."""
    resp = sin(tau * 2 * x)
    cai = S(0.3, 0.62, x) * (1 - S(0.64, 0.69, x))
    q.gira('Body', 9 + 1.8 * resp + 4 * cai)
    q.move('Body', y=-0.3)
    q.gira('Head', 8 - 1.2 * resp + 11 * cai, 0, 7 - 4 * cai)
    for l, s in LADOS:
        q.mao(l, (0, -0.7 - 0.12 * resp, -0.4), (-9 - 1.8 * resp - 4 * cai, 0, 0))
    q.orelhas(-13 - 3 * resp, -5)
    q.olhos(1)


def limpa(q, x):
    """Groom: esfrega o focinho com as duas patas e puxa uma orelha de cada vez."""
    vai = J(x, 0.08, 0.9, 0.06)
    cara = J(x, 0.1, 0.4, 0.05) + J(x, 0.8, 0.88, 0.04)
    a = tau * 11 * x
    q.gira('Body', 5 * vai)
    puxa = {'L': J(x, 0.46, 0.58, 0.04), 'R': J(x, 0.65, 0.76, 0.04)}
    q.gira('Head', 9 * cara + 2.2 * cara * sin(a), 0, 15 * (puxa['R'] - puxa['L']))
    for l, s in LADOS:
        f, r = puxa[l], sin(tau * 14 * x)
        q.mao(l, (s * (0.35 * cara + 3.6 * f), (2.3 + 0.75 * sin(a + (0.6 if s < 0 else 0))) * cara + (5.0 + 0.9 * r) * f, 0.4 * cara + 0.2 * f))
        q.gira('Ear_' + l, (22 + 12 * r) * f, 0, -s * 12 * f)
    q.olhos(max(cara, 0.0))


# ---- ofícios -------------------------------------------------------------------------------------

def forja_martelo(q, x):
    """Ferreiro: duas marteladas com o corpo todo, a segunda mais forte."""
    m = [mistura(x, (a, (0,)), (a + 0.2, (1,)), (a + 0.25, (1,)), (a + 0.31, (2,)), (a + 0.36, (2,)), (a + 0.44, (0,)))[0] for a in (0.02, 0.5)]
    sobe = sum(min(v, 1) if v <= 1 else 2 - v for v in m)
    bate = sum(max(0, v - 1) for v in m)
    quica = sum(J(x, a + 0.31, a + 0.32, 0.03) for a in (0.02, 0.5))
    q.gira('Body', -10 * sobe + 20 * bate, 10 * sobe - 9 * bate, 0)
    q.gira('Head', -4 * sobe - 8 * bate + 3 * quica, -8 * sobe + 6 * bate, 0)
    q.move('Pelvis', y=0.5 * sobe - 0.15 * bate)
    q.mao('R', (-1.6 * sobe + 1.4 * bate, 5.6 * sobe + 1.6 * bate, -1.6 * sobe + 1.4 * bate), (-34 * sobe + 56 * bate, 0, 0))
    q.mao('L', (-0.6 * bate, 1.4 * sobe + 0.4 * bate, 0.4 * sobe))
    q.orelhas(-16 * quica - 5 * sobe)
    q.olhos(quica)


def assa(q, x):
    """Padeiro: cheira o pão de olho fechado e dá duas batidinhas nele com o rolo."""
    cheira = J(x, 0.1, 0.4, 0.08)
    junto = J(x, 0.54, 0.88, 0.07)
    tapa = J(x, 0.64, 0.66, 0.045) + J(x, 0.78, 0.8, 0.045)
    q.gira('Body', 4 * cheira + 3 * junto + 3 * tapa, 7 * cheira - 4 * junto)
    q.gira('Head', 8 * cheira + 2 * cheira * sin(tau * 16 * x) + 7 * junto, 20 * cheira + 10 * junto, 4 * cheira)
    q.mao('L', (-2.6 * cheira - 2.6 * junto, 2.0 * cheira + 0.3 * junto - 0.5 * tapa, 0.9 * cheira + 1.0 * junto), (-12 * cheira, 0, 0))
    q.mao('R', (2.6 * junto, (3.6 - 1.7 * tapa) * junto, 2.6 * junto), (-14 * junto, -18 * junto, -84 * junto - 26 * tapa))
    q.orelhas(-8 * tapa, 5 * cheira)
    q.olhos(J(x, 0.16, 0.38, 0.03))


def toca(q, x):
    """Bardo: dedilha, corre a mão pelo braço do alaúde, balança e marca o compasso com o pé."""
    b = tau * 4 * x                                   # quatro tempos
    canta = J(x, 0.52, 0.94, 0.05)
    q.gira('Pelvis', 0, 0, 2.5 * sin(b / 2))
    q.gira('Body', -3 * canta, 5 * sin(b / 2), 2 * sin(b / 2))
    q.gira('Head', 3 * sin(b) - 9 * canta, -6 * sin(b / 2), 8 * sin(b / 2))
    q.mao('R', (0.3 * sin(b * 2), 0.95 * sin(b * 2), 0.2))
    corre = mistura(x, (0, (0,)), (0.12, (0,)), (0.2, (1,)), (0.4, (1,)), (0.5, (-0.6,)), (0.68, (-0.6,)), (0.76, (0.8,)), (0.9, (0.8,)), (1, (0,)))[0]
    q.mao('L', (0.9 * corre, 0.5 * corre + 0.18 * sin(b * 2), 0.1))
    q.gira('Ankle_R', -14 * max(0.0, sin(b)))
    q.orelhas(-5 * sin(b), 3)
    q.olhos(J(x, 0.56, 0.9, 0.03))


def conjura(q, x):
    """Mago: ergue o cajado, gira a ponta no ar e bate com ele no chão."""
    alto = J(x, 0.12, 0.62, 0.1)
    roda = J(x, 0.24, 0.56, 0.06)
    a = tau * 3 * x
    bate = J(x, 0.74, 0.8, 0.03)
    q.gira('Body', -8 * alto + 5 * bate, -5 * alto)
    q.gira('Head', -7 * alto + 6 * bate, -7 * alto, 0)
    q.move('Pelvis', y=0.45 * alto)
    q.mao('R', (0.5 * roda * cos(a) - 0.4 * alto, 4.4 * alto + 0.5 * roda * sin(a) - 0.9 * bate, 0.6 * alto), (15 * roda * sin(a) + 6 * alto, 0, 13 * roda * cos(a)))
    q.mao('L', (0.9 * alto, (4.2 + 0.5 * sin(a * 2)) * alto + 0.8 * bate, 0.8 * alto))
    q.orelhas(-10 * bate, 3 * alto)
    q.olhos(J(x, 0.28, 0.52, 0.03) + J(x, 0.76, 0.77, 0.02))


def atira(q, x):
    """Arqueiro: vira de lado, puxa a corda até a bochecha, segura a mira e solta."""
    vira = J(x, 0.1, 0.8, 0.09)
    puxa = S(0.24, 0.46, x) * (1 - S(0.62, 0.645, x))
    solta = J(x, 0.645, 0.67, 0.03)
    arma = J(x, 0.2, 0.62, 0.05)
    q.gira('Pelvis', 0, -22 * vira)
    q.gira('Body', -3 * solta, -46 * vira)
    q.gira('Head', 3 * arma - 4 * solta, 58 * vira, -4 * arma)
    q.mao('L', (2.8 * vira, 3.0 * vira + 0.4 * solta, -1.6 * vira), (-10 * vira - 10 * solta, 94 * vira, 8 * vira), 1.3 * vira)
    q.mao('R', (3.6 * arma - 5.4 * puxa * arma, 2.8 * arma + 0.4 * puxa * arma, 1.0 * arma - 1.6 * puxa * arma))
    q.orelhas(-6 * arma - 12 * solta)
    q.olhos(0)
    q.move('Lid_R', z=PISCA * J(x, 0.4, 0.66, 0.02))    # fecha um olho para mirar


def negocia(q, x):
    """Mercador: mostra a moeda, morde para ver se é ouro e aprova com a cabeça."""
    mostra = J(x, 0.08, 0.3, 0.07)
    morde = J(x, 0.42, 0.62, 0.06)
    dente = J(x, 0.46, 0.48, 0.02) + J(x, 0.55, 0.57, 0.02)
    sim = J(x, 0.72, 0.92, 0.04) * sin(tau * 9 * x)
    q.gira('Body', 5 * morde - 3 * mostra, -8 * morde + 8 * mostra)
    q.gira('Head', 8 * morde + 5 * dente + 7 * sim, -26 * morde - 6 * mostra, -8 * morde)
    q.mao('R', (0.4 * mostra + 3.6 * morde, 3.6 * mostra + 2.6 * morde, 1.2 * mostra + 1.6 * morde), (0, 26 * mostra * sin(tau * 7 * x), 0))
    q.mao('L', (1.2 * mostra, 1.6 * mostra, 0))
    q.orelhas(-7 * dente, 4 * mostra)
    q.olhos(J(x, 0.44, 0.6, 0.02))


def ronda(q, x):
    """Vigia: ergue a lanterna, ilumina os dois lados e bate a lança no chão."""
    alto = J(x, 0.1, 0.72, 0.08)
    lado = mistura(x, (0.14, (0,)), (0.26, (1,)), (0.38, (1,)), (0.52, (-1,)), (0.66, (-1,)), (0.76, (0,)))[0]
    bate = sin(pi * (x - 0.8) / 0.1) if 0.8 < x < 0.9 else 0.0
    q.gira('Body', 2 * alto, 14 * lado)
    q.gira('Head', 2 * alto, 20 * lado, 0)
    q.mao('L', (0.2 * alto, 4.2 * alto, 1.6 * alto), (-2 * alto, 0, 5 * lado * cos(tau * 5 * x)))
    q.mao('R', (0, 1.5 * bate, 0))
    q.orelhas(-12 * J(x, 0.9, 0.91, 0.02), 4 * alto)
    q.olhos(J(x, 0.45, 0.465, 0.012) + J(x, 0.895, 0.91, 0.012))


def duela(q, x):
    """Cavaleiro: fecha a guarda com o escudo, desce a espada e faz a saudação com a lâmina em pé ao lado do rosto."""
    guarda = J(x, 0.08, 0.56, 0.06)
    arma = S(0.2, 0.36, x) * (1 - S(0.4, 0.45, x))
    corte = S(0.4, 0.45, x) * (1 - S(0.52, 0.62, x))
    saudacao = J(x, 0.72, 0.9, 0.06)
    q.gira('Body', 4 * guarda - 9 * arma + 13 * corte - 3 * saudacao, 10 * arma - 12 * corte)
    q.gira('Head', 2 * guarda + 5 * arma - 9 * corte + 7 * saudacao, -8 * arma + 9 * corte)
    q.move('Pelvis', y=0.45 * arma - 0.1 * corte)
    q.mao('L', (-1.4 * guarda, 1.0 * guarda, 1.2 * guarda), (0, -20 * guarda, 0))
    q.mao('R', (-1.2 * arma + 1.4 * corte - 1.3 * saudacao, 5.4 * arma + 1.0 * corte + 1.9 * saudacao, -1.4 * arma + 2.2 * corte + 0.9 * saudacao),
          (-52 * arma + 58 * corte - 24 * saudacao, 0, -24 * saudacao))
    q.orelhas(-6 * arma - 14 * corte, 4 * saudacao)
    q.olhos(J(x, 0.44, 0.46, 0.012) + J(x, 0.78, 0.88, 0.02))


def viva(q, x):
    """Cheer do cavaleiro: dois pulos com a espada apontada para o céu."""
    vai = J(x, 0.16, 0.8, 0.1)
    p = abs(sin(tau * 1.5 * (x - 0.2) / 0.6)) if 0.2 < x < 0.8 else 0.0
    q.move('Pelvis', y=1.6 * p)
    q.gira('Body', -5 * vai, -5 * vai)
    q.gira('Head', -7 * vai, 0, 3 * vai * sin(tau * 2 * x))
    q.mao('R', (-1.9 * vai, (5.0 + 0.7 * p) * vai, -2.0 * vai), (-22 * vai, 0, -16 * vai), 0.8 * vai)
    q.mao('L', (0.6 * vai, 0.9 * vai, 0.2 * vai))
    for l, _ in LADOS:
        q.gira('Ankle_' + l, 20 * p)
    q.orelhas(-14 * p, 6 * vai)
    q.olhos(J(x, 0.34, 0.66, 0.03))


def brado(q, x):
    """Guerreiro: bate duas vezes o machado no escudo e solta o brado com o machado no alto."""
    bate = J(x, 0.06, 0.5, 0.07)
    golpe = max(J(x, 0.2, 0.23, 0.05), J(x, 0.36, 0.39, 0.05))
    grito = J(x, 0.6, 0.86, 0.07)
    treme = grito * sin(tau * 24 * x)
    q.gira('Body', 3 * bate + 3 * golpe - 8 * grito, 6 * bate - 5 * golpe)
    q.gira('Head', 3 * bate + 3 * golpe - 13 * grito, 6 * bate, 1.6 * treme)
    q.move('Pelvis', y=0.35 * grito - 0.15 * golpe)
    q.mao('L', (-2.2 * bate + 1.2 * grito, 0.6 * bate + 1.0 * grito, 1.2 * bate - 0.4 * golpe), (0, -14 * bate, 0))
    q.mao('R', (1.6 * bate + 1.0 * golpe - 1.7 * grito, 0.4 * bate - 0.4 * golpe + 5.2 * grito, 2.6 * bate - 0.2 * golpe - 1.2 * grito),
          (14 * bate - 6 * golpe - 34 * grito, 0, -50 * bate - 46 * golpe - 10 * grito), 0.9 * bate)
    q.gira('Cape', 4 + 10 * grito + 3 * treme)
    q.orelhas(-14 * golpe - 20 * grito, 5 * grito)
    q.olhos(max(J(x, 0.215, 0.225, 0.02), J(x, 0.375, 0.385, 0.02), J(x, 0.64, 0.82, 0.03)))


OFICIO = dict(padeiro=(3.6, assa), ferreiro=(2.4, forja_martelo), bardo=(3.2, toca), mago=(3.6, conjura), arqueiro=(3.0, atira),
              mercador=(3.6, negocia), vigia=(4.8, ronda), cavaleiro=(3.6, duela), guerreiro=(3.4, brado))


# ---- de quatro -----------------------------------------------------------------------------------

def _patas(q, y=0.0, giro=0.0):
    for p in ('FL', 'FR', 'BL', 'BR'):
        q.move('Leg_' + p, y=y)
        q.gira('Leg_' + p, giro if p[0] == 'F' else -giro)


def pulo4(q, x):
    """Cheer: pipoca no lugar, como hamster contente."""
    p = abs(sin(tau * 1.5 * (x - 0.12) / 0.72)) if 0.12 < x < 0.84 else 0.0
    vai = J(x, 0.12, 0.84, 0.06)
    q.move('Body', y=3.0 * p)
    q.gira('Body', -9 * p, 9 * vai * sin(tau * 2 * x), 0)
    q.gira('Head', -8 * p, 0, 6 * vai * sin(tau * 2 * x))
    q.gira('Tail', 0, 24 * vai * sin(tau * 6 * x))
    _patas(q, 0, -26 * p)
    q.orelhas(-16 * p, 6 * vai)
    q.olhos(J(x, 0.3, 0.68, 0.03))


def susto4(q, x):
    salto = sin(pi * (x - 0.06) / 0.16) if 0.06 < x < 0.22 else 0.0
    medo = J(x, 0.12, 0.7, 0.05)
    treme = medo * (x > 0.22) * sin(tau * 26 * x)
    q.move('Body', 0.12 * treme, 2.6 * salto - 1.0 * medo * (1 - salto), -1.4 * medo)
    q.gira('Body', -6 * salto, 1.5 * treme)
    q.gira('Head', 8 * medo, -1.8 * treme, 2 * treme)
    _patas(q, 1.0 * medo * (1 - salto), 22 * salto)
    q.orelhas(-34 * medo, 10 * medo)
    q.olhos(J(x, 0.3, 0.5, 0.03))


def sono4(q, x):
    """Sleep: vira um pãozinho, barriga no chão."""
    resp = sin(tau * 2 * x)
    q.move('Body', y=-1.75 + 0.1 * resp)
    q.gira('Body', 0.8 * resp)
    q.gira('Head', 7 - 0.8 * resp, 0, 6)
    _patas(q, 1.75 - 0.1 * resp)
    q.gira('Tail', 0, 10 * J(x, 0.4, 0.44, 0.03))
    q.orelhas(-15 - 3 * resp - 10 * J(x, 0.7, 0.72, 0.02), -4)
    q.olhos(1)


# ---- montagem ------------------------------------------------------------------------------------

def _pisca(clipes, e):
    """Piscadas nos clipes que não mexem nas pálpebras. O passo é curto demais para piscar."""
    for nome, quando in dict(Idle=(0.14, 0.53, 0.57), Eat=(0.8,), Dig=(0.84,), Look=(0.5,)).items():
        c = clipes.get(nome)
        if c is None:
            continue
        for l, _ in LADOS:
            lid = c.group('Lid_' + l)
            if any(k['channel'] == 'position' for k in c._tracks.get(lid.control.uuid, [])):
                continue
            z = PISCA * e
            pontos = [(0.0, 0)] + [(q * c.duration + a, v) for q in quando for a, v in ((-0.07, 0), (-0.03, z), (0.04, z), (0.08, 0))] + [(c.duration, 0)]
            for t, v in pontos:
                lid.key(t, position=(0, 0, v))


def _completa(clipes):
    """Põe em descanso, em cada clipe, as juntas que só outro clipe mexe."""
    usados = {(uid, k['channel']) for c in clipes.values() for uid, ks in c._tracks.items() for k in ks}
    nomes = {c.uuid: c.name for c in next(iter(clipes.values())).editor.controls()}
    for c in clipes.values():
        tem = {(uid, k['channel']) for uid, ks in c._tracks.items() for k in ks}
        for uid, canal in sorted(usados - tem):
            g = c.group(nomes[uid])
            for t in (0.0, c.duration):
                g.key(t, **{canal: (0.0, 0.0, 0.0)})
            if canal == 'position':
                g.key(c.duration / 2, position=(0.0, 0.0, 0.0))
        # O Godot descarta trilha de posição parada e leva a junta para a origem do pai. Meio milímetro no meio evita isso.
        for ks in c._tracks.values():
            pos = sorted((k for k in ks if k['channel'] == 'position'), key=lambda k: k['time'])
            if pos and not any(v for k in pos for v in k['data_points'][0].values()):
                pos[len(pos) // 2]['data_points'][0]['y'] = 0.01


class _Caderno:
    """Repassa ao editor, guarda os clipes criados e pula os que não queremos."""

    def __init__(self, ed):
        self.ed, self.clipes, self.pula = ed, {}, ()

    def animation(self, nome, **k):
        if nome in self.pula:
            return _Nada()
        self.clipes[nome] = c = self.ed.animation(nome, **k)
        return c

    def rest_point(self, *a):
        return self.ed.rest_point(*a)


class _Nada:
    def group(self, _):
        return self

    def key(self, *_, **__):
        return self


def ciclos(ed, asset):
    if not asset.startswith('char_'):
        return
    tipo, ed = asset.split('_')[2], _Caderno(ed)
    quatro = 'quatro' in asset or tipo in ('pretobranco', 'malhado')
    e = ESCALAS.get(asset, E) * (0.96 if quatro else 1)
    if quatro:
        ed.pula = ('Walk',) if 'quatro' in asset else ()
        de_quatro(ed)                       # Idle, Look, Walk
        ed.pula = ()
        if 'quatro' in asset:
            trote(ed)
        gestos = dict(Cheer=(1.5, pulo4), Scare=(2.0, susto4), Sleep=(4.0, sono4))
    else:
        ed.pula = ('Cheer',) if tipo in ('cavaleiro', 'guerreiro') else ()
        em_pe(ed, None if tipo in SEM_ITEM else 'capa' if tipo == 'guerreiro' else 'item')   # Idle, Eat, Dig ou Idle, Cheer
        ed.pula = ()
        bamboleio(ed)
        gestos = dict(Look=(3.0, espia), Scare=(2.0, susto), Sleep=(4.4, cochilo))
        gestos.update(dict(Cheer=(1.9, pulinho), Groom=(3.6, limpa)) if tipo in SEM_ITEM else dict(Work=OFICIO[tipo]))
    if tipo in ('cavaleiro', 'guerreiro'):
        gestos['Cheer'] = (2.0, viva)
    for nome, (D, f) in gestos.items():
        faz(ed, e, nome, D, f)
    _pisca(ed.clipes, e)
    _completa(ed.clipes)
