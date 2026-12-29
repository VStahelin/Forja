"""Trilha do trailer de teste (humor), 96 s a 120 batidas: um compasso dura 2 s, e cada parte casa com um corte.

1-7 contrato sombrio, 8-9 pedágio, 10-11 fanfarra que murcha, 12-18 conversa na cancela, 19-28 pancadaria,
29-31 vila, 32-34 silêncio dos hamsters, 35-38 fuga e ogro, 39-42 chefes, 43-45 logo, 46-48 piada final.
"""
from musica import Musica, acorde

m = Musica("Trailer de teste", bpm=120, compassos=48, tom="d menor", sala="salao", volume_lufs=-16, semente=77,
           tags="trailer, humor, ação, orquestral")
cellos = m.trilha("violoncelos", "violoncelos", volume=-2, pan=.15, sala=.25)
staccato = m.trilha("violoncelos_curto", "violoncelos", volume=-2, pan=.2, sala=.15, articulacao="curta")
baixo = m.trilha("contrabaixo", "contrabaixo", volume=-4, sala=.2)
tremolo = m.trilha("violinos_tremolo", "violinos_tremolo", volume=-9, pan=-.3, sala=.35)
violinos = m.trilha("violinos", "violinos", volume=-5, pan=-.3, sala=.3, articulacao="curta")
pizz = m.trilha("pizz", "violinos_pizz", volume=-3, pan=-.25, sala=.2)
fagote = m.trilha("fagote", "fagote", volume=-1, pan=.25, sala=.2)
trompas = m.trilha("trompas", "trompa", volume=-3, pan=-.2, sala=.35)
trompete = m.trilha("trompete", "trompete", volume=-4, pan=.2, sala=.3)
metal = m.trilha("trombone", "trombone_marcado", volume=-6, pan=.1, sala=.25)
harpa = m.trilha("harpa", "harpa", volume=-3, pan=.3, sala=.35)
flauta = m.trilha("flauta", "flauta_doce_tenor", volume=-5, pan=-.1, sala=.35)
sinos = m.trilha("sinos", "sinos", volume=-6, sala=.4)
gigante = m.trilha("tambor_gigante", "tambor_gigante", volume=1, sala=.3)
timpanos = m.trilha("timpanos", "timpanos", volume=0, sala=.3)
caixa = m.trilha("caixa", "caixa_de_corda", volume=-2, pan=.15, sala=.2)
bumbo = m.trilha("bumbo", "bumbo", volume=1, sala=.2)
gongo = m.trilha("gongo", "gongo", volume=-3, sala=.4)
tamanco = m.trilha("tamanco", "tamanco", volume=-4, pan=-.3, sala=.2)

# 1-7: o contrato
baixo.toca(1, "d2:4~ | d2:4 | r:4 | r:2 r:2 | bb1:4 | g1:4 | a1:3 r:1 |".replace("bb1", "bb2").replace("g1", "g2").replace("a1", "a2"), .7)
cellos.toca(1, "d3:4 | f3:2 e3 | r:4 | r:4 | bb3:4 | g3:4 | a3:3 r:1 |", .65)
harpa.toca(1, "d4:1 a4 f4 a4 | d4:1 a4 e4 g4 |", .5)
sinos.toca(3, "d4:4 |", .7)
tremolo.toca(5, "d4:4 | g4:4 | a4:3 r:1 |", .7)
trompas.toca(5, "d4:4 | bb3:4 | c#4:3 r:1 |", .7)
gigante.bate(5, "macete", "X.......X.......", .25, .8, vezes=2)
gigante.bate(7, "macete", "X...X...X.X.....", .25, .95)


def espreita(c, vezes):
    """Passo de quem cobra pedágio: fagote na ponta dos pés e pizzicato."""
    for i in range(vezes):
        fagote.toca(c + i, ["d3:.5! r f3! r g#3:.5! a3! r:1 |", "a3:.5! r g3! r f3:.5! e3! d3:.5! r |"][i % 2], .7)
        pizz.toca(c + i, "r:.5 a4:.5 r a4 r a4 r a4 |", .5)
        tamanco.bate(c + i, "seco", "..x...x...x..x..", .25, .45)


# 8-9: pedágio. 9,5-11: o herói
espreita(8, 1)
fagote.toca(9, "d3:.5! r r:1 r:2 |", .6)
trompas.toca(9, "r:2 a3:1 a3:.5 a3 |", .7)
trompas.toca(10, "d4:2 f4:1 g4 | a4:1.5 r:2.5 |", .85)
trompete.toca(10, "a4:2 a4:1 c5 | d5:1.5 r:2.5 |", .8)
cellos.toca(10, "d3:4 | d3:1.5 r:2.5 |", .7)
timpanos.bate(10, "t2", "X.......X...X.X.X...............", .25, .7)
# 12-17: conversa. 18: rufo até a pancada em 36 s
fagote.toca(12, "r:1 d3:.5! r c#3! r d3! r |", .6)
espreita(13, 2)
pizz.toca(15, "a4:.5 r:3.5 |", .5)
espreita(16, 1)
cellos.toca(17, "d3:4~ | d3:3.5 r:.5 |", .5)
timpanos.bate(18, "t1", "ooooxxxxXXXXXX..", .25, .7)


def pancadaria(c, tema, forca=.85):
    for i in range(4):
        r = ["d2", "bb2", "g2", "a2"][i]
        staccato.toca(c + i, f"{r}:.5! {r} {r}:.25 {r} {r}:.5 {r}! {r} {r}:.25 {r} {r}:.5 |", forca)
        baixo.toca(c + i, f"{r}:2 {r}:2 |", .8)
        metal.toca(c + i, ["d3:.5! r r d3 r d3! r:1 |", "bb2:.5! r r bb2 r bb2! r:1 |", "g2:.5! r r g2 r g2! r:1 |", "a2:.5! r a2 r a2! a2 a2 a2 |"][i], .8)
    bumbo.bate(c, "normal", "X..X..X.X..X..X.", .25, .9, vezes=4)
    caixa.bate(c, "esteira", "....X..o....X.oo", .25, .85, vezes=4)
    gigante.bate(c, "baqueta", "X.......X.....X.", .25, .8, vezes=4)
    if tema:
        trompete.toca(c, "d5:.5! d5 a4 d5 f5:1 e5:.5 d5 | d5:.5! c5 bb4 c5 d5:1.5 r:.5 | bb4:.5! bb4 g4 bb4 d5:1 c5:.5 bb4 | a4:.5! b4 c#5 e5 a5:1 r |".replace("b4 c#5", "a4 c#5", 1) if tema == 1 else
                       "f5:1.5 e5:.5 d5:1 a4 | bb4:1.5 c5:.5 d5:2 | d5:1.5 c5:.5 bb4:1 g4 | a4:1 c#5 e5 a5 |", .85)
        trompas.toca(c, "d4:4 | f4:4 | g4:4 | e4:4 |", .7)
        violinos.toca(c, "d5:.25 a4 f4 a4 d5 a4 f4 a4 d5 a4 f4 a4 d5 a4 f4 a4 | d5:.25 bb4 f4 bb4 d5 bb4 f4 bb4 d5 bb4 f4 bb4 d5 bb4 f4 bb4 | d5:.25 bb4 g4 bb4 d5 bb4 g4 bb4 d5 bb4 g4 bb4 d5 bb4 g4 bb4 | e5:.25 c#5 a4 c#5 e5 c#5 a4 c#5 e5 c#5 a4 c#5 e5 c#5 a4 c#5 |", .6)


# 19-28: pancadaria (a segunda volta abre com os poderes)
pancadaria(19, 1)
pancadaria(23, 2)
pancadaria(25, 1)
gongo.bate(19, "normal", "X", 1, .7)
# 29-31: a vila
harpa.toca(29, "d4:.5 a4 d5 a4 f4 a4 d5 a4 | bb3:.5 f4 bb4 f4 d4 f4 bb4 f4 | c4:.5 g4 c5 g4 d4:2 |", .55)
flauta.toca(29, "a4:1.5 g4:.5 f4:1 d4 | f4:1.5 g4:.5 f4:2 | e4:1 f4 d4:2 |", .6)
cellos.toca(29, "d3:4 | bb3:4 | c3:2 d3:2 |", .4)
# 32-34: hamsters
pizz.toca(33, "r:3.5 d5:.5 |", .7)
pizz.toca(34, "d5:.5 f5 a5:1 f5:.5 a5 d6:1 |", .75)
sinos.toca(34, "r:3 d5:1 |", .5)
# 35-38: fuga, ogro, riso
violinos.toca(35, "d5:.25 e5 f5 e5 d5 c5 bb4 a4 d5 e5 f5 e5 d5 c5 bb4 a4 | g4:.25 a4 bb4 c5 d5 r r:2.5 |", .7)
fagote.toca(35, "d3:.5! a3! d3! a3! d3! a3! d3! a3! | g3:.5! d3! r:3 |", .7)
gigante.bate(36, "macete", "......X.......X.X.......X.......", .25, .95)
metal.toca(36, "r:1.5 d3:.5! r:1.5 c#3:.5! | d3:1! r d3:1! r |", .85)
timpanos.bate(38, "t1", "....ooooxxxxXXXX", .25, .75)
# 39-42: chefes
pancadaria(39, 2, .95)
trompas.toca(39, "f4:4 | d4:4 | bb4:4 | c#5:4 |".replace("c#5", "a4"), .8)
gongo.bate(39, "normal", "X", 1, .8)
# 43: logo
for t, notas in ((metal, "d3:1! r:3 |"), (trompas, "d4:4~ | d4:3 r:1 |"), (trompete, "a4:4~ | a4:3 r:1 |"), (cellos, "d3:4~ | d3:3 r:1 |"), (baixo, "d2:4~ | d2:3 r:1 |")):
    t.toca(43, notas, .9)
gongo.bate(43, "normal", "X", 1, 1)
gigante.bate(43, "macete", "X", 1, 1)
harpa.toca(45, "d4:.5 f4 a4 d5 r:2 |", .5)
# 46-48: a piada, com o fecho depois do machado (95 s)
fagote.toca(46, "r:1 d3:.5! r f3! r g#3! a3! |", .5)
fagote.toca(48, "r:2.5 a3:.5! d3:.5! r:.5 |", .8)
pizz.toca(48, "r:2.5 a4:.5 d4:.5 r:.5 |", .8)
