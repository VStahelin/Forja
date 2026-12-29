"""Rascunho. Trilha do segundo corte do trailer (humor), 118 s a 120 batidas: um compasso dura 2 s.

Tudo é escrito pelo segundo do vídeo, com em(segundo). Silêncios de propósito: 27,8-31, 74,4-77 e 109-111,5
(e 10-13, só com um sino). O zero de verdade sai na mesa, com assets/trailer_teste_2/cortes.json. Nas falas, 31-43, há respiro em 35-35,5 e 37-38.
"""
from musica import Musica

m = Musica("Trailer de teste 2 (rascunho)", bpm=120, compassos=59, tom="d menor", sala="aberto", loop=False,
           volume_lufs=-15.2, semente=78, tags="rascunho, trailer, humor, ação, orquestral")
cellos = m.trilha("violoncelos", "violoncelos", volume=-2, pan=.15, sala=.25)
staccato = m.trilha("violoncelos_curto", "violoncelos", volume=-2, pan=.2, sala=.15, articulacao="curta")
baixo = m.trilha("contrabaixo", "contrabaixo", volume=-3, sala=.2)
tremolo = m.trilha("violinos_tremolo", "violinos_tremolo", volume=-9, pan=-.3, sala=.3)
violinos = m.trilha("violinos", "violinos", volume=-5, pan=-.3, sala=.25, articulacao="curta")
pizz = m.trilha("pizz", "violinos_pizz", volume=-3, pan=-.25, sala=.15)
fagote = m.trilha("fagote", "fagote", volume=-1, pan=.2, sala=.15)
trompas = m.trilha("trompas", "trompa", volume=-3, pan=-.2, sala=.3)
trompete = m.trilha("trompete", "trompete", volume=-4, pan=.2, sala=.25)
metal = m.trilha("trombone", "trombone_marcado", volume=-6, pan=.1, sala=.2)
trombone = m.trilha("trombone_longo", "trombone", volume=-4, pan=.1, sala=.25)
tuba = m.trilha("tuba", "tuba", volume=-4, sala=.2)
harpa = m.trilha("harpa", "harpa", volume=-3, pan=.3, sala=.3)
flauta = m.trilha("flauta", "flauta_doce_tenor", volume=-5, pan=-.1, sala=.3)
sinos = m.trilha("sinos", "sinos", volume=-4, sala=.35)
gigante = m.trilha("tambor_gigante", "tambor_gigante", volume=0, sala=.25)
timpanos = m.trilha("timpanos", "timpanos", volume=0, sala=.25)
caixa = m.trilha("caixa", "caixa_de_corda", volume=-2, pan=.15, sala=.15)
bumbo = m.trilha("bumbo", "bumbo", volume=0, sala=.15)
gongo = m.trilha("gongo", "gongo", volume=-4, sala=.3)
tamanco = m.trilha("tamanco", "tamanco", volume=-5, pan=-.3, sala=.15)
pandeiro = m.trilha("pandeiro", "pandeiro", volume=-7, pan=.3, sala=.2)
bigorna = m.trilha("bigorna", "bigorna", volume=-8, pan=.25, sala=.2)
banjo = m.trilha("banjo", "cordas_dedilhadas", volume=-6, pan=-.15, sala=.15)
tons = m.trilha("tons", "tons", volume=-3, pan=-.2, sala=.2)


def em(s):
    """Segundo do vídeo vira posição em compassos."""
    return s / 2 + 1


# 0-6: estrada quieta, uma nota só que cresce
for i, f in enumerate((.22, .32, .45)):
    baixo.toca(em(i * 2), "d2:4~" if i < 2 else "d2:3.8", f)
cellos.toca(em(2), "d3:4~", .22)
cellos.toca(em(4), "d3:3.8", .4)
tremolo.toca(em(4), "a4:3.8", .35)
# 6-10: o contrato
cellos.toca(em(6), "d3:2 f3 e3 c#3:1.2", .65)
baixo.toca(em(6), "d2:4 a2:3.2", .65)
trompas.toca(em(6), "a3:4 g3:3.2", .5)
harpa.toca(em(6), "d4:1 a4 f4 a4 e4 a4 c#4 r", .5)
gigante.bate(em(6), "macete", "X...x...", 1, .55)
# 10-13: só um sino
sinos.toca(em(11), "d4:3.5", .75)
# 13-15: o sol some
gigante.bate(em(13), "macete", "X..x..xx", .5, 1)
bumbo.bate(em(13), "normal", "X", 1, 1)
trombone.toca(em(13), "[d2 g#2]:1.5~ [c#2 g2]:2.1", 1)
tuba.toca(em(13), "d2:1.5~ c#2:2.1", .95)
baixo.toca(em(13), "d2:3.6", .9)
trompas.toca(em(13), "[d3 g#3]:1.5~ [c#3 g3]:2.1", .9)
tremolo.toca(em(13), "[d5 c#5]:3.6", .9)
timpanos.bate(em(13), "t1", "xxxxXXXXxxxxoo..", .25, .8)

PASSOS = ["d3:.5! r f3! r g#3! a3! r r", "a3:.5! r g3! r f3! e3! d3! r"]


def espreita(s, volta=0, forca=.7, tempos=8):
    """Passo de quem cobra pedágio: fagote na ponta dos pés e pizzicato. tempos corta a frase no meio."""
    corta = lambda t: " ".join(t.split()[:tempos])
    fagote.toca(em(s), corta(PASSOS[volta % 2]), forca)
    pizz.toca(em(s), corta("r:.5 a4 r a4 r a4 r a4"), forca * .72)
    tamanco.bate(em(s), "seco", "..x...x...x..x.."[:tempos * 2], .25, forca * .65)


# 15-18: o pedágio
espreita(15)
fagote.toca(em(17), "d3:.5! r a2:.5! r", .7)
pizz.toca(em(17), "r:.5 a4 r r", .5)

BAIXOS = {"D": "d2", "B": "bb2", "G": "g2", "A": "a2"}
ARPEJOS = {"D": "d5 a4 f4 a4", "B": "d5 bb4 f4 bb4", "G": "d5 bb4 g4 bb4", "A": "e5 c#5 a4 c#5"}
MARCADO = {"D": "d3:.5! r r d3 r d3! r r", "B": "bb2:.5! r r bb2 r bb2! r r", "G": "g2:.5! r r g2 r g2! r r",
           "A": "a2:.5! r a2 r a2! a2 a2 a2"}
TEMAS = {
    1: ["d5:.5! d5 a4 d5 f5:1 e5:.5 d5", "d5:.5! c5 bb4 c5 d5:1.5 r:.5", "bb4:.5! bb4 g4 bb4 d5:1 c5:.5 bb4", "a4:.5! a4 c#5 e5 a5:1 r"],
    2: ["f5:1.5 e5:.5 d5:1 a4", "bb4:1.5 c5:.5 d5:2", "d5:1.5 c5:.5 bb4:1 g4", "a4:1 c#5 e5 a5"],
}
LONGAS = {"D": "[a3 d4]:3.8", "B": "[bb3 d4]:3.8", "G": "[bb3 d4]:3.8", "A": "[c#4 e4]:3.8"}


def pancadaria(s, acordes, tema, forca=.85, violino=.6):
    for i, a in enumerate(acordes):
        t, r = em(s + 2 * i), BAIXOS[a]
        staccato.toca(t, f"{r}:.5! {r} {r}:.25 {r} {r}:.5 {r}! {r} {r}:.25 {r} {r}:.5", forca)
        baixo.toca(t, f"{r}:2 {r}:2", forca)
        metal.toca(t, MARCADO[a], forca)
        trompete.toca(t, TEMAS[tema]["DBGA".index(a)], forca)
        trompas.toca(t, LONGAS[a], forca * .85)
        violinos.toca(t, " ".join(p + (":.25" if j == 0 else "") for j, p in enumerate((ARPEJOS[a].split()) * 4)), violino)
        bumbo.bate(t, "normal", "X..X..X.X..X..X.", .25, forca)
        caixa.bate(t, "esteira", "....X..o....X.oo", .25, forca)
        gigante.bate(t, "baqueta", "X.......X.....X.", .25, forca * .9)


# 18-24: primeira partida, ainda contida
pancadaria(18, "DGA", 1, .74, .5)
gongo.bate(em(18), "normal", "X", 1, .45)
# 24-27,5: fanfarra heroica que murcha
trompas.toca(em(24), "[d4 a3]:1.5 [d4 a3]:.5 [c4 a3]:1 [d4 bb3]:.9", .85)
trompete.toca(em(24), "a4:1.5 a4:.5 c5:1 d5:.9", .85)
timpanos.bate(em(24), "t2", "X...X.X.X.......", .25, .7)
cellos.toca(em(24), "d3:3.8", .7)
trompete.toca(em(26), "d5:.8~ c#5:.4~ c5:.35~ b4:.35~ bb4:.5", .5)
fagote.toca(em(27), "f2:.35! e2:.3", .6)
# 31-43: conversa, quieta, com buracos em 35-35,5 e 37-38
espreita(31, 0, .5)
espreita(33, 1, .5, 7)
espreita(35.5, 0, .5, 5)
cellos.toca(em(38), "d3:3.8", .3)
espreita(38, 0, .5)
cellos.toca(em(40), "c#3:3.8", .34)
espreita(40, 1, .52)
pizz.toca(em(42), "a4:.5 r a4", .45)
fagote.toca(em(42), "d3:.5! r c#3!", .5)
# 43-44: rufo, com um fio de ar antes da pancada
timpanos.bate(em(43), "t1", "ooxxxXX.", .25, .8)
caixa.bate(em(43), "esteira", "ooooxxxxxXXXXX..", .125, .65)
# 44-52: a pancada e a ação
pancadaria(44, "DBGA", 1, .9)
gongo.bate(em(44), "normal", "X", 1, .8)
bumbo.bate(em(44), "normal", "X", 1, 1)
tuba.toca(em(44), "d2:2", 1)
timpanos.bate(em(51), "t1", "xxxxXXXX", .25, .8)


# 52-62: uma frase por classe, 6 tempos e uma virada em tercina que cai na próxima entrada
def classe(s, a, tema, instrumento, forca=.92):
    t, r = em(s), BAIXOS[a]
    raiz = r[:-1]
    metal.toca(t, f"[{raiz}3 {raiz}2]:1!" if raiz in "da" else f"{raiz}2:1!", 1)
    tuba.toca(t, f"{r}:1.5", .95)
    gongo.bate(t, "normal", "X", 1, .6)
    staccato.toca(t, f"{r}:.5! {r} {r}:.25 {r} {r}:.5 {r}! {r} {r}:.25 {r} {r}:.5 {r}! {r} {r}:.25 {r} {r}:.5", forca)
    baixo.toca(t, f"{r}:2 {r}:2 {r}:2", .85)
    violinos.toca(t, " ".join(p + (":.25" if j == 0 else "") for j, p in enumerate(ARPEJOS[a].split() * 6)), .6)
    trompas.toca(t, LONGAS[a].replace("3.8", "5.8"), .75)
    bumbo.bate(t, "normal", "X..X..X.X..X..X.X..X..X.", .25, .95)
    caixa.bate(t, "esteira", "....X..o....X.oo....X..o", .25, .88)
    gigante.bate(t, "baqueta", "X.......X.....X.X.......", .25, 1)
    instrumento.toca(t, tema, .92)
    gigante.bate(em(s + 3), "baqueta", "XX", 1 / 3, .9)
    caixa.bate(em(s + 3), "esteira", "xxXX", 1 / 6, .85)


classe(52, "D", "a4:1! d5:.5 e5 f5:1 e5:.5 d5 a5:1.8", trompete)
classe(52 + 10 / 3, "B", "f5:.5! d5 bb4 d5 f5 g5 f5 d5 f5:1.8", trompete)
classe(52 + 20 / 3, "A", "a4:.5! c#5 e5:1 a5:.5 g5 e5 g5 a5:1.8", trompete)
# 62-66: a vila
harpa.toca(em(62), "d4:.5 a4 d5 a4 f4 a4 d5 a4 bb3 f4 bb4 f4 d4 f4 bb4 f4", .6)
flauta.toca(em(62), "a4:1.5 g4:.5 f4:1 d4 f4:1.5 g4:.5 f4:1.9", .65)
cellos.toca(em(62), "d3:4 bb2:3.8", .4)
# 66-70: forjar e inventário, com a bigorna no contratempo e mais pulso
bigorna.bate(em(66), "g2", ".X.X.X.X", 1, .8)
bigorna.bate(em(66), "g1", "...o...o...o..oo", .5, .8)
staccato.toca(em(66), "d2:.5! d3 a2 d3 d2! d3 a2 d3 c3! g3 e3 g3 a2! e3 c#3 e3", .6)
bumbo.bate(em(66), "normal", "XxXxXxXx", 1, .6)
pandeiro.bate(em(66), "normal", "x.oxx.oxx.oxx.ox", .25, .6, vezes=2)
harpa.toca(em(66), "[d4 a4]:1 [f4 a4] [d4 a4] [f4 d5] [c4 g4] [e4 g4] [c#4 a4] [e4 a4]", .6)
flauta.toca(em(66), "d5:1 a4:.5 d5 f5:1 e5:.5 d5 e5:1 c5:.5 e5 c#5:1 a4:.9", .7)
# 70-72: a taverna, no banjo
banjo.toca(em(70), "d4:.25 a4 d5 a4 f5 d5 a4 d5 e5 c5 g4 c5 e5 g5 e5 c5", .9)
banjo.toca(em(70), "d3:1 d3 e3 g3", .7)
pizz.toca(em(70), "r:.5 a4 r a4 r g4 r g4", .55)
pandeiro.bate(em(70), "normal", "X.xxX.xxX.xxX.xx", .25, .8)
bumbo.bate(em(70), "normal", "X.X.", 1, .6)
# 72-74,2: a vila alegre, que para seco
banjo.toca(em(72), "d5:.25 a4 f4 a4 d5 a4 f4 a4 c5 g4 e4 g4 c5 g4 e4 g4 [d4 a4]:.2!", .75)
harpa.toca(em(72), "[d4 a4]:.5 d5 [f4 a4] d5 [c4 g4] c5 [e4 g4] c5 [d4 a4 d5]:.2!", .75)
flauta.toca(em(72), "d5:.25 e5 f5:.5 e5:.25 d5 c5:.5 e5:.25 d5 c5:.5 a4:.25 c5 a4:.5 d5:.2!", .8)
pizz.toca(em(72), "d4:.5 a4 d4 a4 c4 g4 c4 g4 d4:.2!", .7)
pandeiro.bate(em(72), "normal", "X.xxX.xxX.xxX.xxX", .25, .8)
# 77-78: fecho em pizzicato
pizz.toca(em(77), "d5:.5 f5:.25 e5 [a4 d5]:.6!", .8)
# 78-81: correria
violinos.toca(em(78), "d5:.25 e5 f5 e5 d5 c5 bb4 a4 d5 e5 f5 e5 d5 c5 bb4 a4 g4 a4 bb4 c5 d5 e5 f5 g5", .8)
fagote.toca(em(78), "d3:.5! a3! d3! a3! d3! a3! d3! a3! g3! d3! g3! a3!", .75)
pizz.toca(em(78), "r:.5 d5 r d5 r d5 r d5 r d5 r d5", .6)
caixa.bate(em(78), "esteira", "o.x.o.x.o.x.o.x.o.xxxxXX", .25, .6)
# 81-83: baque, tensão, ogro em 81,8
gigante.bate(em(81), "macete", "X", 1, 1)
bumbo.bate(em(81), "normal", "X", 1, .9)
timpanos.bate(em(81), "t1", "X", 1, 1)
tuba.toca(em(81), "d2:.5!", 1)
metal.toca(em(81), "[d2 d3]:.5!", 1)
tremolo.toca(em(81.1), "[d4 g#4]:3.6", .6)
trombone.toca(em(81.8), "[d2 g#2]:2.2", 1)
tuba.toca(em(81.8), "d2:2.2", 1)
gigante.bate(em(81.8), "macete", "X..x", .5, 1)
# 83-86: o riso, no metal
metal.toca(em(83), "f3:.5! f3! e3! r d3! d3! c#3! r f3! e3! d3! c#3!", .9)
trompas.toca(em(83), "a3:.5! a3! g3! r f3! f3! e3! r a3! g3! f3! e3!", .8)
tuba.toca(em(83), "d2:1.5 r:.5 a2:1.5 r:.5 d2:1.9", .85)
timpanos.bate(em(83), "t1", "X...X.......X...X.......xxxxXXXX"[:24], .25, .8)
caixa.bate(em(85), "esteira", "ooxxxxXX", .25, .8)
# 86-94: a treta, tudo ao mesmo tempo e a percussão dobrada
pancadaria(86, "DBGA", 2, 1, .8)
gongo.bate(em(86), "normal", "X", 1, .9)
for i, a in enumerate("DBGA"):
    r = BAIXOS[a]
    tuba.toca(em(86 + 2 * i), f"{r}:1.8! {r}:1.8!", 1)
    trombone.toca(em(86 + 2 * i), f"{r}:3.8", .9)
    tremolo.toca(em(86 + 2 * i), {"D": "[d5 a5]:3.8", "B": "[d5 bb5]:3.8", "G": "[d5 g5]:3.8", "A": "[c#5 a5]:3.8"}[a], .85)
    caixa.bate(em(86 + 2 * i), "grave", "XoxoXoxoXoxoXxXx", .25, .7)
    tons.bate(em(86 + 2 * i), "grave", "X.xX..x.X.xX....", .25, .8)
    tons.bate(em(86 + 2 * i), "agudo", "............xXXX", .25, .85)
timpanos.bate(em(86), "t1", "X..xX..xX..xX.xx", .25, .85, vezes=3)
timpanos.bate(em(92), "t1", "X.X.X.X.xxxxXXXX", .25, .95)
gigante.bate(em(90), "macete", "X", 1, 1)
gongo.bate(em(90), "normal", "X", 1, .7)


# 94-102: os chefes, em passo lento: cada um tem 8 passos de 1/3 de segundo
def chefe(s, a, grave, canto, meio):
    t, p = em(s), 2 / 3
    gigante.bate(t, "macete", "X..xX...", p, 1)
    bumbo.bate(t, "normal", "X...X.x.", p, 1)
    timpanos.bate(t, "t1", "X.....xX", p, .9)
    tons.bate(em(s + 7 / 3), "grave", "XX", 1 / 3, .9)
    caixa.bate(t, "esteira", "....X...", p, .95)
    gongo.bate(t, "normal", "X", 1, .75)
    metal.toca(t, f"{grave}:{p:.6f}! r r {grave} {grave}! r r r", 1)
    trombone.toca(t, f"{meio}:4.6", 1)
    tuba.toca(t, f"{a}:4.6", 1)
    baixo.toca(t, f"{a}:4.6", 1)
    staccato.toca(t, " ".join(f"{a}:{1 / 3:.6f}" for _ in range(14)), .8)
    trompas.toca(t, canto, .95)
    trompete.toca(t, canto, .75)
    tremolo.toca(t, {"d2": "[d5 a4]", "bb2": "[d5 bb4]", "a2": "[c#5 a4]"}[a] + ":4.6", .75)


chefe(94, "d2", "[d2 d3]", "d4:2 c#4:1.333 d4:1.3", "[d2 a2]")
chefe(94 + 8 / 3, "bb2", "bb2", "d4:2 c4:1.333 bb3:1.3", "[bb2 f3]")
chefe(94 + 16 / 3, "a2", "[a2 a3]", "c#4:2 d4:1.333 e4:1.3", "[a2 e3]")
# 102-109: letreiro, ré maior aberto; as notas acabam antes para a cauda morrer até 109
for t, notas in ((trombone, "[d3 a3]:9"), (tuba, "d2:9"), (trompas, "[a3 d4]:9"), (trompete, "[f#4 a4 d5]:9"),
                 (cellos, "d3:9.5"), (baixo, "d2:9.5"), (tremolo, "[d5 a5]:9")):
    t.toca(em(102), notas, .95)
gongo.bate(em(102), "normal", "X", 1, .35)
gigante.bate(em(102), "macete", "X", 1, 1)
bumbo.bate(em(102), "normal", "X", 1, 1)
timpanos.bate(em(102), "t2", "X", 1, 1)
harpa.toca(em(104), "d4:.5 f#4 a4 d5 f#5 a5:2", .6)
# 111,5-118: a piada, triste e engraçada; o fecho vem depois do machado
fagote.toca(em(111.5), "a3:1.5 g#3:.5 g3:1.5 r:.5 f3:1 e3:.5 r d3:1.5~ c#3:1 r:1", .55)
pizz.toca(em(113.5), "r:.5 d4 r:2 a3:.5 r:1.5 d4:.5", .4)
fagote.toca(em(117), "a3:.5! d3:.5!", .85)
pizz.toca(em(117), "a4:.5 [d4 a4]:.5", .85)
