"""RASCUNHO 1 para A Obra: a pisada. Pé no chão, palma de madeira e um canto grave que qualquer um assobia."""
from musica import Musica

m = Musica("Rascunho 1 da Obra: a pisada", bpm=96, compassos=24, compasso="4/4", tom="a dorico", sala="salao", volume_lufs=-18,
           semente=41, tags="rascunho, run, ato 2, obra, canto de trabalho")
TEMA = ("a2:1 a2:.5 c3 d3:1 e3 | g3:1.5 e3:.5 d3:2 | c3:1 c3:.5 d3 e3:1 d3:.5 c3 | a2:3 r:1 | "
        "a3:1 a3:.5 g3 e3:1 g3 | f#3:1.5 e3:.5 d3:2 | e3:1 d3:.5 c3 b2:1 g2 | a2:3 r:1 |")
cellos = m.trilha("violoncelos", "violoncelos", camada="canto", volume=-2, pan=-.1, sala=.25)
trompas = m.trilha("trompas", "trompa", camada="canto", volume=-3, pan=.3, sala=.4)
violas = m.trilha("violas", "violas", camada="canto", volume=-4, pan=-.35, sala=.35)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="pisada", volume=-6, sala=.15)
pe = m.trilha("pisada", "bumbo", camada="pisada", volume=2, sala=.3)
palma = m.trilha("madeira", "tronco", camada="pisada", volume=1, pan=.15, sala=.3)
pe.bate(1, "normal", "X.x.....X.......", .25, .85, vezes=24)
palma.bate(1, "agudo", "....X.......X...", .25, .8, vezes=24)
cellos.toca(1, TEMA, .8, vezes=3)
for c in (9, 17):
    trompas.toca(c, TEMA, .7)
    baixo.toca(c, "a2:4 | g2 | c2 | a2 | a2 | d2 | e2:2 g2 | a2:4 |", .7)
violas.toca(17, "e4:4 | d4 | e4 | c4 | e4 | d4 | b3:2 d4 | e4:4 |", .7)
