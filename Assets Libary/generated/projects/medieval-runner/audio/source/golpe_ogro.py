"""O ogro cai, no instante zero, e o chão responde logo depois.

Toca uma vez, por cima dos climas. O acontecimento está no segundo dito acima.
"""
from musica import Musica

m = Musica("Golpe: O Ogro Cai", bpm=60, compassos=1, tom="d menor", sala="aberto", loop=False, volume_lufs=-15,
           semente=127, tags="abertura, gatilho, golpe")
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="golpes", volume=3, sala=0.35)
tuba = m.trilha("tuba", "tuba", camada="base", volume=-2, pan=0.1, sala=0.4)
gigante.golpe(0, "macete", 1).golpe(.4, "macete", .6)
tuba.em(0, "ab2:.4! d2:1", .9)
