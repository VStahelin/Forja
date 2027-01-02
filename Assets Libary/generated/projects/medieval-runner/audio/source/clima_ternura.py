"""A carroça à noite. O tema em fá maior, devagar. A camada filha entra quando ele fala dela.

Trecho em laço da trilha por gatilhos da abertura: 16 s, ré menor, encaixa com os outros clima_*.
"""
from musica import Musica

m = Musica("Clima: Ternura", bpm=60, compassos=4, tom="d menor", sala="aberto", loop=True, volume_lufs=-22,
           semente=110, tags="abertura, gatilho, clima, noite, calor, conversa")
harpa = m.trilha("harpa", "harpa", camada="base", volume=-2, pan=-0.25, sala=0.4)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-7, sala=0.3)
violas = m.trilha("violas", "violas", camada="cordas", volume=-7, pan=0.3, sala=0.45)
violoncelo = m.trilha("violoncelo", "violoncelos", camada="tema", volume=-5, pan=0.1, sala=0.4)
filha = m.trilha("violino_solo", "violino_solo", camada="filha", volume=-5, pan=-0.15, sala=0.5)

harpa.toca(1, "f2:.5 c3 a3 c3 f2 c3 a3 c3 | bb2 f3 d4 f3 bb2 f3 d4 f3 | d2 a2 f3 a2 d2 a2 f3 a2 | c2 g2 e3 g2 c2 g2 e3 g2 |", .45)
baixo.toca(1, "f2:4 | bb1:4 | d2:4 | c2:4 |", .45)
violas.toca(1, "[f3 a3]:4 | [f3 bb3]:4 | [d3 f3]:4 | [e3 g3]:4 |", .42)
violoncelo.toca(1, "f3:.5~ c4:1.5~ bb3:.5~ a3:1.5 | bb3:1~ d4:3 | c4:.5~ a3:3.5 | g3:1~ e3:3 |", .5)
filha.toca(1, "f4:1~ c5:2~ bb4:.5~ a4:.5 | bb4:1~ f4:3 | a4:1~ d5:2~ c5:1 | g4:4 |", .42)
