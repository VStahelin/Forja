"""Ciclos dos aldeões, em graus, nas juntas do herói.

- Idle: respiração e olhar em volta.
- Walk: passo calmo (cerca de 0,85 m/s no Godot).
- Talk: conversa, com as mãos gesticulando em vez alternada e a cabeça acenando.
- Hammer: forjar, com o braço direito subindo e batendo, o esquerdo segurando a tenaz.

Convenção de sinais (frente em +Z): x negativo no ombro leva o braço para a frente e para cima;
x positivo no tronco o inclina para a frente.
"""
from math import sin, cos, tau, pi


def _sm(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _passo(clip, duration, power):
    for frame in range(33):
        t = duration * frame / 32
        p = tau * frame / 32
        step = sin(p)
        beat = cos(2 * p)

        def turn(group, x=0, y=0, z=0):
            clip.group(group).key(t, rotation=(x, y, z))

        clip.group('Pelvis').key(t, position=(0.1 * step * power, (0.2 - 0.3 * beat) * power + 0.05 * sin(p), 0))
        turn('Body', 1.5 + 2.0 * power + 1.2 * sin(p), -5 * step * power, 1.5 * step * power)
        turn('Head', -1 - 1.2 * sin(p), 9 * sin(p) * (1 - power) - 3 * step * power, 0)
        for side, sign in (('L', 1), ('R', -1)):
            hip = power * (30 * step * sign - 6)
            knee = power * (8 + 50 * max(0, -sign * cos(p + 0.4)) ** 2)
            turn('Hip_' + side, hip)
            turn('Knee_' + side, knee)
            turn('Ankle_' + side, -(hip + knee) * 0.6)
            turn('Shoulder_' + side, -24 * step * sign * power + 2 * sin(p), 0, sign * (4 + 1.5 * sin(p)))
            turn('Elbow_' + side, -8 - 12 * power + 3 * sin(p - 0.5))
            turn('Wrist_' + side, 0)


def _conversa(clip, duration):
    frames = 64
    for frame in range(frames + 1):
        t = duration * frame / frames
        p = tau * frame / frames

        def turn(group, x=0, y=0, z=0):
            clip.group(group).key(t, rotation=(x, y, z))

        clip.group('Pelvis').key(t, position=(0.08 * sin(p), 0.04 * sin(2 * p), 0))
        turn('Body', 2 + 1.5 * sin(2 * p), 4 * sin(p), 1.5 * sin(p))
        # Acena com a cabeça duas vezes por ciclo e vira um pouco para os lados.
        turn('Head', -2 + 5 * max(0, sin(4 * p)), 7 * sin(p + 0.6), 2 * sin(p))
        for side, sign, fase in (('L', 1, pi), ('R', -1, 0.0)):
            g = max(0.0, sin(p + fase)) ** 1.5       # quando esta mão gesticula
            k = sin(3 * p + fase)                     # o vai e vem do gesto
            turn('Hip_' + side, 0)
            turn('Knee_' + side, 2)
            turn('Ankle_' + side, -1)
            turn('Shoulder_' + side, -10 - 38 * g - 6 * g * k, 0, sign * (6 + 14 * g))
            turn('Elbow_' + side, -18 - 55 * g + 12 * g * k)
            turn('Wrist_' + side, 0, sign * (-25 * g * k), sign * 10 * g)


def _forja(clip, duration):
    frames = 40
    for frame in range(frames + 1):
        u = frame / frames
        t = duration * u
        # 0 a 0,5 sobe devagar, 0,5 a 0,62 desce batendo, depois descansa sobre a peça.
        if u < 0.5:
            r = _sm(u / 0.5)
        elif u < 0.62:
            r = 1 - _sm((u - 0.5) / 0.12)
        else:
            r = 0.0
        hit = max(0.0, 1 - abs(u - 0.62) / 0.06)

        def turn(group, x=0, y=0, z=0):
            clip.group(group).key(t, rotation=(x, y, z))

        clip.group('Pelvis').key(t, position=(0, -0.15 - 0.1 * hit, 0))
        turn('Body', 10 + 6 * hit - 4 * r, -8 * r, 0)
        turn('Head', 8 - 3 * r, 6, 0)
        for side in ('L', 'R'):
            turn('Hip_' + side, -6 if side == 'L' else 4)
            turn('Knee_' + side, 10)
            turn('Ankle_' + side, -5)
        turn('Shoulder_R', -45 - 110 * r, 0, -8 - 10 * r)
        turn('Elbow_R', -35 - 55 * r + 20 * hit)
        turn('Wrist_R', 20 - 40 * r + 10 * hit)
        turn('Shoulder_L', -42 - 3 * hit, 0, 10)
        turn('Elbow_L', -48)
        turn('Wrist_L', 6)


def ciclos(editor):
    _passo(editor.animation('Idle', duration=3.2, loop=True), 3.2, 0.0)
    _passo(editor.animation('Walk', duration=1.1, loop=True), 1.1, 0.55)
    _conversa(editor.animation('Talk', duration=4.0, loop=True), 4.0)
    _forja(editor.animation('Hammer', duration=1.05, loop=True), 1.05)
