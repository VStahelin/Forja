"""O golpe do logo no instante zero e o tema inteiro, resumido, fechando em ré.

Trilha da abertura. A 60 batidas por minuto, 1 tempo é 1 segundo: cada acento cai no segundo marcado em T.
TEMA e DRAGAO são os mesmos em todas as cenas.
"""
from musica import Musica

m = Musica("Abertura: O Logo", bpm=60, compassos=6, compasso="1/4", tom="d menor", sala="salao", loop=False, volume_lufs=-16,
           semente=79, tags="abertura, cutscene, final, logo, heroica")
TEMA = "d3:2~ a3:2 d4:3~ e4:1 f4:2~ e4:1 d4:1 a3:4 bb3:2~ d4:2 c4:2~ a3:2 g3:1~ a3:1 bb3:1 c4:1 d4:4"
MAIOR = "d3:2~ a3:2 d4:3~ e4:1 f#4:2~ e4:1 d4:1 a3:4 b3:2~ d4:2 c#4:2~ a3:2 b3:1~ c#4:1 d4:1 e4:1 d4:4"
DRAGAO = "d2:3~ eb2:1 ab2:3~ g2:1 eb2:2~ d2:2"
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="golpes", volume=3, sala=.45)
trompetes = m.trilha("trompetes", "trompete", camada="tema", volume=-1, pan=-.15, sala=.45)
violinos = m.trilha("violinos", "violinos", camada="tema", volume=-6, pan=-.3, sala=.45)
cordas = m.trilha("violoncelos", "violoncelos", camada="base", volume=-5, pan=.2, sala=.35)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-4, sala=.3)
gigante.golpe(0, "macete", 1).golpe(2, "macete", .6).golpe(3, "macete", .7).golpe(3.5, "macete", 1)
for t, tom in ((trompetes, 0), (violinos, 12)):
    t.em(0, "d3:.5!~ a3:.5 d4:.75~ e4:.25 f4:.5~ e4:.5 c4:.5 d4:2.5!", .8, tom=tom)
cordas.em(0, "[d3 a3]:1 [d3 bb3]:1 [c3 a3]:1 [c3 g3]:.5 [d3 a3]:2.5", .7)
baixo.em(0, "d2:1 bb1:1 f2:1 c2:.5 d2:2.5", .75)
