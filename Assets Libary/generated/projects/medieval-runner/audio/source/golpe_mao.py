"""A mão do soldado cai, no instante zero. Uma nota que desce.

Toca uma vez, por cima dos climas. O acontecimento está no segundo dito acima.
"""
from musica import Musica

m = Musica("Golpe: A Mão Cai", bpm=60, compassos=1, tom="d menor", sala="salao", loop=False, volume_lufs=-26,
           semente=129, tags="abertura, gatilho, golpe")
violoncelo = m.trilha("violoncelo", "violoncelos", camada="base", volume=0, pan=0.1, sala=0.5)
violoncelo.em(0, "f3:.5~ d3:2", .55)
