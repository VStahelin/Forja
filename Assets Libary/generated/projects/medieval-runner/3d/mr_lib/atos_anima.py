"""Clipes que os atos 2 e 3 somam aos modelos originais dos inimigos (26/12/2026). Nada do que já existia muda.

goblin: Drop (no ar, em laço), Land (cai agachado e se levanta em LEVANTA segundos) e Push (corre empurrando o carrinho).
Toll_Death_Knee e Toll_Death_Turn, _L e _R: as mortes do cobrador da cancela, ato 1.

Ato 3. esqueleto: March (passo de fila, escudo na frente e lança deitada) e Thrust (a estocada da fila).
cultista: Haul (corre puxando a corrente com a mão direita) e Stuck (preso ao peso, puxa e não sai do lugar).
brutamonte: March (anda batendo de leve no tambor), Drum (a batida forte, que pega em BATIDA segundos) Drum_Windup e Drum_Strike (o golpe de perto) e Drum_Death (cai de joelhos com o tambor).
"""
from math import cos, radians, sin, tau

import numpy as np

from mr_lib.arma_na_mao import _euler, _giro, _limpa, _pontos, aponta
from mr_lib.batalha_anima import suave
from mr_lib.run_piloto_anima import _chaves

LEVANTA = 1.1
BATIDA = 0.34


def _laco(editor, g, nome, D, quadro, n=16):
    clip = editor.animation(nome, duration=D, loop=True)
    _chaves(clip, [(D * i / n, quadro(tau * i / n)) for i in range(n + 1)], g)


def _pernas(p, forca=1.0):
    """Corrida curta: joelho sobe na frente e dobra atrás."""
    return dict(Hip_L=(-44 * forca * sin(p), 0, 3), Knee_L=(16 + 48 * forca * max(0, cos(p)), 0, 0), Ankle_L=(-10 * sin(p), 0, 0),
                Hip_R=(44 * forca * sin(p), 0, -3), Knee_R=(16 + 48 * forca * max(0, -cos(p)), 0, 0), Ankle_R=(10 * sin(p), 0, 0))


def _goblin(editor, g):
    _laco(editor, g, 'Drop', 0.4, lambda p: dict(Pelvis=(16, 0, 0), Body=(-10, 8 * sin(p), 0), Head=(18, 0, 0), Shoulder_L=(-150 + 26 * sin(p), 0, 40), Elbow_L=(-24, 0, 0),
                                               Shoulder_R=(-150 - 26 * sin(p), 0, -40), Elbow_R=(-24, 0, 0), Hip_L=(-50 + 22 * sin(p), 0, 12), Knee_L=(70, 0, 0), Hip_R=(-20 - 22 * sin(p), 0, -12), Knee_R=(84, 0, 0)))
    baixo = dict(Pelvis=((10, 0, 0), (0, -3.3, 0)), Body=(52, 0, 0), Head=(-20, 0, 0), Shoulder_L=(-46, 0, 26), Elbow_L=(-10, 0, 0), Shoulder_R=(-46, 0, -26), Elbow_R=(-10, 0, 0),
                 Hip_L=(-104, 0, 22), Knee_L=(122, 0, 0), Ankle_L=(-24, 0, 0), Hip_R=(-104, 0, -22), Knee_R=(122, 0, 0), Ankle_R=(-24, 0, 0))
    tonto = dict(baixo, Pelvis=((6, 0, 0), (0, -2.8, 0)), Body=(44, 14, 6), Head=(-4, -26, 12))
    meio = dict(Pelvis=((4, 0, 0), (0, -1.6, 0)), Body=(28, -8, 0), Head=(-14, 16, -8), Shoulder_L=(-34, 0, 14), Elbow_L=(-24, 0, 0), Shoulder_R=(-20, 0, -12), Elbow_R=(-40, 0, 0),
                Hip_L=(-60, 0, 10), Knee_L=(74, 0, 0), Ankle_L=(-16, 0, 0), Hip_R=(-48, 0, -10), Knee_R=(66, 0, 0), Ankle_R=(-16, 0, 0))
    suave(editor, g, 'Land', [(0, dict(baixo, Pelvis=((8, 0, 0), (0, -1.6, 0)))), (.07, baixo, 'out'), (.3, tonto), (.52, dict(tonto, Body=(46, -12, -6), Head=(-4, 22, -10))), (.8, meio), (LEVANTA, dict(Shoulder_R=(-10, 0, -10), Elbow_R=(-40, 0, 0)))])
    _laco(editor, g, 'Push', 0.56, lambda p: dict(_pernas(p), Pelvis=((12, 0, 0), (0, -0.7 + 0.5 * abs(sin(p)), 0)), Body=(24, 4 * sin(p), 0), Head=(-26, 0, 0),
                                                Shoulder_L=(-66, 0, 8), Elbow_L=(-14, 0, 0), Shoulder_R=(-66, 0, -8), Elbow_R=(-14, 0, 0), Wrist_R=(70, 0, 0)))
    _cobrador(editor, g)


def _espelho(pose):
    """A mesma pose com esquerda e direita trocadas."""
    def vira(v):
        rot, pos = v if isinstance(v[0], tuple) else (v, None)
        rot = (rot[0], -rot[1], -rot[2])
        return rot if pos is None else (rot, (-pos[0], pos[1], pos[2]))
    troca = {'L': 'R', 'R': 'L'}
    return {(j[:-1] + troca[j[-1]] if j[-2] == '_' else j): vira(v) for j, v in pose.items()}


def _cobrador(editor, g):
    """As duas mortes do cobrador da cancela. _L: o poste está à esquerda dele (+X); _R: à direita. Ele cai para o lado livre."""
    def dos_dois_lados(nome, quadros, fps):
        suave(editor, g, nome + '_L', quadros, fps)
        suave(editor, g, nome + '_R', [(k[0], _espelho(k[1]), *k[2:]) for k in quadros], fps)
        # O chapéu fica de fora: no jogo ele salta da cabeça na hora da queda.
        for lado_do_poste in '_L', '_R':
            _assenta(editor, nome + lado_do_poste, {j: _pontos(editor, j) for j in CORPO}, fps)

    q = 5.0
    # Joelhos: o golpe dobra a barriga, ele cambaleia, cai de joelhos com o peso, oscila e tomba de lado sobre o ombro.
    leva = dict(Pelvis=((-10, 0, 4), (0, 0.4, -1.4)), Body=(44, 12, 0), Head=(26, -14, 0), Shoulder_L=(-88, 0, 26), Elbow_L=(-18, 0, 0), Shoulder_R=(-80, 0, -34), Elbow_R=(-14, 0, 0),
                Hip_L=(-34, 0, 8), Knee_L=(20, 0, 0), Hip_R=(-12, 0, -10), Knee_R=(30, 0, 0))
    cambaleia = dict(Pelvis=((-8, -10, -8), (-0.8, -0.9, -2.4)), Body=(-16, -18, -10), Head=(-26, -20, -14), Shoulder_L=(-30, 0, 74), Elbow_L=(-40, 0, 0), Shoulder_R=(-66, 0, -20), Elbow_R=(-96, 0, 0),
                     Hip_L=(-30, 0, 14), Knee_L=(52, 0, 0), Hip_R=(24, 0, -8), Knee_R=(26, 0, 0))
    joelho = dict(Pelvis=((2, -6, 0), (-0.6, -3.1, -1.6)), Body=(40, -6, 4), Head=(34, 10, 6), Shoulder_L=(-16, 0, 20), Elbow_L=(-20, 0, 0), Shoulder_R=(-50, 0, 14), Elbow_R=(-86, 0, 0),
                  Hip_L=(-10, 0, 10), Knee_L=(104, 0, 0), Ankle_L=(30, 0, 0), Hip_R=(-6, 0, -10), Knee_R=(102, 0, 0), Ankle_R=(30, 0, 0))
    ergue = dict(joelho, Pelvis=((-4, 4, -5), (-0.6, -2.9, -1.6)), Body=(4, 10, -8), Head=(-22, 24, -16), Shoulder_L=(2, 0, 22), Elbow_L=(-8, 0, 0))
    vai = dict(joelho, Pelvis=((10, 20, -38), (1.0, -3.6, -1.2)), Body=(16, 14, -14), Head=(4, 20, -26), Shoulder_L=(-40, 0, 60), Elbow_L=(-30, 0, 0), Knee_L=(88, 0, 0), Knee_R=(80, 0, 0))
    lado = dict(Pelvis=((4, 8, -80), (2.4, -q + 0.35, -0.8)), Body=(10, 2, 8), Head=(4, 6, 20), Shoulder_L=(-92, 0, -14), Elbow_L=(-34, 0, 0), Shoulder_R=(-52, 0, 18), Elbow_R=(-50, 0, 0),
                Hip_L=(-46, 0, 4), Knee_L=(74, 0, 0), Hip_R=(-18, 0, -4), Knee_R=(52, 0, 0))
    # O poste fica do lado da alavanca: ele tomba para o outro.
    ergue, vai, lado = _espelho(ergue), _espelho(vai), _espelho(lado)
    dos_dois_lados('Toll_Death_Knee', [(0, dict(Body=(6, 0, 0))), (.07, leva, 'out'), (.13, leva), (.3, cambaleia, 'out'), (.46, joelho, 'in'), (.53, dict(joelho, Pelvis=((6, -6, 0), (-0.6, -3.35, -1.5)), Body=(50, -6, 4)), 'out'),
                                         (.74, ergue), (.9, vai, 'in'), (1.02, lado, 'in'), (1.09, dict(lado, Pelvis=((4, -8, 74), (-2.5, -q + 0.9, -0.8)), Shoulder_L=(-70, 0, 0), Hip_L=(-30, 0, 14)), 'out'),
                                         (1.18, lado, 'in'), (1.36, dict(lado, Head=(10, -10, -14), Shoulder_R=(-98, 0, -4), Knee_L=(40, 0, 0))), (1.6, dict(lado, Head=(10, -10, -14), Shoulder_R=(-98, 0, -4), Knee_L=(40, 0, 0)))], 60)

    # Giro: o golpe roda o corpo num pé só, as pernas se cruzam, ele senta com o peso e escorrega até deitar de costas, torto.
    torce = dict(Pelvis=((-4, 40, 12), (0.6, 0.3, -0.8)), Body=(-8, 44, 18), Head=(-14, 40, 20), Shoulder_L=(-50, 0, 84), Elbow_L=(-20, 0, 0), Shoulder_R=(-20, 0, -88), Elbow_R=(-16, 0, 0),
                 Hip_L=(-10, 0, 6), Knee_L=(24, 0, 0), Hip_R=(20, 0, -26), Knee_R=(62, 0, 0))
    roda = dict(Pelvis=((8, 170, -14), (1.0, -0.9, -1.6)), Body=(12, 34, -12), Head=(10, 20, -18), Shoulder_L=(-34, 0, 96), Elbow_L=(-10, 0, 0), Shoulder_R=(-46, 0, -78), Elbow_R=(-24, 0, 0),
                Hip_L=(-34, 0, 10), Knee_L=(56, 0, 0), Hip_R=(12, 0, -4), Knee_R=(44, 0, 0))
    tropeca = dict(Pelvis=((-14, 292, 10), (0.4, -2.2, -2.6)), Body=(26, 20, 8), Head=(24, 10, 10), Shoulder_L=(-70, 0, 44), Elbow_L=(-30, 0, 0), Shoulder_R=(-84, 0, -40), Elbow_R=(-20, 0, 0),
                   Hip_L=(-62, 0, 12), Knee_L=(70, 0, 0), Hip_R=(-46, 0, -14), Knee_R=(84, 0, 0))
    senta = dict(Pelvis=((-20, 326, 4), (0.2, -q - 0.2, -3.0)), Body=(38, 6, 4), Head=(36, 0, 8), Shoulder_L=(30, 0, 40), Elbow_L=(-14, 0, 0), Shoulder_R=(26, 0, -44), Elbow_R=(-14, 0, 0),
                 Hip_L=(-64, 0, 18), Knee_L=(34, 0, 0), Hip_R=(-70, 0, -20), Knee_R=(56, 0, 0))
    balanca = dict(senta, Pelvis=((-26, 330, -4), (0.2, -q, -3.0)), Body=(12, -8, -10), Head=(-10, -20, -16))
    deita = dict(Pelvis=((-86, 338, 8), (0.2, -q, -3.4)), Body=(-4, -12, 0), Head=(-6, -38, 0), Shoulder_L=(-40, 0, 82), Elbow_L=(-40, 0, 0), Shoulder_R=(-10, 0, -34), Elbow_R=(-70, 0, 0),
                 Hip_L=(-8, 0, 20), Knee_L=(12, 0, 0), Hip_R=(-52, 0, -14), Knee_R=(88, 0, 0))
    dos_dois_lados('Toll_Death_Turn', [(0, dict(Body=(6, 0, 0))), (.07, torce, 'out'), (.27, roda, 'lin'), (.44, tropeca, 'lin'), (.58, senta, 'in'), (.64, dict(senta, Pelvis=((-18, 326, 4), (0.2, -q + 0.5, -3.0)), Hip_L=(-76, 0, 18), Hip_R=(-82, 0, -20)), 'out'),
                                         (.7, senta, 'in'), (.86, balanca), (1.08, deita, 'in'), (1.15, dict(deita, Pelvis=((-80, 338, 6), (0.2, -q + 0.4, -3.4)), Head=(14, -30, 0), Hip_L=(-20, 0, 20)), 'out'),
                                         (1.24, deita, 'in'), (1.4, dict(deita, Hip_R=(-34, 0, -30), Knee_R=(66, 0, 0), Head=(-6, -46, 0))), (1.6, dict(deita, Hip_R=(-34, 0, -30), Knee_R=(66, 0, 0), Head=(-6, -46, 0)))], 60)


def _passo(p, forca=1.0):
    return dict(Hip_L=(-30 * forca * sin(p), 0, 2), Knee_L=(8 + 30 * forca * max(0, cos(p)), 0, 0), Ankle_L=(-4 + 8 * sin(p), 0, 0),
                Hip_R=(30 * forca * sin(p), 0, -2), Knee_R=(8 + 30 * forca * max(0, -cos(p)), 0, 0), Ankle_R=(-4 - 8 * sin(p), 0, 0))


def _esqueleto(editor, g):
    escudo = dict(Shoulder_L=(-40, 0, -16), Elbow_L=(-50, 0, 0), Wrist_L=(84, 0, 0))
    lanca = dict(Shoulder_R=(-6, 0, -12), Elbow_R=(-74, 0, 0), Wrist_R=(130, 0, 0))
    _laco(editor, g, 'March', 0.96, lambda p: dict(_passo(p), **escudo, Pelvis=((4, 0, 0), (0, -0.6 + 0.45 * abs(cos(p)), 0)), Body=(12, 3 * sin(p), 0), Head=(-8, 0, 3 * sin(p)),
                                                 Shoulder_R=(-6 + 3 * sin(2 * p), 0, -12), Elbow_R=(-74, 0, 0), Wrist_R=(130 - 3 * sin(2 * p), 0, 0)))
    base = dict(escudo, **lanca, Pelvis=((4, 0, 0), (0, -0.4, 0)), Body=(12, 0, 0), Head=(-8, 0, 0))
    puxa = dict(base, Pelvis=((0, 0, 0), (0, -1.4, -1.4)), Body=(4, -26, 0), Head=(-2, 22, 0), Shoulder_L=(-40, 26, 12), Shoulder_R=(44, 0, -34), Elbow_R=(-96, 0, 0), Wrist_R=(142, 0, 0), Hip_L=(-30, 0, 4), Knee_L=(34, 0, 0), Hip_R=(16, 0, -4), Knee_R=(22, 0, 0))
    fura = dict(base, Pelvis=((12, 0, 0), (0, -2.2, 3.4)), Body=(20, 26, 0), Head=(-22, -18, 0), Shoulder_R=(-74, -20, -14), Elbow_R=(-4, 0, 0), Shoulder_L=(-34, 0, 6), Wrist_R=(108, 0, 0), Hip_L=(-54, 0, 4), Knee_L=(48, 0, 0), Hip_R=(34, 0, -4), Knee_R=(12, 0, 0))
    suave(editor, g, 'Thrust', [(0, base), (.3, puxa, 'out'), (.5, puxa), (.6, fura, 'in'), (.78, fura), (1.0, base)])
    # A lança vai deitada, reta para o herói, por fora do escudo; e o escudo fica em pé, de frente para ele (29/12/2026).
    aponta(editor, 'Thrust', 'Wrist_R', [(0, 66), (.3, 88), (.5, 88), (.6, 91), (.78, 91), (1.0, 66)])
    aponta(editor, 'Thrust', 'Wrist_L', 10)


def _cultista(editor, g):
    _laco(editor, g, 'Haul', 0.62, lambda p: dict(_pernas(p, 0.85), Pelvis=((10, 0, 0), (0, -0.8 + 0.5 * abs(sin(p)), 0)), Body=(26, -8 + 5 * sin(p), -4), Head=(-20, 8, 5 * sin(p)),
                                                Shoulder_L=(-34 + 14 * sin(p), 0, 20), Elbow_L=(-58, 0, 0), Shoulder_R=(16 + 8 * sin(p), 0, -34), Elbow_R=(-14, 0, 0)))
    _laco(editor, g, 'Stuck', 1.1, lambda p: dict(Pelvis=((16, 0, 0), (0, -2.0 - 0.4 * sin(p), 0.8 * sin(p))), Body=(30 + 6 * sin(p), 22, 0), Head=(-26, -14 + 8 * sin(2 * p), 6),
                                                Shoulder_L=(-20 - 10 * sin(p), 0, 26), Elbow_L=(-50, 0, 0), Shoulder_R=(46 - 6 * sin(p), 0, -26), Elbow_R=(-8, 0, 0),
                                                Hip_L=(-56, 0, 6), Knee_L=(54 + 4 * sin(p), 0, 0), Hip_R=(24, 0, -8), Knee_R=(22, 0, 0)))


# Braço esquerdo do tamboreiro, resolvido no espaço do tronco (o tambor é preso nele): a mão fica do lado de fora do aro e
# a cabeça da baqueta cai na pele. Se o tambor ou a baqueta mudarem em ato_ponte.py, estas poses mudam junto.
TOQUE = dict(Shoulder_L=(-34, 20, 56), Elbow_L=(-52, -20, 0), Wrist_L=(23, -25, -1))
MEIO = dict(Shoulder_L=(-54, 19, 54), Elbow_L=(-33, -20, 0), Wrist_L=(34, -25, 2))
FORTE = dict(Shoulder_L=(-38, 17, 56), Elbow_L=(-49, -20, 0), Wrist_L=(25, -26, -1))
REPIQUE = dict(Shoulder_L=(-44, 23, 54), Elbow_L=(-46, -20, 0), Wrist_L=(27, -25, 0))
ALTO = dict(Shoulder_L=(-99, 17, -1), Elbow_L=(-74, 1, 0), Wrist_L=(51, -3, 1))


def _entre(a, b, u):
    return {j: tuple(x + (y - x) * u for x, y in zip(a[j], b[j])) for j in a}


def _brutamonte(editor, g):
    """O tamboreiro. As duas mãos levam baqueta: no jogo, mob_peca.gd troca a clava por uma igual à da esquerda."""
    dois = lambda pose: dict(pose, **_espelho(pose))
    flexao = lambda a: dict(Hip_L=(-a, 0, 3), Knee_L=(2 * a, 0, 0), Ankle_L=(-a, 0, 0), Hip_R=(-a, 0, -3), Knee_R=(2 * a, 0, 0), Ankle_R=(-a, 0, 0))

    # Uma batida por passo, mãos alternadas: a baqueta quica na pele, sobe e volta a cair.
    def marcha(p):
        esq, dire = _entre(TOQUE, MEIO, abs(sin(p / 2))), _entre(TOQUE, MEIO, abs(cos(p / 2)))
        return dict(_passo(p, 0.8), **esq, **_espelho(dire), Pelvis=((-4, 0, 0), (0, 0.4 * abs(cos(p)), 0)), Body=(-4, 3 * sin(p), 2.5 * cos(p)), Head=(4 + 3 * abs(cos(p)), 5 * cos(p), 0))
    _laco(editor, g, 'March', 1.0, marcha, 24)

    # A batida forte: as duas baquetas sobem acima da cabeça e caem juntas na pele, em BATIDA segundos.
    base = dict(dois(MEIO), Pelvis=((-4, 0, 0), (0, 0, 0)), Body=(-4, 0, 0), Head=(6, 0, 0))
    ergue = dict(dois(ALTO), Pelvis=((-6, 0, 0), (0, 0, 0)), Body=(-10, 0, 0), Head=(-8, 0, 0))
    bate = dict(dois(FORTE), **flexao(27), Pelvis=((0, 0, 0), (0, -1.2, 0)), Body=(3, 0, 0), Head=(16, 0, 0))
    solta = dict(dois(REPIQUE), **flexao(18), Pelvis=((-2, 0, 0), (0, -0.5, 0)), Body=(-1, 0, 0), Head=(10, 0, 0))
    suave(editor, g, 'Drum', [(0, base), (.19, ergue, 'out'), (.25, ergue), (BATIDA, bate, 'in'), (.37, bate), (.46, solta, 'out'), (.7, base)], 60)

    # De perto: o golpe do Brutamonte dobrava o corpo e enterrava o tambor. Aqui ele se inclina pouco, avança um passo e
    # desce as duas baquetas por cima do aro. Mesmos tempos de Windup e Strike, que o jogo usa para o acerto.
    arma = dict(ergue, Pelvis=((-6, 0, 0), (0, 0, -1.2)), Body=(-12, 0, 0), Head=(4, 0, 0))
    treme = dict(arma, Pelvis=((-7, 0, 0), (0, 0, -1.6)), Body=(-14, 0, 0))
    desce = dict(Shoulder_L=(-86, -10, 6), Elbow_L=(-4, 0, 0), Wrist_L=(80, 0, 0), Pelvis=((3, 0, 0), (0, -0.9, 2.6)), Body=(5, 0, 0), Head=(-6, 0, 0),
                 Hip_L=(-40, 0, 5), Knee_L=(40, 0, 0), Ankle_L=(-3, 0, 0), Hip_R=(16, 0, -5), Knee_R=(18, 0, 0), Ankle_R=(-20, 0, 0))
    desce.update({j: v for j, v in _espelho({k: desce[k] for k in ('Shoulder_L', 'Elbow_L', 'Wrist_L')}).items()})
    peso = dict(desce, Pelvis=((4, 0, 0), (0, -1.1, 2.6)), Body=(6, 0, 0), Shoulder_L=(-80, -10, 6), Shoulder_R=(-80, 10, -6))
    suave(editor, g, 'Drum_Windup', [(0, base), (.2, arma, 'out'), (.6, treme, 'lin')])
    suave(editor, g, 'Drum_Strike', [(0, treme), (.07, desce, 'in'), (.24, peso, 'out'), (.42, base)], 60)

    # A morte: cai de joelhos, o tambor bate no chão e segura o peso; ele desaba com a cara na pele e os braços escorregam.
    solto = lambda a, z, c, m=10: dict(Shoulder_L=(a, 0, z), Elbow_L=(c, 0, 0), Shoulder_R=(a, 0, -z), Elbow_R=(c, 0, 0), Wrist_L=(m, 0, 0), Wrist_R=(m, 0, 0))
    joelhos = lambda q, k: dict(Hip_L=(q, 0, 9), Knee_L=(k, 0, 0), Ankle_L=(30, 0, 0), Hip_R=(q, 0, -9), Knee_R=(k, 0, 0), Ankle_R=(30, 0, 0))
    leva = dict(solto(-80, 66, -20), **flexao(14), Pelvis=((-8, 0, 0), (0, 0, -1.2)), Body=(-8, 12, 0), Head=(-24, -12, 0))
    cai = dict(solto(-96, 58, -30), **joelhos(0, 84), Pelvis=((-4, 0, 0), (0, 0, -0.6)), Body=(-2, 4, 0), Head=(-6, 0, 0))
    chao = dict(solto(-40, 40, -40, 30), **joelhos(4, 88), Pelvis=((-5, 0, 0), (0, 0, -0.6)), Body=(-1, 0, 0), Head=(40, 0, 6))
    quica = dict(solto(-58, 46, -34, 20), **joelhos(4, 86), Pelvis=((-7, 0, 3), (0, 0, -0.8)), Body=(-3, 0, 2), Head=(16, 0, -4))
    curva = dict(solto(-34, 34, -30, 44), **joelhos(4, 88), Pelvis=((-5, 0, 0), (0, 0, -0.6)), Body=(0, 0, 0), Head=(58, 8, 14))
    fim = dict(solto(-20, 30, -22, 52), **joelhos(4, 88), Pelvis=((-5, 0, -3), (0, 0, -0.6)), Body=(1, 0, -4), Head=(62, 10, 20))
    _no_piso(editor, g, 'Drum_Death', [(0, dict(dois(MEIO), Pelvis=((0, 0, 0), (0, 0, 0)))), (.1, leva, 'out'), (.36, cai, 'in'), (.44, chao, 'in'), (.56, quica, 'out'), (.68, curva, 'in'), (.95, fim), (1.4, fim)])


CORPO = ('Body', 'Head', 'Shoulder_L', 'Shoulder_R', 'Elbow_L', 'Elbow_R', 'Knee_L', 'Knee_R', 'Ankle_L', 'Ankle_R')


def _no_piso(editor, g, nome, quadros, fps=60):
    """Como `suave`, mas a altura da bacia é a que faz o ponto mais baixo do corpo e do tambor encostar no chão."""
    suave(editor, g, nome, quadros, fps)
    pontos = {}
    for junta in CORPO:
        P = _pontos(editor, junta)
        a, b = P.min(0), P.max(0)
        pontos[junta] = np.array([(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])])
    n, v = np.array((0, cos(radians(34)), sin(radians(34)))), np.array((0, -sin(radians(34)), cos(radians(34))))
    aro = [np.array((0, 14.6, 14.2)) + n * h + 8.8 * (np.array((cos(a), 0, 0)) + v * sin(a)) for h in (-6.6, 7.6) for a in np.linspace(0, tau, 16, endpoint=False)]
    pontos['Body'] = np.vstack([pontos['Body'], aro])
    _assenta(editor, nome, pontos, fps)


def _assenta(editor, nome, pontos, fps=60):
    """Sobe ou desce a bacia, quadro a quadro, até o ponto mais baixo de `pontos` (junta: vértices) encostar no chão."""
    clip = editor._clips[nome]
    total = round(clip.duration * fps)
    alturas = []
    for t in [min(round(clip.duration * i / total, 4), clip.duration) for i in range(total + 1)]:
        baixo = 99.0
        for junta, P in pontos.items():
            o, p = np.array(clip.world_point(junta, t)), np.array(editor.rest_point(junta))
            baixo = min(baixo, ((P - p) @ _giro(editor, clip, junta, t).T + o)[:, 1].min())
        alturas.append((t, _euler(_giro(editor, clip, 'Pelvis', t)), clip.world_point('Pelvis', t), baixo))
    p0 = editor.rest_point('Pelvis')
    _limpa(editor, clip, 'Pelvis')
    for t, giro, o, baixo in alturas:
        clip.group('Pelvis').key(t, rotation=giro, position=(o[0] - p0[0], o[1] - p0[1] - baixo, o[2] - p0[2]))


DO_TIPO = dict(goblin=_goblin, esqueleto=_esqueleto, cultista=_cultista, brutamonte=_brutamonte)


def extras(editor, tipo):
    if tipo in DO_TIPO:
        DO_TIPO[tipo](editor, set(editor.group_names))
