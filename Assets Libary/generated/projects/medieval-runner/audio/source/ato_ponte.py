"""A Ponte, ato 3 de Stonepass: procissão da guarda morta. Órgão, sinos e tambores fundos, que crescem até o Ogro."""
from musica import Musica, acorde

m = Musica("A Ponte", bpm=80, compassos=64, compasso="4/4", tom="b menor", sala="catedral", volume_lufs=-18, semente=37,
           tags="run, ato 3, stonepass, mortos, procissão, órgão, sombria")
T = ("b3:2~ c#4:1~ d4:1 | c#4:2~ f#3:2 | g3:2~ a3:1~ b3:1 | f#3:4 | b3:2~ d4:1~ e4:1 | f#4:2~ e4:1~ d4:1 | c#4:1~ d4:1~ a#3:2 | b3:4 |")
B = ("f#4:3~ g4:1 | f#4:2~ d4:2 | e4:3~ f#4:1 | e4:2~ c#4:2 | d4:2~ e4:1~ f#4:1 | g4:2~ b4:2 | a#4:2~ c#5:1~ f#4:1 | b4:4 |")
HT = ["Bm", "F#m", "G", "F#", "Bm", "D", "F#", "Bm"]
HB = ["Bm", "Bm", "Em", "A", "D", "G", "F#", "Bm"]
# blocos de 8: procissão, tema, segunda parte, marcha, vazio, sobe, tudo, tudo
orgao = m.trilha("orgao", "orgao_tubos", camada="procissao", volume=-9, sala=.45, articulacao="suave")
orgao_forte = m.trilha("orgao_forte", "orgao_tubos", camada="marcha", volume=-12, sala=.45)
sinos = m.trilha("sinos", "sinos", camada="procissao", volume=-6, pan=.35, sala=.6)
arco = m.trilha("salterio_arco", "salterio_arco", camada="procissao", volume=-8, pan=-.4, sala=.6)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="procissao", volume=-5, sala=.3)
cellos = m.trilha("violoncelos", "violoncelos", camada="marcha", volume=-7, pan=.2, sala=.22, articulacao="curta")
violas = m.trilha("violas_tremolo", "violas_tremolo", camada="marcha", volume=-14, pan=.35, sala=.4)
violinos = m.trilha("violinos", "violinos", camada="marcha", volume=-6, pan=-.35, sala=.45)
trombone = m.trilha("trombone", "trombone", camada="marcha", volume=-6, pan=-.2, sala=.4)
trompas = m.trilha("trompas", "trompa", camada="marcha", volume=-5, pan=.3, sala=.5)
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="tambores", volume=7, sala=.4)
caixa = m.trilha("caixa_de_corda", "caixa_de_corda", camada="tambores", volume=0, pan=.2, sala=.35)
timpanos = m.trilha("timpanos", "timpanos", camada="tambores", volume=1, pan=-.15, sala=.4)
gongo = m.trilha("gongo", "gongo", camada="tambores", volume=-3, sala=.4)


def coral(trilha, c, harmonia, forca, base=3):
    for i, h in enumerate(harmonia):
        r, t, q = acorde(h, base)
        r, t, q = (n - 12 if r > 12 * base + 19 else n for n in (r, t, q))
        trilha.soa(c + i, [r, t, q], 4, forca)


def graves(c, harmonia, forca):
    for i, h in enumerate(harmonia):
        r = acorde(h, 1)[0]
        baixo.soa(c + i, [r if r >= 30 else r + 12], 4, forca)


def galope(c, harmonia, forca, dobro):
    """O passo da corrida. Dobra a velocidade quando a guarda acorda."""
    for i, h in enumerate(harmonia):
        r, t, q = acorde(h, 2)
        r, t, q = (n - 12 if r > 45 else n for n in (r, t, q))
        linha = [r, r, q, r, r + 12, r, q, r] if not dobro else [r, r, r, q, r, r, r + 12, q, r, r, r, q, t + 12, r + 12, q, r]
        p = 4 / len(linha)
        for k, n in enumerate(linha):
            cellos.soa(c + i, [n], p, forca * (1 if k % (len(linha) // 4) == 0 else .65), tempo=k * p)


for k in range(8):
    c = 1 + 8 * k
    h = HB if k in (2, 5, 7) else HT
    # Passos da guarda: pesado, arrastado, sempre andando.
    if k != 4:
        gigante.bate(c, "macete", "X.....x.X...x..." if k > 2 else "X.......x.....x.", .25, .8, vezes=8)
        gigante.bate(c, "mao", "....o.....o...o." if k > 0 else "............o...", .25, .7, vezes=8)
    else:
        gigante.bate(c, "macete", "X.......x.......", .25, .8, vezes=8)
    graves(c, h, .7)
    sinos.toca(c, "b3:4 | r | r | f#4:4 | b3 | r | r | b3 |" if k in (0, 1, 4) else "b3:4 | r | r | r | f#4 | r | r | r |", .65)
    if k in (0, 1, 2, 4):
        coral(orgao, c, h, .6)
        orgao.toca(c, B if k == 2 else T, .8, oitava=0 if k == 2 else 1 if k else 0)
    if k in (1, 2, 3):
        galope(c, h, .65 + .05 * k, False)
    if k >= 5:
        galope(c, h, .75, True)
    if k in (3, 5, 6, 7):
        caixa.bate(c, "esteira", "x..ox.o.x.oox.oo", .25, .75, vezes=8)
        coral(violas, c, h, .6)
    if k == 2:
        trompas.toca(c, B, .7, oitava=-1)
    if k == 3:
        trombone.toca(c, T, .75)
        trompas.toca(c, "f#3:4 | a3:4 | d4:4 | c#4:4 | d4:4 | a3:4 | f#3:2 e3:2 | f#3:4 |", .55)
    if k == 4:  # no meio da ponte, só o vento e uma voz de arco
        arco.toca(c, "b4:3~ c#5:1 | d5:2~ c#5:2 | b4:4 | a#4:4 | b4:2~ d5:2 | f#5:3~ e5:1 | c#5:2~ a#4:2 | b4:4 |", .7)
    if k == 5:
        violinos.toca(c, B, .7)
        trompas.toca(c, B, .65, oitava=-1)
        timpanos.bate(c + 7, "t2", "o.o.oxoxxxxxXxXx", .25, .75)
    if k == 6:
        for t in (trombone, orgao_forte):
            t.toca(c, T, .85)
        coral(orgao_forte, c, h, .6)
        trompas.toca(c, T, .8, oitava=-1)
        violinos.toca(c, "f#5:4 | c#5:2~ a4:2 | b4:2~ d5:2 | c#5:4 | d5:2~ f#5:2 | a5:4 | f#5:2~ e5:2 | d5:4 |", .7)
    if k == 7:
        coral(orgao_forte, c, h, .65)
        orgao_forte.toca(c, B, .8)
        violinos.toca(c, B, .8)
        trombone.toca(c, B, .8, oitava=-1)
        trompas.toca(c, "d4:4 | b3:4 | g3:4 | a3:4 | b3:4 | d4:4 | c#4:4 | d4:4 |", .65)
    if k in (6, 7):
        timpanos.bate(c, "t2", "X.......x.....xx", .25, .75, vezes=8)
    if k in (0, 3, 6):
        gongo.bate(c, "normal", "X...............", .25, .7)
