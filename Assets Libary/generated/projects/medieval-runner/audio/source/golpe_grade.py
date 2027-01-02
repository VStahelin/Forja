"""A grade bate, no instante zero, e a corrida acaba.

Toca uma vez, por cima dos climas. O acontecimento está no segundo dito acima.
"""
from musica import Musica

m = Musica("Golpe: A Grade Bate", bpm=60, compassos=1, tom="d menor", sala="salao", loop=False, volume_lufs=-15,
           semente=131, tags="abertura, gatilho, golpe")
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="golpes", volume=3, sala=0.35)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-2, sala=0.3)
gigante.golpe(0, "macete", 1)
baixo.em(0, "d2:2.4!", .8)
