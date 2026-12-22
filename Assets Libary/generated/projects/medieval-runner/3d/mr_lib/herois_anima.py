"""Ciclos dos heróis das classes: Idle, Run, Sprint e Run/Sprint_Strafe_L/R, a mesma curva do
char_warrior_square_loco (mesmas durações e fase, para trocar de herói sem mudar a mistura no Godot),
mais Attack (só tronco e braço direito) e Victory. Só anima as juntas que o modelo tem."""
from math import sin, cos, tau


def _ciclo(editor, grupos, name, duration, power, side=0.0):
    clip = editor.animation(name, duration=duration, loop=True)
    s = side
    for frame in range(33):
        t = duration * frame / 32
        p = tau * frame / 32
        step = sin(p)
        beat = cos(2 * p)
        swing = step * power

        def turn(g, x=0, y=0, z=0):
            if g in grupos:
                clip.group(g).key(t, rotation=(x, y, z))

        rise = (.35 - .49 * beat) * power if power else .06 * step
        clip.group('Pelvis').key(t, position=(.22 * swing + .12 * s * beat * power, rise, 0))
        clip.group('Pelvis').key(t, rotation=(0, -26 * s + 3 * s * step, 4 * s))
        turn('Body', 2 + 8 * power + 1.6 * step + 2 * abs(s), -8 * swing + 17 * s, 2 * swing + 9 * s)
        turn('Head', -2 - 5 * power - 1.3 * step, 6 * swing + 7 * s, -1.5 * swing - 11 * s)
        for sn, sign in (('L', 1), ('R', -1)):
            hip = power * (34 * step * sign - 12)
            knee = power * (11 + 62 * max(0, -sign * cos(p + .40)) ** 2)
            reach = -s * (6 + 9 * max(0, step * sign)) * power
            turn('Hip_' + sn, hip, 0, reach)
            turn('Knee_' + sn, knee)
            turn('Ankle_' + sn, -(hip + knee) + power * (max(0, step * sign) * 29 + max(0, -sign * cos(p + .35)) ** 2 * 46), 0, -reach - 3 * s)
        # Braços balançando em oposição às pernas, cotovelos dobrados como quem corre segurando a arma.
        turn('Shoulder_L', 7 - 35 * swing, 0, 10 + 4 * swing + 6 * s)
        turn('Elbow_L', -14 - 27 * power + 11 * power * cos(p - .32))
        turn('Wrist_L', 7 * power * sin(p - .4), 0, -4)
        turn('Shoulder_R', 7 + 35 * swing, 0, -10 - 4 * swing + 6 * s)
        turn('Elbow_R', -14 - 27 * power - 11 * power * cos(p - .32))
        turn('Wrist_R', -7 * power * sin(p - .4), 0, 4)
        turn('Cape', 5 + 16 * power + 3 * power * sin(2 * p - .48), 3 * swing + 6 * s, 4 * swing + 9 * s)
        turn('Hem', 3 + 9 * power + power * 8 * sin(2 * p - 1.63) + 2 * step, 0, 3 * power * sin(p - 1.2) + 5 * s)
    return clip


def _ataque(editor, grupos):
    d = 0.5
    clip = editor.animation('Attack', duration=d, loop=False)
    for t, ombro, cotovelo, tronco in ((0, 0, -30, 0), (0.15, -150, -70, -12), (0.28, 40, -20, 14), (0.5, 0, -30, 0)):
        clip.group('Shoulder_R').key(t, rotation=(ombro, 0, -10))
        clip.group('Elbow_R').key(t, rotation=(cotovelo, 0, 0))
        clip.group('Body').key(t, rotation=(4, tronco, 0))


def _vitoria(editor, grupos):
    d = 2.0
    clip = editor.animation('Victory', duration=d, loop=True)
    for i in range(9):
        t = d * i / 8
        b = sin(tau * i / 8)
        clip.group('Shoulder_R').key(t, rotation=(-165 + 6 * b, 0, -12))
        clip.group('Elbow_R').key(t, rotation=(-10, 0, 0))
        clip.group('Pelvis').key(t, position=(0, 0.25 * abs(b), 0))
        clip.group('Body').key(t, rotation=(-6, 4 * b, 0))
        clip.group('Head').key(t, rotation=(-8, 0, 0))


# ---------------------------------------------------------------- ataques de classe
# Só tronco, cabeça e braços: no Godot entram sobrepostos à corrida (filtro de juntas do tronco).
# Convenções (conferidas no Godot): ombro x negativo levanta o braço para a frente; cotovelo negativo dobra para a frente;
# ombro z positivo abre o braço esquerdo para fora e z negativo abre o direito.
REPOUSO = {'Body': (6, 0, 0), 'Head': (-4, 0, 0), 'Shoulder_L': (-10, 0, 10), 'Elbow_L': (-40, 0, 0),
           'Wrist_L': (0, 0, 0), 'Shoulder_R': (-10, 0, -10), 'Elbow_R': (-40, 0, 0), 'Wrist_R': (0, 0, 0)}


def golpe(editor, grupos, nome, quadros, loop=False):
    """quadros: lista de (tempo, {junta: (x, y, z)}); juntas omitidas ficam no repouso."""
    clip = editor.animation(nome, duration=quadros[-1][0], loop=loop)
    for t, pose in quadros:
        for j, rep in REPOUSO.items():
            if j in grupos:
                clip.group(j).key(t, rotation=pose.get(j, rep))


def espelho(pose):
    """Troca esquerda e direita (inverte y e z)."""
    out = {}
    for j, (x, y, z) in pose.items():
        k = j.replace('_L', '_X').replace('_R', '_L').replace('_X', '_R')
        out[k] = (x, -y, -z) if k != j else (x, -y, -z)
    return out


def ataques(editor, grupos, classe):
    R = REPOUSO
    if classe == 'guerreiro':
        # Arremesso de machado: arma para trás do ombro, gira o tronco e solta por cima, alternando as mãos.
        arma = {'Body': (4, 22, 0), 'Shoulder_R': (-150, 0, -30), 'Elbow_R': (-110, 0, 0), 'Wrist_R': (30, 0, 0), 'Head': (-4, -10, 0)}
        solta = {'Body': (14, -26, 0), 'Shoulder_R': (-70, -10, -8), 'Elbow_R': (-8, 0, 0), 'Wrist_R': (-30, 0, 0),
                 'Shoulder_L': (20, 0, 20), 'Elbow_L': (-50, 0, 0), 'Head': (-6, 10, 0)}
        q = [(0, R), (0.1, arma), (0.18, solta), (0.33, R)]
        golpe(editor, grupos, 'Throw_Axe_R', q)
        golpe(editor, grupos, 'Throw_Axe_L', [(t, espelho(p)) for t, p in q])
        # Investida: ombro à frente, tronco baixo, braços recolhidos.
        inv = {'Body': (28, -24, 0), 'Head': (-20, 18, 0), 'Shoulder_L': (-60, 0, 8), 'Elbow_L': (-95, 0, 0),
               'Shoulder_R': (30, 0, -18), 'Elbow_R': (-70, 0, 0)}
        golpe(editor, grupos, 'Charge', [(0, R), (0.15, inv), (0.65, inv), (0.8, R)])
    elif classe == 'maga':
        # Seta arcana: só o braço do cajado estica à frente e volta.
        mira = {'Shoulder_R': (-85, 0, -6), 'Elbow_R': (-10, 0, 0), 'Wrist_R': (-20, 0, 0), 'Body': (8, -8, 0)}
        golpe(editor, grupos, 'Cast_Bolt', [(0, R), (0.12, {'Shoulder_R': (-40, 0, -14), 'Elbow_R': (-90, 0, 0)}),
                                           (0.22, mira), (0.5, R)])
        # Bola de fogo: ergue o cajado com as duas mãos acima da cabeça, curva e lança à frente.
        alto = {'Body': (-12, 0, 0), 'Head': (-18, 0, 0), 'Shoulder_R': (-170, 0, -8), 'Elbow_R': (-20, 0, 0),
                'Shoulder_L': (-165, 0, 12), 'Elbow_L': (-30, 0, 0)}
        lanca = {'Body': (22, 0, 0), 'Head': (4, 0, 0), 'Shoulder_R': (-80, 0, -4), 'Elbow_R': (-6, 0, 0),
                 'Shoulder_L': (-75, 0, 6), 'Elbow_L': (-10, 0, 0)}
        golpe(editor, grupos, 'Cast_Big', [(0, R), (0.35, alto), (0.65, alto), (0.8, lanca), (1.2, R)])
    elif classe == 'patrulheira':
        # Arco na esquerda: braço esquerdo estica à frente, a direita puxa a corda até o queixo e solta.
        estica = {'Body': (4, 28, 0), 'Head': (-2, -26, 0), 'Shoulder_L': (-88, 0, 0), 'Elbow_L': (-4, 0, 0),
                  'Shoulder_R': (-88, 0, -20), 'Elbow_R': (-140, 0, 0), 'Wrist_R': (0, 0, 0)}
        solta = dict(estica, Shoulder_R=(-80, 0, -40), Elbow_R=(-100, 0, 0))
        golpe(editor, grupos, 'Shoot_Bow', [(0, R), (0.1, estica), (0.18, solta), (0.3, R)])
        para_cima = {'Body': (-20, 20, 0), 'Head': (-30, -14, 0), 'Shoulder_L': (-150, 0, 0), 'Elbow_L': (-4, 0, 0),
                     'Shoulder_R': (-150, 0, -16), 'Elbow_R': (-140, 0, 0)}
        golpe(editor, grupos, 'Shoot_Up', [(0, R), (0.3, para_cima), (0.55, para_cima),
                                          (0.62, dict(para_cima, Shoulder_R=(-130, 0, -40), Elbow_R=(-90, 0, 0))), (0.9, R)])
    elif classe == 'paladino':
        # Bênção do martelo: ergue o martelo à frente do rosto, pausa e baixa num golpe.
        ergue = {'Body': (-8, 0, 0), 'Head': (-12, 0, 0), 'Shoulder_R': (-140, 0, -4), 'Elbow_R': (-40, 0, 0),
                 'Shoulder_L': (-60, 0, 30), 'Elbow_L': (-110, 0, 0)}
        bate = {'Body': (26, 0, 0), 'Head': (6, 0, 0), 'Shoulder_R': (-50, 0, -4), 'Elbow_R': (-10, 0, 0),
                'Shoulder_L': (-20, 0, 20), 'Elbow_L': (-60, 0, 0)}
        golpe(editor, grupos, 'Hammer_Bless', [(0, R), (0.3, ergue), (0.55, ergue), (0.68, bate), (1.0, R)])
        # Escudo da fé: as duas mãos sobem por cima dos ombros, puxam o escudo e o cravam à frente.
        costas = {'Body': (-6, 0, 0), 'Shoulder_L': (-175, 0, 20), 'Elbow_L': (-120, 0, 0),
                  'Shoulder_R': (-175, 0, -20), 'Elbow_R': (-120, 0, 0)}
        crava = {'Body': (30, 0, 0), 'Head': (10, 0, 0), 'Shoulder_L': (-60, 0, 14), 'Elbow_L': (-30, 0, 0),
                 'Shoulder_R': (-60, 0, -14), 'Elbow_R': (-30, 0, 0)}
        golpe(editor, grupos, 'Raise_Shield', [(0, R), (0.3, costas), (0.55, crava), (0.75, crava), (0.9, R)])
    elif classe == 'bardo':
        # Alaúde na frente do peito: esquerda segura o braço do instrumento, direita dedilha na caixa.
        toca = []
        for i in range(9):
            t = 0.9 * i / 8
            d = 1 if i % 2 else -1
            toca.append((t, {'Body': (6, 8 + 2 * d, 0), 'Head': (-2 + 3 * (i % 4 == 1), -10, 4 * d),
                             'Shoulder_L': (-55, 30, 30), 'Elbow_L': (-80, 0, 0), 'Wrist_L': (-20, 0, 0),
                             'Shoulder_R': (-20, -10, -12), 'Elbow_R': (-95, 0, 0), 'Wrist_R': (16 * d, 0, 0)}))
        golpe(editor, grupos, 'Play_Lute', toca, loop=True)
        # Balada da Taverna: ergue o alaúde acima da cabeça e gira o tronco.
        alto = {'Body': (-10, 0, 0), 'Head': (-20, 0, 0), 'Shoulder_L': (-165, 0, 14), 'Elbow_L': (-20, 0, 0),
                'Shoulder_R': (-160, 0, -14), 'Elbow_R': (-30, 0, 0)}
        golpe(editor, grupos, 'Play_Big', [(0, R), (0.3, alto), (0.65, dict(alto, Body=(-10, 120, 0))),
                                         (1.0, dict(alto, Body=(-10, 240, 0))), (1.2, dict(alto, Body=(-10, 360, 0))), (1.4, R)])


def ciclos(editor, grupos, classe=None):
    for args in (('Idle', 2.4, 0), ('Run', .62, 1), ('Sprint', .5, 1.16)):
        _ciclo(editor, grupos, *args)
    for name, duration, power in (('Run', .62, 1), ('Sprint', .5, 1.16)):
        _ciclo(editor, grupos, name + '_Strafe_L', duration, power, -1)
        _ciclo(editor, grupos, name + '_Strafe_R', duration, power, 1)
    _ataque(editor, grupos)
    _vitoria(editor, grupos)
    if classe:
        ataques(editor, grupos, classe)
