"""Clipes novos dos inimigos para a run piloto (22/12/2026), sem tocar nos modelos aprovados.

Cada asset anim_inimigo_<tipo>_01 tem o mesmo esqueleto de char_inimigo_<tipo>_01 e só os clipes daqui. O GLB
entregue (AN_Char_Inimigo_<Tipo>_01) não leva malha: o Godot soma a biblioteca dele à do inimigo.

Javali: Brake, Crash, Stunned (em laço), GetUp e Turn. Rato: Brake.
Humanoides: Brake. Quem vai na carroça ganha Ride_Idle (em laço), Ride_Shoot, Ride_Throw ou Ride_Cast e Ride_Fall.
Tudo no lugar: deslocamento e giro do corpo inteiro ficam com o jogo.
"""
from math import sin, cos, pi, tau, degrees, acos

from mr_lib.inimigos_anima import QUEDA

PASSAGEIROS = dict(arqueiro='Ride_Shoot', bombardeiro='Ride_Throw', xama='Ride_Cast', cultista='Ride_Cast')
PERNAS = ('FL', 'FR', 'BL', 'BR')


def build(asset: str):
    from mr_lib.monstros import build as monstro
    from mr_lib import monstros
    k = monstros.Kit(asset)
    monstros.VARIANTES[asset.replace('anim_inimigo_', '')[:-3]](k)
    return k.b


def _chaves(clip, quadros, grupos):
    """quadros: (tempo, {junta: rotação ou (rotação, posição)}). Juntas ausentes num quadro voltam a zero."""
    usadas = {j for _, q in quadros for j in q if j in grupos}
    for t, q in quadros:
        for j in usadas:
            v = q.get(j, (0, 0, 0))
            rot, pos = v if isinstance(v[0], tuple) else (v, None)
            clip.group(j).key(t, rotation=rot)
            if pos is not None or any(isinstance(w.get(j, (0,))[0], tuple) for _, w in quadros):
                clip.group(j).key(t, position=pos or (0, 0, 0))


# ------------------------------------------------------------------ javali
def _caido(roda=0.0, cabeca=(0, 0, 0), tremor=0.0):
    """Barriga no chão e patas abertas, uma para cada lado."""
    q = {'Body': ((2, 0, 7 + roda), (0, -6.0, 0)), 'Head': (12 + cabeca[0], cabeca[1], cabeca[2]), 'Tail': (30, 10 * tremor, 0)}
    for n, x, z in (('FL', -74, 26), ('FR', -66, -30), ('BL', 72, 22), ('BR', 64, -28)):
        q['Leg_' + n] = (x + 4 * tremor, 0, z)
        q['Knee_' + n] = (-14 if n[0] == 'F' else 18, 0, 0)
    return q


def _javali(editor, g):
    f = editor.animation('Brake', duration=0.55, loop=False)
    trava = {'Body': ((-9, 0, 0), (0, -1.6, -1.2)), 'Head': (-14, 0, 0), 'Leg_FL': (-36, 0, 0), 'Leg_FR': (-42, 0, 0), 'Leg_BL': (-30, 0, 5), 'Leg_BR': (-24, 0, -5),
             'Knee_FL': (6, 0, 0), 'Knee_FR': (8, 0, 0), 'Knee_BL': (-18, 0, 0), 'Knee_BR': (-22, 0, 0), 'Tail': (-30, 0, 0)}
    fundo = dict(trava, Body=((-13, 0, 3), (0, -2.4, -1.6)), Head=(-20, 8, 0))
    _chaves(f, [(0, {'Body': (4, 0, 0), 'Head': (16, 0, 0)}), (0.1, trava), (0.32, fundo), (0.55, {})], g)

    c = editor.animation('Crash', duration=0.75, loop=False)
    corre = {'Body': (3, 0, 0), 'Head': (22, 0, 0), 'Leg_FL': (-30, 0, 0), 'Leg_FR': (-24, 0, 0), 'Leg_BL': (32, 0, 0), 'Leg_BR': (26, 0, 0)}
    bate = {'Body': ((13, 0, 0), (0, 1.2, 1.0)), 'Head': (-34, 0, 9), 'Leg_FL': (-50, 0, 8), 'Leg_FR': (-46, 0, -8), 'Leg_BL': (40, 0, 0), 'Leg_BR': (46, 0, 0), 'Tail': (-60, 0, 0)}
    volta = {'Body': ((-20, 0, -9), (0, 2.6, -5.0)), 'Head': (-30, 14, -12), 'Leg_FL': (-64, 0, 16), 'Leg_FR': (-58, 0, -18), 'Leg_BL': (-14, 0, 8), 'Leg_BR': (-20, 0, -8), 'Tail': (40, 0, 0)}
    cai = _caido(6)
    cai['Body'] = ((-3, 0, 12), (0, -4.6, -4.0))
    fim = _caido()
    fim['Body'] = (fim['Body'][0], (0, -6.0, -4.0))
    quica = _caido(-5, (-10, 0, 8))
    quica['Body'] = ((0, 0, 3), (0, -5.0, -4.0))
    _chaves(c, [(0, corre), (0.07, bate), (0.24, volta), (0.44, cai), (0.58, quica), (0.75, fim)], g)

    s = editor.animation('Stunned', duration=1.6, loop=True)
    qs = []
    for i in range(17):
        p = tau * i / 16
        q = _caido(1.5 * sin(p), (7 * cos(p) - 6, 20 * sin(p), 13 * cos(p + 0.6)), sin(2 * p))
        q['Body'] = (q['Body'][0], (0, -6.0 + 0.25 * sin(2 * p), -4.0))
        qs.append((1.6 * i / 16, q))
    _chaves(s, qs, g)

    e = editor.animation('GetUp', duration=0.8, loop=False)
    ini = dict(qs[0][1])
    meio = {'Body': ((-14, 0, -3), (0, -3.6, -2.6)), 'Head': (-12, -16, 0), 'Leg_FL': (-22, 0, 6), 'Leg_FR': (-30, 0, -8), 'Leg_BL': (-52, 0, 8), 'Leg_BR': (-46, 0, -8),
            'Knee_FL': (10, 0, 0), 'Knee_FR': (16, 0, 0), 'Knee_BL': (50, 0, 0), 'Knee_BR': (44, 0, 0)}
    _chaves(e, [(0, ini), (0.26, meio), (0.42, {'Body': ((0, 0, 5), (0, 0, -0.8)), 'Head': (6, 26, 14)}), (0.52, {'Body': (0, 0, -5), 'Head': (6, -26, -14)}),
                (0.62, {'Body': (0, 0, 4), 'Head': (6, 20, 10)}), (0.8, {'Head': (8, 0, 0)})], g)

    v = editor.animation('Turn', duration=0.6, loop=False)
    q = []
    for i in range(13):
        u = i / 12
        a = sin(pi * u)
        p = 3 * tau * u
        d = {'Body': ((-6 * a, 0, -12 * a), (0, 0.9 * a * abs(sin(p)), 0)), 'Head': (4 * a, 30 * a, 8 * a), 'Tail': (0, -34 * a, 0)}
        for n, fase in (('FL', 0), ('FR', pi), ('BL', pi), ('BR', 0)):
            d['Leg_' + n] = (24 * a * sin(p + fase), 0, 16 * a * cos(p + fase))
            d['Knee_' + n] = (-26 * a * max(0, cos(p + fase)), 0, 0)
        q.append((0.6 * u, d))
    _chaves(v, q, g)


def _rato(editor, g):
    f = editor.animation('Brake', duration=0.4, loop=False)
    trava = {'Body': ((-12, 0, 0), (0, -0.8, 0)), 'Head': (-12, 0, 0), 'Tail': (-26, 14, 0), 'Leg_FL': (-46, 0, 0), 'Leg_FR': (-38, 0, 0), 'Leg_BL': (-28, 0, 0), 'Leg_BR': (-36, 0, 0)}
    _chaves(f, [(0, {'Body': (6, 0, 0)}), (0.09, trava), (0.24, dict(trava, Tail=(10, -20, 0), Head=(-20, 0, 0))), (0.4, {})], g)


# ------------------------------------------------------------------ humanoides
def _freio(editor, g):
    """Crava o pé da frente, inclina para trás, escorrega e assenta em guarda."""
    f = editor.animation('Brake', duration=0.5, loop=False)
    corre = {'Body': (12, 0, 0), 'Hip_L': (-28, 0, 0), 'Knee_L': (16, 0, 0), 'Hip_R': (26, 0, 0), 'Knee_R': (34, 0, 0), 'Shoulder_L': (22, 0, 10), 'Elbow_L': (-50, 0, 0),
             'Shoulder_R': (-26, 0, -10), 'Elbow_R': (-50, 0, 0)}
    trava = {'Pelvis': ((0, -16, 0), (0, -1.0, -0.8)), 'Body': (-15, 8, 0), 'Head': (12, 8, 0), 'Hip_L': (-46, 14, 4), 'Knee_L': (14, 0, 0), 'Ankle_L': (14, 0, 0),
             'Hip_R': (-6, 12, -8), 'Knee_R': (52, 0, 0), 'Ankle_R': (-24, 0, 0), 'Shoulder_L': (-34, 0, 46), 'Elbow_L': (-30, 0, 0), 'Shoulder_R': (26, 0, -42), 'Elbow_R': (-46, 0, 0),
             'Cape': (-16, 0, 0), 'Hem': (-10, 0, 0)}
    baixo = dict(trava, Pelvis=((0, -16, 0), (0, -1.3, -0.8)), Body=(-9, 10, 0), Cape=(24, 0, 0))
    guarda = {'Body': (10, 0, 0), 'Head': (-6, 0, 0), 'Shoulder_L': (-10, 0, 10), 'Elbow_L': (-40, 0, 0), 'Shoulder_R': (-10, 0, -10), 'Elbow_R': (-40, 0, 0), 'Cape': (5, 0, 0)}
    _chaves(f, [(0, corre), (0.09, trava), (0.28, baixo), (0.5, guarda)], g)


def _pernas(q, hy, p, desce, abre=11):
    """Pernas abertas e dobradas que seguram o corpo enquanto o piso balança."""
    lado = 0.05 * hy * sin(p)
    d = degrees(acos(max(-1, min(1, 1 - desce / (hy * 0.5)))))
    q['Pelvis'] = ((0, 0, 1.5 * sin(p)), (lado, -desce, 0))
    giro = -degrees(lado / max(hy, 1))
    for l, s in (('L', 1), ('R', -1)):
        q['Hip_' + l] = (-d, 0, s * abre + giro - 1.5 * sin(p))
        q['Knee_' + l] = (2 * d, 0, 0)
        q['Ankle_' + l] = (-d, 0, -s * abre)


def _passageiro(editor, g, tipo, hy):
    base = 0.055 * hy
    D = 1.6
    clip = editor.animation('Ride_Idle', duration=D, loop=True)
    qs = []
    for i in range(33):
        p = tau * i / 32
        q = {'Body': (9 + 2 * sin(2 * p), 5 * sin(p), -4.5 * sin(p + 0.4)), 'Head': (-7 - 2 * sin(2 * p), -4 * sin(p), 4 * sin(p + 0.2)),
             'Shoulder_L': (-22 + 5 * sin(2 * p), 0, 34 + 10 * sin(p)), 'Elbow_L': (-42 + 6 * sin(p), 0, 0),
             'Shoulder_R': (-24 - 5 * sin(2 * p), 0, -24 + 8 * sin(p)), 'Elbow_R': (-48, 0, 0), 'Cape': (12 + 6 * sin(2 * p), 0, 5 * sin(p)), 'Hem': (8 + 7 * sin(2 * p - 1), 0, 0)}
        _pernas(q, hy, p, base * (1.25 + 0.5 * sin(2 * p)))
        qs.append((D * i / 32, q))
    _chaves(clip, qs, g)
    ini = qs[0][1]

    def pose(desce=1.25, **j):
        q = {k: v for k, v in ini.items() if k not in ('Pelvis',)}
        _pernas(q, hy, 0, base * desce)
        q.update(j)
        return q

    nome = PASSAGEIROS[tipo]
    if nome == 'Ride_Shoot':
        # Mesmo gesto e mesma soltura (0,60 s) do Shoot que já existe.
        puxa = dict(Shoulder_L=(-88, 0, 0), Elbow_L=(-4, 0, 0), Wrist_L=(88, 0, 0), Shoulder_R=(-88, 0, -20), Body=(4, 25, 0), Head=(-4, -22, 0))
        q = [(0, ini), (0.18, pose(1.5, **puxa, Elbow_R=(-60, 0, 0))), (0.45, pose(1.7, **puxa, Elbow_R=(-142, 0, 0))), (0.6, pose(1.7, **puxa, Elbow_R=(-144, 0, 0))),
             (0.66, pose(1.2, **dict(puxa, Shoulder_R=(-70, 0, -58), Body=(0, 30, 0)), Elbow_R=(-84, 0, 0))), (1.0, ini)]
    elif nome == 'Ride_Throw':
        # Recolhe a bomba atrás da cabeça e arremessa em arco; solta em 0,50 s.
        q = [(0, ini), (0.28, pose(2.0, Body=(-16, 24, 0), Head=(4, -20, 0), Shoulder_R=(-168, 0, -16), Elbow_R=(-86, 0, 0), Shoulder_L=(-70, 0, 22), Elbow_L=(-14, 0, 0))),
             (0.42, pose(2.1, Body=(-18, 26, 0), Head=(4, -22, 0), Shoulder_R=(-174, 0, -16), Elbow_R=(-96, 0, 0), Shoulder_L=(-76, 0, 22), Elbow_L=(-10, 0, 0))),
             (0.5, pose(1.0, Body=(12, -10, 0), Head=(-10, 8, 0), Shoulder_R=(-112, 0, -6), Elbow_R=(-14, 0, 0), Shoulder_L=(-20, 0, 40))),
             (0.62, pose(1.6, Body=(30, -26, 0), Head=(-22, 20, 0), Shoulder_R=(-34, 0, 14), Elbow_R=(-10, 0, 0), Shoulder_L=(24, 0, 44))), (1.0, ini)]
    else:
        # Ergue os braços, segura a carga e empurra a magia; solta em 0,60 s.
        alto = dict(Shoulder_L=(-152, 0, 22), Elbow_L=(-22, 0, 0), Shoulder_R=(-152, 0, -22), Elbow_R=(-22, 0, 0), Head=(-18, 0, 0))
        q = [(0, ini), (0.28, pose(0.9, **alto, Body=(-10, 0, 0))), (0.5, pose(0.7, **alto, Body=(-14, 0, 0))),
             (0.6, pose(1.8, Shoulder_L=(-82, 0, 8), Elbow_L=(-4, 0, 0), Shoulder_R=(-82, 0, -8), Elbow_R=(-4, 0, 0), Body=(18, 0, 0), Head=(-14, 0, 0))),
             (0.78, pose(1.7, Shoulder_L=(-78, 0, 12), Elbow_L=(-8, 0, 0), Shoulder_R=(-78, 0, -12), Elbow_R=(-8, 0, 0), Body=(15, 0, 0), Head=(-12, 0, 0))), (1.1, ini)]
    _chaves(editor.animation(nome, duration=q[-1][0], loop=False), q, g)

    # Queda: leva o golpe, roda os braços no ar e bate de costas. O jogo leva o corpo da carroça ao chão até 0,60 s.
    q = QUEDA[tipo]
    cai = editor.animation('Ride_Fall', duration=1.1, loop=False)
    ar1 = {'Pelvis': ((-28, 0, 8), (0, 1.4, 0)), 'Body': (-22, 0, 0), 'Head': (18, 0, 0), 'Shoulder_L': (-150, 0, 50), 'Elbow_L': (-20, 0, 0), 'Shoulder_R': (-60, 0, -70), 'Elbow_R': (-20, 0, 0),
           'Hip_L': (-50, 0, 14), 'Knee_L': (50, 0, 0), 'Hip_R': (-10, 0, -14), 'Knee_R': (30, 0, 0), 'Cape': (-40, 0, 0)}
    ar2 = {'Pelvis': ((-66, 0, -6), (0, 0.2, 0)), 'Body': (-10, 0, 0), 'Head': (24, 0, 0), 'Shoulder_L': (-60, 0, 80), 'Elbow_L': (-30, 0, 0), 'Shoulder_R': (-150, 0, -50), 'Elbow_R': (-30, 0, 0),
           'Hip_L': (-20, 0, 16), 'Knee_L': (40, 0, 0), 'Hip_R': (-64, 0, -12), 'Knee_R': (60, 0, 0), 'Cape': (-50, 0, 0)}
    chao = {'Pelvis': ((-90, 0, 0), (0, -q, 0)), 'Body': (4, 0, 0), 'Head': (-8, 0, 0), 'Shoulder_L': (-30, 0, 84), 'Shoulder_R': (-20, 0, -80), 'Elbow_L': (-10, 0, 0), 'Elbow_R': (-16, 0, 0),
            'Hip_L': (-46, 0, 12), 'Knee_L': (54, 0, 0), 'Hip_R': (-38, 0, -12), 'Knee_R': (36, 0, 0)}
    quica = dict(chao, Pelvis=((-84, 0, 5), (0, -q + 1.6, 0)), Body=(-8, 0, 0))
    fim = dict(chao, Hip_L=(-4, 0, 12), Knee_L=(10, 0, 0), Hip_R=(-2, 0, -14), Knee_R=(4, 0, 0))
    _chaves(cai, [(0, ini), (0.12, dict(ar1, Pelvis=((-14, 0, 6), (0, 0.6, 0)))), (0.3, ar1), (0.46, ar2), (0.6, chao), (0.74, quica), (0.88, chao), (1.1, fim)], g)


def ciclos(editor, grupos, asset):
    tipo = asset.split('_inimigo_')[1][:-3]
    if tipo == 'javali':
        _javali(editor, grupos)
    elif tipo == 'rato':
        _rato(editor, grupos)
    else:
        _freio(editor, grupos)
        if tipo in PASSAGEIROS:
            _passageiro(editor, grupos, tipo, editor.rest_point('Pelvis')[1])
