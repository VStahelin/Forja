"""A Cancela, ato 1 de Stonepass: dança torta dos goblins cobradores. Leve e debochada, com fagote e charamela."""
from musica import Musica, acorde

m = Musica("A Cancela", bpm=159, compassos=136, compasso="6/8", tom="g mixolidio", sala="aberto", volume_lufs=-18, semente=11,
           tags="run, ato 1, stonepass, goblin, debochada, dança")
A = ("g4:1 b4:.5 d5:1 b4:.5 | c5 b4 a4 g4:1 d4:.5 | f4:1 a4:.5 c5:1 a4:.5 | b4 a4 f4 g4:1.5 | "
     "g4:1 b4:.5 d5:1 g5:.5 | f5 e5 d5 c5:1 a4:.5 | b4 c5 b4 a4 g4 f4 | g4:1.5 g4:.5! r:1 |")
B = ("d5:.5 r d5 d5 e5 f5 | e5:1 c5:.5 g4:1.5 | c5:.5 r c5 c5 d5 e5 | d5:1 b4:.5 g4:1.5 | "
     "g5:1 f5:.5 e5:1 d5:.5 | c5 d5 e5 f5:1 d5:.5 | b4 d5 g4 a4 c5 f4 | g4:1 d4:.5 g4:1.5 |")
# A parte da moeda: vira menor e anda na ponta dos pés.
C = ("g3:.5 r bb3 r d4 c#4 | c4:1 a3:.5 f3:1.5 | g3:.5 r bb3 r d4 f4 | e4:1 c#4:.5 d4:1.5 | "
     "g3:.5 r bb3 r d4 c#4 | c4:1 a3:.5 f3:1.5 | bb3:.5 a3 g3 f3:1 d3:.5 | g3:1.5 g3:.5! r:1 |")
RISO = "r:1.5 d5:.5! c#5 d5 | r:3 | r:1.5 f5:.5! e5 f5 | r:3 | r:1.5 d5:.5! c#5 d5 | r:3 | g5:.5 f5 d5 c5 bb4 a4 | g4:1.5 g5:.5! r:1 |"
HA = ["G", "G", "F", "G", "G", "C", "F", "G"]
HB = ["Dm", "C", "C", "G", "C", "F", "G", "G"]
HC = ["Gm", "F", "Gm", "D", "Gm", "F", "Dm", "Gm"]
FORMA = "A A B A C C B A D C C B B A D A A".split()

fagote = m.trilha("fagote", "fagote", camada="melodia", volume=1, pan=-.25, sala=.2)
charamela = m.trilha("charamela", "charamela", camada="melodia", volume=-2, pan=.25, sala=.28, agudos=6500)
flauta = m.trilha("flauta", "flauta_doce_soprano", camada="melodia", volume=-6, pan=.45, sala=.35)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="passo", volume=0, sala=.12, articulacao="pizz")
cordas = m.trilha("cordas", "cordas_dedilhadas", camada="passo", volume=-8, pan=-.45, sala=.2)
pizz = m.trilha("violinos_pizz", "violinos_pizz", camada="passo", volume=-9, pan=.4, sala=.25)
pandeiro = m.trilha("pandeiro", "pandeiro", camada="batida", volume=-3, pan=.3, sala=.2)
tamanco = m.trilha("tamanco", "tamanco", camada="batida", volume=1, pan=-.3, sala=.22)
adufe = m.trilha("adufe", "adufe", camada="batida", volume=2, sala=.18)
corrente = m.trilha("moedas", "corrente", camada="batida", volume=0, pan=.5, sala=.3)
catraca = m.trilha("catraca", "catraca", camada="batida", volume=0, pan=-.5, sala=.3)
chicote = m.trilha("chicote", "chicote", camada="batida", volume=-3, pan=.1, sala=.35)


def passo(c, harmonia, cheio):
    """Baixo manco: fundamental, resposta no contratempo, quinta."""
    for i, nome in enumerate(harmonia):
        r, t, q = acorde(nome, 2)
        r, t, q = (n - 12 if r > 43 else n for n in (r, t, q))
        baixo.soa(c + i, [r], 1, .85).soa(c + i, [q if q < 50 else q - 12], 1, .65, tempo=1.5)
        alto = [n + 24 if n + 24 < 74 else n + 12 for n in (r, t, q)]
        for tempo in (1, 2.5):
            pizz.soa(c + i, alto, .4, .6, tempo=tempo)
            if cheio:
                cordas.soa(c + i, alto, .45, .6, tempo=tempo, arrasto=.03)


vista = {}
for k, parte in enumerate(FORMA):
    c = 1 + 8 * k
    n = vista[parte] = vista.get(parte, 0) + 1
    if parte == "A":
        fagote.toca(c, A, .75, oitava=-2 if n != 4 else -1)
        if n > 1:
            charamela.toca(c, A, .65)
        if n >= 4:
            flauta.toca(c, A, .6, oitava=1)
        passo(c, HA, n > 1)
    elif parte == "B":
        charamela.toca(c, B, .75)
        fagote.toca(c, "d3:1.5 a2 | c3 g2 | c3 e3 | g2 d3 | c3 e3 | f3 c3 | g3 f3 | g2:1.5 g2:.5! r:1 |", .6)
        if n > 2:
            flauta.toca(c, B, .55, oitava=1)
        passo(c, HB, True)
    elif parte == "C":
        fagote.toca(c, C, .8)
        if n % 2 == 0:
            charamela.toca(c, RISO, .6)
        passo(c, HC, False)
    else:  # D: pergunta e resposta, quase parando na cancela
        for i in range(4):
            fagote.toca(c + 2 * i, "g2:.5! r g2 r d3 f3 | g3:1.5! r:1.5 |" if i < 3 else "g2:.5 a2 b2 c3 d3 f3 | g3:1.5! r:1.5 |", .8)
            charamela.toca(c + 2 * i, "r:3 | r:1.5 d5:.5 f5 g5 |" if i % 2 == 0 else "r:3 | r:1.5 b4:.5 d5 f5 |", .7)
        passo(c, ["G", "G", "F", "F", "C", "C", "D", "G"], False)
        chicote.bate(c + 1, "normal", "X.....|......", .5, .8, vezes=4)
    # batida: cada parte tem a sua
    pandeiro.bate(c, "normal", {"A": "o.xX.x", "B": "X.xX.x", "C": "...x..", "D": "o..o.."}[parte], .5, .8, vezes=8)
    tamanco.bate(c, "seco", {"A": "x..ox.", "B": "x.ox.o", "C": "x.x.xo", "D": "..x..x"}[parte], .5, .75, vezes=8)
    adufe.bate(c, "grave", {"A": "X..o..", "B": "X..x..", "C": "x.....", "D": "X....."}[parte], .5, .8, vezes=8)
    if parte in "CD":
        corrente.bate(c, "normal", "...o..|x....o", .5, .8, vezes=4)
    if k % 2:
        catraca.bate(c + 7, "normal", "...x..", .5, .7)
    if parte in "AB":
        chicote.bate(c + 7, "normal", "...X..", .5, .6)
