"""Começo da run: tímpanos rolam, as trompas chamam em quinta e o tambor grande marca a partida.
Curta, para a fala do herói entrar logo depois."""
from musica import Musica

m = Musica("Início da run", bpm=132, compassos=2, compasso="4/4", tom="d dorico", sala="aberto", loop=False, volume_lufs=-15, semente=5,
           tags="transicao, inicio, run, batalha")
m.trilha("trompa", "trompa", volume=-1, pan=-.25, sala=.35).toca(1, "a3:.5! a3:.25! a3:.25! d4:.5! e4:.5! d4:2!", .85)
m.trilha("trompa_2", "trompa", volume=-4, pan=.25, sala=.4).toca(1, "d3:.5! d3:.25! d3:.25! a3:.5! a3:.5! d4:2!", .8)
m.trilha("trombone", "trombone", volume=-5, pan=.1, sala=.35).toca(1, "r:1 d3:1! [d3 a3]:2!", .75)
m.trilha("violoncelos", "violoncelos", volume=-6, sala=.3).toca(1, "d2:1 d2:.5 c2:.5 d2:2!", .75)
m.trilha("violas", "violas_tremolo", volume=-11, pan=-.1, sala=.35).toca(1, "[d3 a3]:2 [a3 d4]:2", .6)
m.trilha("timpanos", "timpanos", volume=-3, pan=.05, sala=.35).bate(1, "t2", "xxxxxxxxX...", .25, .7)
m.trilha("tambor", "tambor_gigante", volume=0, sala=.35).bate(1, "macete", "X...x.x.X...", .25, .85)
m.trilha("caixa", "caixa_de_corda", volume=-12, sala=.3).bate(1, "esteira", "o.oxoxoxX...", .25, .65)
