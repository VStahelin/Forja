"""Impacto grave solto. O golpe está no instante zero.

Trilha da abertura. A 60 batidas por minuto, 1 tempo é 1 segundo: cada acento cai no segundo marcado em T.
TEMA e DRAGAO são os mesmos em todas as cenas.
"""
from musica import Musica

m = Musica("Acento: Impacto Grave", bpm=60, compassos=3, compasso="1/4", tom="d menor", sala="salao", loop=False, volume_lufs=-16,
           semente=81, tags="abertura, cutscene, acento, impacto")
TEMA = "d3:2~ a3:2 d4:3~ e4:1 f4:2~ e4:1 d4:1 a3:4 bb3:2~ d4:2 c4:2~ a3:2 g3:1~ a3:1 bb3:1 c4:1 d4:4"
MAIOR = "d3:2~ a3:2 d4:3~ e4:1 f#4:2~ e4:1 d4:1 a3:4 b3:2~ d4:2 c#4:2~ a3:2 b3:1~ c#4:1 d4:1 e4:1 d4:4"
DRAGAO = "d2:3~ eb2:1 ab2:3~ g2:1 eb2:2~ d2:2"
gigante = m.trilha("tambor_gigante", "tambor_gigante", volume=3, sala=.5)
gongo = m.trilha("gongo", "gongo", volume=-8, sala=.5)
tuba = m.trilha("tuba", "tuba", volume=-4, sala=.45)
baixo = m.trilha("contrabaixo", "contrabaixo", volume=-3, sala=.35)
gigante.golpe(0, "macete", 1)
gongo.golpe(0, "normal", .6)
tuba.em(0, "d2:1.5!", .8)
baixo.em(0, "d2:2!", .8).dinamica((0, 0), (2.5, -20))
