"""A Obra, ato 2 de Stonepass: canto de trabalho sem voz, em 7/8. Um puxa, a turma responde, a bigorna marca.

Poucos instrumentos de propósito: o Vitor achou a primeira versão carregada. No máximo sete por parte (eram treze),
e a percussão marca pouco.
"""
from musica import Musica, acorde

m = Musica("A Obra", bpm=126, compassos=96, compasso="7/8", tom="e frigio", sala="salao", volume_lufs=-18, semente=23,
           tags="run, ato 2, stonepass, obra, trabalho, sóbria")
CHAMADA = "e3:1 g3:1 a3:1.5 | b3:2~ a3:.5~ g3:1 | a3:1 g3:1 f3:1.5 | e3:3.5 |"
RESPOSTA = "b3:1 d4:1 c4:1.5 | b3:2~ a3:.5~ g3:1 | f3:1 a3:1 g3:.5~ f3:1 | e3:3.5 |"
SOL = "b4:2~ c5:1.5 | d5:2~ b4:1.5 | a4:2~ c5:1.5 | b4:3.5 | g4:2~ a4:1.5 | b4:2~ g4:1.5 | f4:2~ a4:1.5 | e4:3.5 |"
RIFF = "e2:.5! r:1.5 f2:.5 e2 d2 | e2:.5! r:1.5 d2:.5! r:1 |"
RIFF_F = "f2:.5! r:1.5 g2:.5 f2 e2 | f2:.5! r:1.5 e2:.5! r:1 |"
HS = ["Em", "G", "F", "Em", "C", "G", "F", "Em"]
# 12 blocos de 8 compassos
FORMA = "riff canto canto sombra canto sol sol martelo sombra canto sol canto".split()

tuba = m.trilha("tuba", "tuba", camada="maquina", volume=-5, sala=.15, articulacao="curta")
baixo = m.trilha("contrabaixo", "contrabaixo", camada="maquina", volume=-5, pan=.15, sala=.12, articulacao="curta")
cellos = m.trilha("violoncelos", "violoncelos", camada="maquina", volume=-6, pan=.25, sala=.3)
trombone = m.trilha("trombone", "trombone", camada="canto", volume=-3, pan=-.2, sala=.35)
trompas = m.trilha("trompas", "trompa", camada="canto", volume=-2, pan=.3, sala=.4)
violinos = m.trilha("violinos", "violinos", camada="canto", volume=-5, pan=-.35, sala=.4)
bigorna = m.trilha("bigorna", "bigorna", camada="oficina", volume=-7, pan=.4, sala=.4)
tronco = m.trilha("tronco", "tronco", camada="oficina", volume=-1, pan=-.25, sala=.25)
bumbo = m.trilha("bumbo", "bumbo", camada="oficina", volume=3, sala=.3)

for k, parte in enumerate(FORMA):
    c = 1 + 8 * k
    # A oficina: bumbo no 1 e no 5, madeira no meio, bigorna só de dois em dois compassos.
    if parte != "sombra":
        bumbo.bate(c, "normal", "X...x..", .5, .8, vezes=8)
        tronco.bate(c, "agudo", "..x...x|..x.x..", .5, .7, vezes=4)
    bigorna.bate(c, "g1", {"sombra": "x......|.......|.......|.......", "martelo": "X...x..|X......"}.get(parte, "X......|......."), .5, .7,
                 vezes=2 if parte == "sombra" else 4)
    if parte in ("riff", "martelo"):
        for t in (tuba, baixo):
            t.toca(c, RIFF, .8, vezes=4)
        if parte == "martelo":
            trombone.toca(c + 4, "r:2 e3:1.5 | e3:3.5 | r:2 f3:1.5 | e3:3.5 |", .55)
    elif parte == "canto":  # um puxa, a turma responde
        for i, r in enumerate((RIFF, RIFF, RIFF_F, RIFF)):
            baixo.toca(c + 2 * i, r, .7)
            if k > 1:
                tuba.toca(c + 2 * i, r, .6)
        trombone.toca(c, CHAMADA, .75)
        trompas.toca(c + 4, RESPOSTA, .75)
        if k == len(FORMA) - 1:
            trombone.toca(c + 4, RESPOSTA, .7)
    elif parte == "sombra":  # a obra para: sobram o vento e uma trompa
        cellos.toca(c, "e3:.5 b2 e3 b2 f3 e3 b2 |", .95, vezes=8)
        baixo.toca(c, "e2:3.5 | r | f2:3.5 | r | e2:3.5 | r | d2:3.5 | r |", .9)
        trompas.toca(c, "r:3.5 | b3:1~ c4:1~ b3:1.5 | r:3.5 | a3:1~ c4:1~ f3:1.5 | r:3.5 | b3:1~ d4:1~ c4:1.5 | r:3.5 | a3:3.5 |", .9)
    else:  # a hora do dia em que a luz chega no fundo da obra
        for i, h in enumerate(HS):
            r = acorde(h, 2)[0]
            cellos.soa(c + i, [r if r >= 40 else r + 12, r + 7 if r >= 40 else r + 19], 3.5, .8)
            baixo.soa(c + i, [r if r < 45 else r - 12], 1.5, .65)
        violinos.toca(c, SOL, .75)
        if FORMA[k - 1] == "sol":
            trompas.toca(c, SOL, .6, oitava=-1)
