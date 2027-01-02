"""O rei com pressa, de peito aberto. Serve para o rolo e para a soberba.

Trecho em laço da trilha por gatilhos da abertura: 16 s, ré menor, encaixa com os outros clima_*.
"""
from musica import Musica

m = Musica("Clima: Orgulho", bpm=120, compassos=8, tom="d menor", sala="salao", loop=True, volume_lufs=-19,
           semente=102, tags="abertura, gatilho, clima, rei, pressa")
pressa = m.trilha("violoncelos_curtos", "violoncelos", camada="base", volume=-4, pan=0.15, sala=0.2, articulacao="curta")
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-5, sala=0.3)
trompetes = m.trilha("trompetes", "trompete", camada="tema", volume=-4, pan=-0.2, sala=0.4)
fagote = m.trilha("fagote", "fagote", camada="aviso", volume=-7, pan=0.1, sala=0.35)

for c, (r, q) in enumerate((("d2", "a2"), ("d2", "a2"), ("g2", "d3"), ("a2", "e3")) * 2):
    pressa.toca(1 + c, f"{r}:.5! {q} {r} {q} {r}! {q} {r} {q} |", .6)
baixo.toca(1, "d2:4 | d2:4 | g1:4 | a1:4 |", .55, vezes=2)
trompetes.toca(1, "d4:1.5~ e4:.5 f#4:2 | e4:1~ d4:1 a3:2 | b3:1.5~ d4:.5 b3:2 | a3:4 | d4:1.5~ e4:.5 f#4:2 | a4:2~ f#4:2 | g4:1~ f#4:1 e4:2 | c#4:4 |", .55)
# O chão avisa que isso vai acabar mal: uma nota que não combina, no fim de cada frase.
fagote.toca(4, "eb3:4 |", .5).toca(8, "eb3:4 |", .55)
