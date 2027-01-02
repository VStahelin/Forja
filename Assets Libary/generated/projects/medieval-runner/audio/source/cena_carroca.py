"""A conversa na carroça. Calor humano, com a filha no meio da frase.

Trilha da abertura. A 60 batidas por minuto, 1 tempo é 1 segundo: cada acento cai no segundo marcado em T.
TEMA e DRAGAO são os mesmos em todas as cenas.
"""
from musica import Musica

m = Musica("Abertura: A Carroça", bpm=60, compassos=16, compasso="1/4", tom="d menor", sala="aberto", loop=True, volume_lufs=-21,
           semente=75, tags="abertura, cutscene, noite, calor, conversa")
TEMA = "d3:2~ a3:2 d4:3~ e4:1 f4:2~ e4:1 d4:1 a3:4 bb3:2~ d4:2 c4:2~ a3:2 g3:1~ a3:1 bb3:1 c4:1 d4:4"
MAIOR = "d3:2~ a3:2 d4:3~ e4:1 f#4:2~ e4:1 d4:1 a3:4 b3:2~ d4:2 c#4:2~ a3:2 b3:1~ c#4:1 d4:1 e4:1 d4:4"
DRAGAO = "d2:3~ eb2:1 ab2:3~ g2:1 eb2:2~ d2:2"
T = {"filha": 7}
harpa = m.trilha("harpa", "harpa", camada="base", volume=-3, pan=-.25, sala=.4)
cordas = m.trilha("violas", "violas", camada="base", volume=-10, pan=.3, sala=.45)
cello = m.trilha("violoncelo", "violoncelos", camada="tema", volume=-5, pan=.1, sala=.4)
filha = m.trilha("violino_solo", "violino_solo", camada="filha", volume=-7, pan=-.15, sala=.5)
harpa.em(0, "f2:.5 c3 a3 c3 f2 c3 a3 c3 bb2 f3 d4 f3 bb2 f3 c4 f3 f2 c3 a3 c3 e2 c3 g3 c3 d2 a2 f3 a2 c2 g2 e3 g2", .5)
cordas.em(0, "[f3 a3]:4 [f3 bb3]:4 [f3 a3]:2 [e3 g3]:2 [d3 f3]:2 [e3 g3]:2", .45)
# O tema principal em fá maior, devagar, como quem conta uma coisa boa.
cello.em(1, "f3:1~ c4:2 bb3:1~ a3:1", .55)
filha.em(T["filha"], "f4:1~ c5:2 d5:1~ c5:1 a4:3", .45)
