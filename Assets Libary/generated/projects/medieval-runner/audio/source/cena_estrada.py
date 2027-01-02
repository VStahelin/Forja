"""A estrada pronta: esperança e movimento. A sombra passa por cima no fim.

Trilha da abertura. A 60 batidas por minuto, 1 tempo é 1 segundo: cada acento cai no segundo marcado em T.
TEMA e DRAGAO são os mesmos em todas as cenas.
"""
from musica import Musica

m = Musica("Abertura: A Estrada", bpm=60, compassos=14, compasso="1/4", tom="d menor", sala="aberto", loop=False, volume_lufs=-17,
           semente=72, tags="abertura, cutscene, esperança, estrada, heroica")
TEMA = "d3:2~ a3:2 d4:3~ e4:1 f4:2~ e4:1 d4:1 a3:4 bb3:2~ d4:2 c4:2~ a3:2 g3:1~ a3:1 bb3:1 c4:1 d4:4"
MAIOR = "d3:2~ a3:2 d4:3~ e4:1 f#4:2~ e4:1 d4:1 a3:4 b3:2~ d4:2 c#4:2~ a3:2 b3:1~ c#4:1 d4:1 e4:1 d4:4"
DRAGAO = "d2:3~ eb2:1 ab2:3~ g2:1 eb2:2~ d2:2"
T = {"abre": 0, "sobe": 4, "sombra": 11.5, "fim": 14}
cordas = m.trilha("violas", "violas", camada="base", volume=-4, pan=.3, sala=.4)
passo = m.trilha("violoncelos", "violoncelos", camada="base", volume=-6, pan=.15, sala=.2, articulacao="curta")
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-6, sala=.3)
trompetes = m.trilha("trompetes", "trompete", camada="tema", volume=-2, pan=-.15, sala=.45)
violinos = m.trilha("violinos", "violinos", camada="tema", volume=-1, pan=-.3, sala=.45)
tambor = m.trilha("adufe", "adufe", camada="percussao", volume=-3, pan=-.1, sala=.3)
sombra = m.trilha("tuba", "tuba", camada="dragao", volume=-3, sala=.45)
trompetes.em(0, "d3:2~ a3:2 d4:3~ e4:1 f#4:2~ e4:1 d4:1 a3:4 b3:2~ d4:2 c#4:2~ a3:2", .8, passo=.5)
violinos.em(T["sobe"], "d4:2~ f#4:2 a4:4 b4:2~ d5:2 a4:3", .65, passo=.5)
cordas.em(0, "[f#3 a3]:2 [f#3 b3]:2 [d3 a3]:2 [e3 a3]:2 [d3 g3]:2 [e3 a3]:1.5", .55)
passo.em(0, "d2 a2 d3 a2 d2 a2 d3 a2 b2 f#2 b2 f#2 b2 f#2 b2 f#2 d2 a2 d3 a2 d2 a2 d3 a2 a2 e2 a2 e2 c#3 a2 e2 a2 g2 d2 g2 d2 b2 g2 d2 g2 a2 e2 a2 c#3 a2 e2", .6, passo=.25)
baixo.em(0, "d2:2 b1:2 d2:2 a1:2 g1:2 a1:1.5", .65)
for i in range(11):
    tambor.golpe(i, "grave", .75 if i % 2 == 0 else .5).golpe(i + .5, "agudo", .35).golpe(i + .75, "agudo", .3)
# A estrada se abre aos poucos: começa contida e enche quando a câmera sobe.
for t in (cordas, passo, trompetes, tambor):
    t.dinamica((0, -9), (T["sobe"], -1), (T["sombra"] - 1, 3), (T["sombra"], -4))
# A sombra cobre a festa: a alegria some e sobra o passo do dragão.
sombra.em(T["sombra"], "d2:1.2~ eb2:1.3", .85)
baixo.em(T["sombra"], "d2:1.2~ eb2:1.3", .8)
