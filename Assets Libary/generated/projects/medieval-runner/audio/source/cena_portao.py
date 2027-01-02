"""A grade cai, e sobra o alívio triste de quem chegou sozinho.

Trilha da abertura. A 60 batidas por minuto, 1 tempo é 1 segundo: cada acento cai no segundo marcado em T.
TEMA e DRAGAO são os mesmos em todas as cenas.
"""
from musica import Musica

m = Musica("Abertura: O Portão", bpm=60, compassos=32, compasso="1/4", tom="d menor", sala="salao", loop=False, volume_lufs=-21,
           semente=78, tags="abertura, cutscene, vila, alívio, triste")
TEMA = "d3:2~ a3:2 d4:3~ e4:1 f4:2~ e4:1 d4:1 a3:4 bb3:2~ d4:2 c4:2~ a3:2 g3:1~ a3:1 bb3:1 c4:1 d4:4"
MAIOR = "d3:2~ a3:2 d4:3~ e4:1 f#4:2~ e4:1 d4:1 a3:4 b3:2~ d4:2 c#4:2~ a3:2 b3:1~ c#4:1 d4:1 e4:1 d4:4"
DRAGAO = "d2:3~ eb2:1 ab2:3~ g2:1 eb2:2~ d2:2"
T = {"grade": 0, "respira": 2.5, "trigo": 14, "volto": 26, "fim": 32}
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="golpes", volume=-4, sala=.5)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-7, sala=.3)
harpa = m.trilha("harpa", "harpa", camada="base", volume=-4, pan=-.25, sala=.45)
cordas = m.trilha("violas", "violas", camada="base", volume=-9, pan=.3, sala=.45)
cello = m.trilha("violoncelo", "violoncelos", camada="tema", volume=-5, pan=.1, sala=.45)
fagote = m.trilha("fagote", "fagote", camada="volto", volume=-5, pan=-.15, sala=.5)
gigante.golpe(T["grade"], "macete", .8)
baixo.em(0, "d2:2.4", .6).em(T["respira"], "d2:4 bb1:4 f2:3.5 bb1:4 g1:4 a1:4", .5)
for s, notas in ((2.5, "d3:1 a3:1 f4:2"), (6.5, "bb2:1 f3:1 d4:2"), (10.5, "f3:1 c4:1 a4:1.5"), (14, "bb2:1 f3:1 d4:2"), (18, "g2:1 d3:1 bb3:2"), (22, "a2:1 e3:1 c4:2")):
    harpa.em(s, notas, .45)
cello.em(5, "d3:1~ a3:2.5", .5).em(T["trigo"], "d4:1.5~ c4:.5 bb3:2 a3:1~ g3:3", .5)
# "Depois eu volto lá": a luz de ré maior aparece e o tema começa de novo.
cordas.em(T["volto"], "[d3 a3]:2 [g3 b3]:2 [f#3 a3]:2", .55)
baixo.em(T["volto"], "d2:2 g1:2 d2:2", .6)
fagote.em(T["volto"], "d3:1~ a3:1 d4:1.5~ e4:.5 f#4:2", .6)
