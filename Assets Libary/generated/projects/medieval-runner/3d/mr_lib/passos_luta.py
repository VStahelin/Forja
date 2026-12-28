"""Passos de luta do herói na praça do chefe (28/12/2026), somados ao modelo original sem mexer nos clipes que já existiam.

Fight_Idle: guarda parada, joelhos dobrados. Fight_F, Fight_B, Fight_L e Fight_R: avança, recua e anda de lado sem tirar
o peito do inimigo. A bacia vira para o rumo do passo e o tronco desvira a mesma conta. Um ciclo são duas passadas.
O jogo mistura os quatro pelo rumo do herói (scripts/passos_luta.gd) e acerta o ritmo pela velocidade.
"""
from math import cos, sin, tau

PASSADA = 0.5
QUADROS = 24


def _chave(clip, g, t, pose):
    for j, v in pose.items():
        if j in g:
            rot, pos = v if isinstance(v[0], tuple) else (v, None)
            clip.group(j).key(t, rotation=rot)
            if pos is not None:
                clip.group(j).key(t, position=pos)


def _bracos(balanco=0.0, respira=0.0):
    """Broquel à frente do peito e machado recolhido ao lado, prontos para o golpe."""
    return {'Shoulder_L': (-14 - 7 * balanco - respira, 0, 15), 'Elbow_L': (-58 + 5 * balanco, 0, 0), 'Wrist_L': (0, 0, -4),
            'Shoulder_R': (-30 + 7 * balanco - respira, 10, -13), 'Elbow_R': (-60 - 5 * balanco, 0, 0), 'Wrist_R': (0, 0, 4)}


def _perna(lado, p, passo, abre, base, levanta):
    """p: fase da perna. Meia volta com o pé no chão, indo de +1 a -1 no rumo, e meia volta no ar, voltando dobrada.
    passo: graus para a frente (negativo é para trás); abre: graus para fora, no sentido do rumo lateral."""
    p %= tau
    if p < tau / 2:
        vai, ar = 1 - 2 * p / (tau / 2), 0.0
    else:
        u = (p - tau / 2) / (tau / 2)
        vai, ar = -1 + 2 * u * u * (3 - 2 * u), sin(u * tau / 2)
    hip = base[0] - passo * vai - levanta * 0.55 * ar
    joelho = base[1] + levanta * ar
    fora = base[2] * lado + abre * vai
    return {'Hip': (hip, 0, fora), 'Knee': (joelho, 0, 0), 'Ankle': (-(hip + joelho) * (1 - .35 * ar), 0, -fora * .8)}


def _ciclo(editor, g, nome, passo, abre, giro, inclina, levanta, base=(-21, 34, 5)):
    clip = editor.animation(nome, duration=PASSADA, loop=True)
    for i in range(QUADROS + 1):
        p = tau * i / QUADROS
        s = sin(p)
        pose = {'Pelvis': ((0, giro, 2.0 * s), (0.2 * s, -0.85 + 0.42 * cos(2 * p - .5), 0)),
                'Body': (inclina[0], -giro + 5 * s, inclina[1] - 2.0 * s), 'Head': (-inclina[0] * .7, -5 * s, -inclina[1] * .7),
                'Cape': (12 + 4 * sin(2 * p - .5), 3 * s, 4 * s - inclina[1]), 'Hem': (8 + 6 * sin(2 * p - 1.6), 0, 4 * s)}
        pose.update(_bracos(s))
        for sn, lado, fase in (('L', 1, 0.0), ('R', -1, tau / 2)):
            for junta, r in _perna(lado, p + fase, passo, abre, base, levanta).items():
                pose[junta + '_' + sn] = r
        _chave(clip, g, PASSADA * i / QUADROS, pose)


def guerreiro(editor, g):
    d = 1.5
    clip = editor.animation('Fight_Idle', duration=d, loop=True)
    for i in range(17):
        s = sin(tau * i / 16)
        # Pé esquerdo à frente, direito atrás, peso no meio.
        pose = {'Pelvis': ((0, -14, 0), (0.12 * s, -0.95 - 0.22 * s, 0)), 'Body': (9 + 1.4 * s, 14, 0), 'Head': (-6 - s, 0, 0),
                'Hip_L': (-34 - 1.5 * s, 0, 9), 'Knee_L': (36 + 3 * s, 0, 0), 'Ankle_L': (-2 - 1.5 * s, 0, -8),
                'Hip_R': (-2 - 1.5 * s, 0, -9), 'Knee_R': (32 + 3 * s, 0, 0), 'Ankle_R': (-30 - 1.5 * s, 0, 8),
                'Cape': (7 + 1.5 * s, 0, 1.5 * s), 'Hem': (5 + 2 * s, 0, 0)}
        pose.update(_bracos(0.0, 2.5 * s))
        _chave(clip, g, d * i / 16, pose)
    _ciclo(editor, g, 'Fight_F', 31, 0, 0, (14, 0), 48)
    _ciclo(editor, g, 'Fight_B', -26, 0, 0, (2, 0), 34)
    # De lado: a bacia vira quase meia volta para o rumo, e a perna de trás cruza.
    _ciclo(editor, g, 'Fight_L', 25, 13, 42, (9, 5), 40)
    _ciclo(editor, g, 'Fight_R', 25, -13, -42, (9, -5), 40)
