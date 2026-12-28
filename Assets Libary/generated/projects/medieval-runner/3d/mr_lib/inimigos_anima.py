"""Ciclos dos inimigos: humanoides reaproveitam a corrida dos heróis (herois_anima._ciclo);
quadrúpedes têm galope próprio. Todos ganham Attack, Hit e Death."""
from math import sin, cos, tau

from mr_lib.herois_anima import _ciclo, golpe


# Altura do quadril e meia espessura do tronco: na queda o corpo desce até encostar no chão.
QUEDA = dict(goblin=5.0, arqueiro=5.0, bombardeiro=2.0, xama=5.4, esqueleto=12.0, escudeiro=9.6, brutamonte=10.2, cultista=10.4)


def _morte(editor, grupos, tipo):
    d = 0.7
    q = QUEDA[tipo]
    clip = editor.animation('Death', duration=d, loop=False)
    for t, inc, desce in ((0, 0, 0), (0.25, -40, -0.25 * q), (0.5, -85, -0.92 * q), (0.7, -90, -q)):
        clip.group('Pelvis').key(t, position=(0, desce, desce * 0.5))
        clip.group('Pelvis').key(t, rotation=(inc, 0, 0))
        if 'Head' in grupos:
            clip.group('Head').key(t, rotation=(-inc * 0.3, 0, 0))
        for s in ('L', 'R'):
            clip.group('Shoulder_' + s).key(t, rotation=(-60 * t / d, 0, (40 if s == 'L' else -40) * t / d))


def _acerto(editor, grupos):
    clip = editor.animation('Hit', duration=0.3, loop=False)
    for t, b in ((0, 0), (0.08, -18), (0.3, 0)):
        clip.group('Body').key(t, rotation=(b, 0, 0))
        clip.group('Head').key(t, rotation=(b * 0.8, 0, 0))


def humanoides(editor, grupos, tipo):
    _ciclo(editor, grupos, 'Idle', 2.0, 0)
    _ciclo(editor, grupos, 'Walk', 1.0, 0.55)
    _ciclo(editor, grupos, 'Run', 0.7, 0.9)
    if tipo == 'escudeiro':
        # Avança com o escudo firme na frente: o braço esquerdo não balança.
        braco = {'Shoulder_L', 'Elbow_L', 'Wrist_L'}
        clip = _ciclo(editor, grupos - braco, 'Block', 1.0, 0.5)
        for t in (0, 1.0):
            clip.group('Shoulder_L').key(t, rotation=(0, -14, 0))
            clip.group('Elbow_L').key(t, rotation=(0, 0, 0))
    # Golpe genérico de cima para baixo com a direita (porrete, lança, clava) e o tiro/arremesso.
    R = {'Shoulder_R': (-10, 0, -10), 'Elbow_R': (-40, 0, 0)}
    golpe(editor, grupos, 'Attack', [(0, R), (0.18, {'Shoulder_R': (-160, 0, -10), 'Elbow_R': (-60, 0, 0), 'Body': (-8, 0, 0)}),
                                     (0.3, {'Shoulder_R': (-40, 0, -10), 'Elbow_R': (-10, 0, 0), 'Body': (18, 0, 0)}), (0.6, R)])
    golpe(editor, grupos, 'Cast', [(0, R), (0.3, {'Shoulder_L': (-150, 0, 20), 'Elbow_L': (-20, 0, 0), 'Shoulder_R': (-150, 0, -20),
                                                 'Elbow_R': (-20, 0, 0), 'Head': (-15, 0, 0)}), (0.6, {'Shoulder_L': (-80, 0, 10),
                                                 'Shoulder_R': (-80, 0, -10), 'Body': (12, 0, 0)}), (0.9, R)])
    golpe(editor, grupos, 'Shoot', [(0, R), (0.15, {'Shoulder_L': (-88, 0, 0), 'Elbow_L': (-4, 0, 0), 'Shoulder_R': (-88, 0, -20),
                                                   'Elbow_R': (-140, 0, 0), 'Body': (4, 25, 0)}), (0.6, {'Shoulder_L': (-88, 0, 0),
                                                   'Elbow_L': (-4, 0, 0), 'Shoulder_R': (-80, 0, -40), 'Elbow_R': (-100, 0, 0), 'Body': (4, 25, 0)}), (0.9, R)])
    _acerto(editor, grupos)
    _morte(editor, grupos, tipo)


def quadrupedes(editor, grupos, tipo):
    # O javali é pesado: trota com passada curta e investe de cabeça baixa. O rato galopa solto.
    pesado = tipo == 'javali'
    ciclos_q = (('Idle', 1.8, 0.1), ('Run', 0.62, 0.62), ('Charge', 0.36, 1.0)) if pesado else (('Idle', 1.6, 0.1), ('Run', 0.45, 1.0), ('Charge', 0.32, 1.3))
    for nome, d, pw in ciclos_q:
        baixa = 20 if pesado and nome == 'Charge' else 0
        clip = editor.animation(nome, duration=d, loop=True)
        for f in range(17):
            t = d * f / 16
            p = tau * f / 16
            clip.group('Body').key(t, position=(0, 0.6 * pw * abs(sin(p)), 0))
            clip.group('Body').key(t, rotation=(4 * pw * sin(p), 0, 0))
            clip.group('Head').key(t, rotation=(baixa - 6 * pw * sin(p + 0.6), 0, 0))
            if 'Tail' in grupos:
                clip.group('Tail').key(t, rotation=(10 * pw * sin(2 * p), 12 * sin(p), 0))
            for perna, fase in (('FL', 0.0), ('FR', 3.14), ('BL', 3.14), ('BR', 0.0)) if pesado and nome == 'Run' else (('FL', 0.0), ('FR', 0.4), ('BL', 3.0), ('BR', 3.4)):
                a = sin(p + fase)
                clip.group('Leg_' + perna).key(t, rotation=(40 * pw * a, 0, 0))
                clip.group('Knee_' + perna).key(t, rotation=(-35 * pw * max(0.0, cos(p + fase)), 0, 0))
    clip = editor.animation('Paw', duration=0.6, loop=True)
    for f, a in enumerate((0, 35, 0, 35, 0)):
        clip.group('Leg_FL').key(0.15 * f, rotation=(-a, 0, 0))
        clip.group('Head').key(0.15 * f, rotation=((14 if pesado else 0) + a * 0.3, 0, 0))
    clip = editor.animation('Death', duration=0.6, loop=False)
    # O javali é largo: deitado de lado, precisa descer mais para o flanco encostar no chão.
    for t, r, y in ((0, 0, 0), (0.3, 60, -2.2 if pesado else -0.5), (0.6, 90, -4.1 if pesado else -1.5)):
        clip.group('Body').key(t, rotation=(0, 0, r))
        clip.group('Body').key(t, position=(0, y, 0))
    clip = editor.animation('Hit', duration=0.25, loop=False)
    for t, b in ((0, 0), (0.08, -10), (0.25, 0)):
        clip.group('Body').key(t, rotation=(b, 0, 0))


def ciclos(editor, grupos, tipo):
    if 'Leg_FL' in grupos:
        quadrupedes(editor, grupos, tipo)
    else:
        humanoides(editor, grupos, tipo)
