"""O fogo pega, no instante zero, e corre para cima.

Toca uma vez, por cima dos climas. O acontecimento está no segundo dito acima.
"""
from musica import Musica

m = Musica("Golpe: Fogo", bpm=60, compassos=1, tom="d menor", sala="salao", loop=False, volume_lufs=-17,
           semente=123, tags="abertura, gatilho, golpe")
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="golpes", volume=3, sala=0.35)
fuga = m.trilha("violoncelos_curtos", "violoncelos", camada="base", volume=-2, pan=0.15, sala=0.25, articulacao="curta")
perda = m.trilha("violinos", "violinos", camada="base", volume=-3, pan=-0.3, sala=0.4)
gigante.golpe(0, "macete", .8)
fuga.em(0, "d2:.125! eb2 ab2 a2 d3 eb3 ab3 a3", .75)
perda.em(.25, "bb4:.5~ c5:1", .7)
