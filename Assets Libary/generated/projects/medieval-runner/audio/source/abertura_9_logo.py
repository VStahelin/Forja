"""Abertura 9: O Logo. Golpe junto do nome do jogo e fecho em 5 s, mais a cauda. Toca uma vez e termina.

Parte da trilha da abertura: todas em ré menor, a 60 ou 120 batidas, para passar de uma à outra em fusão.
"""
from musica import Musica

m = Musica("Abertura 9: O Logo", bpm=60, compassos=1, compasso="5/4", tom="d menor", sala="salao", loop=False,
           volume_lufs=-18, semente=59, tags="abertura, cutscene, sombria, final, logo")
baixo = m.trilha("contrabaixo", "contrabaixo", volume=-4, sala=.3)
trompas = m.trilha("trompas", "trompa", volume=-3, pan=-.15, sala=.4)
cellos = m.trilha("violoncelos", "violoncelos", volume=-5, pan=.15, sala=.35)
cordas = m.trilha("violas", "violas", volume=-9, pan=.3, sala=.4)
tambor = m.trilha("tambor_gigante", "tambor_gigante", volume=0, sala=.4)
sino = m.trilha("sinos", "sinos", volume=-9, pan=.3, sala=.45)
baixo.toca(1, "d2:2 bb1:.5 a1:.5 d2:2 |", .75)
cordas.toca(1, "[f3 a3]:2 [f3 bb3]:.5 [e3 a3]:.5 [f3 a3]:2 |", .6)
for t in (trompas, cellos):
    t.toca(1, "d3:1!~ a3:1~ bb3:.5~ a3:.5~ d3:2 |", .75)
# O primeiro golpe é o do logo; o segundo assenta o acorde final.
tambor.bate(1, "macete", "X.....X...", .5, .85)
sino.toca(1, "r:3 d4:2 |", .6)
