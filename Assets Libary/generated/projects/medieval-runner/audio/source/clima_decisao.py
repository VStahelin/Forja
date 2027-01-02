"""Ele pega o machado. O tema começa por baixo e o pulso acelera. A camada percussão entra com a horda.

Trecho em laço da trilha por gatilhos da abertura: 16 s, ré menor, encaixa com os outros clima_*.
"""
from musica import Musica

m = Musica("Clima: Decisão", bpm=120, compassos=8, tom="d menor", sala="aberto", loop=True, volume_lufs=-20,
           semente=114, tags="abertura, gatilho, clima, decisão, virada")
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-3, sala=0.3)
passo = m.trilha("violoncelos_curtos", "violoncelos", camada="base", volume=-5, pan=0.15, sala=0.15, articulacao="curta")
trompetes = m.trilha("trompetes", "trompete", camada="tema", volume=-4, pan=-0.15, sala=0.4)
tambor = m.trilha("tambor_gigante", "tambor_gigante", camada="percussao", volume=0, sala=0.25)

baixo.toca(1, "d2:4~ | d2:4 | bb1:4 | c2:4 |", .65, vezes=2)
passo.toca(1, "d2:1 d2 d2 d2 | d2:.5 d2 d2 d2 d2 d2 d2 d2 | bb2:1 bb2 bb2 bb2 | c2:.5 c2 c2 c2 c2 c2 c2 c2 |", .6, vezes=2)
trompetes.toca(1, "d3:1~ a3:3 | d4:3~ e4:1 | f4:3~ d4:1 | e4:4 |", .6, vezes=2)
tambor.bate(1, "baqueta", "x.x.x.xx", .5, .7, vezes=8)
