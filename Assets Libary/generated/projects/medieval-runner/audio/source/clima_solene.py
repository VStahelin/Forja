"""O rei de costas, e depois de frente. O tema em ré maior, baixo e devagar.

Trecho em laço da trilha por gatilhos da abertura: 16 s, ré menor, encaixa com os outros clima_*.
"""
from musica import Musica

m = Musica("Clima: Solene", bpm=60, compassos=4, tom="d menor", sala="salao", loop=True, volume_lufs=-22,
           semente=101, tags="abertura, gatilho, clima, rei")
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-3, sala=0.3)
violoncelos = m.trilha("violoncelos", "violoncelos", camada="base", volume=-6, pan=0.2, sala=0.4)
metais = m.trilha("trombone", "trombone", camada="tema", volume=-4, pan=-0.15, sala=0.45)

baixo.toca(1, "d2:4~ | d2:4 | g1:4 | a1:4 |", .55)
violoncelos.toca(1, "[d3 f#3]:4~ | [d3 f#3]:4 | [b2 d3]:4 | [c#3 e3]:4 |", .45)
metais.toca(1, "d3:1~ a3:1 d4:2 | c#4:1~ b3:1 a3:2 | b3:1.5~ d4:.5 b3:2 | a3:4 |", .5)
