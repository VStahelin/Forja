"""Um compasso que leva do menor ao ré maior. O clima novo entra em 4,0 s.

Toca uma vez, por cima dos climas. O acontecimento está no segundo dito acima.
"""
from musica import Musica

m = Musica("Passagem: Para a Luz", bpm=60, compassos=1, tom="d menor", sala="salao", loop=False, volume_lufs=-22,
           semente=135, tags="abertura, gatilho, passagem")
violas = m.trilha("violas", "violas", camada="base", volume=-3, pan=0.3, sala=0.4)
violoncelo = m.trilha("violoncelo", "violoncelos", camada="base", volume=-2, pan=0.1, sala=0.4)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-4, sala=0.3)

violas.em(0, "[d3 g3]:2~ [e3 a3]:1~ [e3 g3]:1", .5)
violoncelo.em(0, "bb3:1~ a3:1~ g3:1~ c#3:1", .55)
baixo.em(0, "g1:2 a1:2", .6)
