"""Clique em Jogar: uma chamada curta que cai no primeiro compasso de carregando.py, no mesmo tom e andamento."""
from musica import Musica

m = Musica("Início do jogo", bpm=104, compassos=2, compasso="4/4", tom="d dorico", sala="salao", loop=False, volume_lufs=-17, semente=3,
           tags="transicao, inicio, menu")
m.trilha("harpa", "harpa", volume=-2, pan=.2, sala=.4).toca(1, "d3:.25 a3 d4 e4 a4 d5:2.75", .7)
m.trilha("trompa", "trompa", volume=-5, pan=-.2, sala=.5, agudos=3000).toca(1, "a3:.75~ g3:.25~ a3:.5~ d4:2.5~", .65)
m.trilha("violoncelos", "violoncelos", volume=-7, sala=.4).toca(1, "[d2 a2]:3.5", .6)
m.trilha("violas", "violas", volume=-13, pan=.1, sala=.45).toca(1, "r:1 [f3 a3]:2.5", .5)
m.trilha("sinos", "sinos", volume=-17, pan=.3, sala=.6).toca(1, "r:1.5 d5:2.5", .5)
m.trilha("tambor", "tambor_gigante", volume=-1, sala=.4).bate(1, "macete", "X...", 1, .75)
