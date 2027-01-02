"""A carroça esmaga o soldado, no instante zero. Depois dele, silêncio.

Toca uma vez, por cima dos climas. O acontecimento está no segundo dito acima.
"""
from musica import Musica

m = Musica("Golpe: Desastre", bpm=60, compassos=1, tom="d menor", sala="aberto", loop=False, volume_lufs=-14,
           semente=128, tags="abertura, gatilho, golpe")
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="golpes", volume=3, sala=0.35)
tuba = m.trilha("tuba", "tuba", camada="base", volume=-2, pan=0.1, sala=0.4)
metais = m.trilha("trombone", "trombone", camada="base", volume=-3, pan=-0.15, sala=0.4)
gigante.golpe(0, "macete", 1)
tuba.em(0, "d2:.4!", 1)
metais.em(0, "[d3 eb3]:.35!", .9)
