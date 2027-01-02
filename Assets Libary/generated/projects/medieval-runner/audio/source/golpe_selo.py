"""O ponto final da assinatura, no instante zero.

Toca uma vez, por cima dos climas. O acontecimento está no segundo dito acima.
"""
from musica import Musica

m = Musica("Golpe: Selo", bpm=60, compassos=1, tom="d menor", sala="salao", loop=False, volume_lufs=-19,
           semente=117, tags="abertura, gatilho, golpe")
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="golpes", volume=3, sala=0.35)
metais = m.trilha("trombone", "trombone", camada="base", volume=-3, pan=-0.15, sala=0.4)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-2, sala=0.3)
gigante.golpe(0, "macete", .6)
metais.em(0, "[d3 a3]:.6", .7)
baixo.em(0, "d2:.7!", .8)
