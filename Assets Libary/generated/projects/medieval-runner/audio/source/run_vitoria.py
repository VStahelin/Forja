"""Vitória: duas trompas perguntam, o trompete responde e tudo abre em ré maior, com tímpanos e sino."""
from musica import Musica

m = Musica("Vitória da run", bpm=132, compassos=3, compasso="4/4", tom="d mixolidio", sala="salao", loop=False, volume_lufs=-15, semente=6,
           tags="transicao, final, vitoria, festa")
m.trilha("trompa", "trompa", volume=-2, pan=-.25, sala=.35).toca(1, "a3:.75! a3:.25! d4:1! d4:.5 e4:1.5! | d4:1! d4:1! e4:2! | [a3 d4]:3.5! r:.5 |", .8)
m.trilha("trompa_2", "trompa", volume=-5, pan=.3, sala=.4).toca(1, "d3:.75! d3:.25! a3:1! a3:.5 a3:1.5! | g3:1! b3:1! a3:2! | [f#3 a3]:3.5! r:.5 |", .75)
m.trilha("trombone", "trombone", volume=-6, pan=.2, sala=.35).toca(1, "r:2 d3:2 | g3:2 a3:2 | [d3 a3]:3.5! r:.5 |", .75)
m.trilha("trompete", "trompete", volume=-7, pan=.1, sala=.4).toca(1, "r:2 a4:.5! a4:.25! a4:.25! d5:1! | b4:.5! c5:.5! d5:.5! e5:.5! [e5]:1.5! a4:.5! | f#5:3.5! r:.5 |", .75)
m.trilha("violinos", "violinos", volume=-8, pan=-.05, sala=.4).toca(1, "r:4 | [g4 b4]:2 [a4 c#5]:2 | [f#4 a4 d5]:3.5 r:.5 |", .7)
m.trilha("violoncelos", "violoncelos", volume=-6, sala=.35).toca(1, "d2:2 d2:2 | g2:2 a2:2 | [d2 a2]:3.5! r:.5 |", .7)
m.trilha("sinos", "sinos", volume=-10, sala=.5).toca(3, "d4:2 d5:2", .7)
m.trilha("timpanos", "timpanos", volume=-3, sala=.35).bate(1, "t2", "X...x...|x.x.xxxx|X.......", .5, .8)
m.trilha("tambor", "tambor_gigante", volume=-1, sala=.35).bate(1, "macete", "X...X...|x...x...|X.......", .5, .8)
m.trilha("pandeiro", "pandeiro", volume=-15, pan=-.4, sala=.3).bate(1, "normal", "....x.xx|x.xxxxxx|X.......", .5, .7)
