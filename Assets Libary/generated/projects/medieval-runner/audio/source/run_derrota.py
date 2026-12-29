"""Derrota: sino, violino sozinho que não consegue subir e os graves descendo até o fim.
Dura o tempo da cortina preta que cobre a tela."""
from musica import Musica

m = Musica("Derrota na run", bpm=72, compassos=2, compasso="4/4", tom="d menor", sala="catedral", loop=False, volume_lufs=-16, semente=8,
           tags="transicao, final, derrota, triste")
m.trilha("violino", "violino_solo", volume=-7, pan=.15, sala=.55).toca(1, "r:.5 a4:.5~ d5:1~ c5:.5~ a#4:.5~ a4:1~ | f4:1~ e4:.5~ d4:2~ r:.5 |", .55)
m.trilha("violoncelos", "violoncelos", volume=-3, pan=-.15, sala=.4).toca(1, "a3:1! g3:.5~ f3:.5~ d3:1~ c#3:1~ | d3:3.5~ r:.5 |", .7)
m.trilha("trombone", "trombone", volume=-10, pan=.25, sala=.45, agudos=1800).toca(1, "d3:2 a#2:1 a2:1 | d2:3.5 r:.5 |", .55)
m.trilha("contrabaixo", "contrabaixo", volume=-5, sala=.35).toca(1, "d2:2 a#1:1 a1:1 | d2:3.5 r:.5 |", .6)
m.trilha("violas", "violas", volume=-13, pan=-.3, sala=.5).toca(1, "[f3 a3]:2 [d3 f3]:1 [e3 a3]:1 | [d3 a3]:3.5 r:.5 |", .5)
m.trilha("sinos", "sinos", volume=-10, pan=.3, sala=.6).toca(1, "d4:4 | d4:4 |", .6)
m.trilha("tambor", "tambor_gigante", volume=1, sala=.5).bate(1, "macete", "X..x....|X.......", .5, .75)
