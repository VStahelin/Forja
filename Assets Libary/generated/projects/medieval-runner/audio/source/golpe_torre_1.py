"""A torre 1 de 3 cai, no instante zero. Cada uma mais grave que a anterior.

Toca uma vez, por cima dos climas. O acontecimento está no segundo dito acima.
"""
from musica import Musica

m = Musica("Golpe: Torre 1", bpm=60, compassos=1, tom="d menor", sala="salao", loop=False, volume_lufs=-16,
           semente=120, tags="abertura, gatilho, golpe")
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="golpes", volume=3, sala=0.35)
tuba = m.trilha("tuba", "tuba", camada="base", volume=-2, pan=0.1, sala=0.4)
perda = m.trilha("violinos", "violinos", camada="base", volume=-2, pan=-0.3, sala=0.4)
gigante.golpe(0, "macete", 0.8)
tuba.em(0, "c2:0.5", .85)
perda.em(0, "g4:0.45", .75)
