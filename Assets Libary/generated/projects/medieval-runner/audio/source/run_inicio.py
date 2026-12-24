"""Começo da run: a trompa chama e o tambor empurra. Curta, para a fala do herói entrar logo depois."""
from musica import Musica

m = Musica("Início da run", bpm=132, compassos=2, compasso="4/4", tom="d dorico", sala="aberto", loop=False, volume_lufs=-15, semente=5,
           tags="transicao, inicio, run, batalha")
m.trilha("trompa", "trompa", volume=-1, pan=-.2, sala=.35).toca(1, "a3:.5 a3:.5 d4:2.5!", .8)
m.trilha("trombone", "trombone", volume=-4, pan=.2, sala=.35).toca(1, "d3:.5 d3:.5 [d3 a3]:2.5!", .75)
m.trilha("violoncelos", "violoncelos", volume=-6, sala=.3).toca(1, "d2:1 d2:2.5!", .7)
m.trilha("bumbo", "bumbo", volume=2, sala=.3).bate(1, "normal", "x.x.X...", .25, .85)
m.trilha("caixa", "caixa_de_corda", volume=-9, sala=.3).bate(1, "esteira", "o.oxX...", .25, .7)
