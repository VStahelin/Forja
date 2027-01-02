"""A garra bate no contrato, no instante zero.

Toca uma vez, por cima dos climas. O acontecimento está no segundo dito acima.
"""
from musica import Musica

m = Musica("Golpe: Garra", bpm=60, compassos=1, tom="d menor", sala="salao", loop=False, volume_lufs=-15,
           semente=118, tags="abertura, gatilho, golpe")
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="golpes", volume=3, sala=0.35)
tuba = m.trilha("tuba", "tuba", camada="base", volume=-2, pan=0.1, sala=0.4)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-2, sala=0.3)
gigante.golpe(0, "macete", 1)
tuba.em(0, "d2:1.4!", .9)
baixo.em(0, "d2:1.8!", .9)
