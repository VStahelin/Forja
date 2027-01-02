"""A vara bate, no instante zero. Madeira e chão.

Toca uma vez, por cima dos climas. O acontecimento está no segundo dito acima.
"""
from musica import Musica

m = Musica("Golpe: A Cancela Fecha", bpm=60, compassos=1, tom="d menor", sala="salao", loop=False, volume_lufs=-17,
           semente=130, tags="abertura, gatilho, golpe")
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="golpes", volume=3, sala=0.35)
tronco = m.trilha("tronco", "tronco", camada="golpes", volume=6, pan=-0.1, sala=0.3)
pizz = m.trilha("contrabaixo_pizz", "contrabaixo", camada="base", volume=0, sala=0.3, articulacao="pizz")
gigante.golpe(0, "macete", .7)
tronco.golpe(0, "grave", .9)
pizz.em(0, "d2:1!", .9)
