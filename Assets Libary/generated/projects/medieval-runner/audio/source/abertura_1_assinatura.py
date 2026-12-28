"""O rei assina o trato e o olho do dragão se abre. Quase nada tocando.

Parte da trilha da abertura: todas em ré menor, a 60 ou 120 batidas, para passar de uma à outra em fusão.
"""
from musica import Musica, acorde

m = Musica("Abertura 1: A Assinatura", bpm=60, compassos=6, tom="d menor", sala="salao", loop=True, volume_lufs=-20, semente=51,
           tags="abertura, cutscene, sombria, tensa, íntima")
baixo = m.trilha("contrabaixo", "contrabaixo", volume=-4, sala=.3)
cello = m.trilha("violoncelo", "violoncelos", volume=-7, pan=.2, sala=.4)
harpa = m.trilha("harpa", "harpa", volume=-5, pan=-.3, sala=.5)
olho = m.trilha("violas_tremolo", "violas_tremolo", camada="dragao", volume=-15, pan=.35, sala=.5)
baixo.toca(1, "d2:4~ | d2:4~ | d2:4 | d2:4~ | d2:4~ | d2:4 |", .6)
# As quatro primeiras notas do tema, uma por vez, como quem escreve um nome.
harpa.toca(1, "d4:2 a4:2 | bb4:3 a4:1 | f4:4 | r:4 | d4:2 a4:2 | r:4 |", .55)
# O semitom do dragão: ré, mi bemol, ré.
cello.toca(3, "d3:4~ | eb3:4~ | d3:4 |", .55)
olho.toca(3, "[d4 a4]:4 | [eb4 a4]:4 | [d4 a4]:4 |", .5)
