"""O dragão cobra em três golpes, tudo para, o sol apaga, e uma hora de luz volta.

Trilha da abertura. A 60 batidas por minuto, 1 tempo é 1 segundo: cada acento cai no segundo marcado em T.
TEMA e DRAGAO são os mesmos em todas as cenas.
"""
from musica import Musica

m = Musica("Abertura: A Cobrança", bpm=60, compassos=20, compasso="1/4", tom="d menor", sala="salao", loop=False, volume_lufs=-17,
           semente=73, tags="abertura, cutscene, dragão, perda, sombria")
TEMA = "d3:2~ a3:2 d4:3~ e4:1 f4:2~ e4:1 d4:1 a3:4 bb3:2~ d4:2 c4:2~ a3:2 g3:1~ a3:1 bb3:1 c4:1 d4:4"
MAIOR = "d3:2~ a3:2 d4:3~ e4:1 f#4:2~ e4:1 d4:1 a3:4 b3:2~ d4:2 c#4:2~ a3:2 b3:1~ c#4:1 d4:1 e4:1 d4:4"
DRAGAO = "d2:3~ eb2:1 ab2:3~ g2:1 eb2:2~ d2:2"
T = {"pousa": 0, "castelo": 3, "campo": 5.5, "sol": 8, "parada": 10, "apaga": 11.5, "luz": 14, "noite": 18, "fim": 20}
metais = m.trilha("trombone", "trombone", camada="dragao", volume=-3, pan=-.15, sala=.45)
dragao = m.trilha("tuba", "tuba", camada="dragao", volume=-3, pan=.1, sala=.45)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="dragao", volume=-4, sala=.3)
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="golpes", volume=4, sala=.5)
gongo = m.trilha("gongo", "gongo", camada="golpes", volume=-4, sala=.5)
perda = m.trilha("violinos", "violinos", camada="perda", volume=-6, pan=-.3, sala=.45)
subida = m.trilha("violinos_tremolo", "violinos_tremolo", camada="perda", volume=-8, pan=.3, sala=.45)
solo = m.trilha("violino_solo", "violino_solo", camada="luz", volume=6, pan=-.1, sala=.55)
harpa = m.trilha("harpa", "harpa", camada="luz", volume=1, pan=.3, sala=.5)
for t in (dragao, metais):
    t.em(T["pousa"], DRAGAO, .85, passo=.25, tom=12 if t is metais else 0)
# Três golpes: cada perda desce o chão e as cordas respondem, cada vez mais alto.
for quando, grave, grito in ((T["castelo"], "c2:2.3", "g4:.5~ ab4:1.6"), (T["campo"], "bb1:2.3", "bb4:.5~ c5:1.6"), (T["sol"], "ab1:1.9", "d5:.5~ eb5:1.4")):
    gigante.golpe(quando, "macete", 1).golpe(quando + .5, "macete", .5)
    dragao.em(quando, grave, .9)
    metais.em(quando, grave, .8, tom=12)
    perda.em(quando + .25, grito, .75)
baixo.em(0, "d2:3 c2:2.5 bb1:2.5 ab1:1.95", .8)
subida.em(T["sol"], "[ab4 d5]:2", .7).dinamica((T["sol"], -16), (T["parada"] - .1, 6), (T["parada"], -60))
# Parada: nada toca de T["parada"] até o sol apagar.
gigante.golpe(T["apaga"], "macete", 1)
gongo.golpe(T["apaga"], "normal", .7)
baixo.em(T["apaga"], "d2:2.5", .6)
# Uma hora de luz: um violino só, com o tema em ré maior, e ele não chega ao fim.
solo.em(T["luz"], "d4:1~ a4:1 f#4:1~ e4:.9", .5)
harpa.em(T["luz"], "d3:.5 a3 d4 f#4:1.5", .45)
baixo.em(T["noite"], "d2:2", .55)
solo.em(T["noite"], "f4:1.8", .35)
