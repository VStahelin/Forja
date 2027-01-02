"""'Depois eu volto lá.' O tema recomeça em ré maior, baixinho, e sobe até o logo.

Trecho em laço da trilha por gatilhos da abertura: 16 s, ré menor, encaixa com os outros clima_*.
"""
from musica import Musica

m = Musica("Clima: Promessa", bpm=60, compassos=4, tom="d menor", sala="salao", loop=True, volume_lufs=-21,
           semente=116, tags="abertura, gatilho, clima, promessa, virada")
fagote = m.trilha("fagote", "fagote", camada="tema", volume=-3, pan=-0.15, sala=0.4)
violas = m.trilha("violas", "violas", camada="base", volume=-4, pan=0.3, sala=0.45)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-4, sala=0.3)
timpanos = m.trilha("timpanos", "timpanos", camada="percussao", volume=-3, sala=0.35)

fagote.toca(1, "d3:1~ a3:1 d4:2 | e4:1~ c#4:1~ a3:2 | b3:1~ d4:1~ b3:2 | c4:2~ e4:2 |", .55)
violas.toca(1, "[f#3 a3]:4 | [e3 a3]:4 | [d3 g3]:4 | [e3 g3]:4 |", .5)
baixo.toca(1, "d2:4 | c#2:4 | b1:4 | c2:4 |", .6)
timpanos.bate(1, "t2", "x...", 1, .5, vezes=4)
