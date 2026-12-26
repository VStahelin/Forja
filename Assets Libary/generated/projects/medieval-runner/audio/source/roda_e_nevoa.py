"""Roda e Névoa: música com viela de roda (hurdy-gurdy) no comando, a pedido do Vitor. Ainda sem lugar no jogo.

Começa só com a roda e os bordões, a manivela dá os trancos do ritmo, e o tambor chega depois.
"""
from musica import Musica

m = Musica("Roda e Névoa", bpm=112, compassos=60, compasso="4/4", tom="g dorico", sala="salao", volume_lufs=-17, semente=53,
           tags="viela de roda, hurdy-gurdy, dança, folk, névoa")
A = "g4:1 a4:.5 bb4 c5:1 bb4:.5 a4 | g4:.5 a4 bb4 g4 a4:1 d4 | g4:1 a4:.5 bb4 c5:1 d5 | bb4:.5 a4 g4 f4 g4:2 |"
B = "d5:1 d5:.5 e5 f5:1 e5:.5 d5 | c5:.5 d5 e5 c5 d5:2 | d5:1 c5:.5 bb4 c5:1 bb4:.5 a4 | g4:.5 a4 bb4 f4 g4:2 |"
LONGA = "d5:3~ c5:1 | bb4:2~ a4:2 | c5:3~ bb4:1 | a4:4 | bb4:3~ c5:1 | d5:2~ f5:2 | e5:2~ c5:2 | d5:4 |"
viela = m.trilha("viela_de_roda", "viela_de_roda", camada="roda", volume=0, pan=-.08, sala=.22)
bordao = m.trilha("bordao", "viela_bordao", camada="roda", volume=-6, pan=.12, sala=.2)
cachorro = m.trilha("cachorro", "viela_cachorro", camada="roda", volume=-3, pan=.1, sala=.18)
bumbo = m.trilha("bumbo", "bumbo", camada="tambor", volume=6, sala=.3)
adufe = m.trilha("adufe", "adufe", camada="tambor", volume=6, pan=.2, sala=.25)
cellos = m.trilha("violoncelos", "violoncelos", camada="cordas", volume=1, pan=.3, sala=.3)
violinos = m.trilha("violinos", "violinos", camada="cordas", volume=1, pan=-.35, sala=.35)


def roda(c, compassos, tranco):
    """Bordão de sol e ré o tempo todo, e o tranco da manivela no ritmo."""
    for i in range(0, compassos, 2):
        bordao.soa(c + i, [43, 50], 8, .8)
    for i in range(compassos):
        for k, x in enumerate(tranco):
            if x != ".":
                cachorro.soa(c + i, [50], .3, {"X": .95, "x": .7, "o": .5}[x], tempo=k * .5)


# 60 compassos: entrada, dança, longa, dança cheia, só a roda, final
roda(1, 4, "X..x..x.")
viela.toca(1, "g4:4 | a4:2~ bb4:2 | a4:4 | g4:4 |", .75)
roda(5, 16, "X..x..xx")
for c, parte in ((5, A), (9, A), (13, B), (17, B)):
    viela.toca(c, parte, .85)
bumbo.bate(13, "normal", "X.....x.X.......", .25, .85, vezes=8)
adufe.bate(13, "agudo", "....x..o....x.o.", .25, .7, vezes=8)
roda(21, 8, "X.......")
viela.toca(21, LONGA, .85)
cellos.toca(21, "g2:4 | g2 | f2 | f2 | eb3 | bb2 | c3 | d3 |", .75)
bumbo.bate(21, "normal", "X.......X.......", .25, .8, vezes=8)
roda(29, 16, "X..x..xx")
for c, parte in ((29, A), (33, A), (37, B), (41, B)):
    viela.toca(c, parte, .9)
    cellos.toca(c, "g2:4 | f2:2 d2 | eb3:2 f2 | g2:4 |" if parte == A else "bb2:4 | f2:2 bb2 | g2:2 f2 | g2:4 |", .75)
violinos.toca(37, "bb4:4 | a4:2 f4 | g4:2 f4 | d4:4 |", .7, vezes=2)
bumbo.bate(29, "normal", "X.....x.X..x....", .25, .9, vezes=16)
adufe.bate(29, "agudo", "..o.x..o..o.x.oo", .25, .75, vezes=16)
roda(45, 8, "X..x..x.")
viela.toca(45, A, .8, oitava=-1).toca(49, B, .8, oitava=-1)
roda(53, 8, "X..x..xx")
viela.toca(53, B, .95).toca(57, A, .95)
violinos.toca(53, B, .75).toca(57, A, .75)
cellos.toca(53, "bb2:4 | f2:2 bb2 | g2:2 f2 | g2:4 | g2:4 | f2:2 d2 | eb3:2 f2 | g2:4 |", .8)
bumbo.bate(53, "normal", "X.....x.X..x....", .25, .95, vezes=8)
adufe.bate(53, "agudo", "..o.x..o..o.x.oo", .25, .8, vezes=8)
