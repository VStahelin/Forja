"""A cancela e a fila. Um passo que não muda e o dragão por baixo.

Trecho em laço da trilha por gatilhos da abertura: 16 s, ré menor, encaixa com os outros clima_*.
"""
from musica import Musica

m = Musica("Clima: Resignação", bpm=60, compassos=4, tom="d menor", sala="salao", loop=True, volume_lufs=-20,
           semente=109, tags="abertura, gatilho, clima, cancela, opressão")
orgao_pedal = m.trilha("orgao_pedal", "orgao_pedal", camada="base", volume=-7, sala=0.4)
passo = m.trilha("contrabaixo_pizz", "contrabaixo", camada="base", volume=-1, sala=0.3, articulacao="pizz")
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="percussao", volume=-3, sala=0.35)
fagote = m.trilha("fagote", "fagote", camada="tema", volume=-5, pan=0.2, sala=0.4)
povo = m.trilha("violas", "violas", camada="povo", volume=-3, pan=-0.3, sala=0.45)

orgao_pedal.toca(1, "d2:4~ | d2:4 | eb2:4 | d2:4 |", .6)
passo.toca(1, "d2:1 a1 d2 a1 | d2 a1 d2 a1 | eb2 bb1 eb2 bb1 | d2 a1 d2 a1 |", .6)
gigante.bate(1, "macete", "x.x.", 1, .6, vezes=4)
fagote.toca(1, "r:2 d3:1.5~ eb3:.5 | ab3:1.5~ g3:2.5 | r:4 | eb3:1~ d3:3 |", .55)
povo.toca(1, "f4:2~ e4:2 | d4:4 | g4:2~ f4:2 | e4:1~ d4:3 |", .5)
