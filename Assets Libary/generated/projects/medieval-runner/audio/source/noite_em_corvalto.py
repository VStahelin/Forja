"""Noite em Corvalto: fundo da praça. Calma, com espaço para as falas e os sons da vila."""
from musica import Musica
from musica.medieval import acompanhar, bordao, enfeitar, segunda_voz

m = Musica("Noite em Corvalto", bpm=84, compassos=32, compasso="3/4", tom="d dorico", sala="aberto", tags="vila, noite, calma, fundo",
           volume_lufs=-19, semente=11)
A = ["Dm", "C", "Dm", "Am", "F", "C", "G", "Dm"]
B = ["F", "C", "Dm", "Am", "F", "G", "Am", "Dm"]

harpa = m.trilha("harpa", "harpa", camada="base", volume=-6, pan=-.25, sala=.35)
acompanhar(harpa, A + A + B + A, "harpa", faixa=(48, 57), forca=.55)
violas = m.trilha("violas", "violas", camada="base", volume=-15, pan=.2, sala=.45, agudos=3000)
bordao(violas, "d3 a3", cada=2, forca=.45)

CANTO_A = "a4:2 g4:1 | e4:2 g4:1 | f4:1.5~ e4:.5 d4:1 | e4:3 | a4:1.5~ b4:.5 c5:1 | g4:2 e4:1 | d4:1~ e4 g4 | d4:2 r:1 |"
CANTO_B = "c5:2 a4:1 | g4:1~ a4 c5 | d5:2 a4:1 | c5:1.5~ b4:.5 a4:1 | a4:1~ c5 f4 | g4:2 b4:1 | a4:1~ g4 e4 | d4:2 r:1 |"
flauta = m.trilha("flauta", "flauta_doce_tenor", camada="melodia", volume=-7, pan=.1, sala=.45)
flauta.toca(9, CANTO_A, .6).toca(17, CANTO_B, .7).toca(25, CANTO_A, .6)
baixa = m.trilha("flauta_baixo", "flauta_doce_baixo", camada="melodia", volume=-11, pan=-.1, sala=.45)
segunda_voz(flauta, baixa, passos=-4, inicio=25, compassos=8)
enfeitar(flauta, .35)

sinos = m.trilha("sinos", "sinos", camada="base", volume=-22, pan=.5, sala=.7)
for c in (1, 17):
    sinos.toca(c, "d4:3", .4)
