"""O logo aparece no instante zero. O tema inteiro, e a última nota abre em ré maior em 4 s.

Toca uma vez, por cima dos climas. O acontecimento está no segundo dito acima.
"""
from musica import Musica

m = Musica("Golpe: O Logo", bpm=60, compassos=2, tom="d menor", sala="salao", loop=False, volume_lufs=-15,
           semente=132, tags="abertura, gatilho, golpe")
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="golpes", volume=3, sala=0.45)
trompetes = m.trilha("trompetes", "trompete", camada="tema", volume=1, pan=-0.15, sala=0.45)
violinos = m.trilha("violinos", "violinos", camada="tema", volume=-1, pan=-0.3, sala=0.45)
metais = m.trilha("trombone", "trombone", camada="base", volume=0, pan=0.15, sala=0.45)
violas = m.trilha("violas", "violas", camada="base", volume=-5, pan=0.3, sala=0.45)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-4, sala=0.3)

gigante.golpe(0, "macete", 1).golpe(2, "macete", .7).golpe(3.5, "macete", .8).golpe(4, "macete", 1)
for voz, tom in ((trompetes, 0), (violinos, 12)):
    voz.em(0, "d3:.5!~ a3:.5 d4:.75~ e4:.25 f4:.5~ e4:.25 d4:.25 c4:.5~ e4:.5 d4:2.7!", .8, tom=tom)
metais.em(0, "[d3 a3]:1 [bb2 f3]:1 [f3 a3]:1 [c3 g3]:1 [d3 f#3]:2.7", .7)
violas.em(0, "[f3 a3]:1 [f3 bb3]:1 [f3 a3]:1 [e3 g3]:1 [f#3 a3]:2.7", .7)
baixo.em(0, "d2:1 bb1:1 f2:1 c2:1 d2:2.7", .8)
