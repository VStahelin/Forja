"""RASCUNHO 3 para A Obra: vento no desfiladeiro. Corrida viva de rabeca e tambor, com a paisagem aberta em volta."""
from musica import Musica, acorde

m = Musica("Rascunho 3 da Obra: vento no desfiladeiro", bpm=138, compassos=32, compasso="4/4", tom="e dorico", sala="aberto", volume_lufs=-18,
           semente=47, tags="rascunho, run, ato 2, obra, viva, corrida")
A = "e4:.5 g4 b4 g4 a4 b4 g4 e4 | d4 f#4 a4 f#4 b4:1 a4 | e4:.5 g4 b4 g4 a4 b4 d5 b4 | a4 f#4 d4 f#4 e4:2 |"
B = "e5:1 d5:.5 b4 d5:1 b4 | a4:.5 b4 a4 g4 f#4:1 d4 | g4:1 a4:.5 b4 d5:1 b4 | a4:.5 g4 f#4 d4 e4:2 |"
HA, HB = ["Em", "D", "Em", "D"], ["Em", "D", "G", "D"]
rabeca = m.trilha("rabeca", "violino_solo", camada="melodia", volume=-3, pan=-.15, sala=.25)
flauta = m.trilha("flauta", "flauta_doce_contralto", camada="melodia", volume=-3, pan=.3, sala=.35)
cellos = m.trilha("violoncelos", "violoncelos", camada="passo", volume=-3, pan=.2, sala=.2, articulacao="curta")
baixo = m.trilha("contrabaixo", "contrabaixo", camada="passo", volume=-5, sala=.15)
couro = m.trilha("adufe", "adufe", camada="tambor", volume=2, sala=.2)
for k, parte in enumerate("ABxABBxA"):
    c = 1 + 4 * k
    if parte != "x":
        rabeca.toca(c, A if parte == "A" else B, .8)
        if k >= 3:
            flauta.toca(c, A if parte == "A" else B, .65)
    else:
        flauta.toca(c, "b4:3 a4:1 | f#4:4 | g4:3 b4:1 | a4:2 f#4 |", .7)
    for i, nome in enumerate(HB if parte == "B" else HA):
        r, t, q = acorde(nome, 2)
        r, t, q = (n - 12 if r > 45 else n for n in (r, t, q))
        for j, n in enumerate((r, r, q, r, r + 12, r, q, r)):
            cellos.soa(c + i, [n], .5, .8 if j % 4 == 0 else .55, tempo=j * .5)
        baixo.soa(c + i, [r], 4, .6)
    couro.bate(c, "grave", "X..x..x.", .5, .85, vezes=4)
    couro.bate(c, "agudo", "..o.x..o", .5, .65, vezes=4)
