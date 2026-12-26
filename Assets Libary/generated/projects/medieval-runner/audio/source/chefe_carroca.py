"""Carroça-Forte, chefe do ato 1: o tema da Cancela em disparada, em tom menor e no galope."""
from musica import Musica, acorde

m = Musica("Carroça-Forte", bpm=168, compassos=128, compasso="2/4", tom="g menor", sala="aberto", volume_lufs=-17, semente=13,
           tags="chefe, ato 1, stonepass, perseguição, galope")
A = ("g4:1 bb4:.5 d5 | c5 bb4 a4 g4 | f4:1 a4:.5 c5 | bb4 a4 g4:1 | g4:1 bb4:.5 d5 | g5:1 f5:.5 d5 | eb5 d5 c5 a4 | g4:1.5 g4:.5! |")
B = ("d5:.5! d5 eb5 f5 | eb5:1 c5 | c5:.5! c5 d5 eb5 | d5:1 bb4 | g5:.5! f5 eb5 d5 | c5 d5 eb5 f5 | d5 bb4 f#4 a4 | g4:1.5 d4:.5! |")
HA = ["Gm", "Cm", "F", "Gm", "Gm", "Bb", "D", "Gm"]
HB = ["Bb", "Cm", "Cm", "Gm", "Cm", "F", "D", "Gm"]
trompete = m.trilha("trompete", "trompete", camada="melodia", volume=-3, pan=-.15, sala=.3)
charamela = m.trilha("charamela", "charamela", camada="melodia", volume=-4, pan=.3, sala=.25)
fagote = m.trilha("fagote", "fagote", camada="melodia", volume=-1, pan=-.35, sala=.2)
violinos = m.trilha("violinos", "violinos", camada="passo", volume=-10, pan=.4, sala=.25, articulacao="curta")
baixo = m.trilha("contrabaixo", "contrabaixo", camada="passo", volume=-6, sala=.12, articulacao="curta")
metal = m.trilha("trombone_marcado", "trombone_marcado", camada="passo", volume=-11, pan=.15, sala=.25)
tamanco = m.trilha("cascos", "tamanco", camada="galope", volume=-3, pan=-.2, sala=.2)
caixa = m.trilha("caixa", "caixa_de_corda", camada="galope", volume=1, pan=.2, sala=.22)
bumbo = m.trilha("bumbo", "bumbo", camada="galope", volume=1, sala=.25)
corrente = m.trilha("corrente", "corrente", camada="galope", volume=-5, pan=.5, sala=.3)
chicote = m.trilha("chicote", "chicote", camada="galope", volume=-2, pan=-.5, sala=.35)
for k, parte in enumerate("i A A B A x x B B A i A B x B A".split()):
    c, h = 1 + 8 * k, HB if parte == "B" else HA
    if parte == "x":
        h = ["Gm", "Gm", "Eb", "Eb", "F", "F", "D", "D"]
    for i, nome in enumerate(h):
        r, t, q = acorde(nome, 2)
        r, t, q = (n - 12 if r > 43 else n for n in (r, t, q))
        baixo.soa(c + i, [r], .5, .9).soa(c + i, [r], .25, .6, tempo=.5).soa(c + i, [r], .25, .6, tempo=.75).soa(c + i, [q], .5, .75, tempo=1).soa(c + i, [r], .5, .65, tempo=1.5)
        for tempo in (.5, 1.5):
            violinos.soa(c + i, [n + 24 if n + 24 < 77 else n + 12 for n in (r + 12, t, q)], .4, .65, tempo=tempo)
    # cascos: galope de três batidas
    tamanco.bate(c, "seco", "X.xxX.xx", .25, .75, vezes=8)
    bumbo.bate(c, "normal", "X...x...", .25, .85, vezes=8)
    caixa.bate(c, "esteira", "..o.x.oo", .25, .8, vezes=8)
    corrente.bate(c, "normal", "o...x...", .25, .8, vezes=8)
    chicote.bate(c, "normal", "X.......", .25, .8)
    if parte == "A":
        trompete.toca(c, A, .75)
        fagote.toca(c, A, .7, oitava=-1)
    elif parte == "B":
        charamela.toca(c, B, .8)
        trompete.toca(c, "bb4:2 | c5:2 | eb5:2 | d5:2 | c5:2 | f5:2 | f#4:2 | g4:2 |", .5)
        fagote.toca(c, B, .65, oitava=-1)
    elif parte == "x":  # as rodas batem na pedra
        metal.toca(c, "g2:.5! r g2 bb2 | r g2 d3! r | eb3! r eb3 g3 | r eb3 bb2! r | f2! r f2 a2 | r f2 c3! r | d3! r d3 f#3 | r d3 a2! d3 |", .85)
        charamela.toca(c, "r:2 | r:1 d5:.5 g5 | r:2 | r:1 eb5:.5 bb5 | r:2 | r:1 f5:.5 a5 | f#5:1 a5 | d5:2 |", .65)
    else:
        metal.toca(c, "g2:.5! g2 r g2 | r g2 bb2 a2 |", .8, vezes=4)
        fagote.toca(c, "g3:.5! g3 r g3 | r g3 bb3 a3 |", .7, vezes=4)
