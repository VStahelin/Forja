"""A emboscada. Seca e rápida, no mesmo passo da corrida. A camada ogro entra com ele.

Trecho em laço da trilha por gatilhos da abertura: 16 s, ré menor, encaixa com os outros clima_*.
"""
from musica import Musica

m = Musica("Clima: Luta", bpm=120, compassos=8, tom="d menor", sala="aberto", loop=True, volume_lufs=-17,
           semente=112, tags="abertura, gatilho, clima, luta, rápida")
passo = m.trilha("violoncelos_curtos", "violoncelos", camada="base", volume=-3, pan=0.15, sala=0.15, articulacao="curta")
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-5, sala=0.3)
tambor = m.trilha("tambor_gigante", "tambor_gigante", camada="percussao", volume=1, sala=0.2)
tronco = m.trilha("tronco", "tronco", camada="percussao", volume=3, pan=-0.3, sala=0.15)
metais = m.trilha("trombone_marcado", "trombone_marcado", camada="metais", volume=-5, pan=-0.2, sala=0.25)
ogro = m.trilha("tuba", "tuba", camada="ogro", volume=-4, pan=0.1, sala=0.3)

for c, (r, q) in enumerate((("d2", "a2"), ("d2", "a2"), ("eb2", "bb2"), ("d2", "a2"), ("f2", "c3"), ("eb2", "bb2"), ("ab2", "d3"), ("g2", "c#3"))):
    passo.toca(1 + c, f"{r}:.5! {r} {q} {r} {r}! {r} {q} {q} |", .75)
baixo.toca(1, "d2:4 | d2:4 | eb2:4 | d2:4 | f2:4 | eb2:4 | ab1:4 | g1:4 |", .65)
tambor.bate(1, "baqueta", "X..xX..xX..xX.xx", .25, .85, vezes=8)
tronco.bate(1, "grave", "..x...x...x..x..", .25, .7, vezes=8)
metais.toca(1, "r:4 | d3:.5! r:1 d3:.5 r:2 | r:4 | eb3:.5! r:1 eb3:.5 r:2 | r:4 | f3:.5! r:1 f3:.5 r:2 | ab3:.5! r:3.5 | g3:.5! r:1 g3:.5! r:2 |", .8)
ogro.toca(1, "d2:3~ eb2:1 | ab2:4 | g2:3~ eb2:1 | d2:4 | f2:3~ eb2:1 | ab2:4 | g2:4 | eb2:4 |", .75)
