"""O fecho, com o nome do jogo na tela. Toca uma vez e termina.

Parte da trilha da abertura: todas em ré menor, a 60 ou 120 batidas, para passar de uma à outra em fusão.
"""
from musica import Musica, acorde

m = Musica("Abertura 9: O Logo", bpm=60, compassos=5, tom="d menor", sala="salao", loop=False, volume_lufs=-18, semente=59,
           tags="abertura, cutscene, sombria, final, logo")
baixo = m.trilha("contrabaixo", "contrabaixo", volume=-4, sala=.35)
trompas = m.trilha("trompas", "trompa", volume=-3, pan=-.15, sala=.55)
cellos = m.trilha("violoncelos", "violoncelos", volume=-5, pan=.15, sala=.45)
cordas = m.trilha("violas", "violas", volume=-9, pan=.3, sala=.5)
tambor = m.trilha("tambor_gigante", "tambor_gigante", volume=0, sala=.5)
sino = m.trilha("sinos", "sinos", volume=-9, pan=.3, sala=.6)
baixo.toca(1, "d2:4 | bb1:4 | g1:2 a1:2 | d2:4 |", .7)
cordas.toca(1, "[f3 a3]:4 | [f3 bb3]:4 | [g3 bb3]:2 [e3 a3]:2 | [f3 a3]:4 |", .6)
for t in (trompas, cellos):
    t.toca(1, "d3:2~ a3:2 | bb3:3~ a3:1 | g3:2~ e3:2 | d3:4 |", .75)
tambor.bate(1, "macete", "X.......|X.......|X...x...|X.......", .5, .7)
sino.toca(4, "d4:4 |", .6)
