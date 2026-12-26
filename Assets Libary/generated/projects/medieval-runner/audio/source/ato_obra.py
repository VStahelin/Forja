"""A Obra, ato 2 de Stonepass: a pisada. Pé no chão, batida na madeira e um canto grave de quem trabalha junto.

Refeita do zero a partir do rascunho 1, que o Vitor escolheu com os outros dois. Poucos instrumentos de propósito:
as duas primeiras versões tinham gente demais tocando.
"""
from musica import Musica

m = Musica("A Obra", bpm=96, compassos=64, compasso="4/4", tom="a dorico", sala="salao", volume_lufs=-18, semente=41,
           tags="run, ato 2, stonepass, obra, canto de trabalho")
TEMA = ("a2:1 a2:.5 c3 d3:1 e3 | g3:1.5 e3:.5 d3:2 | c3:1 c3:.5 d3 e3:1 d3:.5 c3 | a2:3 r:1 | "
        "a3:1 a3:.5 g3 e3:1 g3 | f#3:1.5 e3:.5 d3:2 | e3:1 d3:.5 c3 b2:1 g2 | a2:3 r:1 |")
PONTE = ("e3:1 e3:.5 g3 a3:1 g3 | c4:1.5 b3:.5 a3:2 | g3:1 e3:.5 g3 d3:1 e3:.5 d3 | c3:3 r:1 | "
         "e3:1 e3:.5 g3 a3:1 b3 | c4:1.5 d4:.5 b3:2 | a3:1 g3:.5 e3 d3:1 b2 | a2:3 r:1 |")
CHAO = "a2:4 | g2 | c2 | a2 | a2 | d2 | e2:2 g2 | a2:4 |"
CHAO_PONTE = "a2:4 | f2 | g2 | c2 | a2 | f2:2 g2 | d2 e2 | a2:4 |"
ALTO = "e4:4 | d4 | e4 | c4 | e4 | d4 | b3:2 d4 | e4:4 |"
# 8 blocos de 8 compassos
FORMA = "so tema ponte tema longe ponte tema cheio".split()

cellos = m.trilha("violoncelos", "violoncelos", camada="canto", volume=-2, pan=-.1, sala=.25)
trompas = m.trilha("trompas", "trompa", camada="canto", volume=-3, pan=.3, sala=.4)
violas = m.trilha("violas", "violas", camada="canto", volume=-4, pan=-.35, sala=.35)
fagote = m.trilha("fagote", "fagote", camada="canto", volume=-4, pan=.15, sala=.35)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="pisada", volume=-5, sala=.15)
pe = m.trilha("pisada", "bumbo", camada="pisada", volume=2, sala=.3)
palma = m.trilha("madeira", "tronco", camada="pisada", volume=1, pan=.15, sala=.3)
bigorna = m.trilha("bigorna", "bigorna", camada="pisada", volume=-12, pan=.4, sala=.5)

for k, parte in enumerate(FORMA):
    c = 1 + 8 * k
    pe.bate(c, "normal", "X.......X......." if parte == "longe" else "X.x.....X.......", .25, .85, vezes=8)
    if parte != "longe":
        palma.bate(c, "agudo", "....X.......X...|....X.......X..x", .25, .8, vezes=4)
    if parte == "so":
        cellos.toca(c, TEMA, .8)
    elif parte == "tema":
        cellos.toca(c, TEMA, .8)
        trompas.toca(c, TEMA, .7)
        baixo.toca(c, CHAO, .7)
        if k > 3:
            violas.toca(c, ALTO, .7)
    elif parte == "ponte":
        cellos.toca(c, PONTE, .8)
        baixo.toca(c, CHAO_PONTE, .7)
        if k > 3:
            violas.toca(c, PONTE, .75, oitava=1)
    elif parte == "longe":  # a turma se afasta: um fagote sozinho, e o passo
        fagote.toca(c, TEMA, .85)
        violas.toca(c, "a3:4 | b3 | c4 | a3 | c4 | a3 | b3 | a3 |", .6)
        bigorna.bate(c, "g1", "....X...........|................", .25, .6, vezes=4)
    else:
        for t in (cellos, trompas):
            t.toca(c, TEMA, .85)
        violas.toca(c, "a4:2~ g4:2 | b4:2~ a4:2 | g4:2~ e4:2 | e4:4 | c5:2~ b4:2 | a4:4 | g4:2~ f#4:2 | e4:4 |", .8)
        baixo.toca(c, CHAO, .8)
