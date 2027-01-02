"""O dragão pousa, no instante zero, e o chão escorrega meio tom.

Toca uma vez, por cima dos climas. O acontecimento está no segundo dito acima.
"""
from musica import Musica

m = Musica("Golpe: Pouso", bpm=60, compassos=1, tom="d menor", sala="salao", loop=False, volume_lufs=-15,
           semente=119, tags="abertura, gatilho, golpe")
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="golpes", volume=3, sala=0.35)
tuba = m.trilha("tuba", "tuba", camada="base", volume=-2, pan=0.1, sala=0.4)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-2, sala=0.3)
gigante.golpe(0, "macete", 1).golpe(.45, "macete", .45)
tuba.em(0, "d2:1~ eb2:.9", .9)
baixo.em(0, "d2:1~ eb2:1", .9)
