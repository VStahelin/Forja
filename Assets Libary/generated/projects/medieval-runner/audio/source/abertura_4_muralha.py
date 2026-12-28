"""O dragão pousa diante do portão. Só graves, com espaço para o rugido.

Parte da trilha da abertura: todas em ré menor, a 60 ou 120 batidas, para passar de uma à outra em fusão.
"""
from musica import Musica, acorde

m = Musica("Abertura 4: A Muralha", bpm=60, compassos=6, tom="d menor", sala="salao", loop=True, volume_lufs=-20, semente=54,
           tags="abertura, cutscene, sombria, dragão, ameaça")
baixo = m.trilha("contrabaixo", "contrabaixo", volume=-3, sala=.3)
tuba = m.trilha("tuba", "tuba", camada="dragao", volume=-7, sala=.45)
cellos = m.trilha("violoncelos", "violoncelos", camada="dragao", volume=-9, pan=.25, sala=.45)
tambor = m.trilha("tambor_gigante", "tambor_gigante", camada="dragao", volume=-1, sala=.5)
baixo.toca(1, "d2:4~ | d2:4 | eb2:4 | d2:4~ | d2:4 | eb2:2 d2:2 |", .7)
tuba.toca(1, "d2:3 r:1 | r:4 | eb2:3 r:1 | d2:3 r:1 | r:4 | eb2:2~ d2:2 |", .65)
cellos.toca(1, "[d2 a2]:4 | r:4 | [eb2 bb2]:4 | [d2 a2]:4 | r:4 | [d2 a2]:4 |", .55)
# Duas batidas longe uma da outra, como um coração enorme.
tambor.bate(1, "macete", "Xo......|........|Xo......|........|Xo......|........", .5, .7)
