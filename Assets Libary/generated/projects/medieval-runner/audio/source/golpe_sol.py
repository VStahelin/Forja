"""O maior golpe da abertura, no instante zero. Dispare depois de um segundo de silêncio.

Toca uma vez, por cima dos climas. O acontecimento está no segundo dito acima.
"""
from musica import Musica

m = Musica("Golpe: O Sol Apaga", bpm=60, compassos=1, tom="d menor", sala="salao", loop=False, volume_lufs=-13,
           semente=124, tags="abertura, gatilho, golpe")
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="golpes", volume=3, sala=0.35)
tuba = m.trilha("tuba", "tuba", camada="base", volume=-2, pan=0.1, sala=0.4)
metais = m.trilha("trombone", "trombone", camada="base", volume=-3, pan=-0.15, sala=0.4)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-2, sala=0.3)
gigante.golpe(0, "macete", 1).golpe(.02, "macete", 1)
tuba.em(0, "d2:.7!", 1)
metais.em(0, "[d3 a3]:.5!", .95)
baixo.em(0, "d2:1!", 1)
