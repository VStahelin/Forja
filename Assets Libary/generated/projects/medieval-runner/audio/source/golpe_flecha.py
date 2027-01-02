"""A flecha acerta, no instante zero. Seco, com um susto nas cordas.

Toca uma vez, por cima dos climas. O acontecimento está no segundo dito acima.
"""
from musica import Musica

m = Musica("Golpe: Flecha", bpm=60, compassos=1, tom="d menor", sala="aberto", loop=False, volume_lufs=-17,
           semente=125, tags="abertura, gatilho, golpe")
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="golpes", volume=3, sala=0.35)
susto = m.trilha("violas_tremolo", "violas_tremolo", camada="base", volume=-1, pan=0.3, sala=0.3)
gigante.golpe(0, "macete", .8)
susto.em(0, "[d4 ab4 eb5]:.5!", .8)
