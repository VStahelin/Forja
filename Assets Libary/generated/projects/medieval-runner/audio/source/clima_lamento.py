"""O sol dado como garantia, e tudo o que se perde. O tema em menor, só nas cordas.

Trecho em laço da trilha por gatilhos da abertura: 16 s, ré menor, encaixa com os outros clima_*.
"""
from musica import Musica

m = Musica("Clima: Lamento", bpm=60, compassos=4, tom="d menor", sala="salao", loop=True, volume_lufs=-21,
           semente=104, tags="abertura, gatilho, clima, perda, sol")
violinos = m.trilha("violinos", "violinos", camada="tema", volume=-4, pan=-0.25, sala=0.5)
violoncelos = m.trilha("violoncelos", "violoncelos", camada="base", volume=-5, pan=0.2, sala=0.4)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-5, sala=0.3)

violinos.toca(1, "d4:1~ a4:2~ f4:1 | e4:1~ d4:1 e4:2 | f4:1~ bb4:2~ a4:1 | g4:1~ f4:1 e4:2 |", .6)
violoncelos.toca(1, "[bb2 f3]:4 | [a2 e3]:4 | [g2 d3]:4 | [a2 e3]:4 |", .55)
baixo.toca(1, "bb1:4 | a1:4 | g1:4 | a1:4 |", .6)
