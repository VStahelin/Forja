"""O portão. Alívio triste, com lugar para a conversa.

Trecho em laço da trilha por gatilhos da abertura: 16 s, ré menor, encaixa com os outros clima_*.
"""
from musica import Musica

m = Musica("Clima: Chegada", bpm=60, compassos=4, tom="d menor", sala="salao", loop=True, volume_lufs=-24,
           semente=115, tags="abertura, gatilho, clima, vila, alívio, conversa")
harpa = m.trilha("harpa", "harpa", camada="base", volume=-2, pan=-0.25, sala=0.45)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-6, sala=0.3)
violoncelo = m.trilha("violoncelo", "violoncelos", camada="tema", volume=-4, pan=0.1, sala=0.45)
violas = m.trilha("violas", "violas", camada="cordas", volume=-7, pan=0.3, sala=0.45)

harpa.toca(1, "d3:1 a3 f4:2 | bb2:1 f3 d4:2 | g2:1 d3 bb3:2 | a2:1 e3 c4:2 |", .45)
baixo.toca(1, "d2:4 | bb1:4 | g1:4 | a1:4 |", .45)
violoncelo.toca(1, "r:2 a3:1~ g3:1 | f3:3 r:1 | bb3:1~ a3:1~ g3:2 | e3:3 r:1 |", .5)
violas.toca(1, "[f3 a3]:4 | [f3 bb3]:4 | [g3 bb3]:4 | [e3 a3]:4 |", .4)
