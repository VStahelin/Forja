"""Mestre Breu e o Bate-Estaca, chefe do ato 2: a pisada da Obra virou marretada. O tema é o mesmo, mais rápido e com raiva."""
from musica import Musica

m = Musica("Mestre Breu", bpm=132, compassos=56, compasso="4/4", tom="a menor", sala="salao", volume_lufs=-17, semente=29,
           tags="chefe, ato 2, stonepass, pesada, luta")
TEMA = ("a2:1 a2:.5 c3 d3:1 e3 | g3:1.5 e3:.5 d3:2 | c3:1 c3:.5 d3 e3:1 d3:.5 c3 | a2:3 r:1 | "
        "a3:1 a3:.5 g3 e3:1 g3 | f3:1.5 e3:.5 d3:2 | e3:1 d3:.5 c3 b2:1 g#2 | a2:3 r:1 |")
RAIVA = ("e3:1 e3:.5 f3 a3:1 g#3 | b3:1.5 a3:.5 g#3:2 | a3:1 f3:.5 a3 d3:1 f3:.5 d3 | e3:3 r:1 | "
         "e3:1 e3:.5 f3 a3:1 b3 | c4:1.5 d4:.5 b3:2 | a3:1 f3:.5 d3 b2:1 g#2 | a2:3 r:1 |")
RAIZ = ["a2", "a2", "c3", "a2", "a2", "d2", "e2", "a2"]
RAIZ_RAIVA = ["a2", "e2", "d2", "e2", "a2", "a2", "e2", "a2"]
trombone = m.trilha("trombone", "trombone", camada="canto", volume=-2, pan=-.15, sala=.3)
trompas = m.trilha("trompas", "trompa", camada="canto", volume=-2, pan=.3, sala=.4)
violinos = m.trilha("violinos", "violinos_tremolo", camada="canto", volume=-1, pan=-.35, sala=.4)
cellos = m.trilha("violoncelos", "violoncelos", camada="maquina", volume=-6, pan=.15, sala=.18, articulacao="curta")
baixo = m.trilha("contrabaixo", "contrabaixo", camada="maquina", volume=-4, sala=.12, articulacao="curta")
estaca = m.trilha("estaca", "bumbo", camada="estaca", volume=4, sala=.35)
palma = m.trilha("madeira", "tronco", camada="estaca", volume=1, pan=.15, sala=.25)
bigorna = m.trilha("bigorna", "bigorna", camada="estaca", volume=-6, pan=.35, sala=.4)
for k, parte in enumerate("tema tema raiva tema queda raiva tema".split()):
    c = 1 + 8 * k
    if parte == "queda":  # a estaca sobe devagar, todo mundo espera, e ela cai
        for i in range(4):
            d = c + 2 * i
            estaca.bate(d, "normal", "X" + "." * 15, .25, 1)
            bigorna.bate(d, "g1", "X" + "." * 15, .25, .9)
            baixo.toca(d, "a2:1! r:3 | r:4 |", .95)
            cellos.toca(d, "a2:1! r:3 | r:4 |", .95)
            violinos.toca(d, ["e4:4~ f4:4", "g#4:4~ a4:4", "b4:4~ c5:4", "d5:4~ e5:4"][i], .8 + .06 * i)
            palma.bate(d + 1, "agudo", "x...x...x.x.xxxx", .25, .7 + .08 * i)
        continue
    estaca.bate(c, "normal", "X.x.....X...x...", .25, .95, vezes=8)
    palma.bate(c, "agudo", "....X.......X.x.", .25, .85, vezes=8)
    bigorna.bate(c, "g1", "X...............|................", .25, .8, vezes=4)
    for i, r in enumerate(RAIZ_RAIVA if parte == "raiva" else RAIZ):
        cellos.toca(c + i, f"{r}:.5! {r}:.25 {r}:.25 {r}:.5! {r}:.5 {r}:.5! {r}:.25 {r}:.25 {r}:.5! {r}:.5 |", .75)
        baixo.toca(c + i, f"{r}:1! {r}:1 {r}:1! {r}:1 |", .8)
    trombone.toca(c, RAIVA if parte == "raiva" else TEMA, .85)
    if k:
        trompas.toca(c, RAIVA if parte == "raiva" else TEMA, .75)
    if k in (3, 5, 6):
        violinos.toca(c, "a4:4 | b4 | c5 | a4 | c5 | d5 | b4 | a4 |" if parte == "tema" else "c5:4 | b4 | a4 | g#4 | c5 | d5 | b4 | a4 |", .7)
