"""Derrota: os graves descem e um sino fecha. Dura o tempo da cortina preta que cobre a tela."""
from musica import Musica

m = Musica("Derrota na run", bpm=72, compassos=2, compasso="4/4", tom="d menor", sala="catedral", loop=False, volume_lufs=-16, semente=8,
           tags="transicao, final, derrota, triste")
m.trilha("violoncelos", "violoncelos", volume=-2, pan=-.1, sala=.4).toca(1, "a3:1! g3:.5~ f3:.5~ e3:1 d3:2.5~", .7)
m.trilha("trombone", "trombone", volume=-8, pan=.25, sala=.45, agudos=1800).toca(1, "f3:1 e3:1 a2:1 a2:2.5", .55)
m.trilha("contrabaixo", "contrabaixo", volume=-5, sala=.35).toca(1, "d2:1 c2:1 a1:1 d2:2.5", .6)
m.trilha("sinos", "sinos", volume=-9, pan=.3, sala=.6).toca(1, "r:3 d4:3", .6)
m.trilha("bumbo", "bumbo", volume=2, sala=.5).bate(1, "normal", "X..x", 1, .8)
