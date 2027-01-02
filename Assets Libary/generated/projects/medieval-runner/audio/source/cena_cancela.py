"""O povo paga para passar. Um passo pesado que não muda, e o tema do dragão por baixo.

Trilha da abertura. A 60 batidas por minuto, 1 tempo é 1 segundo: cada acento cai no segundo marcado em T.
TEMA e DRAGAO são os mesmos em todas as cenas.
"""
from musica import Musica

m = Musica("Abertura: A Cancela", bpm=60, compassos=12, compasso="1/4", tom="d menor", sala="salao", loop=True, volume_lufs=-20,
           semente=74, tags="abertura, cutscene, opressão, cancela, sombria")
TEMA = "d3:2~ a3:2 d4:3~ e4:1 f4:2~ e4:1 d4:1 a3:4 bb3:2~ d4:2 c4:2~ a3:2 g3:1~ a3:1 bb3:1 c4:1 d4:4"
MAIOR = "d3:2~ a3:2 d4:3~ e4:1 f#4:2~ e4:1 d4:1 a3:4 b3:2~ d4:2 c#4:2~ a3:2 b3:1~ c#4:1 d4:1 e4:1 d4:4"
DRAGAO = "d2:3~ eb2:1 ab2:3~ g2:1 eb2:2~ d2:2"
orgao = m.trilha("orgao_pedal", "orgao_pedal", camada="base", volume=-6, sala=.4)
passo = m.trilha("contrabaixo_pizz", "contrabaixo", camada="base", volume=-1, sala=.3, articulacao="pizz")
tronco = m.trilha("tambor_gigante", "tambor_gigante", camada="percussao", volume=0, sala=.4)
dragao = m.trilha("fagote", "fagote", camada="dragao", volume=-3, pan=.2, sala=.4)
choro = m.trilha("violas", "violas", camada="tema", volume=-2, pan=-.3, sala=.45)
orgao.em(0, "d2:4~ eb2:4~ d2:4", .6)
for i in range(6):
    tronco.golpe(2 * i, "macete", .7)
passo.em(0, "d2:1 a1:1 d2:1 a1:1 eb2:1 bb1:1 eb2:1 bb1:1 d2:1 a1:1 d2:1 a1:1", .65)
dragao.em(2, DRAGAO, .7, passo=.5, tom=12)
choro.em(8, "f4:1.5~ e4:.5 d4:2", .55)
