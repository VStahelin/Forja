"""A conversa no portão com a guardiã do livro. Calor contido, sem perder a sombra.

Parte da trilha da abertura: todas em ré menor, a 60 ou 120 batidas, para passar de uma à outra em fusão.
"""
from musica import Musica, acorde

m = Musica("Abertura 8: Corvalto", bpm=60, compassos=8, tom="d menor", sala="salao", loop=True, volume_lufs=-20, semente=58,
           tags="abertura, cutscene, sombria, calma, vila")
harpa = m.trilha("harpa", "harpa", volume=-3, pan=-.25, sala=.4)
cordas = m.trilha("violas", "violas", volume=-9, pan=.25, sala=.45)
cello = m.trilha("violoncelo", "violoncelos", camada="tema", volume=-6, pan=.1, sala=.4)
baixo = m.trilha("contrabaixo", "contrabaixo", volume=-8, sala=.3)
HARMONIA = ["Dm", "Bb", "F", "C", "Dm", "Gm", "Bb", "Am"]
for i, nome in enumerate(HARMONIA):
    raiz, terca, quinta = acorde(nome, 3 if nome not in ("Bb", "Am") else 2)
    harpa.soa(1 + i, [raiz], 2, .5)
    harpa.soa(1 + i, [quinta], 2, .4, tempo=1)
    harpa.soa(1 + i, [terca + 12], 2, .45, tempo=2)
baixo.toca(1, "d2:4 | bb1:4 | f2:4 | c2:4 | d2:4 | g1:4 | bb1:4 | a1:4 |", .55)
cordas.toca(1, "[f3 a3]:4 | [f3 bb3]:4 | [f3 a3]:4 | [e3 g3]:4 | [f3 a3]:4 | [g3 bb3]:4 | [f3 bb3]:4 | [e3 a3]:4 |", .5)
cello.toca(3, "a3:3~ g3:1 | e3:4 | r:4 | r:4 | d3:2~ f3:2 | e3:4 |", .5)
