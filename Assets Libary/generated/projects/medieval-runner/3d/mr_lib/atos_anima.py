"""Clipes que os atos 2 e 3 somam aos modelos originais dos inimigos (26/12/2026). Nada do que já existia muda.

goblin: Drop (no ar, em laço), Land (cai agachado e se levanta em LEVANTA segundos) e Push (corre empurrando o carrinho).
Toll_Death_Knee e Toll_Death_Turn, _L e _R: as mortes do cobrador da cancela, ato 1.

Ato 3. esqueleto: March (passo de fila, escudo na frente e lança deitada) e Thrust (a estocada da fila).
cultista: Haul (corre puxando a corrente com a mão direita) e Stuck (preso ao peso, puxa e não sai do lugar).
brutamonte: March (anda batendo de leve no tambor) e Drum (a batida forte, que pega em BATIDA segundos).
"""
from math import cos, sin, tau

from mr_lib.arma_na_mao import aponta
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
    lado = dict(Pelvis=((8, 26, -86), (2.4, -q + 0.35, -0.8)), Body=(18, 6, -4), Head=(12, 10, -14), Shoulder_L=(-92, 0, 10), Elbow_L=(-34, 0, 0), Shoulder_R=(-52, 0, 18), Elbow_R=(-50, 0, 0),
                Hip_L=(-46, 0, 4), Knee_L=(74, 0, 0), Hip_R=(-18, 0, -4), Knee_R=(52, 0, 0))
    # O poste fica do lado da alavanca: ele tomba para o outro.
    ergue, vai, lado = _espelho(ergue), _espelho(vai), _espelho(lado)
    dos_dois_lados('Toll_Death_Knee', [(0, dict(Body=(6, 0, 0))), (.07, leva, 'out'), (.13, leva), (.3, cambaleia, 'out'), (.46, joelho, 'in'), (.53, dict(joelho, Pelvis=((6, -6, 0), (-0.6, -3.35, -1.5)), Body=(50, -6, 4)), 'out'),
                                         (.74, ergue), (.9, vai, 'in'), (1.02, lado, 'in'), (1.09, dict(lado, Pelvis=((8, -26, 80), (-2.5, -q + 0.9, -0.8)), Shoulder_L=(-70, 0, 0), Hip_L=(-30, 0, 14)), 'out'),
                                         (1.18, lado, 'in'), (1.36, dict(lado, Head=(18, -14, 20), Shoulder_R=(-98, 0, -4), Knee_L=(40, 0, 0))), (1.6, dict(lado, Head=(18, -14, 20), Shoulder_R=(-98, 0, -4), Knee_L=(40, 0, 0)))], 60)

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


def _brutamonte(editor, g):
    # A mão direita segura a clava e a esquerda a baqueta: as pontas caem na pele do tambor, na frente da barriga.
    def toca(p):
        a, b = max(0, sin(2 * p)), max(0, -sin(2 * p))
        return dict(Shoulder_L=(-48 - 26 * a, 0, 8), Elbow_L=(-52 - 14 * a, -34, 0), Wrist_L=(30, 0, 0), Shoulder_R=(-48 - 26 * b, 0, -8), Elbow_R=(-52 - 14 * b, 34, 0), Wrist_R=(30, 0, 0))
    _laco(editor, g, 'March', 1.0, lambda p: dict(_passo(p, 0.8), **toca(p), Pelvis=((-4, 0, 0), (0, 0.4 * abs(cos(p)), 0)), Body=(-4, 3 * sin(p), 3 * sin(p)), Head=(4, 0, 6 * sin(p))))
    base = dict(toca(0), Pelvis=((-4, 0, 0), (0, 0, 0)), Body=(-4, 0, 0), Head=(4, 0, 0))
    ergue = dict(base, Body=(-20, 0, 0), Head=(-10, 0, 0), Shoulder_L=(-158, 0, 18), Elbow_L=(-40, -10, 0), Shoulder_R=(-158, 0, -18), Elbow_R=(-40, 10, 0), Hip_L=(-8, 0, 6), Hip_R=(-8, 0, -6))
    bate = dict(base, Pelvis=((6, 0, 0), (0, -1.6, 0)), Body=(12, 0, 0), Head=(6, 0, 0), Shoulder_L=(-54, 0, 6), Elbow_L=(-28, -34, 0), Wrist_L=(24, 0, 0), Shoulder_R=(-54, 0, -6), Elbow_R=(-28, 34, 0), Wrist_R=(24, 0, 0),
                Hip_L=(-24, 0, 8), Knee_L=(26, 0, 0), Hip_R=(-24, 0, -8), Knee_R=(26, 0, 0))
    suave(editor, g, 'Drum', [(0, base), (.2, ergue, 'out'), (.26, ergue), (BATIDA, bate, 'in'), (.42, dict(bate, Shoulder_L=(-70, 0, 8), Shoulder_R=(-70, 0, -8)), 'out'), (.7, base)])


DO_TIPO = dict(goblin=_goblin, esqueleto=_esqueleto, cultista=_cultista, brutamonte=_brutamonte)


def extras(editor, tipo):
    if tipo in DO_TIPO:
        DO_TIPO[tipo](editor, set(editor.group_names))
