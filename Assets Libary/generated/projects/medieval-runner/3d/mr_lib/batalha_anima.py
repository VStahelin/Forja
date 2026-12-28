"""Clipes de batalha (23/12/2026), somados aos modelos originais sem mexer nos clipes que já existiam.

Heróis: Hurt em todos. Guerreiro: Axe_Sweep_L, Axe_Sweep_R, Axe_Chop e as variações (Axe_Cross, Axe_Upper,
Axe_Thrust, Shield_Bash, Axe_Spin, Axe_Quake), Roll_L, Roll_R e Roll_B (rolagem do dash para os lados e para trás), golpes de perto com o machado na mão esquerda. O jogo estica o tempo deles para casar com o acerto (scripts/hero_combat.gd): a lâmina entra em
GOLPE_ENTRA e termina o arco em GOLPE_SAI.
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


def heroi(editor, grupos, classe):
    _dor(editor, grupos)
    if classe == 'guerreiro':
        _guerreiro(editor, grupos)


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
    esmagado = {'Pelvis': ((90, 0, 0), (0, -q, 0)), 'Head': (0, 30, 0), 'Shoulder_L': (-120, 0, 70), 'Elbow_L': (-20, 0, 0), 'Shoulder_R': (-120, 0, -70), 'Elbow_R': (-20, 0, 0), 'Hip_L': (0, 0, 20), 'Knee_L': (30, 0, 0), 'Hip_R': (0, 0, -20), 'Knee_R': (16, 0, 0)}
    suave(editor, g, 'Death_Slam', [
        (0, {'Body': (10, 0, 0)}),
        (.07, {'Pelvis': ((14, 0, 0), (0, -.4 * q, 0)), 'Body': (46, 0, 0), 'Head': (40, 0, 0), 'Shoulder_L': (20, 0, 40), 'Shoulder_R': (20, 0, -40), 'Hip_L': (-80, 0, 12), 'Knee_L': (110, 0, 0), 'Hip_R': (-80, 0, -12), 'Knee_R': (110, 0, 0)}, 'out'),
        (.2, esmagado, 'in'), (.29, dict(esmagado, Pelvis=((80, 0, 0), (0, -.72 * q, 0)), Hip_L=(20, 0, 20), Hip_R=(24, 0, -20)), 'out'),
        (.4, esmagado, 'in'), (.75, esmagado)])


# ---------------------------------------------------------------- rato e javali
def _bicho(editor, g, tipo):
    m = 1.0 if tipo == 'rato' else 2.4
    encolhe = {'Body': ((-14, 0, 0), (0, -1.0 * m, -1.4 * m)), 'Head': (-16, 0, 0), 'Tail': (-30, 0, 0), 'Leg_FL': (-30, 0, 0), 'Leg_FR': (-30, 0, 0), 'Leg_BL': (-44, 0, 0), 'Leg_BR': (-44, 0, 0), 'Knee_BL': (40, 0, 0), 'Knee_BR': (40, 0, 0)}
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


def inimigo(editor, grupos, tipo):
    if 'Leg_FL' in grupos:
        _bicho(editor, grupos, tipo)
        return
    _golpes(editor, grupos, tipo)
    _reacoes(editor, grupos)
    _mortes(editor, grupos, tipo)
