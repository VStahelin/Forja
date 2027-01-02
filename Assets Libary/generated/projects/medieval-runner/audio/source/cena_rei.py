"""O rei orgulhoso e apressado, o olho do dragão, e as três garantias.

Trilha da abertura. A 60 batidas por minuto, 1 tempo é 1 segundo: cada acento cai no segundo marcado em T.
TEMA e DRAGAO são os mesmos em todas as cenas.
"""
from musica import Musica

m = Musica("Abertura: O Rei e o Trato", bpm=60, compassos=16, compasso="1/4", tom="d menor", sala="salao", loop=False, volume_lufs=-18,
           semente=71, tags="abertura, cutscene, rei, dragão, tensão")
TEMA = "d3:2~ a3:2 d4:3~ e4:1 f4:2~ e4:1 d4:1 a3:4 bb3:2~ d4:2 c4:2~ a3:2 g3:1~ a3:1 bb3:1 c4:1 d4:4"
MAIOR = "d3:2~ a3:2 d4:3~ e4:1 f#4:2~ e4:1 d4:1 a3:4 b3:2~ d4:2 c#4:2~ a3:2 b3:1~ c#4:1 d4:1 e4:1 d4:4"
DRAGAO = "d2:3~ eb2:1 ab2:3~ g2:1 eb2:2~ d2:2"
T = {"contrato": 3.5, "olho": 7.5, "castelo": 10, "campo": 11.5, "sol": 13.5, "fim": 16}
trompetes = m.trilha("trompetes", "trompete", camada="rei", volume=-2, pan=-.15, sala=.4)
pressa = m.trilha("violoncelos", "violoncelos", camada="rei", volume=-5, pan=.2, sala=.2, articulacao="curta")
timpano = m.trilha("timpanos", "timpanos", camada="golpes", volume=0, sala=.35)
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="golpes", volume=4, sala=.45)
dragao = m.trilha("tuba", "tuba", camada="dragao", volume=-3, sala=.45)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="dragao", volume=-4, sala=.3)
tremor = m.trilha("violas_tremolo", "violas_tremolo", camada="dragao", volume=-3, pan=.35, sala=.45)
# O rei anda depressa e de peito aberto, em ré maior.
trompetes.em(0, "d3:2~ a3:2 d4:3~ e4:1 f#4:2~ e4:1 d4:1 a3:3", .8, passo=.5)
pressa.em(0, "d2 a2 d3 a2 " * 2 + "b2 f#2 b2 f#2 a2 e2 a2 c#3 " + "d2 a2 d3 a2 " * 3, .6, passo=.25)
pressa.em(4.5, "d2 a2 d3 a2 c#2 a2 c#3 a2 c2 g2 c3 g2", .6, passo=.25)
timpano.golpe(0, "t2", .8).golpe(2, "t2", .6)
# O olho abre: tudo para, e a terra muda de tom.
gigante.golpe(T["olho"], "macete", .35)
dragao.em(T["olho"], "d2:1.5~ eb2:1", .8)
baixo.em(T["olho"], "d2:2.5 eb2:1.5 e2:2 f2:2.4", .75)
# Cada garantia sobe um degrau e aperta mais.
for quando, nota, forca in ((T["castelo"], "eb2:1.3", .6), (T["campo"], "e2:1.8", .78), (T["sol"], "f2:2.4", 1)):
    gigante.golpe(quando, "macete", forca)
    dragao.em(quando, nota, forca)
tremor.em(T["olho"], "[d3 ab3]:2.5 [eb3 a3]:1.5 [e3 bb3]:2 [f3 b3]:2.4", .6)
tremor.dinamica((T["olho"], -14), (T["sol"], -3), (T["fim"] - .15, 5), (T["fim"], -60))
# Do olho em diante começa quase mudo e só cresce, até cortar seco no fim.
for t in (baixo, dragao):
    t.dinamica((T["olho"], -11), (T["castelo"], -6), (T["sol"], 2), (T["fim"] - .1, 5), (T["fim"], -60))
