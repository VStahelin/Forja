"""Ciclos da botânica: Idle, Walk e Talk dos aldeões, e Moer (soca e gira o pilão na bancada, e olha para quem chegou).

Moer põe a mão direita sobre ALVO, em metros a partir dos pés dela: é onde fica a boca do pilão na cena.
"""
from math import acos, asin, atan2, cos, degrees, hypot, radians, sin, tau

from mr_lib.aldeoes_anima import _conversa, _passo

QUADRIL, OMBRO, OMBRO_X = 12.7, 20.2, 3.8                 # iguais a botanica_dona.dona
A1 = (OMBRO - QUADRIL) * 0.62
A2 = (OMBRO - QUADRIL) * 0.52
ALVO = (-0.16, 1.17, 0.42)                                 # altura do punho ao socar


def braco(lado, x, y, z, incl):
    """Ângulos de ombro, cotovelo e punho para o punho chegar em (x, y, z), em unidades, com o tronco inclinado."""
    t = radians(incl)
    dy, dz = y - QUADRIL, z
    ly, lz = dy * cos(t) + dz * sin(t) - (OMBRO - QUADRIL), -dy * sin(t) + dz * cos(t)
    lx = x - lado * OMBRO_X
    # o braço dobra num plano em pé, virado para o alvo por uma volta em y
    vira = atan2(lx, lz)
    frente = hypot(lx, lz)
    d = min(hypot(frente, ly), (A1 + A2) * 0.995)
    o = atan2(frente, -ly) - acos((A1 * A1 + d * d - A2 * A2) / (2 * A1 * d))
    c = tau / 2 - acos((A1 * A1 + A2 * A2 - d * d) / (2 * A1 * A2))
    return -degrees(o), -degrees(c), degrees(vira)


def _x(g):
    g = radians(g); return [[1, 0, 0], [0, cos(g), -sin(g)], [0, sin(g), cos(g)]]


def _y(g):
    g = radians(g); return [[cos(g), 0, sin(g)], [0, 1, 0], [-sin(g), 0, cos(g)]]


def _z(g):
    g = radians(g); return [[cos(g), -sin(g), 0], [sin(g), cos(g), 0], [0, 0, 1]]


def _vezes(*ms):
    r = ms[0]
    for m in ms[1:]:
        r = [[sum(r[i][k] * m[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return r


def em_pe(incl, o, c, a, balanca=0.0, lado=0.0):
    """Rotação do punho que deixa o socador em pé, seja qual for o braço (ordem Z, Y, X)."""
    m = _vezes(_x(-(o + c)), _y(-a), _x(-incl), _z(lado), _x(balanca))
    return degrees(atan2(m[2][1], m[2][2])), -degrees(asin(max(-1, min(1, m[2][0])))), degrees(atan2(m[1][0], m[0][0]))


def _sm(a, b, x):
    x = max(0.0, min(1.0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def moer(clip, dur=6.0, n=120):
    for q in range(n + 1):
        u = q / n
        t = dur * u
        soca = 1 - _sm(0.42, 0.47, u) + _sm(0.95, 1.0, u)      # primeiro soca, depois gira o socador
        p = tau * u * 10
        bate = max(0.0, sin(p)) * soca
        roda = tau * u * 8
        g = (1 - soca) * 0.42
        olha = _sm(0.56, 0.62, u) - _sm(0.82, 0.88, u)          # levanta os olhos para quem está na frente
        incl = 9 - 3 * olha + 1.2 * sin(p) * soca

        def turn(group, x=0, y=0, z=0):
            clip.group(group).key(t, rotation=(x, y, z))

        clip.group('Pelvis').key(t, position=(0.06 * sin(tau * u), 0.03 * sin(2 * tau * u), 0))
        turn('Body', incl)
        turn('Head', 12 - 19 * olha + 1.5 * sin(tau * u), 3 * (1 - olha) + 3 * sin(tau * u * 2) * olha, 3 * olha)
        x, y, z = (v * 16 for v in ALVO)
        o, c, a = braco(-1, x + g * sin(roda), y + 1.3 * bate, z + g * cos(roda), incl)
        turn('Shoulder_R', o, a); turn('Elbow_R', c)
        turn('Wrist_R', *em_pe(incl, o, c, a, 7 * (1 - soca) * cos(roda), -7 * (1 - soca) * sin(roda)))
        # a esquerda segura a borda do pilão
        o, c, a = braco(1, x + 3.1, y - 1.9, z - 0.2, incl)
        turn('Shoulder_L', o, a); turn('Elbow_L', c); turn('Wrist_L', *em_pe(incl, o, c, a, -55, 12))
        for side in 'LR':
            turn('Hip_' + side, 0); turn('Knee_' + side, 2); turn('Ankle_' + side, -1)


def ciclos(editor):
    _passo(editor.animation('Idle', duration=3.2, loop=True), 3.2, 0.0)
    _passo(editor.animation('Walk', duration=1.1, loop=True), 1.1, 0.55)
    _conversa(editor.animation('Talk', duration=4.0, loop=True), 4.0)
    moer(editor.animation('Moer', duration=6.0, loop=True))
