"""O reino, a estrada e o castelo. O tema inteiro, grandioso, com uma sombra no fim.

Parte da trilha da abertura: todas em ré menor, a 60 ou 120 batidas, para passar de uma à outra em fusão.
"""
from musica import Musica, acorde

m = Musica("Abertura 2: A Estrada", bpm=60, compassos=6, tom="d menor", sala="salao", loop=True, volume_lufs=-18, semente=52,
           tags="abertura, cutscene, sombria, grandiosa, reino")
baixo = m.trilha("contrabaixo", "contrabaixo", volume=-5, sala=.3)
cordas = m.trilha("violas", "violas", volume=-10, pan=.3, sala=.45)
trompas = m.trilha("trompas", "trompa", camada="tema", volume=-3, pan=-.15, sala=.5)
cellos = m.trilha("violoncelos", "violoncelos", camada="tema", volume=-5, pan=.15, sala=.4)
tambor = m.trilha("tambor_gigante", "tambor_gigante", camada="tambor", volume=-1, sala=.45)
baixo.toca(1, "d2:4 | bb1:4 | f2:2 c2:2 | bb1:4 | eb2:4 | d2:4 |", .7)
for i, (nome, oitava) in enumerate([("Dm", 3), ("Bb", 3), ("F", 3), ("Bb", 3), ("Eb", 3), ("Dm", 3)]):
    cordas.soa(1 + i, acorde(nome, oitava), 4, .6)
TEMA = "d3:2~ a3:2 | bb3:3~ a3:1 | f3:1~ g3:1 a3:2 | d4:3~ c4:1 | bb3:3~ g3:1 | a3:4 |"
trompas.toca(1, TEMA, .75)
cellos.toca(1, TEMA, .65)
tambor.bate(1, "macete", "X.......|X.......|X...x...|X.......|X.......|X.....ox", .5, .65)
