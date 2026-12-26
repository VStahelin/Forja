"""A Obra, ato 2 de Stonepass: canto de trabalho sem voz, em 7/8. Bigorna, martelo e metais graves no desfiladeiro."""
from musica import Musica, acorde

m = Musica("A Obra", bpm=126, compassos=96, compasso="7/8", tom="e frigio", sala="salao", volume_lufs=-18, semente=23,
           tags="run, ato 2, stonepass, obra, pesada, trabalho")
CHAMADA = "e3:1 g3:1 a3:1.5 | b3:2~ a3:.5~ g3:1 | a3:1 g3:1 f3:1.5 | e3:3.5 |"
RESPOSTA = "b3:1 d4:1 c4:1.5 | b3:2~ a3:.5~ g3:1 | f3:1 a3:1 g3:.5~ f3:1 | e3:3.5 |"
SOL = ("b4:2~ c5:1.5 | d5:2~ b4:1.5 | a4:2~ c5:1.5 | b4:3.5 | g4:2~ a4:1.5 | b4:2~ g4:1.5 | f4:2~ a4:1.5 | e4:3.5 |")
RIFF = "e2:.5! r e2 r f2 e2 d2 | e2! r b1 r d2 r d2 |"
RIFF_F = "f2:.5! r f2 r g2 f2 e2 | f2! r c2 r e2 r e2 |"
RIFF_G = "g2:.5! r g2 r a2 g2 f2 | g2! r d2 r f2 r f2 |"
HS = ["Em", "G", "F", "Em", "C", "G", "F", "Em"]
# 12 blocos de 8 compassos
FORMA = "riff canto canto sombra canto2 sol sol martelo sombra canto2 sol fim".split()

tuba = m.trilha("tuba", "tuba", camada="maquina", volume=-5, sala=.15, articulacao="curta")
baixo = m.trilha("contrabaixo", "contrabaixo", camada="maquina", volume=-6, pan=.15, sala=.12, articulacao="curta")
marcado = m.trilha("trombone_marcado", "trombone_marcado", camada="maquina", volume=-9, pan=-.3, sala=.22)
trombone = m.trilha("trombone", "trombone", camada="canto", volume=-3, pan=-.2, sala=.35)
trompas = m.trilha("trompas", "trompa", camada="canto", volume=-3, pan=.3, sala=.4)
cellos = m.trilha("violoncelos", "violoncelos", camada="canto", volume=-7, pan=.15, sala=.3)
trompete = m.trilha("trompete", "trompete", camada="canto", volume=-6, pan=.1, sala=.45, agudos=6000)
tremolo = m.trilha("violas_tremolo", "violas_tremolo", camada="maquina", volume=-7, pan=.35, sala=.4)
violinos = m.trilha("violinos", "violinos", camada="canto", volume=-4, pan=-.35, sala=.4)
bigorna = m.trilha("bigorna", "bigorna", camada="oficina", volume=-5, pan=.4, sala=.4)
ferro = m.trilha("ferro", "ferro", camada="oficina", volume=-1, pan=-.45, sala=.35)
tronco = m.trilha("tronco", "tronco", camada="oficina", volume=1, pan=-.2, sala=.25)
tons = m.trilha("tons", "tons", camada="oficina", volume=4, pan=.1, sala=.25)
bumbo = m.trilha("bumbo", "bumbo", camada="oficina", volume=5, sala=.3)
corrente = m.trilha("corrente", "corrente", camada="oficina", volume=-4, pan=.5, sala=.35)


def maquina(c, forte, desenho="EEFE"):
    for i, x in enumerate(desenho):
        r = {"E": RIFF, "F": RIFF_F, "G": RIFF_G}[x]
        tuba.toca(c + 2 * i, r, forte)
        baixo.toca(c + 2 * i, r, forte)
        marcado.toca(c + 2 * i, r, forte * .85, oitava=1 if i % 2 else 0)


for k, parte in enumerate(FORMA):
    c = 1 + 8 * k
    cheio = parte in ("canto", "canto2", "sol", "fim")
    # A oficina: martelo no 1, resposta no 5, 2+2+3
    bigorna.bate(c, "g1", "X...x..|X.x.x.." if cheio else "X......|....x..", .5, .75, vezes=4)
    if parte != "sombra":
        ferro.bate(c, "martelo", "..x...o|..x..xo", .5, .7, vezes=4)
        bumbo.bate(c, "normal", "X...x..", .5, .8, vezes=8)
        tons.bate(c, "grave", "X..o..x|X.o.x.x", .5, .7, vezes=4)
    tronco.bate(c, "agudo", "o.xo.xo", .5, .7, vezes=8).bate(c, "grave", "x...x..", .5, .7, vezes=8)
    corrente.bate(c, "normal", "......x|.......", .5, .7, vezes=4)
    if cheio or parte == "martelo":
        tons.bate(c + 7, "agudo", ".x.x..xxXXXXXX", .25, .7)
    if parte == "riff":
        maquina(c, .8)
    elif parte == "canto":  # um puxa, a turma responde
        maquina(c, .65)
        trombone.toca(c, CHAMADA, .75)
        trompas.toca(c + 4, RESPOSTA, .75)
        cellos.toca(c + 4, RESPOSTA, .7)
        if FORMA[k - 1] == "canto":
            cellos.toca(c, CHAMADA, .6)
            trompete.toca(c + 4, RESPOSTA, .55, oitava=1)
    elif parte == "canto2":  # a turma inteira, subindo uma quarta e voltando
        maquina(c, .75, "EEGE")
        for t in (trombone, cellos):
            t.toca(c, CHAMADA, .8).toca(c + 4, RESPOSTA, .8)
        trompas.toca(c, "b3:3.5 | e4:2~ d4:1.5 | c4:3.5 | b3:3.5 | d4:3.5 | e4:2~ d4:1.5 | c4:3.5 | b3:3.5 |", .65)
        trompete.toca(c, "r:3.5 | r:2 e5:.5! d5 b4 | r:3.5 | r:2 b4:.5! c5 b4 | r:3.5 | r:2 g5:.5! f5 d5 | r:3.5 | r:2 e5:.5! f5 e5 |", .6)
    elif parte == "sombra":  # para tudo: sobra o desfiladeiro
        tremolo.toca(c, "[e3 b3]:7~ [f3 c4]:7~ [e3 b3]:7~ [d3 a3]:7", .85)
        baixo.toca(c, "e2:.5! r:3 | r:3.5 | f2:.5! r:3 | r:3.5 | e2:.5! r:3 | r:3.5 | d2:.5! r:3 | r:2 d2:.5! e2 f2 |", .8)
        tuba.toca(c, "e2:.5! r e2 r r:1.5 | r:3.5 |", .75, vezes=4)
        cellos.toca(c, "e3:.5 b2 e3 b2 f3 e3 b2 |", .75, vezes=8)
        tons.bate(c, "grave", "X..o..o|X..o.xx", .5, .8, vezes=4)
        trompete.toca(c, "r:3.5 | b4:1~ c5:1~ b4:1.5 | r:3.5 | a4:1~ c5:1~ f4:1.5 | r:3.5 | b4:1~ d5:1~ c5:1.5 | r:3.5 | a4:3.5 |", .5)
    elif parte == "sol":  # a hora do dia em que a luz chega no fundo da obra
        if FORMA[k - 1] == "sol":
            maquina(c, .5, "EEEE")
        for i, h in enumerate(HS):
            r, t, q = acorde(h, 3)
            r, t, q = (n - 12 if r > 57 else n for n in (r, t, q))
            tremolo.soa(c + i, [r, t, q], 3.5, .6)
            cellos.soa(c + i, [r - 12 if r - 12 > 35 else r], 3.5, .7)
        violinos.toca(c, SOL, .75)
        trompas.toca(c, SOL, .6, oitava=-1)
    elif parte == "martelo":  # só oficina e baixo
        tuba.toca(c, RIFF, .85, vezes=4)
        baixo.toca(c, RIFF, .8, vezes=4)
        ferro.bate(c, "solto", "x......|.......", .5, .8, vezes=4)
    else:
        maquina(c, .8, "EFGE")
        for t in (trombone, cellos):
            t.toca(c, CHAMADA, .85).toca(c + 4, RESPOSTA, .85)
        violinos.toca(c, CHAMADA, .7, oitava=1).toca(c + 4, RESPOSTA, .7, oitava=1)
        trompas.toca(c, RESPOSTA, .7).toca(c + 4, CHAMADA, .6)
