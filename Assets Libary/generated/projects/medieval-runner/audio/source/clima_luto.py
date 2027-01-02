"""O soldado caído. Três notas da filha, num violoncelo só, e mais nada.

Trecho em laço da trilha por gatilhos da abertura: 16 s, ré menor, encaixa com os outros clima_*.
"""
from musica import Musica

m = Musica("Clima: Luto", bpm=60, compassos=4, tom="d menor", sala="aberto", loop=True, volume_lufs=-28,
           semente=113, tags="abertura, gatilho, clima, luto, perda")
violoncelo = m.trilha("violoncelo", "violoncelos", camada="tema", volume=-2, pan=0.1, sala=0.5)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-7, sala=0.3)

violoncelo.toca(1, "d3:1~ a3:3 | f3:4 | g3:1~ f3:1~ d3:2 | e3:4 |", .5)
baixo.toca(1, "d2:4~ | d2:4 | bb1:4 | a1:4 |", .4)
