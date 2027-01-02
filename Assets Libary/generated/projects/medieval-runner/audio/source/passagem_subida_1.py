"""Cresce por 1 s e corta seco. Dispare 1 s antes do acontecimento.

Toca uma vez, por cima dos climas. O acontecimento está no segundo dito acima.
"""
from musica import Musica

m = Musica("Passagem: Subida de 1 s", bpm=60, compassos=1, tom="d menor", sala="seco", loop=False, volume_lufs=-18,
           semente=133, tags="abertura, gatilho, passagem")
cordas = m.trilha("violas_tremolo", "violas_tremolo", camada="base", volume=-3, pan=0.3, sala=0.1)
altas = m.trilha("violinos_tremolo", "violinos_tremolo", camada="base", volume=-4, pan=-0.3, sala=0.1)
metais = m.trilha("trombone", "trombone", camada="base", volume=-5, sala=0.1)
timpanos = m.trilha("timpanos", "timpanos", camada="base", volume=-3, sala=0.1)

FIM = 1
cordas.em(0, "[d3 a3]:1 [eb3 bb3]:1 [e3 b3]:1.1", .7, passo=FIM / 3)
altas.em(0, "[a4 d5]:1 [bb4 eb5]:1 [b4 f5]:1.1", .7, passo=FIM / 3)
metais.em(0, "d3:1~ eb3:1~ e3:1.1", .7, passo=FIM / 3)
for k in range(FIM * 8):
    timpanos.golpe(k / 8, "t2", .5)
m.dinamica((0, -24), (FIM - .06, 0), (FIM, -90))
