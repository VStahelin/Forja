"""Vitória: fanfarra curta que abre em ré maior, com sino e tambor."""
from musica import Musica

m = Musica("Vitória da run", bpm=112, compassos=2, compasso="4/4", tom="d mixolidio", sala="salao", loop=False, volume_lufs=-15, semente=6,
           tags="transicao, final, vitoria, festa")
m.trilha("trompa", "trompa", volume=-2, pan=-.25, sala=.35).toca(1, "a3:.75 a3:.25 a3:.5 d4:.5 e4:1 d4:.5 e4:.5 | [a3 d4]:3.5! r:.5 |", .8)
m.trilha("trombone", "trombone", volume=-5, pan=.25, sala=.35).toca(1, "d3:1.5 a3:.5 f#3:1 g3:1 | [f#3 a3]:3.5! r:.5 |", .7)
m.trilha("violoncelos", "violoncelos", volume=-6, sala=.35).toca(1, "d2:2 d2:1 c3:1 | [d2 a2]:3.5! r:.5 |", .7)
FANFARRA = "d5:.75 d5:.25 d5:.5 f#5:.5 a5:1 g5:.5 a5:.5 | d6:3.5! r:.5 |"
m.trilha("flauta", "flauta_doce_soprano", volume=-6, pan=.15, sala=.35).toca(1, FANFARRA, .75)
m.trilha("violinos", "violinos", volume=-7, pan=.1, sala=.4).toca(1, FANFARRA, .75, oitava=-1).toca(2, "[f#4 a4 d5]:3.5", .7)
m.trilha("sinos", "sinos", volume=-10, sala=.5).toca(2, "d4:4", .7)
m.trilha("bumbo", "bumbo", volume=1, sala=.35).bate(1, "normal", "X.x.X.xx|X...", .5, .8)
m.trilha("pandeiro", "pandeiro", volume=-14, pan=-.4, sala=.3).bate(1, "normal", "x.xxx.xx|X...", .5, .7)
