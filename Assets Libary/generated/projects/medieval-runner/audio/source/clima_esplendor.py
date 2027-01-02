"""A estrada pronta: o tema inteiro em ré maior, em movimento.

Trecho em laço da trilha por gatilhos da abertura: 16 s, ré menor, encaixa com os outros clima_*.
"""
from musica import Musica

m = Musica("Clima: Esplendor", bpm=120, compassos=8, tom="d menor", sala="aberto", loop=True, volume_lufs=-17,
           semente=105, tags="abertura, gatilho, clima, estrada, esperança")
trompetes = m.trilha("trompetes", "trompete", camada="tema", volume=-1, pan=-0.15, sala=0.4)
violinos = m.trilha("violinos", "violinos", camada="cordas", volume=-3, pan=-0.3, sala=0.45)
violas = m.trilha("violas", "violas", camada="cordas", volume=-5, pan=0.3, sala=0.4)
festa = m.trilha("violoncelos_curtos", "violoncelos", camada="base", volume=-5, pan=0.15, sala=0.2, articulacao="curta")
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-4, sala=0.3)
adufe = m.trilha("adufe", "adufe", camada="percussao", volume=-3, pan=-0.1, sala=0.3)

trompetes.toca(1, "d3:2~ a3:2 | d4:3~ e4:1 | f#4:2~ e4:1 d4:1 | a3:4 | b3:2~ d4:2 | c#4:2~ a3:2 | b3:1~ c#4:1 d4:1 e4:1 | d4:4 |", .75)
violinos.toca(3, "a4:4 | f#4:4 | d5:2~ b4:2 | a4:4 | g4:4 | a4:4 |", .55)
violas.toca(1, "[f#3 a3]:4 | [f#3 a3]:4 | [f#3 b3]:4 | [f#3 a3]:4 | [d3 g3]:4 | [e3 a3]:4 | [d3 g3]:4 | [f#3 a3]:4 |", .5)
for c, (r, q) in enumerate((("d2", "a2"), ("d2", "a2"), ("b2", "f#2"), ("d2", "a2"), ("g2", "d2"), ("a2", "e2"), ("g2", "d2"), ("d2", "a2"))):
    festa.toca(1 + c, f"{r}:.5! {q} {r} {q} {r}! {q} {r} {q} |", .6)
baixo.toca(1, "d2:4 | d2:4 | b1:4 | d2:4 | g1:4 | a1:4 | g1:4 | d2:4 |", .6)
adufe.bate(1, "grave", "X.x.", 1, .7, vezes=8).bate(1, "agudo", ".o.o.ooo", .5, .7, vezes=8)
