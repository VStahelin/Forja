"""Cresce por 3 s e corta seco. O corte é o momento do acontecimento.

Trilha da abertura. A 60 batidas por minuto, 1 tempo é 1 segundo: cada acento cai no segundo marcado em T.
TEMA e DRAGAO são os mesmos em todas as cenas.
"""
from musica import Musica

m = Musica("Acento: Subida", bpm=60, compassos=3, compasso="1/4", tom="d menor", sala="seco", loop=False, volume_lufs=-18,
           semente=82, tags="abertura, cutscene, acento, subida")
TEMA = "d3:2~ a3:2 d4:3~ e4:1 f4:2~ e4:1 d4:1 a3:4 bb3:2~ d4:2 c4:2~ a3:2 g3:1~ a3:1 bb3:1 c4:1 d4:4"
MAIOR = "d3:2~ a3:2 d4:3~ e4:1 f#4:2~ e4:1 d4:1 a3:4 b3:2~ d4:2 c#4:2~ a3:2 b3:1~ c#4:1 d4:1 e4:1 d4:4"
DRAGAO = "d2:3~ eb2:1 ab2:3~ g2:1 eb2:2~ d2:2"
cordas = m.trilha("violas_tremolo", "violas_tremolo", volume=-4, pan=.3, sala=.1)
altas = m.trilha("violinos_tremolo", "violinos_tremolo", volume=-5, pan=-.3, sala=.1)
baixo = m.trilha("contrabaixo", "contrabaixo", volume=-4, sala=.1)
tambor = m.trilha("timpanos", "timpanos", volume=-3, sala=.1)
cordas.em(0, "[d3 a3]:1 [eb3 bb3]:1 [e3 b3]:1.2", .7)
altas.em(1, "[ab4 d5]:1 [a4 eb5]:1.2", .7)
baixo.em(0, "d2:3.2", .7)
for k in range(24):
    tambor.golpe(k / 8, "t2", .5)
for t in m.trilhas:
    t.dinamica((0, -26), (2.9, 0), (3, -70))
