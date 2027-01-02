"""Um acerto na luta, no instante zero. Curto, para repetir.

Toca uma vez, por cima dos climas. O acontecimento está no segundo dito acima.
"""
from musica import Musica

m = Musica("Golpe: Acerto na Luta", bpm=60, compassos=1, tom="d menor", sala="aberto", loop=False, volume_lufs=-17,
           semente=126, tags="abertura, gatilho, golpe")
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="golpes", volume=3, sala=0.35)
metais = m.trilha("trombone_marcado", "trombone_marcado", camada="base", volume=-2, pan=-0.2, sala=0.25)
gigante.golpe(0, "macete", .8)
metais.em(0, "[d3 a3]:.25!", .85)
