"""Clipes que os atos 2 e 3 somam aos modelos originais dos inimigos (26/12/2026). Nada do que já existia muda.

goblin: Drop (no ar, em laço), Land (cai agachado e se levanta em LEVANTA segundos) e Push (corre empurrando o carrinho).

Ato 3. esqueleto: March (passo de fila, escudo na frente e lança deitada) e Thrust (a estocada da fila).
cultista: Haul (corre puxando a corrente com a mão direita) e Stuck (preso ao peso, puxa e não sai do lugar).
brutamonte: March (anda batendo de leve no tambor) e Drum (a batida forte, que pega em BATIDA segundos).
"""
from math import cos, sin, tau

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


def _passo(p, forca=1.0):
    return dict(Hip_L=(-30 * forca * sin(p), 0, 2), Knee_L=(8 + 30 * forca * max(0, cos(p)), 0, 0), Ankle_L=(-4 + 8 * sin(p), 0, 0),
                Hip_R=(30 * forca * sin(p), 0, -2), Knee_R=(8 + 30 * forca * max(0, -cos(p)), 0, 0), Ankle_R=(-4 - 8 * sin(p), 0, 0))


def _esqueleto(editor, g):
    escudo = dict(Shoulder_L=(-40, 0, -16), Elbow_L=(-50, 0, 0), Wrist_L=(84, 0, 0))
    lanca = dict(Shoulder_R=(-6, 0, -12), Elbow_R=(-74, 0, 0), Wrist_R=(130, 0, 0))
    _laco(editor, g, 'March', 0.96, lambda p: dict(_passo(p), **escudo, Pelvis=((4, 0, 0), (0, -0.6 + 0.45 * abs(cos(p)), 0)), Body=(12, 3 * sin(p), 0), Head=(-8, 0, 3 * sin(p)),
                                                 Shoulder_R=(-6 + 3 * sin(2 * p), 0, -12), Elbow_R=(-74, 0, 0), Wrist_R=(130 - 3 * sin(2 * p), 0, 0)))
    base = dict(escudo, **lanca, Pelvis=((4, 0, 0), (0, -0.4, 0)), Body=(12, 0, 0), Head=(-8, 0, 0))
    puxa = dict(base, Pelvis=((0, 0, 0), (0, -1.4, -1.4)), Body=(4, -26, 0), Head=(-2, 22, 0), Shoulder_R=(44, 0, -16), Elbow_R=(-96, 0, 0), Wrist_R=(142, 0, 0), Hip_L=(-30, 0, 4), Knee_L=(34, 0, 0), Hip_R=(16, 0, -4), Knee_R=(22, 0, 0))
    fura = dict(base, Pelvis=((12, 0, 0), (0, -2.2, 3.4)), Body=(20, 26, 0), Head=(-22, -18, 0), Shoulder_R=(-74, 0, -4), Elbow_R=(-4, 0, 0), Wrist_R=(108, 0, 0), Hip_L=(-54, 0, 4), Knee_L=(48, 0, 0), Hip_R=(34, 0, -4), Knee_R=(12, 0, 0))
    suave(editor, g, 'Thrust', [(0, base), (.3, puxa, 'out'), (.5, puxa), (.6, fura, 'in'), (.78, fura), (1.0, base)])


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
