"""A cancela que não estava lá, a flecha, a luta, e o soldado caído.

Trilha da abertura. A 60 batidas por minuto, 1 tempo é 1 segundo: cada acento cai no segundo marcado em T.
TEMA e DRAGAO são os mesmos em todas as cenas.
"""
from musica import Musica

m = Musica("Abertura: A Emboscada", bpm=60, compassos=32, compasso="1/4", tom="d menor", sala="aberto", loop=False, volume_lufs=-17,
           semente=76, tags="abertura, cutscene, emboscada, luta, tensão")
TEMA = "d3:2~ a3:2 d4:3~ e4:1 f4:2~ e4:1 d4:1 a3:4 bb3:2~ d4:2 c4:2~ a3:2 g3:1~ a3:1 bb3:1 c4:1 d4:4"
MAIOR = "d3:2~ a3:2 d4:3~ e4:1 f#4:2~ e4:1 d4:1 a3:4 b3:2~ d4:2 c#4:2~ a3:2 b3:1~ c#4:1 d4:1 e4:1 d4:4"
DRAGAO = "d2:3~ eb2:1 ab2:3~ g2:1 eb2:2~ d2:2"
T = {"cobrador": 3, "ameaca": 9, "silencio": 13.5, "flecha": 15, "ogro_cai": 22, "caido": 23.5, "corre": 28.5, "fim": 32}
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=0, sala=.3)
tremor = m.trilha("violas_tremolo", "violas_tremolo", camada="base", volume=-3, pan=.35, sala=.4)
dragao = m.trilha("fagote", "fagote", camada="dragao", volume=-1, pan=-.15, sala=.35)
passo = m.trilha("violoncelos_curtos", "violoncelos", camada="luta", volume=-2, pan=.15, sala=.15, articulacao="curta")
metais = m.trilha("trombone", "trombone_marcado", camada="luta", volume=-3, pan=-.2, sala=.3)
baqueta = m.trilha("tambor_baqueta", "tambor_gigante", camada="percussao", volume=3, sala=.25)
tronco = m.trilha("tronco", "tronco", camada="percussao", volume=5, pan=-.3, sala=.15)
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="percussao", volume=4, sala=.45)
solo = m.trilha("violoncelo", "violoncelos", camada="caido", volume=3, pan=.1, sala=.5)
trompas = m.trilha("trompas", "trompa", camada="corre", volume=-4, pan=-.15, sala=.45)
# A conversa: um chão que não assenta, e o dragão na boca do cobrador.
baixo.em(0, "d2:9~ eb2:4.4", .6).dinamica((0, -3), (T["silencio"] - .1, 2), (T["silencio"], -60), (T["flecha"] - .01, -60), (T["flecha"], 0))
dragao.em(T["cobrador"], "d2:1.5~ eb2:.5 ab2:1.5~ g2:.5", .65)
tremor.em(T["ameaca"], "[d3 a3]:2 [eb3 bb3]:2.4", .6).dinamica((T["ameaca"], -14), (T["silencio"] - .1, 3), (T["silencio"], -60))
# Silêncio até a flecha.
gigante.golpe(T["flecha"], "macete", 1)
for i, raiz in enumerate(("d2", "d2", "eb2", "d2", "f2", "eb2", "d2")[:int((T["ogro_cai"] - T["flecha"]))]):
    s = T["flecha"] + i
    passo.em(s, f"{raiz}:.25! d3 {raiz} a2!", .8).em(s + .0, "r:.25", .1)
    for k, f in ((0, .95), (.375, .5), (.5, .7), (.75, .6), (.875, .5)):
        baqueta.golpe(s + k, "baqueta", f)
    tronco.golpe(s + .25, "grave", .6).golpe(s + .625, "grave", .5)
for s, n in ((2, "eb3:.25! r:.25 eb3:.25"), (4, "f3:.25! r:.25 f3:.25"), (6, "ab3:.25! g3:.25 eb3:.25")):
    metais.em(T["flecha"] + s, n, .8)
gigante.golpe(T["ogro_cai"], "macete", 1)
baixo.em(T["ogro_cai"], "d2:1.4", .8)
# O soldado caído: um violoncelo, três notas da filha, e mais nada.
solo.em(T["caido"], "d3:1~ a3:1.8 f3:1.8", .42)
# "Alguém tem que chegar": o chão volta e cresce até a corrida.
baixo.em(T["corre"], "d2:1.5 a1:2", .7)
trompas.em(T["corre"] + .5, "d3:1~ a3:2", .7)
for k in range(12):
    baqueta.golpe(T["corre"] + .5 + k * .25, "baqueta", .25 + .05 * k)
