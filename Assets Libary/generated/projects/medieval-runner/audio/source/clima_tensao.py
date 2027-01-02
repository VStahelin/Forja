"""O cobrador. Um chão que não assenta e o tema do dragão na voz dele.

Trecho em laço da trilha por gatilhos da abertura: 16 s, ré menor, encaixa com os outros clima_*.
"""
from musica import Musica

m = Musica("Clima: Tensão Fria", bpm=60, compassos=4, tom="d menor", sala="aberto", loop=True, volume_lufs=-22,
           semente=111, tags="abertura, gatilho, clima, cobrador, tensão")
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-3, sala=0.3)
tremor = m.trilha("violas_tremolo", "violas_tremolo", camada="tremor", volume=-3, pan=0.35, sala=0.35)
dragao = m.trilha("fagote", "fagote", camada="tema", volume=-3, pan=-0.15, sala=0.3)
passo = m.trilha("contrabaixo_pizz", "contrabaixo", camada="pulso", volume=-2, pan=0.15, sala=0.2, articulacao="pizz")

baixo.toca(1, "d2:4~ | d2:4 | eb2:4~ | eb2:2 d2:2 |", .55)
tremor.toca(1, "[d3 ab3]:4 | [d3 a3]:4 | [eb3 a3]:4 | [d3 ab3]:4 |", .5)
dragao.toca(1, "d2:1.5~ eb2:.5 ab2:2 | g2:1~ eb2:3 | r:4 | ab2:1~ g2:1~ eb2:2 |", .55)
passo.toca(1, "d2:1 r r d2:.5 d2 |", .5, vezes=4)
