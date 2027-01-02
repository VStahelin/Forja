"""O dragão olha. O tema dele, grave, e um tremor por cima.

Trecho em laço da trilha por gatilhos da abertura: 16 s, ré menor, encaixa com os outros clima_*.
"""
from musica import Musica

m = Musica("Clima: Ameaça", bpm=60, compassos=4, tom="d menor", sala="salao", loop=True, volume_lufs=-20,
           semente=103, tags="abertura, gatilho, clima, dragão")
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-3, sala=0.3)
dragao = m.trilha("tuba", "tuba", camada="tema", volume=-2, pan=0.1, sala=0.45)
tremor = m.trilha("violas_tremolo", "violas_tremolo", camada="tremor", volume=-5, pan=0.35, sala=0.45)
coracao = m.trilha("tambor_gigante", "tambor_gigante", camada="percussao", volume=-3, sala=0.45)

baixo.toca(1, "d2:4~ | eb2:4~ | d2:4~ | d2:2 eb2:2 |", .65)
dragao.toca(1, "d2:3~ eb2:1 | ab2:3~ g2:1 | d2:3~ eb2:1 | ab2:2~ g2:1~ eb2:1 |", .75)
tremor.toca(1, "[d3 a3]:4 | [eb3 bb3]:4 | [d3 ab3]:4 | [eb3 a3]:4 |", .55)
coracao.bate(1, "macete", "Xo......", .5, .55, vezes=4)
