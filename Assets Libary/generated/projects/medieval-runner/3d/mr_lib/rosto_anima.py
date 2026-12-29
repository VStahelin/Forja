"""Expressões do rosto do Guerreiro (29/12/2026), somadas aos clipes que já existem sem mexer nas trilhas do corpo.

Ossos de herois2.rosto_guerreiro: Jaw, Brow_L e Brow_R, só com giro. Uma expressão é (abre, sobe, inclina):
abre: quanto o queixo desce, em fração da cabeça (0 fechado, 0.1 dentes de cima, 0.2 dentes cerrados, 0.3 grito);
sobe: quanto a sobrancelha sobe, em fração da cabeça; inclina: graus a mais para o nariz (negativo levanta a ponta de dentro).
A fala não entra aqui: o jogo soma a boca pelo volume da voz.
"""
from math import asin, cos, degrees, tau

from mr_lib.herois2 import ROSTO_QUEIXO, ROSTO_SOBRANCELHA

SERIO = (0, .012, -5)
FORCA = (.13, -.012, 3)       # dentes à mostra, de esforço
CERRADO = (.17, -.02, 6)
GRITO = (.35, -.035, 10)
DOR = (.25, .045, -30)
SUSTO = (.31, .065, -22)
LEVE = (.15, .045, -15)


def _chave(clip, t, e):
    abre, sobe, inclina = e
    clip.group('Jaw').key(t, rotation=(degrees(asin(abre / (ROSTO_QUEIXO + .3))), 0, 0))
    lift = -degrees(asin(sobe / (ROSTO_SOBRANCELHA + .1)))
    clip.group('Brow_L').key(t, rotation=(lift, 0, inclina))
    clip.group('Brow_R').key(t, rotation=(lift, 0, -inclina))


def _mais(e, abre=0, sobe=0, inclina=0):
    return (max(0, e[0] + abre), e[1] + sobe, e[2] + inclina)


def guerreiro(editor):
    clipes = editor._clips

    def poe(nome, quadros):
        """quadros: (tempo em segundos, expressão)."""
        for t, e in quadros:
            _chave(clipes[nome], t, e)

    def ciclo(nome, base, abre=0.0, sobe=0.0, vezes=1, n=8):
        """Laço: a expressão com uma respiração por cima."""
        d = clipes[nome].duration
        n *= vezes
        poe(nome, [(d * i / n, _mais(base, abre * (1 - cos(tau * vezes * i / n)) / 2, sobe * (1 - cos(tau * vezes * i / n)) / 2)) for i in range(n + 1)])

    ciclo('Idle', SERIO, .018, .012)
    ciclo('Fight_Idle', (0, -.012, 3), .018, .006)
    for nome in ('Run', 'Run_Strafe_L', 'Run_Strafe_R'):
        ciclo(nome, FORCA, .035, .008, 2)
    for nome in ('Sprint', 'Sprint_Strafe_L', 'Sprint_Strafe_R'):
        ciclo(nome, CERRADO, .035, .008, 2)
    for nome in ('Fight_F', 'Fight_B', 'Fight_L', 'Fight_R'):
        ciclo(nome, FORCA, .03, .006)
    ciclo('Victory', LEVE, .06, .01, 2)
    # Golpes: cerra os dentes ao armar, grita quando a lâmina entra (0,145), segura depois que ela sai (0,24), para dar tempo de ver, e volta. O jogo estica o clipe junto.
    for nome in ('Axe_Sweep_L', 'Axe_Sweep_R', 'Axe_Cross', 'Axe_Upper', 'Axe_Thrust', 'Shield_Bash'):
        poe(nome, [(0, FORCA), (.09, (.03, -.03, 8)), (.13, (.05, -.03, 9)), (.155, _mais(GRITO, -.02)), (.38, _mais(GRITO, -.02)), (.46, CERRADO), (.5, FORCA)])
    for nome in ('Axe_Chop', 'Axe_Spin', 'Axe_Quake'):
        poe(nome, [(0, FORCA), (.08, (.02, -.03, 9)), (.125, (.06, -.03, 9)), (.155, GRITO), (.4, GRITO), (.47, CERRADO), (.5, FORCA)])
    poe('Attack', [(0, FORCA), (.14, (.03, -.03, 8)), (.24, GRITO), (.34, GRITO), (.5, FORCA)])
    for nome in ('Throw_Axe_R', 'Throw_Axe_L'):
        poe(nome, [(0, FORCA), (.1, (.03, -.03, 8)), (.17, _mais(GRITO, -.05)), (.24, _mais(GRITO, -.05)), (.33, FORCA)])
    poe('Charge', [(0, FORCA), (.12, CERRADO), (.2, GRITO), (.58, GRITO), (.8, FORCA)])
    poe('Hurt', [(0, FORCA), (.05, DOR), (.2, _mais(DOR, -.05)), (.36, FORCA)])
    for nome in ('Roll_L', 'Roll_R', 'Roll_B'):
        poe(nome, [(0, FORCA), (.08, (.02, -.03, 8)), (.36, (.04, -.03, 8)), (.48, FORCA)])
    # Queda da ponte: susto, força para se segurar, grito ao largar.
    poe('Fall_Hole', [(0, FORCA), (.1, SUSTO), (.42, SUSTO), (.52, CERRADO), (.88, _mais(CERRADO, -.03)), (1.0, SUSTO), (1.9, _mais(SUSTO, .02))])
    # No fim: um clipe novo do herói sem expressão não passa despercebido.
    falta = [n for n, c in clipes.items() if not any(x.name == 'Jaw' and x.uuid in c._tracks for x in editor.controls())]
    if falta:
        raise ValueError(f'Clipes sem expressão: {falta}')
