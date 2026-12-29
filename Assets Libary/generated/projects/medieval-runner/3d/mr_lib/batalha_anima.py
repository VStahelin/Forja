"""Clipes de batalha (23/12/2026), somados aos modelos originais sem mexer nos clipes que já existiam.

Heróis: Hurt e Fall_Hole (queda no buraco da Ponte) em todos. Guerreiro: Axe_Sweep_L, Axe_Sweep_R, Axe_Chop e as variações (Axe_Cross, Axe_Upper,
Axe_Thrust, Shield_Bash, Axe_Spin, Axe_Quake), Roll_L, Roll_R e Roll_B (rolagem do dash para os lados e para trás), golpes de perto com o machado na mão esquerda. O jogo estica o tempo deles para casar com o acerto (scripts/hero_combat.gd): a lâmina entra em
GOLPE_ENTRA e termina o arco em GOLPE_SAI. Patrulheira: tiros (Shoot_Bow, Shoot_Bow_B, Shoot_Fan, Shoot_Crossbow, Bow_Draw,
Shoot_Full, Shoot_Up), adaga (Dagger_Slash, Dagger_Back, Dagger_Stab) e esquivas (Roll_L, Roll_R, Roll_B e Roll_F).
Inimigos: Windup (arma e segura) e Strike (solta), Hit_L, Hit_R e Hit_F (reação para cada lado), Death_Fly,
Death_Spin e Death_Slam. O deslocamento pelo chão fica com o jogo.
"""
from mr_lib.inimigos_anima import QUEDA

GOLPE_ENTRA, GOLPE_SAI, GOLPE_FIM = .145, .24, .5
EASE = {'lin': lambda u: u, 'in': lambda u: u * u, 'out': lambda u: 1 - (1 - u) ** 2, 'io': lambda u: u * u * (3 - 2 * u)}


def _par(v):
    return v if isinstance(v[0], tuple) else (v, (0, 0, 0))


def _mistura(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b))


def suave(editor, grupos, nome, quadros, fps=40):
    """quadros: (tempo, {junta: rotação ou (rotação, posição)}, ease). Amostra denso, então giro acima de 180° e
    aceleração chegam ao GLB como foram desenhados. Junta ausente num quadro fica em zero."""
    clip = editor.animation(nome, duration=quadros[-1][0], loop=False)
    juntas = sorted({j for q in quadros for j in q[1] if j in grupos})
    move = {j for q in quadros for j, v in q[1].items() if isinstance(v[0], tuple)}
    tempos = {q[0] for q in quadros}
    n = round(quadros[-1][0] * fps)
    tempos |= {round(quadros[-1][0] * i / n, 4) for i in range(n + 1)}
    limpos = []
    for t in sorted(tempos):
        if not limpos or t - limpos[-1] > .004:
            limpos.append(t)
        elif t in {q[0] for q in quadros}:
            limpos[-1] = t
    for t in limpos:
        k = next(i for i in range(1, len(quadros)) if t <= quadros[i][0] + 1e-6)
        a, b = quadros[k - 1], quadros[k]
        u = EASE[b[2] if len(b) > 2 else 'io'](max(0, min(1, (t - a[0]) / (b[0] - a[0]))))
        for j in juntas:
            (ra, pa), (rb, pb) = _par(a[1].get(j, (0, 0, 0))), _par(b[1].get(j, (0, 0, 0)))
            clip.group(j).key(t, rotation=_mistura(ra, rb, u))
            if j in move:
                clip.group(j).key(t, position=_mistura(pa, pb, u))


# ---------------------------------------------------------------- heróis
# Só tronco, cabeça e braços: entram por cima da corrida.
def _guerreiro(editor, g):
    base = {'Body': (8, 0, 0), 'Head': (-4, 0, 0), 'Shoulder_L': (-12, 0, 12), 'Elbow_L': (-40, 0, 0), 'Wrist_L': (72, 0, 0),
            'Shoulder_R': (-6, 0, -22), 'Elbow_R': (-45, 0, 0)}
    # 1: da esquerda para a direita. O machado sai bem para fora do ombro, onde a câmera de trás o vê.
    arma = {'Body': (-4, 46, -8), 'Head': (0, -30, 0), 'Shoulder_L': (-96, 74, 0), 'Elbow_L': (-52, 0, 0), 'Wrist_L': (104, 0, 0),
            'Shoulder_R': (-46, 0, -18), 'Elbow_R': (-62, 0, 0)}
    entra = {'Body': (10, 24, -4), 'Head': (-4, -14, 0), 'Shoulder_L': (-90, 44, 0), 'Elbow_L': (-8, 0, 0), 'Wrist_L': (150, 0, 0),
             'Shoulder_R': (-20, 0, -34), 'Elbow_R': (-50, 0, 0)}
    sai = {'Body': (15, -42, 6), 'Head': (-6, 26, 0), 'Shoulder_L': (-82, -58, 0), 'Elbow_L': (-6, 0, 0), 'Wrist_L': (164, 0, 0),
           'Shoulder_R': (34, 0, -46), 'Elbow_R': (-40, 0, 0)}
    passa = {'Body': (12, -54, 9), 'Head': (-4, 34, 0), 'Shoulder_L': (-88, -82, 0), 'Elbow_L': (-26, 0, 0), 'Wrist_L': (150, 0, 0),
             'Shoulder_R': (40, 0, -50), 'Elbow_R': (-46, 0, 0)}
    suave(editor, g, 'Axe_Sweep_L', [(0, base), (.1, arma, 'out'), (GOLPE_ENTRA, entra, 'in'), (GOLPE_SAI, sai, 'lin'), (.33, passa, 'out'), (GOLPE_FIM, base)], 60)
    # 2: revés, da direita para a esquerda, subindo.
    arma = {'Body': (10, -52, 6), 'Head': (-4, 34, 0), 'Shoulder_L': (-84, -84, 0), 'Elbow_L': (-58, 0, 0), 'Wrist_L': (112, 0, 0),
            'Shoulder_R': (30, 0, -40), 'Elbow_R': (-60, 0, 0)}
    entra = {'Body': (8, -26, 2), 'Head': (-4, 16, 0), 'Shoulder_L': (-78, -44, 0), 'Elbow_L': (-10, 0, 0), 'Wrist_L': (152, 0, 0),
             'Shoulder_R': (4, 0, -40), 'Elbow_R': (-50, 0, 0)}
    sai = {'Body': (2, 40, -8), 'Head': (-2, -24, 0), 'Shoulder_L': (-104, 62, 0), 'Elbow_L': (-4, 0, 0), 'Wrist_L': (166, 0, 0),
           'Shoulder_R': (-40, 0, -20), 'Elbow_R': (-56, 0, 0)}
    passa = {'Body': (-4, 52, -11), 'Head': (0, -32, 0), 'Shoulder_L': (-122, 84, 0), 'Elbow_L': (-20, 0, 0), 'Wrist_L': (150, 0, 0),
             'Shoulder_R': (-52, 0, -14), 'Elbow_R': (-64, 0, 0)}
    suave(editor, g, 'Axe_Sweep_R', [(0, base), (.1, arma, 'out'), (GOLPE_ENTRA, entra, 'in'), (GOLPE_SAI, sai, 'lin'), (.33, passa, 'out'), (GOLPE_FIM, base)], 60)
    # 3: de cima para baixo, com o corpo inteiro. Segura embaixo antes de voltar.
    arma = {'Body': (-24, 14, 0), 'Head': (6, -8, 0), 'Shoulder_L': (-186, 6, 0), 'Elbow_L': (-46, 0, 0), 'Wrist_L': (112, 0, 0),
            'Shoulder_R': (-104, 0, -40), 'Elbow_R': (-34, 0, 0)}
    entra = {'Body': (6, 4, 0), 'Head': (-4, -2, 0), 'Shoulder_L': (-128, 0, 0), 'Elbow_L': (-10, 0, 0), 'Wrist_L': (150, 0, 0),
             'Shoulder_R': (-40, 0, -50), 'Elbow_R': (-40, 0, 0)}
    sai = {'Body': (44, -14, 0), 'Head': (-26, 8, 0), 'Shoulder_L': (-62, -10, 0), 'Elbow_L': (-2, 0, 0), 'Wrist_L': (150, 0, 0),
           'Shoulder_R': (48, 0, -44), 'Elbow_R': (-30, 0, 0)}
    passa = {'Body': (39, -12, 0), 'Head': (-22, 6, 0), 'Shoulder_L': (-58, -10, 0), 'Elbow_L': (-10, 0, 0), 'Wrist_L': (142, 0, 0),
             'Shoulder_R': (40, 0, -42), 'Elbow_R': (-34, 0, 0)}
    suave(editor, g, 'Axe_Chop', [(0, base), (.105, arma, 'out'), (GOLPE_ENTRA, entra, 'in'), (GOLPE_SAI - .03, sai, 'lin'), (.35, passa, 'out'), (GOLPE_FIM, base)], 60)

    _guerreiro_variacoes(editor, g, base)
    _rolagem(editor, g, base)


def _guerreiro_variacoes(editor, g, base):
    """Golpes que variam as sequências (23/12/2026). Mesmos tempos dos três primeiros: o jogo troca um pelo outro."""
    def golpe(nome, arma, entra, sai, passa, fim_do_arco=GOLPE_SAI, segura=.33):
        suave(editor, g, nome, [(0, base), (.1, arma, 'out'), (GOLPE_ENTRA, entra, 'in'), (fim_do_arco, sai, 'lin'), (segura, passa, 'out'), (GOLPE_FIM, base)], 60)

    # Diagonal: sai de cima do ombro direito e rasga até embaixo, à esquerda.
    golpe('Axe_Cross',
          {'Body': (-16, -44, -10), 'Head': (4, 30, 0), 'Shoulder_L': (-166, -58, 0), 'Elbow_L': (-62, 0, 0), 'Wrist_L': (108, 0, 0), 'Shoulder_R': (34, 0, -48), 'Elbow_R': (-50, 0, 0)},
          {'Body': (6, -16, -2), 'Head': (-4, 12, 0), 'Shoulder_L': (-126, -30, 0), 'Elbow_L': (-10, 0, 0), 'Wrist_L': (150, 0, 0), 'Shoulder_R': (4, 0, -46), 'Elbow_R': (-46, 0, 0)},
          {'Body': (32, 40, 12), 'Head': (-20, -26, 0), 'Shoulder_L': (-44, 58, 0), 'Elbow_L': (-4, 0, 0), 'Wrist_L': (160, 0, 0), 'Shoulder_R': (-54, 0, -26), 'Elbow_R': (-60, 0, 0)},
          {'Body': (30, 52, 14), 'Head': (-18, -34, 0), 'Shoulder_L': (-18, 66, 10), 'Elbow_L': (-18, 0, 0), 'Wrist_L': (146, 0, 0), 'Shoulder_R': (-62, 0, -20), 'Elbow_R': (-66, 0, 0)})
    # Gancho: agacha com o machado atrás do quadril e sobe estourando o queixo.
    golpe('Axe_Upper',
          {'Body': (36, 34, 8), 'Head': (-28, -24, 0), 'Shoulder_L': (52, 14, 18), 'Elbow_L': (-24, 0, 0), 'Wrist_L': (120, 0, 0), 'Shoulder_R': (-70, 0, -22), 'Elbow_R': (-70, 0, 0)},
          {'Body': (22, 14, 4), 'Head': (-16, -10, 0), 'Shoulder_L': (-28, 6, 4), 'Elbow_L': (-6, 0, 0), 'Wrist_L': (148, 0, 0), 'Shoulder_R': (-40, 0, -34), 'Elbow_R': (-56, 0, 0)},
          {'Body': (-22, -26, -8), 'Head': (6, 16, 0), 'Shoulder_L': (-164, -12, 0), 'Elbow_L': (-4, 0, 0), 'Wrist_L': (156, 0, 0), 'Shoulder_R': (46, 0, -44), 'Elbow_R': (-34, 0, 0)},
          {'Body': (-28, -32, -10), 'Head': (10, 20, 0), 'Shoulder_L': (-192, -14, 0), 'Elbow_L': (-22, 0, 0), 'Wrist_L': (134, 0, 0), 'Shoulder_R': (52, 0, -46), 'Elbow_R': (-38, 0, 0)})
    # Estocada: recolhe o cotovelo e soca com a cabeça do machado, braço todo esticado.
    golpe('Axe_Thrust',
          {'Body': (4, 48, 0), 'Head': (-2, -40, 0), 'Shoulder_L': (48, 6, 16), 'Elbow_L': (-118, 0, 0), 'Wrist_L': (150, 0, 0), 'Shoulder_R': (-78, 0, -6), 'Elbow_R': (-34, 0, 0)},
          {'Body': (14, 10, 0), 'Head': (-8, -8, 0), 'Shoulder_L': (-50, 2, 4), 'Elbow_L': (-60, 0, 0), 'Wrist_L': (164, 0, 0), 'Shoulder_R': (-20, 0, -30), 'Elbow_R': (-60, 0, 0)},
          {'Body': (22, -46, 0), 'Head': (-14, 38, 0), 'Shoulder_L': (-100, 34, 0), 'Elbow_L': (0, 0, 0), 'Wrist_L': (172, 0, 0), 'Shoulder_R': (52, 0, -30), 'Elbow_R': (-76, 0, 0)},
          {'Body': (20, -42, 0), 'Head': (-12, 34, 0), 'Shoulder_L': (-96, 32, 0), 'Elbow_L': (-6, 0, 0), 'Wrist_L': (168, 0, 0), 'Shoulder_R': (46, 0, -30), 'Elbow_R': (-72, 0, 0)}, .2)
    # Escudada: o broquel vai na frente, com o ombro e o peso atrás.
    golpe('Shield_Bash',
          {'Body': (6, -46, 0), 'Head': (-4, 36, 0), 'Shoulder_L': (-40, 0, 26), 'Elbow_L': (-70, 0, 0), 'Wrist_L': (84, 0, 0), 'Shoulder_R': (34, 0, -24), 'Elbow_R': (-112, 0, 0)},
          {'Body': (16, -6, 0), 'Head': (-8, 4, 0), 'Shoulder_L': (0, 0, 34), 'Elbow_L': (-60, 0, 0), 'Wrist_L': (84, 0, 0), 'Shoulder_R': (-50, 0, -8), 'Elbow_R': (-74, 0, 0)},
          {'Body': (26, 48, 0), 'Head': (-16, -38, 0), 'Shoulder_L': (50, 0, 40), 'Elbow_L': (-50, 0, 0), 'Wrist_L': (84, 0, 0), 'Shoulder_R': (-96, -34, 0), 'Elbow_R': (-8, 0, 0)},
          {'Body': (24, 44, 0), 'Head': (-14, -34, 0), 'Shoulder_L': (44, 0, 38), 'Elbow_L': (-54, 0, 0), 'Wrist_L': (84, 0, 0), 'Shoulder_R': (-92, -32, 0), 'Elbow_R': (-16, 0, 0)}, .2)
    # Redemoinho: braço aberto e tronco baixo. Quem gira o corpo inteiro é o jogo.
    aberto = {'Body': (18, 16, -10), 'Head': (-10, -10, 6), 'Shoulder_L': (-88, 84, 0), 'Elbow_L': (-2, 0, 0), 'Wrist_L': (166, 0, 0), 'Shoulder_R': (-30, 0, -74), 'Elbow_R': (-30, 0, 0)}
    golpe('Axe_Spin',
          {'Body': (14, 56, -6), 'Head': (-8, -44, 0), 'Shoulder_L': (-70, 88, 0), 'Elbow_L': (-50, 0, 0), 'Wrist_L': (110, 0, 0), 'Shoulder_R': (-70, 0, -10), 'Elbow_R': (-70, 0, 0)},
          aberto, aberto, dict(aberto, Body=(22, 0, -4)), GOLPE_SAI, .36)
    # Racha-chão: salta com os dois braços lá em cima e desce tudo.
    golpe('Axe_Quake',
          {'Body': (-34, 0, 0), 'Head': (12, 0, 0), 'Shoulder_L': (-204, -16, 0), 'Elbow_L': (-56, 0, 0), 'Wrist_L': (112, 0, 0), 'Shoulder_R': (-200, 22, 0), 'Elbow_R': (-60, 0, 0)},
          {'Body': (-10, 0, 0), 'Head': (0, 0, 0), 'Shoulder_L': (-160, -16, 0), 'Elbow_L': (-14, 0, 0), 'Wrist_L': (146, 0, 0), 'Shoulder_R': (-156, 24, 0), 'Elbow_R': (-24, 0, 0)},
          {'Body': (60, 0, 0), 'Head': (-40, 0, 0), 'Shoulder_L': (-56, -16, 0), 'Elbow_L': (0, 0, 0), 'Wrist_L': (150, 0, 0), 'Shoulder_R': (-54, 24, 0), 'Elbow_R': (-10, 0, 0)},
          {'Body': (56, 0, 0), 'Head': (-36, 0, 0), 'Shoulder_L': (-52, -16, 0), 'Elbow_L': (-6, 0, 0), 'Wrist_L': (144, 0, 0), 'Shoulder_R': (-50, 24, 0), 'Elbow_R': (-14, 0, 0)}, GOLPE_SAI - .03, .38)


# Rolagem do dash para o lado (28/12/2026). Corpo inteiro, ao contrário dos golpes: o jogo troca a corrida por ela.
# Deslocamento da bacia a cada 0,02 s, calculado sobre a malha para o ponto mais baixo encostar no chão e o corpo girar
# em volta do próprio centro. Mudou uma pose, precisa refazer a tabela.
ROLA_BACIA = [
    (0.0, -0.47, 0.0), (-0.38, -0.09, -0.36), (-2.23, -0.06, -1.02), (-4.26, -0.13, -1.4), (-4.89, 0.27, -1.06),
    (-3.2, 4.1, 0.12), (-0.47, 5.81, 1.32), (2.52, 3.47, 2.11), (4.59, 0.04, 2.83), (5.82, -1.79, 3.45), (6.02, -5.36,
    3.8), (5.18, -7.81, 3.72), (3.48, -7.23, 3.15), (1.24, -7.54, 2.14), (-0.75, -7.27, 0.8), (-1.5, -6.7, -0.51),
    (-1.61, -5.13, -1.33), (-1.56, -3.89, -1.68), (-1.51, -3.61, -1.71), (-1.17, -2.66, -1.49), (-0.66, -1.35, -1.02),
    (-0.25, -0.35, -0.49), (-0.05, -0.05, -0.14), (0.0, -0.27, -0.01), (0.0, -0.47, 0.0)]

ROLA_BACIA_TRAS = [
    (0.0, -0.47, 0.0), (0.0, -1.03, -0.27), (0.0, -4.14, -1.34), (0.0, -6.12, -2.58), (0.0, -6.75, -2.39), (0.0,
    -6.85, -0.59), (0.0, -7.89, 1.55), (0.0, -7.27, 3.75), (0.0, -7.32, 5.91), (0.0, -7.78, 7.5), (0.0, -3.73, 7.89),
    (0.0, -0.47, 7.02), (0.0, 2.09, 5.05), (0.0, 4.69, 2.38), (0.0, 3.68, -1.59), (0.0, -1.49, -4.17), (0.0, -2.35,
    -4.22), (0.0, -2.35, -3.7), (0.0, -2.29, -3.56), (0.0, -1.88, -2.99), (0.0, -1.31, -1.93), (0.0, -0.82, -0.9),
    (0.0, -0.55, -0.24), (0.0, -0.47, -0.02), (0.0, -0.47, 0.0)]


def _rolagem(editor, g, base):
    pe = dict(base, Body=(12, 0, 0), Head=(-8, 0, 0), Shoulder_R=(-12, 0, -14), Cape=(16, 0, 0), Hem=(8, 0, 0), Pelvis=(0, 0, 0),
              Hip_L=(-34, 0, 0), Knee_L=(40, 0, 0), Ankle_L=(-10, 0, 0), Hip_R=(16, 0, 0), Knee_R=(30, 0, 0), Ankle_R=(-20, 0, 0))
    mergulha = dict(pe, Pelvis=(38, 58, 0), Body=(30, 0, 0), Head=(14, 0, 0), Shoulder_L=(-104, 0, 14), Elbow_L=(-36, 0, 0),
                    Shoulder_R=(-104, 0, -14), Elbow_R=(-36, 0, 0), Hip_L=(-66, 0, 0), Knee_L=(70, 0, 0), Ankle_L=(10, 0, 0),
                    Hip_R=(-14, 0, 0), Knee_R=(34, 0, 0), Ankle_R=(20, 0, 0), Cape=(4, 0, 0), Hem=(2, 0, 0))
    bola = dict(pe, Pelvis=(128, 76, 0), Body=(60, 0, 0), Head=(44, 0, 0), Shoulder_L=(-66, 0, 8), Elbow_L=(-96, 0, 0),
                Shoulder_R=(-66, 0, -8), Elbow_R=(-96, 0, 0), Hip_L=(-112, 0, 6), Knee_L=(122, 0, 0), Ankle_L=(20, 0, 0),
                Hip_R=(-104, 0, -6), Knee_R=(118, 0, 0), Ankle_R=(20, 0, 0), Cape=(0, 0, 0), Hem=(0, 0, 0))
    agachado = dict(pe, Pelvis=(340, 26, 0), Body=(44, 0, 0), Head=(-14, 0, 0), Shoulder_L=(-30, 0, 26), Elbow_L=(-50, 0, 0),
                    Shoulder_R=(-30, 0, -30), Elbow_R=(-50, 0, 0), Hip_L=(-92, 0, 6), Knee_L=(104, 0, 0), Ankle_L=(8, 0, 0),
                    Hip_R=(-52, 0, -6), Knee_R=(100, 0, 0), Ankle_R=(-10, 0, 0), Cape=(10, 0, 0), Hem=(14, 0, 0))
    poses = [(0, pe), (.06, mergulha, 'out'), (.14, bola, 'lin'), (.26, dict(bola, Pelvis=(272, 62, 0)), 'lin'),
             (.35, agachado, 'out'), (.48, dict(pe, Pelvis=(360, 0, 0)), 'io')]
    esquerda, direita = [], []
    for i, (x, y, z) in enumerate(ROLA_BACIA):
        t = round(.02 * i, 2)
        k = next(k for k in range(1, len(poses)) if t <= poses[k][0] + 1e-6)
        a, b = poses[k - 1], poses[k]
        u = EASE[b[2]](min(1, (t - a[0]) / (b[0] - a[0])))
        pose = {j: _mistura(a[1][j], b[1][j], u) for j in pe}
        # A direita é a esquerda no espelho: troca os lados e inverte os giros em Y e Z.
        outra = {j[:-1] + {'L': 'R', 'R': 'L'}[j[-1]] if j[-2:] in ('_L', '_R') else j: (r[0], -r[1], -r[2]) for j, r in pose.items()}
        outra['Wrist_L'] = pose['Wrist_L']  # o machado fica na mão esquerda dos dois lados
        outra.pop('Wrist_R')
        esquerda.append((t, dict(pose, Pelvis=(pose['Pelvis'], (x, y, z))), 'lin'))
        direita.append((t, dict(outra, Pelvis=(outra['Pelvis'], (-x, y, z))), 'lin'))
    suave(editor, g, 'Roll_L', esquerda, 50)
    suave(editor, g, 'Roll_R', direita, 50)

    # Para trás: senta, passa por cima das costas e dos ombros e cai agachado, sem virar de lado.
    senta = dict(pe, Pelvis=(-14, 0, 0), Body=(44, 0, 0), Head=(18, 0, 0), Shoulder_L=(-52, 0, 12), Elbow_L=(-70, 0, 0),
                 Shoulder_R=(-52, 0, -12), Elbow_R=(-70, 0, 0), Hip_L=(-88, 0, 5), Knee_L=(104, 0, 0), Ankle_L=(-6, 0, 0),
                 Hip_R=(-80, 0, -5), Knee_R=(100, 0, 0), Ankle_R=(-6, 0, 0), Cape=(4, 0, 0), Hem=(0, 0, 0))
    bola = dict(senta, Pelvis=(-108, 0, 0), Body=(62, 0, 0), Head=(46, 0, 0), Shoulder_L=(-60, 0, 8), Elbow_L=(-100, 0, 0),
                Shoulder_R=(-60, 0, -8), Elbow_R=(-100, 0, 0), Hip_L=(-114, 0, 6), Knee_L=(120, 0, 0), Ankle_L=(20, 0, 0),
                Hip_R=(-108, 0, -6), Knee_R=(116, 0, 0), Ankle_R=(20, 0, 0), Cape=(0, 0, 0))
    agachado = dict(pe, Pelvis=(-346, 0, 0), Body=(40, 0, 0), Head=(-30, 0, 0), Shoulder_L=(-24, 0, 34), Elbow_L=(-50, 0, 0),
                    Shoulder_R=(-24, 0, -36), Elbow_R=(-50, 0, 0), Hip_L=(-96, 0, 8), Knee_L=(96, 0, 0), Ankle_L=(-14, 0, 0),
                    Hip_R=(-40, 0, -8), Knee_R=(98, 0, 0), Ankle_R=(-40, 0, 0), Cape=(8, 0, 0), Hem=(10, 0, 0))
    poses = [(0, pe), (.07, senta, 'out'), (.15, bola, 'lin'), (.27, dict(bola, Pelvis=(-262, 0, 0)), 'lin'),
             (.35, agachado, 'out'), (.48, dict(pe, Pelvis=(-360, 0, 0)), 'io')]
    tras = []
    for i, bacia in enumerate(ROLA_BACIA_TRAS):
        t = round(.02 * i, 2)
        k = next(k for k in range(1, len(poses)) if t <= poses[k][0] + 1e-6)
        a, b = poses[k - 1], poses[k]
        u = EASE[b[2]](min(1, (t - a[0]) / (b[0] - a[0])))
        pose = {j: _mistura(a[1][j], b[1][j], u) for j in pe}
        tras.append((t, dict(pose, Pelvis=(pose['Pelvis'], bacia)), 'lin'))
    suave(editor, g, 'Roll_B', tras, 50)


def _dor(editor, g):
    base = {'Body': (8, 0, 0), 'Head': (-4, 0, 0), 'Shoulder_L': (-12, 0, 12), 'Elbow_L': (-40, 0, 0), 'Shoulder_R': (-12, 0, -12), 'Elbow_R': (-40, 0, 0)}
    leva = {'Body': (-20, 22, 10), 'Head': (-24, -20, -8), 'Shoulder_L': (24, 0, 48), 'Elbow_L': (-60, 0, 0), 'Shoulder_R': (-30, 0, -52), 'Elbow_R': (-70, 0, 0)}
    curva = {'Body': (24, 8, 4), 'Head': (16, -6, 0), 'Shoulder_L': (-20, 0, 22), 'Elbow_L': (-70, 0, 0), 'Shoulder_R': (-34, 0, -14), 'Elbow_R': (-84, 0, 0)}
    suave(editor, g, 'Hurt', [(0, base), (.06, leva, 'out'), (.2, curva), (.36, base)])


def _adaga(editor, g):
    """Adaga da Patrulheira, na mão direita (o arco segue na esquerda, recolhido). Mesmos tempos do machado, mas
    curta e rápida: o cotovelo trabalha mais que o ombro. O punho em 80 alinha a lâmina com o antebraço."""
    base = {'Body': (8, 0, 0), 'Head': (-4, 0, 0), 'Shoulder_L': (-12, 0, 20), 'Elbow_L': (-70, 0, 0), 'Shoulder_R': (-12, 0, -12), 'Elbow_R': (-50, 0, 0), 'Wrist_R': (20, 0, 0)}
    arco = {'Shoulder_L': (28, 0, 40), 'Elbow_L': (-70, 0, 0)}

    def golpe(nome, arma, entra, sai, passa):
        poses = [dict(arco, **p) for p in (arma, entra, sai, passa)]
        suave(editor, g, nome, [(0, base), (.1, poses[0], 'out'), (GOLPE_ENTRA, poses[1], 'in'), (GOLPE_SAI, poses[2], 'lin'), (.33, poses[3], 'out'), (GOLPE_FIM, base)], 60)

    # Talho: abre o braço direito e corta para a esquerda.
    golpe('Dagger_Slash',
          {'Body': (0, -46, 6), 'Head': (0, 32, 0), 'Shoulder_R': (-92, -70, 0), 'Elbow_R': (-70, 0, 0), 'Wrist_R': (30, 0, 0)},
          {'Body': (12, -20, 2), 'Head': (-6, 12, 0), 'Shoulder_R': (-88, -40, 0), 'Elbow_R': (-14, 0, 0), 'Wrist_R': (76, 0, 0)},
          {'Body': (18, 42, -6), 'Head': (-8, -28, 0), 'Shoulder_R': (-80, 52, 0), 'Elbow_R': (-10, 0, 0), 'Wrist_R': (84, 0, 0)},
          {'Body': (14, 52, -8), 'Head': (-6, -34, 0), 'Shoulder_R': (-84, 74, 0), 'Elbow_R': (-44, 0, 0), 'Wrist_R': (70, 0, 0)})
    # Volta: do ombro esquerdo para fora, subindo.
    golpe('Dagger_Back',
          {'Body': (14, 50, -6), 'Head': (-6, -34, 0), 'Shoulder_R': (-82, 76, 0), 'Elbow_R': (-84, 0, 0), 'Wrist_R': (40, 0, 0)},
          {'Body': (10, 24, -2), 'Head': (-4, -14, 0), 'Shoulder_R': (-78, 40, 0), 'Elbow_R': (-18, 0, 0), 'Wrist_R': (78, 0, 0)},
          {'Body': (2, -42, 8), 'Head': (-2, 28, 0), 'Shoulder_R': (-108, -58, 0), 'Elbow_R': (-6, 0, 0), 'Wrist_R': (86, 0, 0)},
          {'Body': (-4, -50, 10), 'Head': (0, 34, 0), 'Shoulder_R': (-124, -76, 0), 'Elbow_R': (-26, 0, 0), 'Wrist_R': (70, 0, 0)})
    # Furo: recolhe no quadril e estoca com o corpo atrás.
    golpe('Dagger_Stab',
          {'Body': (4, -50, 0), 'Head': (-2, 40, 0), 'Shoulder_R': (46, 0, -16), 'Elbow_R': (-112, 0, 0), 'Wrist_R': (10, 0, 0)},
          {'Body': (16, -8, 0), 'Head': (-8, 6, 0), 'Shoulder_R': (-48, 0, -6), 'Elbow_R': (-56, 0, 0), 'Wrist_R': (60, 0, 0)},
          {'Body': (26, 48, 0), 'Head': (-16, -38, 0), 'Shoulder_R': (-100, -36, 0), 'Elbow_R': (0, 0, 0), 'Wrist_R': (88, 0, 0)},
          {'Body': (24, 44, 0), 'Head': (-14, -34, 0), 'Shoulder_R': (-96, -34, 0), 'Elbow_R': (-8, 0, 0), 'Wrist_R': (84, 0, 0)})


def _arco(editor, g):
    """Tiros da Patrulheira. O arco fica na mão esquerda e a direita puxa a corda até o rosto. Nos tiros rápidos a flecha
    sai no começo do clipe, então a corda já está puxada em 0,03 s; o resto é a mão voltando para a aljava."""
    base = {'Body': (8, 0, 0), 'Head': (-4, 0, 0), 'Shoulder_L': (-10, 0, 10), 'Elbow_L': (-40, 0, 0), 'Wrist_L': (0, 0, 0),
            'Shoulder_R': (-10, 0, -10), 'Elbow_R': (-40, 0, 0), 'Wrist_R': (0, 0, 0)}
    puxa = {'Body': (4, -30, 0), 'Head': (-2, 28, 0), 'Shoulder_L': (-90, 28, 0), 'Elbow_L': (-2, 0, 0), 'Wrist_L': (0, 0, 0),
            'Shoulder_R': (-86, -46, 0), 'Elbow_R': (-142, 0, 0), 'Wrist_R': (0, 0, 0)}
    solta = dict(puxa, Body=(2, -36, 0), Head=(-2, 33, 0), Shoulder_L=(-94, 34, 0), Shoulder_R=(-84, -78, 0), Elbow_R=(-88, 0, 0))
    # A mão direita passa por cima do ombro e pega a próxima flecha nas costas.
    aljava = dict(base, Body=(6, -14, -4), Head=(-2, 12, 0), Shoulder_L=(-58, 12, 4), Elbow_L=(-22, 0, 0),
                  Shoulder_R=(-168, 0, -26), Elbow_R=(-122, 0, 0))
    suave(editor, g, 'Shoot_Bow', [(0, dict(base, Shoulder_L=(-50, 12, 4), Shoulder_R=(-62, -10, -8), Elbow_R=(-96, 0, 0))), (.03, puxa, 'out'),
                                   (.08, solta, 'out'), (.19, aljava), (.32, base)], 60)
    # O mesmo tiro com o arco deitado e o corpo mais baixo, para a rajada não repetir a pose.
    deita = {'Wrist_L': (0, -38, 0), 'Body': (15, -22, 7), 'Head': (-9, 20, -4)}
    suave(editor, g, 'Shoot_Bow_B', [(0, dict(base, Shoulder_L=(-46, 10, 4), Shoulder_R=(-54, -10, -8), Elbow_R=(-96, 0, 0))), (.03, dict(puxa, Shoulder_L=(-80, 20, 0), Shoulder_R=(-72, -50, 0), **deita), 'out'),
                                     (.08, dict(solta, Shoulder_L=(-84, 26, 0), Shoulder_R=(-68, -84, 0), **deita), 'out'), (.19, dict(aljava, Wrist_L=(0, -14, 0))), (.32, base)], 60)
    # Leque: arco na horizontal, na altura do peito, com três flechas na corda.
    leque = {'Wrist_L': (0, -84, 0), 'Body': (14, -26, 0), 'Head': (-8, 24, 0)}
    suave(editor, g, 'Shoot_Fan', [(0, dict(base, Shoulder_L=(-44, 10, 4), Shoulder_R=(-50, -10, -8), Elbow_R=(-92, 0, 0), Wrist_L=(0, -50, 0))), (.03, dict(puxa, Shoulder_L=(-80, 24, 0), Shoulder_R=(-62, -54, 0), **leque), 'out'),
                                   (.09, dict(solta, Shoulder_L=(-88, 30, 0), Shoulder_R=(-58, -92, 0), Elbow_R=(-46, 0, 0), **leque), 'out'), (.21, dict(aljava, Wrist_L=(0, -30, 0))), (.36, base)], 60)
    # Besta: coronha no ombro, coice para trás e a mão direita rearma a corda.
    mira = {'Body': (10, -20, 0), 'Head': (0, 18, 6), 'Shoulder_L': (-78, 22, 0), 'Elbow_L': (-24, 0, 0), 'Wrist_L': (12, 0, 0),
            'Shoulder_R': (-58, 6, -6), 'Elbow_R': (-78, 0, 0), 'Wrist_R': (0, 0, 0)}
    coice = dict(mira, Body=(-10, -27, 0), Head=(4, 25, 4), Shoulder_L=(-98, 20, 0), Elbow_L=(-42, 0, 0), Shoulder_R=(-66, 0, -14), Elbow_R=(-104, 0, 0))
    encaixa = dict(mira, Body=(20, -6, 0), Head=(16, 6, 0), Shoulder_L=(-46, 8, 4), Elbow_L=(-50, 0, 0), Shoulder_R=(-56, 40, -4), Elbow_R=(-40, 0, 0))
    arma = dict(encaixa, Body=(8, -14, 0), Shoulder_R=(-24, 34, -14), Elbow_R=(-112, 0, 0))
    suave(editor, g, 'Shoot_Crossbow', [(0, mira), (.05, coice, 'out'), (.17, mira), (.3, encaixa), (.42, arma, 'in'), (.58, base)], 60)
    # Tiro cheio: Bow_Draw é a força (o jogo para no quadro que corresponde à carga) e Shoot_Full é a soltura.
    pega = dict(base, Body=(10, -8, 0), Head=(-4, 6, 0), Shoulder_L=(-48, 8, 6), Elbow_L=(-30, 0, 0), Shoulder_R=(-46, 34, -8), Elbow_R=(-46, 0, 0))
    meio = dict(puxa, Body=(6, -24, 0), Head=(-3, 22, 0), Shoulder_L=(-84, 22, 0), Elbow_L=(-6, 0, 0), Shoulder_R=(-86, -8, 0), Elbow_R=(-84, 0, 0))
    cheio = dict(puxa, Body=(-3, -44, -3), Head=(1, 41, 3), Shoulder_L=(-92, 42, 0), Shoulder_R=(-90, -50, 0), Elbow_R=(-150, 0, 0))
    suave(editor, g, 'Bow_Draw', [(0, base), (.14, pega, 'out'), (.38, meio), (.7, cheio, 'out')], 40)
    voa = dict(cheio, Body=(-9, -54, -5), Head=(4, 50, 4), Shoulder_L=(-102, 50, 0), Shoulder_R=(-88, -94, 0), Elbow_R=(-30, 0, 0))
    assenta = dict(voa, Body=(12, -34, 0), Head=(-6, 31, 0), Shoulder_L=(-80, 30, 0), Elbow_L=(-12, 0, 0), Shoulder_R=(-50, -60, 0), Elbow_R=(-60, 0, 0))
    suave(editor, g, 'Shoot_Full', [(0, cheio), (.05, voa, 'out'), (.17, dict(voa, Body=(-5, -50, -4)), 'lin'), (.3, assenta), (.46, base)], 60)
    # Chuva de flechas: abaixa, abre o peito para o céu e solta.
    baixo = dict(puxa, Body=(26, -16, 0), Head=(-10, 12, 0), Shoulder_L=(-60, 14, 0), Elbow_L=(-14, 0, 0), Shoulder_R=(-58, 0, -6), Elbow_R=(-80, 0, 0))
    ceu = dict(puxa, Body=(-24, -26, 0), Head=(-26, 20, 0), Shoulder_L=(-140, 24, 0), Shoulder_R=(-128, -44, 0), Elbow_R=(-134, 0, 0))
    suave(editor, g, 'Shoot_Up', [(0, base), (.1, baixo, 'out'), (.24, ceu, 'out'), (.32, dict(ceu, Body=(-27, -28, 0)), 'lin'),
                                  (.38, dict(ceu, Body=(-30, -34, 0), Shoulder_L=(-148, 28, 0), Shoulder_R=(-120, -80, 0), Elbow_R=(-60, 0, 0)), 'out'),
                                  (.52, dict(ceu, Body=(-12, -26, 0), Shoulder_L=(-112, 20, 0), Shoulder_R=(-66, -50, 0), Elbow_R=(-60, 0, 0))), (.7, base)], 60)


class _Chao:
    """Mede a malha numa pose, para pôr o ponto mais baixo no chão sem tabela escrita à mão."""

    def __init__(self, editor):
        from lib.kinematics import IDENTITY, Rig, rot_zyx, mv, add, scale
        self.mv, self.add, self.scale, self.I = mv, add, scale, IDENTITY
        dados = editor._data
        self.rig = Rig.from_document(dados)
        self.nomes = {n.name: u for u, n in self.rig.nodes.items()}
        malhas = {e['uuid']: e for e in dados['elements'] if e.get('vertices')}
        self.pontos = {}

        def visita(no, pai):
            if isinstance(no, str):
                e = malhas.get(no)
                if e and pai:
                    r = rot_zyx(e.get('rotation') or (0, 0, 0))
                    self.pontos.setdefault(pai, []).extend(add(tuple(e['origin']), mv(r, tuple(v))) for v in e['vertices'].values())
                return
            for f in no.get('children', []):
                visita(f, no['uuid'])
        for raiz in dados['outliner']:
            visita(raiz, None)
        # Pano dobra no chão: capa e barra não seguram o corpo no alto.
        self.pano = {self.nomes.get('Cape'), self.nomes.get('Hem')}
        # O rosto tem muitos blocos pequenos e puxaria o centro do corpo para a frente: ele inteiro pesa como as 14
        # peças fixas (8 pontos cada) que substituiu, para a esquiva não mudar quando o rosto muda.
        self.rosto = {u for n, u in self.nomes.items() if n.split('_')[0] in ('Face', 'Jaw', 'Brow', 'Lid', 'Eye', 'Cheek', 'Mouth')}
        self.peso = 14 * 8 / max(1, sum(len(v) for u, v in self.pontos.items() if u in self.rosto))

    def medir(self, pose):
        """(altura do ponto mais baixo, centro x, centro z) com a bacia no lugar de repouso."""
        frames = self.rig.fk({self.nomes[j]: {'rotation': r} for j, r in pose.items() if j in self.nomes})
        baixo, somas, n = 1e9, [0.0, 0.0], 0
        for uid, pts in self.pontos.items():
            if uid in self.pano:
                continue
            q = frames[uid].compose(self.I, self.scale(self.rig.nodes[uid].origin, -1.0))
            peso = self.peso if uid in self.rosto else 1
            for v in pts:
                w = self.add(q.origin, self.mv(q.linear, v))
                baixo = min(baixo, w[1]); somas[0] += w[0] * peso; somas[1] += w[2] * peso; n += peso
        return baixo, somas[0] / n, somas[1] / n


def _esquivas(editor, g):
    """Rolagens da Patrulheira, corpo inteiro. Para os lados ela mergulha esticada, rola no ombro e já sai de joelho com o
    arco puxado; para trás é um mortal; para a frente ela desliza de joelho por baixo do golpe. Sair com a corda
    puxada é o aviso de que o próximo tiro vai cheio."""
    chao = _Chao(editor)
    pe = {'Pelvis': (0, 0, 0), 'Body': (12, 0, 0), 'Head': (-8, 0, 0), 'Shoulder_L': (-10, 0, 10), 'Elbow_L': (-40, 0, 0), 'Wrist_L': (0, 0, 0),
          'Shoulder_R': (-10, 0, -10), 'Elbow_R': (-40, 0, 0), 'Wrist_R': (0, 0, 0), 'Cape': (16, 0, 0), 'Hem': (8, 0, 0),
          'Hip_L': (-34, 0, 0), 'Knee_L': (40, 0, 0), 'Ankle_L': (-10, 0, 0), 'Hip_R': (16, 0, 0), 'Knee_R': (30, 0, 0), 'Ankle_R': (-20, 0, 0)}
    mira = {'Shoulder_L': (-90, 30, 0), 'Elbow_L': (-2, 0, 0), 'Shoulder_R': (-86, -46, 0), 'Elbow_R': (-142, 0, 0)}

    def clipe(nome, poses, salto=()):
        """salto: (começo, fim, altura) do arco no ar, somado ao apoio no chão."""
        nomes = [j for j in pe if j in g]
        fim = poses[-1][0]
        n = round(fim / .02)
        linhas = []
        b0, x0, z0 = chao.medir({j: pe[j] for j in nomes})
        for i in range(n + 1):
            t = round(fim * i / n, 4)
            k = next(k for k in range(1, len(poses)) if t <= poses[k][0] + 1e-6)
            a, b = poses[k - 1], poses[k]
            u = EASE[b[2]](min(1, (t - a[0]) / (b[0] - a[0])))
            pose = {j: _mistura(a[1][j], b[1][j], u) for j in nomes}
            baixo, x, z = chao.medir(pose)
            ar = 0
            for ini, sai, alto in salto:
                if ini < t < sai:
                    f = (t - ini) / (sai - ini)
                    ar += alto * 4 * f * (1 - f)
            linhas.append([t, pose, x0 - x, ar - baixo, z0 - z])
        # Alisa o caminho da bacia, para o apoio trocar de pé para ombro sem tranco.
        quadros = []
        for i, (t, pose, *_r) in enumerate(linhas):
            v = [linhas[max(0, min(n, i + d))][2:] for d in (-1, 0, 1)]
            bacia = tuple(v[0][c] * .25 + v[1][c] * .5 + v[2][c] * .25 for c in range(3)) if 0 < i < n else tuple(v[1])
            quadros.append((t, dict(pose, Pelvis=(pose['Pelvis'], bacia)), 'lin'))
        suave(editor, g, nome, quadros, 50)

    def lado(s):
        """s = 1 rola para a esquerda dela, -1 para a direita. O arco fica na mão esquerda nos dois."""
        def p(**k):
            d = dict(pe, **k)
            if s > 0:
                return d
            o = {}
            for j, (x, y, z) in d.items():
                if j[:-1].endswith('_') and j.split('_')[0] in ('Hip', 'Knee', 'Ankle'):
                    j = j[:-1] + ('R' if j[-1] == 'L' else 'L')
                    o[j] = (x, -y, -z)
                elif j in ('Pelvis', 'Cape', 'Hem'):
                    o[j] = (x, -y, -z)
                else:
                    o[j] = (x, y, z)
            return o
        mergulha = p(Pelvis=(62, 70, 0), Body=(2, 0, 0), Head=(-20, 0, 0), Shoulder_L=(-158, 0, 10), Elbow_L=(-12, 0, 0), Shoulder_R=(-150, 0, -12), Elbow_R=(-16, 0, 0),
                     Hip_L=(-20, 0, 4), Knee_L=(26, 0, 0), Ankle_L=(30, 0, 0), Hip_R=(24, 0, -4), Knee_R=(14, 0, 0), Ankle_R=(34, 0, 0), Cape=(2, 0, 0), Hem=(0, 0, 0))
        bola = p(Pelvis=(150, 82, 0), Body=(58, 0, 0), Head=(46, 0, 0), Shoulder_L=(-74, 0, 6), Elbow_L=(-84, 0, 0), Shoulder_R=(-58, 0, -6), Elbow_R=(-108, 0, 0),
                 Hip_L=(-116, 0, 6), Knee_L=(126, 0, 0), Ankle_L=(24, 0, 0), Hip_R=(-100, 0, -6), Knee_R=(112, 0, 0), Ankle_R=(24, 0, 0), Cape=(0, 0, 0), Hem=(0, 0, 0))
        joelho = p(Pelvis=(352, 14, 0), Body=(10, -30, 0), Head=(0, 26, 0), Hip_L=(-96, 0, 8), Knee_L=(98, 0, 0), Ankle_L=(-4, 0, 0),
                   Hip_R=(-6, 0, -8), Knee_R=(104, 0, 0), Ankle_R=(18, 0, 0), Cape=(14, 0, 0), Hem=(16, 0, 0), **mira)
        return [(0, pe), (.08, mergulha, 'out'), (.16, bola, 'in'), (.26, dict(bola, Pelvis=(292, 60 * s, 0)), 'lin'),
                (.34, joelho, 'out'), (.4, joelho, 'lin'), (.48, dict(p(), Pelvis=(360, 0, 0)), 'io')]

    clipe('Roll_L', lado(1), [(.03, .15, 5.0)])
    clipe('Roll_R', lado(-1), [(.03, .15, 5.0)])
    # Para trás: agacha, salta de costas encolhida e cai de joelho.
    agacha = dict(pe, Pelvis=(6, 0, 0), Body=(34, 0, 0), Shoulder_L=(26, 0, 16), Elbow_L=(-20, 0, 0), Shoulder_R=(34, 0, -16), Elbow_R=(-20, 0, 0),
                  Hip_L=(-72, 0, 4), Knee_L=(92, 0, 0), Ankle_L=(-26, 0, 0), Hip_R=(-64, 0, -4), Knee_R=(86, 0, 0), Ankle_R=(-26, 0, 0))
    impulso = dict(pe, Pelvis=(-44, 0, 0), Body=(-16, 0, 0), Head=(-22, 0, 0), Shoulder_L=(-164, 0, 12), Elbow_L=(-14, 0, 0), Shoulder_R=(-164, 0, -12), Elbow_R=(-14, 0, 0),
                   Hip_L=(-6, 0, 3), Knee_L=(10, 0, 0), Ankle_L=(36, 0, 0), Hip_R=(-2, 0, -3), Knee_R=(12, 0, 0), Ankle_R=(36, 0, 0), Cape=(30, 0, 0), Hem=(14, 0, 0))
    encolhe = dict(pe, Pelvis=(-170, 0, 0), Body=(44, 0, 0), Head=(26, 0, 0), Shoulder_L=(-62, 0, 14), Elbow_L=(-76, 0, 0), Shoulder_R=(-62, 0, -10), Elbow_R=(-96, 0, 0),
                   Hip_L=(-112, 0, 5), Knee_L=(118, 0, 0), Ankle_L=(20, 0, 0), Hip_R=(-108, 0, -5), Knee_R=(114, 0, 0), Ankle_R=(20, 0, 0), Cape=(44, 0, 0), Hem=(20, 0, 0))
    pousa = dict(pe, Pelvis=(-352, 0, 0), Body=(12, -30, 0), Head=(-2, 28, 0), Hip_L=(-98, 0, 8), Knee_L=(98, 0, 0), Ankle_L=(-8, 0, 0),
                 Hip_R=(-10, 0, -8), Knee_R=(102, 0, 0), Ankle_R=(10, 0, 0), Cape=(4, 0, 0), Hem=(18, 0, 0), **mira)
    clipe('Roll_B', [(0, pe), (.05, agacha, 'out'), (.12, impulso, 'in'), (.21, encolhe, 'lin'), (.27, dict(encolhe, Pelvis=(-262, 0, 0)), 'lin'),
                     (.35, pousa, 'out'), (.4, pousa, 'lin'), (.48, dict(pe, Pelvis=(-360, 0, 0)), 'io')], [(.08, .34, 13.0)])
    # Para a frente: desliza com um joelho no chão, a outra perna esticada e o arco já apontado.
    desce = dict(pe, Pelvis=(-10, -4, 0), Body=(24, 0, 0), Hip_L=(-70, 0, 4), Knee_L=(60, 0, 0), Ankle_L=(8, 0, 0), Hip_R=(-8, 0, -4), Knee_R=(84, 0, 0), Ankle_R=(10, 0, 0))
    desliza = dict(pe, Pelvis=(-26, -6, 0), Body=(-4, -26, 0), Head=(12, 28, 0), Hip_L=(-62, 0, 6), Knee_L=(4, 0, 0), Ankle_L=(4, 0, 0),
                   Hip_R=(-26, 0, -12), Knee_R=(136, 0, 0), Ankle_R=(40, 0, 0), Cape=(46, 0, 0), Hem=(24, 0, 0), **mira)
    clipe('Roll_F', [(0, pe), (.07, desce, 'out'), (.15, desliza, 'out'), (.33, dict(desliza, Body=(-8, -30, 0)), 'lin'), (.48, pe, 'io')])


def _queda(editor, g):
    """Fall_Hole, queda no buraco da Ponte, em todos os heróis: o pé não acha chão, os braços rodam, ele se agarra na
    beirada do outro lado, a mão direita escapa, depois a outra, e ele despenca de costas girando. O caminho do corpo
    é do jogo (scripts/run/queda_heroi.gd), com os mesmos tempos: AGARRA .5 e SOLTA 1.0."""
    corre = {'Pelvis': (0, 0, 0), 'Body': (12, 0, 0), 'Head': (-8, 0, 0), 'Shoulder_L': (-12, 0, 12), 'Elbow_L': (-40, 0, 0), 'Shoulder_R': (-12, 0, -14), 'Elbow_R': (-45, 0, 0),
             'Wrist_L': (72, 0, 0), 'Wrist_R': (0, 0, 0), 'Hip_L': (-34, 0, 0), 'Knee_L': (40, 0, 0), 'Ankle_L': (-10, 0, 0), 'Hip_R': (16, 0, 0), 'Knee_R': (30, 0, 0), 'Ankle_R': (-20, 0, 0),
             'Cape': (16, 0, 0), 'Hem': (8, 0, 0)}
    falta = dict(corre, Pelvis=(7, 0, -5), Body=(20, -8, -6), Head=(16, 0, 4), Shoulder_L=(-34, 0, 62), Elbow_L=(-24, 0, 0), Shoulder_R=(10, 0, -66), Elbow_R=(-24, 0, 0),
                 Hip_L=(-26, 0, 4), Knee_L=(4, 0, 0), Ankle_L=(34, 0, 0), Hip_R=(24, 0, -4), Knee_R=(66, 0, 0), Ankle_R=(10, 0, 0), Cape=(10, 0, 0))
    roda = dict(corre, Pelvis=(-8, 0, 6), Body=(-14, 10, 8), Head=(-6, 0, -6), Shoulder_L=(-172, 0, 40), Elbow_L=(-20, 0, 0), Shoulder_R=(-120, 0, -70), Elbow_R=(-24, 0, 0),
                Hip_L=(-72, 0, 8), Knee_L=(78, 0, 0), Ankle_L=(20, 0, 0), Hip_R=(10, 0, -10), Knee_R=(38, 0, 0), Ankle_R=(24, 0, 0), Cape=(44, 0, 0), Hem=(22, 0, 0))
    estica = dict(corre, Pelvis=(16, 0, 0), Body=(20, 0, 0), Head=(-34, 0, 0), Shoulder_L=(-166, 0, 8), Elbow_L=(-8, 0, 0), Shoulder_R=(-166, 0, -8), Elbow_R=(-8, 0, 0),
                  Hip_L=(16, 0, 5), Knee_L=(30, 0, 0), Ankle_L=(30, 0, 0), Hip_R=(-12, 0, -5), Knee_R=(50, 0, 0), Ankle_R=(30, 0, 0), Cape=(58, 0, 0), Hem=(26, 0, 0))
    agarra = dict(corre, Pelvis=(-10, 0, 0), Body=(10, 0, 0), Head=(-20, 0, 0), Shoulder_L=(-88, 0, 12), Elbow_L=(-6, 0, 0), Shoulder_R=(-88, 0, -12), Elbow_R=(-6, 0, 0),
                  Hip_L=(-12, 0, 4), Knee_L=(46, 0, 0), Ankle_L=(30, 0, 0), Hip_R=(-2, 0, -4), Knee_R=(34, 0, 0), Ankle_R=(30, 0, 0), Cape=(6, 0, 0), Hem=(4, 0, 0))
    balanca = dict(agarra, Pelvis=(4, 0, 0), Body=(4, 0, 0), Head=(-30, 0, 0), Shoulder_L=(-98, 0, 12), Elbow_L=(-6, 0, 0), Shoulder_R=(-98, 0, -12), Elbow_R=(-6, 0, 0),
                   Hip_L=(16, 0, 4), Knee_L=(30, 0, 0), Hip_R=(-26, 0, -4), Knee_R=(84, 0, 0), Cape=(12, 0, 0))
    escapa = dict(balanca, Pelvis=(0, -16, 9), Body=(2, -26, 10), Head=(-34, 22, 0), Shoulder_L=(-114, 0, 10), Elbow_L=(-2, 0, 0), Shoulder_R=(-70, 0, -58), Elbow_R=(-30, 0, 0),
                  Hip_L=(-12, 0, 6), Knee_L=(50, 0, 0), Hip_R=(18, 0, -14), Knee_R=(30, 0, 0), Cape=(10, 0, 8))
    solta = dict(escapa, Pelvis=(-12, -20, 6), Body=(-10, -20, 4), Head=(-6, 10, 0), Shoulder_L=(-124, 0, 20), Elbow_L=(-8, 0, 0), Shoulder_R=(-96, 0, -62), Elbow_R=(-20, 0, 0),
                 Hip_L=(-12, 0, 10), Knee_L=(60, 0, 0), Hip_R=(8, 0, -12), Knee_R=(44, 0, 0), Cape=(30, 0, 0), Hem=(20, 0, 0))
    ar1 = dict(solta, Pelvis=(-96, -46, 10), Body=(-16, 12, 0), Head=(18, -12, 0), Shoulder_L=(-84, 0, 74), Elbow_L=(-30, 0, 0), Shoulder_R=(-150, 0, -50), Elbow_R=(-16, 0, 0),
               Hip_L=(-70, 0, 14), Knee_L=(64, 0, 0), Hip_R=(-26, 0, -16), Knee_R=(20, 0, 0), Cape=(70, 0, 0), Hem=(34, 0, 0))
    ar2 = dict(ar1, Pelvis=(-250, -78, 14), Body=(10, -14, 0), Head=(10, 10, 0), Shoulder_L=(-160, 0, 48), Elbow_L=(-14, 0, 0), Shoulder_R=(-70, 0, -80), Elbow_R=(-34, 0, 0),
               Hip_L=(-16, 0, 16), Knee_L=(30, 0, 0), Hip_R=(-74, 0, -14), Knee_R=(70, 0, 0), Cape=(60, 0, 0))
    ar3 = dict(ar1, Pelvis=(-440, -104, 10), Shoulder_L=(-100, 0, 80), Shoulder_R=(-150, 0, -60))
    quadros = [(0, corre), (.1, falta, 'out'), (.25, roda), (.42, estica), (.5, agarra, 'in'), (.68, balanca), (.8, dict(balanca, Shoulder_L=(-104, 0, 12), Shoulder_R=(-106, 0, -12), Head=(-20, -14, 0), Hip_L=(-26, 0, 4), Knee_L=(84, 0, 0), Hip_R=(14, 0, -4), Knee_R=(30, 0, 0)), 'lin'),
               (.9, escapa, 'out'), (1.0, solta, 'in'), (1.26, ar1, 'in'), (1.56, ar2, 'lin'), (1.9, ar3, 'lin')]
    # A bacia também mexe de lugar: o Godot joga fora a posição parada e a poria no zero ao sair da corrida.
    suave(editor, g, 'Fall_Hole', [(q[0], dict(q[1], Pelvis=(q[1]['Pelvis'], (0, -.4 if .4 < q[0] < .9 else 0, 0))), *q[2:]) for q in quadros])


def heroi(editor, grupos, classe):
    _dor(editor, grupos)
    _queda(editor, grupos)
    if classe == 'guerreiro':
        _guerreiro(editor, grupos)
    elif classe == 'patrulheira':
        _arco(editor, grupos)
        _adaga(editor, grupos)
        _esquivas(editor, grupos)


# ---------------------------------------------------------------- inimigos de pé
def _golpes(editor, g, tipo):
    """Windup leva 0,3 s até a pose e fica nela; Strike solta o golpe em 0,07 s e segura o peso embaixo."""
    pe = {'Hip_L': (-26, 0, 6), 'Knee_L': (34, 0, 0), 'Ankle_L': (-8, 0, 0), 'Hip_R': (20, 0, -6), 'Knee_R': (18, 0, 0), 'Ankle_R': (-32, 0, 0)}
    base = {'Body': (10, 0, 0), 'Shoulder_L': (-10, 0, 10), 'Elbow_L': (-40, 0, 0), 'Shoulder_R': (-10, 0, -10), 'Elbow_R': (-40, 0, 0)}
    if tipo == 'esqueleto':        # lança: recolhe e estoca
        arma = dict(pe, Pelvis=((0, -26, 0), (0, -1.2, -1.6)), Body=(4, -24, 0), Head=(-4, 44, 0), Shoulder_R=(44, 0, -20), Elbow_R=(-96, 0, 0), Shoulder_L=(-74, 0, 8), Elbow_L=(-24, 0, 0))
        solta = dict(pe, Pelvis=((0, 24, 0), (0, -1.8, 3.0)), Body=(24, 26, 0), Head=(-16, -42, 0), Shoulder_R=(-84, 0, -4), Elbow_R=(-6, 0, 0), Shoulder_L=(34, 0, 26), Elbow_L=(-30, 0, 0), Hip_L=(-52, 0, 4), Knee_L=(40, 0, 0), Hip_R=(34, 0, -4))
    elif tipo == 'brutamonte':     # clava com as duas mãos
        arma = dict(pe, Pelvis=((-8, 0, 0), (0, -.6, -1.2)), Body=(-24, -10, 0), Head=(20, 8, 0), Shoulder_R=(-172, 0, -6), Elbow_R=(-58, 0, 0), Shoulder_L=(-168, 0, 6), Elbow_L=(-62, 0, 0))
        solta = dict(pe, Pelvis=((8, 0, 0), (0, -2.6, 2.4)), Body=(48, 6, 0), Head=(-34, -4, 0), Shoulder_R=(-52, 0, 6), Elbow_R=(-6, 0, 0), Shoulder_L=(-50, 0, -6), Elbow_L=(-10, 0, 0), Hip_L=(-54, 0, 8), Knee_L=(58, 0, 0), Hip_R=(4, 0, -8), Knee_R=(50, 0, 0))
    else:                          # porrete ou clava curta, na diagonal
        arma = dict(pe, Pelvis=((0, -18, 0), (0, -1.0, -1.0)), Body=(-14, -30, 6), Head=(8, 40, 0), Shoulder_R=(-160, 0, -34), Elbow_R=(-72, 0, 0), Shoulder_L=(-58, 0, 22), Elbow_L=(-30, 0, 0))
        solta = dict(pe, Pelvis=((6, 16, 0), (0, -1.4, 2.2)), Body=(34, 34, -6), Head=(-22, -38, 0), Shoulder_R=(-46, 0, 14), Elbow_R=(-6, 0, 0), Shoulder_L=(38, 0, 30), Elbow_L=(-40, 0, 0), Hip_L=(-48, 0, 6), Knee_L=(42, 0, 0))
    treme = dict(arma, Body=(arma['Body'][0] - 5, arma['Body'][1] - 5, arma['Body'][2]))
    suave(editor, g, 'Windup', [(0, base), (.2, arma, 'out'), (.6, treme, 'lin')])
    peso = dict(solta, Body=(solta['Body'][0] - 7, solta['Body'][1] * .8, 0))
    suave(editor, g, 'Strike', [(0, arma), (.07, solta, 'in'), (.24, peso, 'out'), (.42, base)], 60)


def _reacoes(editor, g):
    base = {'Body': (10, 0, 0), 'Shoulder_L': (-10, 0, 10), 'Elbow_L': (-40, 0, 0), 'Shoulder_R': (-10, 0, -10), 'Elbow_R': (-40, 0, 0)}
    # s = +1: o corpo é jogado para a esquerda dele (+X), como quem levou o golpe pela direita.
    for nome, s in (('Hit_L', 1), ('Hit_R', -1)):
        leva = {'Pelvis': ((-8, 20 * s, -14 * s), (1.6 * s, -.9, -1.0)), 'Body': (-14, 34 * s, -22 * s), 'Head': (-12, 30 * s, -26 * s),
                'Shoulder_L': (-40, 0, 70), 'Elbow_L': (-24, 0, 0), 'Shoulder_R': (-40, 0, -70), 'Elbow_R': (-24, 0, 0),
                'Hip_L': (-30, 0, 16), 'Knee_L': (30, 0, 0), 'Hip_R': (14, 0, -16), 'Knee_R': (40, 0, 0)}
        volta = {'Pelvis': ((4, 6 * s, -4 * s), (.6 * s, -1.2, 0)), 'Body': (22, 8 * s, -4 * s), 'Head': (18, -10 * s, 10 * s), 'Shoulder_L': (-20, 0, 24), 'Elbow_L': (-50, 0, 0),
                 'Shoulder_R': (-20, 0, -24), 'Elbow_R': (-50, 0, 0), 'Hip_L': (-26, 0, 8), 'Knee_L': (40, 0, 0), 'Hip_R': (-6, 0, -8), 'Knee_R': (36, 0, 0)}
        suave(editor, g, nome, [(0, base), (.06, leva, 'out'), (.13, leva), (.27, volta), (.4, base)], 60)
    leva = {'Pelvis': ((-18, 0, 0), (0, -.8, -2.0)), 'Body': (26, 0, 0), 'Head': (30, 0, 0), 'Shoulder_L': (-86, 0, 24), 'Elbow_L': (-10, 0, 0), 'Shoulder_R': (-86, 0, -24), 'Elbow_R': (-10, 0, 0),
            'Hip_L': (-34, 0, 8), 'Knee_L': (12, 0, 0), 'Hip_R': (-20, 0, -8), 'Knee_R': (20, 0, 0)}
    volta = {'Pelvis': ((-4, 0, 0), (0, -1.0, -.6)), 'Body': (-8, 0, 0), 'Head': (-14, 0, 0), 'Shoulder_L': (-20, 0, 30), 'Elbow_L': (-40, 0, 0), 'Shoulder_R': (-20, 0, -30), 'Elbow_R': (-40, 0, 0),
             'Hip_L': (-24, 0, 6), 'Knee_L': (36, 0, 0), 'Hip_R': (6, 0, -6), 'Knee_R': (28, 0, 0)}
    suave(editor, g, 'Hit_F', [(0, base), (.06, leva, 'out'), (.13, leva), (.27, volta), (.4, base)], 60)


def _mortes(editor, g, tipo):
    q = QUEDA[tipo]
    solto = {'Shoulder_L': (-150, 0, 50), 'Elbow_L': (-20, 0, 0), 'Shoulder_R': (-130, 0, -64), 'Elbow_R': (-30, 0, 0)}
    chao = dict(solto, Pelvis=((-90, 0, 0), (0, -q, 0)), Body=(0, 0, 0), Head=(0, 34, 0), Hip_L=(-4, 0, 12), Knee_L=(10, 0, 0), Hip_R=(-14, 0, -8), Knee_R=(26, 0, 0))
    # Arrancado do chão, dobrado no golpe, cai de costas e quica.
    suave(editor, g, 'Death_Fly', [
        (0, {'Pelvis': ((-8, 0, 0), (0, 0, 0)), 'Body': (16, 0, 0)}),
        (.09, {'Pelvis': ((-34, 0, 0), (0, .1 * q, 0)), 'Body': (36, 0, 0), 'Head': (34, 0, 0), 'Shoulder_L': (-100, 0, 14), 'Shoulder_R': (-100, 0, -14), 'Hip_L': (-58, 0, 6), 'Knee_L': (14, 0, 0), 'Hip_R': (-40, 0, -6), 'Knee_R': (20, 0, 0)}, 'out'),
        (.26, dict(solto, Pelvis=((-78, 0, 0), (0, -.35 * q, 0)), Body=(8, 0, 0), Head=(-20, 0, 0), Hip_L=(-46, 0, 10), Knee_L=(30, 0, 0), Hip_R=(-20, 0, -10), Knee_R=(44, 0, 0)), 'lin'),
        (.38, dict(chao, Hip_L=(-50, 0, 10), Hip_R=(-36, 0, -10), Head=(24, 0, 0)), 'in'),
        (.47, dict(chao, Pelvis=((-86, 0, 5), (0, -.84 * q, 0)), Hip_L=(-30, 0, 10), Hip_R=(-30, 0, -10)), 'out'),
        (.57, chao, 'in'), (.8, chao)])
    # Gira no próprio eixo com o corte de lado e desaba de bruços.
    bruco = {'Pelvis': ((88, 300, 0), (0, -q, 0)), 'Body': (0, 0, 0), 'Head': (0, -40, 0), 'Shoulder_L': (-160, 0, 36), 'Elbow_L': (-40, 0, 0), 'Shoulder_R': (10, 0, -30), 'Elbow_R': (-10, 0, 0), 'Hip_L': (6, 0, 14), 'Knee_L': (24, 0, 0), 'Hip_R': (4, 0, -6), 'Knee_R': (6, 0, 0)}
    suave(editor, g, 'Death_Spin', [
        (0, {'Body': (10, 0, 0)}),
        (.1, {'Pelvis': ((0, 90, -12), (0, .06 * q, 0)), 'Body': (-10, 30, 0), 'Head': (-10, 30, 0), 'Shoulder_L': (-60, 0, 80), 'Shoulder_R': (-60, 0, -80), 'Hip_L': (-20, 0, 14), 'Knee_L': (30, 0, 0), 'Hip_R': (10, 0, -14), 'Knee_R': (50, 0, 0)}, 'out'),
        (.3, {'Pelvis': ((26, 250, -8), (0, -.3 * q, 0)), 'Body': (14, 10, 0), 'Head': (14, 0, 0), 'Shoulder_L': (-70, 0, 70), 'Shoulder_R': (-30, 0, -60), 'Hip_L': (-40, 0, 8), 'Knee_L': (80, 0, 0), 'Hip_R': (-20, 0, -8), 'Knee_R': (86, 0, 0)}, 'lin'),
        (.45, bruco, 'in'), (.52, dict(bruco, Pelvis=((84, 304, 0), (0, -.9 * q, 0))), 'out'), (.6, bruco, 'in'), (.8, bruco)])
    # Esmagado pela machadada: os joelhos cedem e a cara vai ao chão.
    esmagado = {'Pelvis': ((90, 0, 0), (0, -q, 0)), 'Head': (0, 30, 0), 'Shoulder_L': (-186, 0, 44), 'Elbow_L': (-6, 0, 0), 'Shoulder_R': (-186, 0, -44), 'Elbow_R': (-6, 0, 0), 'Hip_L': (0, 0, 20), 'Knee_L': (30, 0, 0), 'Hip_R': (0, 0, -20), 'Knee_R': (16, 0, 0)}
    suave(editor, g, 'Death_Slam', [
        (0, {'Body': (10, 0, 0)}),
        (.07, {'Pelvis': ((14, 0, 0), (0, -.4 * q, 0)), 'Body': (46, 0, 0), 'Head': (40, 0, 0), 'Shoulder_L': (20, 0, 40), 'Shoulder_R': (20, 0, -40), 'Hip_L': (-80, 0, 12), 'Knee_L': (110, 0, 0), 'Hip_R': (-80, 0, -12), 'Knee_R': (110, 0, 0)}, 'out'),
        (.2, esmagado, 'in'), (.29, dict(esmagado, Pelvis=((80, 0, 0), (0, -.72 * q, 0)), Hip_L=(20, 0, 20), Hip_R=(24, 0, -20)), 'out'),
        (.4, esmagado, 'in'), (.75, esmagado)])


# ---------------------------------------------------------------- rato e javali
def _bicho(editor, g, tipo):
    m = 1.0 if tipo == 'rato' else 2.4
    encolhe = {'Body': ((-14, 0, 0), (0, -1.0 * m, -1.4 * m)), 'Head': (-16, 0, 0), 'Tail': (16 if tipo == 'rato' else -30, 0, 0), 'Leg_FL': (-30, 0, 0), 'Leg_FR': (-30, 0, 0), 'Leg_BL': (-44, 0, 0), 'Leg_BR': (-44, 0, 0), 'Knee_BL': (40, 0, 0), 'Knee_BR': (40, 0, 0)}
    bote = {'Body': ((-26, 0, 0), (0, 2.4 * m, 3.0 * m)), 'Head': (26, 0, 0), 'Tail': (24, 0, 0), 'Leg_FL': (-74, 0, 6), 'Leg_FR': (-74, 0, -6), 'Leg_BL': (54, 0, 0), 'Leg_BR': (54, 0, 0)}
    suave(editor, g, 'Windup', [(0, {}), (.18, encolhe, 'out'), (.6, dict(encolhe, Head=(-24, 0, 0)), 'lin')])
    suave(editor, g, 'Strike', [(0, encolhe), (.08, bote, 'out'), (.2, {'Body': ((10, 0, 0), (0, .2, 1.4 * m)), 'Head': (30, 14, 0), 'Leg_FL': (-20, 0, 0), 'Leg_FR': (-20, 0, 0)}, 'in'), (.4, {})], 60)
    for nome, s in (('Hit_L', 1), ('Hit_R', -1)):
        leva = {'Body': ((-10, 24 * s, -24 * s), (1.2 * m * s, .8 * m, -1.0 * m)), 'Head': (-18, 34 * s, -14 * s), 'Tail': (0, -40 * s, 0), 'Leg_FL': (-30, 0, 24), 'Leg_FR': (-30, 0, -24), 'Leg_BL': (20, 0, 20), 'Leg_BR': (20, 0, -20)}
        suave(editor, g, nome, [(0, {}), (.06, leva, 'out'), (.12, leva), (.34, {})], 60)
    leva = {'Body': ((-22, 0, 0), (0, .8 * m, -1.8 * m)), 'Head': (-30, 0, 0), 'Leg_FL': (-50, 0, 8), 'Leg_FR': (-50, 0, -8), 'Leg_BL': (-14, 0, 0), 'Leg_BR': (-14, 0, 0)}
    suave(editor, g, 'Hit_F', [(0, {}), (.06, leva, 'out'), (.12, leva), (.34, {})], 60)
    # A malha gira pelo pivô do tronco: de barriga para cima, as patas é que dão a altura.
    y = -1.5 if tipo == 'rato' else -3.2
    fim = {'Body': ((0, 0, 180), (0, y, 0)), 'Head': (-20, 20, 0), 'Tail': (30, 0, 0), 'Leg_FL': (-24, 0, 16), 'Leg_FR': (-40, 0, -16), 'Leg_BL': (30, 0, 16), 'Leg_BR': (14, 0, -16), 'Knee_FL': (40, 0, 0), 'Knee_FR': (30, 0, 0), 'Knee_BL': (-36, 0, 0), 'Knee_BR': (-20, 0, 0)}
    voa = {'Body': ((-30, 0, 110), (0, 3.0 * m, 0)), 'Head': (-30, 0, 0), 'Tail': (50, 0, 0), 'Leg_FL': (-60, 0, 0), 'Leg_FR': (40, 0, 0), 'Leg_BL': (50, 0, 0), 'Leg_BR': (-40, 0, 0)}
    suave(editor, g, 'Death_Fly', [(0, {}), (.16, voa, 'out'), (.36, fim, 'in'), (.44, dict(fim, Body=((0, 0, 188), (0, y + .9 * m, 0))), 'out'), (.54, fim, 'in'), (.8, fim)])
    lado = dict(fim, Body=((0, 0, 92), (0, y, 0)))
    suave(editor, g, 'Death_Spin', [(0, {}), (.14, {'Body': ((0, 160, 40), (0, 2.0 * m, 0)), 'Leg_FL': (-50, 0, 20), 'Leg_BR': (40, 0, -20)}, 'out'), (.34, dict(lado, Body=((0, 330, 92), (0, y, 0))), 'in'), (.42, dict(lado, Body=((0, 345, 86), (0, y + .5 * m, 0))), 'out'), (.5, dict(lado, Body=((0, 350, 92), (0, y, 0))), 'in'), (.75, dict(lado, Body=((0, 350, 92), (0, y, 0))))])
    esmaga = {'Body': ((6, 0, 0), (0, -2.2 * m, 0)), 'Head': (30, 24, 0), 'Leg_FL': (-70, 0, 34), 'Leg_FR': (-70, 0, -34), 'Leg_BL': (70, 0, 34), 'Leg_BR': (70, 0, -34)}
    suave(editor, g, 'Death_Slam', [(0, {}), (.07, esmaga, 'in'), (.15, dict(esmaga, Body=((-4, 0, 6), (0, -1.4 * m, 0))), 'out'), (.24, esmaga, 'in'), (.7, esmaga)], 60)


PANCADA, PRESO = .95, 1.5   # tempos de elite_mecanica.gd: a marreta pega e fica presa


def _pancada(editor, g):
    """Slam_Stuck, do Brutamonte de elite: ergue com as duas mãos, crava a marreta no chão e faz força até soltar."""
    base = {'Body': (10, 0, 0), 'Shoulder_L': (-10, 0, 10), 'Elbow_L': (-40, 0, 0), 'Shoulder_R': (-10, 0, -10), 'Elbow_R': (-40, 0, 0)}
    alto = {'Pelvis': ((-8, 0, 0), (0, -.6, -1.2)), 'Body': (-22, -8, 0), 'Head': (18, 6, 0), 'Shoulder_R': (-160, 0, -8), 'Elbow_R': (-40, 0, 0), 'Shoulder_L': (-156, 0, 8), 'Elbow_L': (-46, 0, 0),
            'Hip_L': (-26, 0, 6), 'Knee_L': (34, 0, 0), 'Ankle_L': (-8, 0, 0), 'Hip_R': (20, 0, -6), 'Knee_R': (18, 0, 0), 'Ankle_R': (-32, 0, 0)}
    chao = {'Pelvis': ((10, 0, 0), (0, -3.4, 2.4)), 'Body': (50, 4, 0), 'Head': (-36, -4, 0), 'Shoulder_R': (-54, 0, 8), 'Elbow_R': (-6, 0, 0), 'Shoulder_L': (-54, 0, -10), 'Elbow_L': (-12, 0, 0),
            'Hip_L': (-62, 0, 8), 'Knee_L': (66, 0, 0), 'Ankle_L': (-14, 0, 0), 'Hip_R': (4, 0, -8), 'Knee_R': (54, 0, 0), 'Ankle_R': (-20, 0, 0)}
    puxa = dict(chao, Pelvis=((6, 0, 0), (0, -3.0, 1.0)), Body=(44, 4, 0), Head=(-20, -4, 0), Shoulder_R=(-46, 0, 8), Shoulder_L=(-46, 0, -10))
    fim = PANCADA + PRESO
    quadros = [(0, base), (.4, alto, 'out'), (PANCADA - .1, dict(alto, Body=(-28, -8, 0)), 'lin'), (PANCADA, chao, 'in'), (PANCADA + .25, chao)]
    quadros += [(PANCADA + .45, puxa), (PANCADA + .6, chao), (PANCADA + .82, puxa), (PANCADA + .97, chao), (fim - .28, puxa), (fim, base)]
    suave(editor, g, 'Slam_Stuck', quadros)


def inimigo(editor, grupos, tipo):
    if 'Leg_FL' in grupos:
        _bicho(editor, grupos, tipo)
        return
    _golpes(editor, grupos, tipo)
    if tipo == 'brutamonte':
        _pancada(editor, grupos)
    _reacoes(editor, grupos)
    _mortes(editor, grupos, tipo)
