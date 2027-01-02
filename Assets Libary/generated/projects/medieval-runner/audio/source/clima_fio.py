"""Depois do sol apagado: um violino só, longe, e o chão.

Trecho em laço da trilha por gatilhos da abertura: 16 s, ré menor, encaixa com os outros clima_*.
"""
from musica import Musica

m = Musica("Clima: Um Fio", bpm=60, compassos=4, tom="d menor", sala="salao", loop=True, volume_lufs=-32,
           semente=107, tags="abertura, gatilho, clima, silêncio, noite")
solo = m.trilha("violino_solo", "violino_solo", camada="tema", volume=-3, pan=-0.1, sala=0.5)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-9, sala=0.3)

solo.toca(1, "d5:4~ | d5:4~ | d5:4~ | d5:4~ |", .4)
baixo.toca(1, "d2:4~ | d2:4~ | d2:4~ | d2:4~ |", .4)
