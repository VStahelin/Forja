"""A luz volta. O tema em ré maior, frágil, num violino sozinho.

Trecho em laço da trilha por gatilhos da abertura: 16 s, ré menor, encaixa com os outros clima_*.
"""
from musica import Musica

m = Musica("Clima: Uma Hora de Luz", bpm=60, compassos=4, tom="d menor", sala="salao", loop=True, volume_lufs=-22,
           semente=108, tags="abertura, gatilho, clima, luz, esperança")
solo = m.trilha("violino_solo", "violino_solo", camada="tema", volume=-2, pan=-0.1, sala=0.5)
harpa = m.trilha("harpa", "harpa", camada="base", volume=-3, pan=0.3, sala=0.5)
violas = m.trilha("violas", "violas", camada="cordas", volume=-8, pan=0.3, sala=0.5)

solo.toca(1, "d4:.5~ a4:1.5~ f#4:2 | e4:1~ f#4:1 d4:2 | d4:.5~ b4:1.5~ a4:2 | g4:1~ f#4:1 e4:2 |", .5)
harpa.toca(1, "d3:.5 a3 d4 f#4 a4:2 | b2:.5 f#3 b3 d4 f#4:2 | g2:.5 d3 g3 b3 d4:2 | a2:.5 e3 a3 c#4 e4:2 |", .45)
violas.toca(1, "[f#3 a3]:4 | [f#3 b3]:4 | [g3 b3]:4 | [e3 a3]:4 |", .4)
