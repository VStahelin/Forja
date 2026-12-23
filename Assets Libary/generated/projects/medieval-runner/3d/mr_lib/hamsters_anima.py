"""Ciclos dos hamsters. De pé: Idle (respira, fareja, olha em volta), Eat (rói a semente), Dig (cisca
o chão) e Cheer (ergue a
arma). De quatro: Idle (fareja o chão), Look (levanta a cabeça) e Walk (passinho rápido)."""
from math import sin, cos, tau

from mr_lib.hamsters import ESCALA as E


def _s(a, b, x):
    x = max(0.0, min(1.0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def _janela(x, a, b, r=0.05):
    """1 entre a e b, com subida e descida suaves."""
    return _s(a - r, a, x) * (1 - _s(b, b + r, x))


def _orelhas(clip, t, x, quando):
    for i, l in enumerate(('L', 'R')):
        sinal = 1 if l == 'L' else -1
        treme = sum(_janela(x, q, q + 0.03, 0.02) for q in quando[i::2])
        clip.group('Ear_' + l).key(t, rotation=(-16 * treme, 0, sinal * -10 * treme))


def em_pe(ed, armado):
    D, N = 4.8, 97  # divisões primas: não coincidem com as amostras do exportador
    c = ed.animation('Idle', duration=D, loop=True)
    for f in range(N + 1):
        x, t = f / N, D * f / N
        resp = sin(tau * 3 * x)
        olha = _janela(x, 0.18, 0.36, 0.05) - _janela(x, 0.62, 0.8, 0.05)
        fareja = _janela(x, 0.42, 0.54, 0.03) * sin(tau * 24 * x)
        c.group('Body').key(t, rotation=(1.6 * resp, 0, 0))
        c.group('Head').key(t, rotation=(-1.6 * resp - 6 * _janela(x, 0.42, 0.54) + 3 * fareja, 26 * olha, 5 * olha))
        for l, s in (('L', 1), ('R', -1)):
            c.group('Shoulder_' + l).key(t, rotation=(2.5 * resp + (0 if armado else 5 * fareja), 0, 0))
        _orelhas(c, t, x, (0.1, 0.4, 0.56, 0.86))
        if armado == 'capa':
            c.group('Cape').key(t, rotation=(3 + 3 * sin(tau * 2 * x - 0.7), 0, 0))
    if armado:
        D, N = 2.4, 48
        c = ed.animation('Cheer', duration=D, loop=True)
        for f in range(N + 1):
            x, t = f / N, D * f / N
            sobe = _janela(x, 0.22, 0.72, 0.16)
            pula = abs(sin(tau * 2 * (x - 0.25))) if 0.25 < x < 0.75 else 0.0
            c.group('Pelvis').key(t, position=(0, 1.3 * E * pula, 0))
            c.group('Body').key(t, rotation=(-5 * sobe, 0, 0))
            c.group('Head').key(t, rotation=(-9 * sobe, 0, 3 * sobe * sin(tau * 2 * x)))
            c.group('Shoulder_R').key(t, rotation=(-78 * sobe - 8 * pula, 0, 16 * sobe))
            c.group('Wrist_R').key(t, rotation=(62 * sobe + 8 * pula, 0, 0))
            c.group('Shoulder_L').key(t, rotation=(-10 * sobe, 0, 0))
            for l in ('L', 'R'):
                c.group('Ankle_' + l).key(t, rotation=(16 * pula, 0, 0))
            _orelhas(c, t, x, (0.2, 0.2, 0.7, 0.7))
            if armado == 'capa':
                c.group('Cape').key(t, rotation=(3 + 14 * pula, 0, 0))
    else:
        D, N = 2.4, 97
        c = ed.animation('Eat', duration=D, loop=True)
        for f in range(N + 1):
            x, t = f / N, D * f / N
            roi = _janela(x, 0.06, 0.66, 0.05)
            r = sin(tau * 16 * x) * roi
            c.group('Body').key(t, rotation=(3 * roi, 0, 0))
            c.group('Head').key(t, rotation=(7 * roi + 2.4 * r, 0, 4 * sin(tau * x)))
            for l in ('L', 'R'):
                c.group('Shoulder_' + l).key(t, rotation=(-17 * roi - 2.5 * r, 0, 0))
            _orelhas(c, t, x, (0.3, 0.74, 0.8, 0.8))
        # Cisca: abaixa, raspa o chão com as duas patas em duas rajadas e levanta para olhar o que achou.
        D, N = 2.4, 113
        c = ed.animation('Dig', duration=D, loop=True)
        for f in range(N + 1):
            x, t = f / N, D * f / N
            baixa = _janela(x, 0.10, 0.74, 0.08)
            raspa = _janela(x, 0.14, 0.38, 0.03) + _janela(x, 0.48, 0.72, 0.03)
            r = sin(tau * 20 * x) * raspa
            c.group('Body').key(t, rotation=(34 * baixa, 4 * r, 0))
            c.group('Head').key(t, rotation=(-12 * baixa + 2 * r, 12 * _janela(x, 0.86, 0.92, 0.05), 0))
            for l, s in (('L', 1), ('R', -1)):
                c.group('Shoulder_' + l).key(t, rotation=(-24 * baixa + 34 * s * r, 0, 0))
            _orelhas(c, t, x, (0.12, 0.44, 0.8, 0.9))


PATAS = (('FL', 0.0), ('BR', 0.12), ('FR', 0.5), ('BL', 0.62))


def de_quatro(ed):
    D, N = 3.6, 96
    c = ed.animation('Idle', duration=D, loop=True)
    for f in range(N + 1):
        x, t = f / N, D * f / N
        olha = sin(tau * x)
        c.group('Body').key(t, rotation=(1.2 * sin(tau * 3 * x), 0, 0))
        c.group('Head').key(t, rotation=(12 + 3 * sin(tau * 18 * x), 16 * olha, 0))
        c.group('Tail').key(t, rotation=(0, 8 * sin(tau * 2 * x), 0))
        _orelhas(c, t, x, (0.2, 0.45, 0.7, 0.9))
    D, N = 2.4, 48
    c = ed.animation('Look', duration=D, loop=True)
    for f in range(N + 1):
        x, t = f / N, D * f / N
        c.group('Body').key(t, rotation=(-3 + 1.2 * sin(tau * 2 * x), 0, 0))
        c.group('Head').key(t, rotation=(-12, 24 * (_janela(x, 0.15, 0.4, 0.07) - _janela(x, 0.6, 0.85, 0.07)), 0))
        _orelhas(c, t, x, (0.1, 0.5, 0.5, 0.9))
    D, N = 0.36, 16
    c = ed.animation('Walk', duration=D, loop=True)
    for f in range(N + 1):
        x, t = f / N, D * f / N
        c.group('Body').key(t, position=(0, 0.35 * E * (1 - cos(tau * 2 * x)) / 2, 0))
        c.group('Body').key(t, rotation=(1.5 * sin(tau * 2 * x), 3 * sin(tau * x), 0))
        c.group('Head').key(t, rotation=(2 - 2 * sin(tau * 2 * x), -3 * sin(tau * x), 0))
        c.group('Tail').key(t, rotation=(0, -12 * sin(tau * x), 0))
        for p, fase in PATAS:
            a = tau * (x + fase)
            c.group('Leg_' + p).key(t, rotation=(32 * sin(a), 0, 0))
            c.group('Leg_' + p).key(t, position=(0, 0.6 * E * max(0.0, -cos(a)), 0))


def trote(ed):
    """Trotinho do dourado: pares em diagonal, corpo quicando e bumbum gingando."""
    D, N = 0.40, 17
    c = ed.animation('Walk', duration=D, loop=True)
    for f in range(N + 1):
        x, t = f / N, D * f / N
        c.group('Body').key(t, position=(0, 0.8 * E * abs(sin(tau * x)), 0))
        c.group('Body').key(t, rotation=(2.5 * sin(tau * 2 * x), 5 * sin(tau * x), 3.5 * sin(tau * x)))
        c.group('Head').key(t, rotation=(-3 - 3 * sin(tau * 2 * x - 0.6), -5 * sin(tau * x), -3.5 * sin(tau * x)))
        c.group('Tail').key(t, rotation=(0, -22 * sin(tau * x), 0))
        for l, s in (('L', 1), ('R', -1)):
            c.group('Ear_' + l).key(t, rotation=(-9 * abs(sin(tau * x - 0.5)), 0, 0))
        for p, fase in (('FL', 0.0), ('BR', 0.04), ('FR', 0.5), ('BL', 0.54)):
            a = tau * (x + fase)
            c.group('Leg_' + p).key(t, rotation=(34 * sin(a), 0, 0))
            c.group('Leg_' + p).key(t, position=(0, 0.9 * E * max(0.0, -cos(a)), 0))


def ciclos(ed, asset):
    if 'quatro' in asset:
        trote(ed)
    elif 'malhado' in asset:
        de_quatro(ed)
    elif asset.startswith('char_'):
        em_pe(ed, {'cavaleiro': 'aco', 'guerreiro': 'capa'}.get(asset.split('_')[2]))
