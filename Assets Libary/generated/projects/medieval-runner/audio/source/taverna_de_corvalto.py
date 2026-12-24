"""Taverna de Corvalto: jiga de fim de noite. Toca na taverna ou com o bardo na praça."""
from musica import Musica, acorde

m = Musica("Taverna de Corvalto", bpm=168, compassos=32, compasso="6/8", tom="d dorico", sala="taverna", semente=7,
           tags="taverna, festa, dança, alegre")
A = ["Dm", "Dm", "C", "C", "Dm", "Dm", "Am", "Dm"]
B = ["F", "F", "C", "C", "G", "G", "Am", "Dm"]
FORMA = A + A + B + B
RAIZ = {"Dm": "d", "C": "c", "Am": "a", "F": "f", "G": "g"}

# Mão do alaúde: baixo no 1, acorde curto nas outras colcheias.
alaude = m.trilha("alaude", "cordas_dedilhadas", camada="base", volume=-10, pan=-.35, sala=.2)
for i, nome in enumerate(FORMA):
    r, t, q = acorde(nome, 3)
    if r > 57:  # sol e lá descem uma oitava, para a mão não pular
        r, t, q = r - 12, t, q
    r = max(r, 50) if r >= 50 else r + 12
    alaude.soa(i + 1, [r], 1.4, .8)
    alaude.soa(i + 1, [q, r + 12, t + 12], .45, .5, tempo=1, arrasto=.03)
    alaude.soa(i + 1, [q], .9, .68, tempo=1.5)
    alaude.soa(i + 1, [r + 12, t + 12], .45, .52, tempo=2.5, arrasto=.03)

baixo = m.trilha("baixo", "contrabaixo", camada="base", volume=-9, sala=.12, articulacao="pizz")
for i, nome in enumerate(FORMA):
    r = acorde(nome, 2)[0]
    r = r - 12 if r > 43 else r
    baixo.soa(i + 1, [r], 1.4, .8)
    baixo.soa(i + 1, [r + 7 if i % 2 else r], 1.2, .62, tempo=1.5)

A1 = "d5:.5 a4 d5 f5 e5 d5 | e5 f5 g5 a5:1 f5:.5 | g5 e5 c5 c5 d5 e5 | g5:1 e5:.5 c5:1 e5:.5 |"
A2 = "d5:.5 a4 d5 f5 e5 d5 | e5 f5 g5 a5:1 b5:.5 | c6 b5 a5 g5 f5 e5 | d5:1.5! d5:1 r:.5 |"
B1 = "a5:1! f5:.5 c6:1 a5:.5 | a5 g5 f5 a5:1 f5:.5 | g5:1! e5:.5 c6:1 g5:.5 | g5 f5 e5 g5:1 e5:.5 |"
B2 = "b5:1! g5:.5 d6:1 b5:.5 | b5 a5 g5 b5:1 g5:.5 | a5 b5 c6 b5 a5 e5 | f5 e5 c5 d5:1.5! |"
flauta = m.trilha("flauta", "flauta_doce_soprano", camada="melodia", volume=-5, pan=.12, sala=.3)
flauta.toca(1, A1 + A2, vezes=2).toca(17, B1 + B2, vezes=2)

# Na repetição entra a segunda voz, uma terça ou sexta abaixo.
A1b = "f4:.5 f4 a4 d5 c5 a4 | c5 d5 e5 f5:1 d5:.5 | e5 c5 g4 g4 b4 c5 | e5:1 c5:.5 g4:1 c5:.5 |"
A2b = "f4:.5 f4 a4 d5 c5 a4 | c5 d5 e5 f5:1 g5:.5 | a5 g5 f5 e5 d5 c5 | a4:1.5 a4:1 r:.5 |"
B1b = "f5:1 c5:.5 a5:1 f5:.5 | f5 e5 c5 f5:1 c5:.5 | e5:1 c5:.5 g5:1 e5:.5 | e5 d5 c5 e5:1 c5:.5 |"
B2b = "g5:1 d5:.5 b5:1 g5:.5 | g5 f5 d5 g5:1 d5:.5 | e5 g5 a5 g5 e5 c5 | d5 c5 a4 a4:1.5 |"
rabeca = m.trilha("rabeca", "violino_solo", camada="melodia", volume=-6, pan=-.15, sala=.3, agudos=6500)
rabeca.toca(9, A1b + A2b, forca=.65).toca(25, B1b + B2b, forca=.7)

salterio = m.trilha("salterio", "salterio", camada="melodia", volume=-10, pan=.45, sala=.4)
for i in range(16, 32, 2):
    r, t, q = acorde(FORMA[i], 5)
    r, t, q = (x - 12 if x > 84 else x for x in (r, t, q))
    salterio.soa(i + 1, [r, t, q], 1.4, .55, tempo=1.5, arrasto=.5)

adufe = m.trilha("adufe", "adufe", camada="festa", volume=-6, pan=.1, sala=.2)
adufe.bate(1, "grave", "X..o.. x..o..", passo=.5, vezes=16)
adufe.bate(1, "abafado", "..o.xo ..oxxo", passo=.5, vezes=16)
pandeiro = m.trilha("pandeiro", "pandeiro", camada="festa", volume=-14, pan=-.4, sala=.25, graves=500)
pandeiro.bate(9, "normal", "o.oX.o", passo=.5, vezes=24)
