"""Estrada da Noite: música da run. As camadas entram conforme a horda aperta."""
from musica import Musica, acorde

m = Musica("Estrada da Noite", bpm=144, compassos=32, tom="d menor", sala="salao", semente=3,
           tags="run, batalha, tenso, estrada")
A = ["Dm", "Dm", "Bb", "C", "Dm", "Dm", "Gm", "Am"]
B = ["Bb", "C", "Dm", "Dm", "Gm", "Bb", "C", "Am"]
FORMA = A + A + B + A


def baixa(n, teto):
    while n > teto:
        n -= 12
    return n


# estrada: o passo da corrida, sempre ligado.
cellos = m.trilha("violoncelos", "violoncelos", camada="estrada", volume=-6, pan=.25, sala=.18, articulacao="curta")
for i, nome in enumerate(FORMA):
    r, t, q = acorde(nome, 3)
    r = baixa(r, 53)
    linha = [r, r, r + 12, r, r + 7, r, r + 12, r + 7] if nome != "Am" else [r, r, r + 12, r, r + 7, r + 12, r + 7, r]
    for k, n in enumerate(linha):
        cellos.soa(i + 1, [n], .5, .9 if k in (0, 3, 6) else .6, tempo=k * .5)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="estrada", volume=-7, sala=.12)
for i, nome in enumerate(FORMA):
    baixo.soa(i + 1, [baixa(acorde(nome, 2)[0], 41)], 4, .7)
adufe = m.trilha("adufe", "adufe", camada="estrada", volume=-6, pan=-.1, sala=.22)
adufe.bate(1, "grave", "X.....x...X.....", vezes=32)
adufe.bate(1, "abafado", "....o.....o..o.o", vezes=32)

# horda: tambores e violinos picados.
darbuca = m.trilha("darbuca", "darbuca", camada="horda", volume=-9, pan=.3, sala=.2)
darbuca.bate(1, "g1", "X..x..x.X..x..x.", vezes=32).bate(1, "g3", ".oo.oo.o.oo.oo.o", vezes=32)
bumbo = m.trilha("bumbo", "bumbo", camada="horda", volume=-5, sala=.3)
bumbo.bate(1, "normal", "X.......X..x....", vezes=32, forca=.85)
picado = m.trilha("violinos", "violinos", camada="horda", volume=-9, pan=-.35, sala=.25, articulacao="curta")
violas = m.trilha("violas", "violas", camada="horda", volume=-9, pan=.1, sala=.25, articulacao="curta")
for i, nome in enumerate(FORMA):
    r, t, q = acorde(nome, 4)
    r, t, q = (n - 12 if r > 67 else n for n in (r, t, q))
    for k, n in enumerate([r + 12, q, t, q, r + 12, q, t + 12, q]):
        picado.soa(i + 1, [n], .5, .85 if k in (0, 3, 6) else .55, tempo=k * .5)
    for k in (0, 1.5, 3):
        violas.soa(i + 1, [t, q], .5, .8, tempo=k)

# batalha: o tema, na trompa e depois nos violinos.
TEMA_A = "d4:3 a4:1 | g4:1.5~ f4:.5 e4:1 f4 | d4:3 f4:1 | e4:1.5~ g4:.5 c4:2 | d4:3 a4:1 | bb4:1.5~ a4:.5 g4:1 a4 | bb4:2 g4 | a4:3 r:1 |"
TEMA_B = "f5:2 d5:1 f5 | g5:1.5~ f5:.5 e5:1 c5 | a5:3 g5:1 | f5:1~ e5 d5:2 | bb5:2 a5:1 g5 | f5:1.5~ g5:.5 f5:1 d5 | e5:2 g5 | a5:1~ g5 e5:2 |"
trompa = m.trilha("trompa", "trompa", camada="batalha", volume=-3, pan=-.2, sala=.4)
trompa.toca(1, TEMA_A, forca=.75, oitava=-1).toca(9, TEMA_A, forca=.9, oitava=-1).toca(25, TEMA_A, forca=1, oitava=-1)
tema = m.trilha("violinos_tema", "violinos", camada="batalha", volume=-6, pan=-.3, sala=.35, articulacao="sustenta")
tema.toca(9, TEMA_A, forca=.6, oitava=1).toca(17, TEMA_B, forca=.9).toca(25, TEMA_A, forca=.85, oitava=1)
trombone = m.trilha("trombone", "trombone", camada="batalha", volume=-9, pan=.35, sala=.35)
for i, nome in enumerate(FORMA):
    if i >= 16:
        r, t, q = acorde(nome, 3)
        trombone.soa(i + 1, [baixa(r, 53), baixa(q, 60)], 3.8, .75)
timpanos = m.trilha("timpanos", "timpanos", camada="batalha", volume=-8, sala=.35)
for c in range(8, 33, 8):
    timpanos.bate(c, "t2", "x.......o.o.x.xX")
    if c < 32:
        timpanos.bate(c + 1, "t2", "X...")
timpanos.bate(1, "t2", "X...")
