"""Salão sob a Montanha: canto grave de um povo antigo, contado só pelos instrumentos. Melodia original."""
from musica import Musica
from musica.medieval import acompanhar, bordao

m = Musica("Salão sob a Montanha", bpm=58, compassos=36, compasso="4/4", tom="c menor", sala="catedral", volume_lufs=-17, semente=7,
           tags="montanha, solene, grave, lenta, saudade")
CANTO = ("g3:3~ f3:1 | eb3:2~ d3:1~ c3 | bb2:2~ c3:2 | g2:4 | ab2:2~ c3:2 | eb3:3~ d3:1 | c3:2~ bb2:2 | c3:4 |")
SUBIDA = ("g2:2 c3:1~ d3 | eb3:3 ab3:1~ | g3:2~ f3:1~ d3 | eb3:4 | f3:2~ eb3:1~ d3 | ab3:3~ g3:1 | f3:2~ d3:2 | c3:4 |")
BAIXO_CANTO = "c2:4 | ab1:4 | bb1:4 | g1:4 | ab1:4 | c2:4 | g1:4 | c2:4 |"
BAIXO_SUBIDA = "c2:4 | ab1:4 | g1:4 | c2:4 | bb1:4 | f2:4 | g1:4 | c2:4 |"
# 1 a 4 entrada; 5 a 12 violoncelos sozinhos; 13 a 20 entram os metais; 21 a 28 a subida; 29 a 36 o canto volta e se apaga.

cellos = m.trilha("violoncelos", "violoncelos", camada="canto", volume=-3, pan=-.1, sala=.4)
cellos.toca(5, CANTO, .5).toca(13, CANTO, .62).toca(21, SUBIDA, .75).toca(29, CANTO, .55)
trombone = m.trilha("trombone", "trombone", camada="canto", volume=-10, pan=.2, sala=.5, agudos=1800)
trombone.toca(13, "eb3:4 | c3:4 | f2:4 | d3:4 | c3:4 | g3:4 | eb3:2~ d3:2 | eb3:4 |", .45)
trombone.toca(21, SUBIDA, .6)
trompa = m.trilha("trompa", "trompa", camada="canto", volume=-9, pan=-.3, sala=.55, agudos=2600)
trompa.toca(21, "eb3:4 | c4:4 | bb3:4 | g3:4 | bb3:4 | c4:4 | bb3:4 | g3:4 |", .55).toca(29, "c3:4 | c3:4 | d3:4 | d3:4 |", .4)

baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-7, sala=.35)
bordao(baixo, "c2", compassos=12, forca=.4)
baixo.toca(13, BAIXO_CANTO, .5).toca(21, BAIXO_SUBIDA, .6).toca(29, BAIXO_CANTO, .45)
bordao(m.trilha("violas", "violas", camada="base", volume=-14, pan=.35, sala=.5), "c3 g3", inicio=3, compassos=10, forca=.35)
harpa = m.trilha("harpa", "harpa", camada="base", volume=-6, pan=.3, sala=.45)
acompanhar(harpa, ["Cm", "Cm", "Cm", "Gm"], inicio=1, faixa=(43, 55), forca=.42)
acompanhar(harpa, ["Cm", "Ab", "Bb", "Gm", "Ab", "Cm", "Gm", "Cm"], inicio=13, faixa=(43, 55), forca=.45)
acompanhar(harpa, ["Cm", "Ab", "Gm", "Cm", "Bb", "Fm", "Gm", "Cm"], inicio=21, faixa=(43, 55), forca=.55)
acompanhar(harpa, ["Cm", "Ab", "Bb", "Gm", "Ab", "Cm", "Gm", "Cm"], inicio=29, faixa=(43, 55), forca=.38)

# Passos pesados na pedra, ao longe.
bumbo = m.trilha("bumbo", "bumbo", camada="passos", volume=2, sala=.6, agudos=900)
bumbo.bate(13, "normal", "x.......", .5, .5, vezes=8).bate(21, "normal", "X.....o.", .5, .65, vezes=8).bate(29, "normal", "o.......", .5, .5, vezes=4)
violinos = m.trilha("violinos", "violinos", camada="canto", volume=-13, pan=.15, sala=.6, agudos=4500)
violinos.toca(21, "g3:4 | eb4:4 | d4:4 | c4:4 | d4:4 | f4:4 | d4:4 | eb4:4 |", .5)
