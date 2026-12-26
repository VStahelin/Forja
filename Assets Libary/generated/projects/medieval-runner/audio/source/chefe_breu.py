"""Mestre Breu e o Bate-Estaca, chefe do ato 2: o canto da Obra virou máquina. O peso cai no 1 de cada compasso."""
from musica import Musica

m = Musica("Mestre Breu", bpm=138, compassos=44, compasso="5/4", tom="e frigio", sala="salao", volume_lufs=-17, semente=29,
           tags="chefe, ato 2, stonepass, máquina, pesada, fogo")
R1 = "e2:1! e2:.5 f2 r e2 g2 f2 e2 d2 |"
R2 = "e2:1! e2:.5 f2 r e2 bb2! a2 f2 d2 |"
CANTO = "e3:3~ g3:2 | a3:3~ b3:2 | a3:2~ g3:1~ f3:2 | e3:5 |"
TURMA = "b3:3~ d4:2 | c4:3~ b3:2 | f3:2~ a3:1~ g3:2 | e3:5 |"
tuba = m.trilha("tuba", "tuba", camada="maquina", volume=-7, sala=.15, articulacao="curta")
baixo = m.trilha("contrabaixo", "contrabaixo", camada="maquina", volume=-8, sala=.12, articulacao="curta")
marcado = m.trilha("trombone_marcado", "trombone_marcado", camada="maquina", volume=-10, pan=-.3, sala=.22)
cellos = m.trilha("violoncelos", "violoncelos", camada="maquina", volume=-11, pan=.3, sala=.2, articulacao="curta")
trombone = m.trilha("trombone", "trombone", camada="canto", volume=-2, pan=-.2, sala=.35)
trompas = m.trilha("trompas", "trompa", camada="canto", volume=-2, pan=.3, sala=.4)
trompete = m.trilha("trompete", "trompete", camada="canto", volume=-3, pan=.1, sala=.35)
fogo = m.trilha("violinos_tremolo", "violinos_tremolo", camada="canto", volume=-5, pan=-.35, sala=.4)
estaca = m.trilha("bumbo", "bumbo", camada="estaca", volume=8, sala=.4)
gongo = m.trilha("gongo", "gongo", camada="estaca", volume=-4, sala=.35)
bigorna = m.trilha("bigorna", "bigorna", camada="estaca", volume=-2, pan=.3, sala=.4)
ferro = m.trilha("ferro", "ferro", camada="estaca", volume=0, pan=-.4, sala=.35)
tons = m.trilha("tons", "tons", camada="estaca", volume=4, pan=.1, sala=.25)
for k, parte in enumerate("riff canto canto fogo riff canto peso peso fogo canto canto".split()):
    c = 1 + 4 * k
    estaca.bate(c, "normal", "X.........", .5, 1, vezes=4)
    bigorna.bate(c, "g1", "X.........", .5, .9, vezes=4)
    gongo.bate(c, "normal", "x.........", .5, .8)
    if parte == "peso":  # a estaca sobe, todo mundo espera, a estaca cai
        for i in range(2):
            fogo.toca(c + 2 * i, "e4:2~ f4:1~ g4:1~ a4:1~ | bb4:2~ b4:1~ c5:1~ d5:1 |", .6 + .15 * i, oitava=i)
        tuba.toca(c, "e2:1! r:4 |", .95, vezes=4)
        baixo.toca(c, "e2:1! r:4 |", .95, vezes=4)
        ferro.bate(c, "martelo", "..o.o.o.x.|x.x.x.xxxx", .5, .8, vezes=2)
        tons.bate(c + 3, "agudo", "........xxxxxxxxXXXX", .25, .8)
        continue
    for i in range(4):
        r = R2 if i == 3 else R1
        for t, o in ((tuba, 0), (baixo, 0), (marcado, 0), (cellos, 1)):
            t.toca(c + i, r, .8, oitava=o)
    tons.bate(c, "grave", "X..x.xx.x.", .5, .75, vezes=4).bate(c, "agudo", "..o...o.xx", .5, .7, vezes=4)
    ferro.bate(c, "martelo", "..x.x..x.x", .5, .75, vezes=4)
    if parte == "canto":
        trombone.toca(c, CANTO, .85)
        trompas.toca(c, TURMA, .75)
        if k in (2, 9, 10):
            trompete.toca(c, CANTO, .65, oitava=1)
    elif parte == "fogo":  # o piche pega fogo
        fogo.toca(c, "[e5 b4]:3~ [f5 c5]:2 | [g5 b4]:3~ [f5 a4]:2 | [e5 b4]:2~ [d5 a4]:3 | [e5 b4]:5 |", .75)
        trompete.toca(c, "r:3 e5:.5! f5 e5 r | r:3 g5:.5! f5 e5 r | r:3 bb4:.5! a4 f4 r | e5:1! r:4 |", .75)
