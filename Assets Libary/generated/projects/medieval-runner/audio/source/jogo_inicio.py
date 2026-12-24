"""Clique em Jogar: uma chamada curta que cai no primeiro compasso de carregando.py, no mesmo tom e andamento."""
from musica import Musica

m = Musica("Início do jogo", bpm=104, compassos=2, compasso="4/4", tom="d dorico", sala="salao", loop=False, volume_lufs=-17, semente=3,
           tags="transicao, inicio, menu")
m.trilha("harpa", "harpa", volume=-2, pan=.2, sala=.4).toca(1, "d3:.25 a3 d4 a4 d5:3", .7)
m.trilha("trompa", "trompa", volume=-6, pan=-.2, sala=.5, agudos=3000).toca(1, "a3:1 d4:2.5~", .6)
m.trilha("violoncelos", "violoncelos", volume=-7, sala=.4).toca(1, "[d2 a2]:3.5", .55)
m.trilha("bumbo", "bumbo", volume=0, sala=.4).bate(1, "normal", "X...", 1, .7)
