"""RASCUNHO 2 para A Obra: nos andaimes. Tensa e discreta, valsa de quem anda na tábua solta e ouve algo embaixo."""
from musica import Musica, acorde

m = Musica("Rascunho 2 da Obra: nos andaimes", bpm=126, compassos=40, compasso="3/4", tom="f# menor", sala="salao", volume_lufs=-18,
           semente=43, tags="rascunho, run, ato 2, obra, tensa, suspense")
HARMONIA = ["F#m", "F#m", "D", "D", "Bm", "Bm", "C#", "C#"]
TEMA = "c#4:2 d4:1 | c#4:2 a3:1 | f#3:2 a3:1 | d4:3 | b3:2 c#4:1 | d4:2 b3:1 | g#3:2 b3:1 | c#4:3 |"
FIM = "c#4:2 d4:1 | f#4:2 e4:1 | d4:2 c#4:1 | a3:3 | b3:2 d4:1 | f#4:2 d4:1 | c#4:2 g#3:1 | f#3:3 |"
harpa = m.trilha("harpa", "harpa", camada="passo", volume=0, pan=.2, sala=.3)
baixo = m.trilha("contrabaixo", "contrabaixo", camada="passo", volume=-1, sala=.15, articulacao="pizz")
fagote = m.trilha("fagote", "fagote", camada="melodia", volume=-2, pan=-.25, sala=.3)
violas = m.trilha("violas", "violas", camada="melodia", volume=3, pan=.35, sala=.4)
couro = m.trilha("adufe", "adufe", camada="passo", volume=3, pan=-.1, sala=.3)
for bloco in range(5):
    c = 1 + 8 * bloco
    h = HARMONIA[:7] + (["F#m"] if bloco in (2, 4) else ["C#"])
    for i, nome in enumerate(h):
        r, t, q = acorde(nome, 3)
        r, t, q = (n - 12 if r > 56 else n for n in (r, t, q))
        for k, n in enumerate((r, q, r + 12, t + 12, r + 12, q)):
            harpa.soa(c + i, [n], 1, .8 if k == 0 else .6, tempo=k * .5)
        baixo.soa(c + i, [r - 12], 1.5, .8)
        if bloco >= 2 and bloco != 3:
            violas.soa(c + i, [t, q], 3, .65)
    if bloco:
        fagote.toca(c, FIM if bloco in (2, 4) else TEMA, .8)
    couro.bate(c, "grave", "X.....|X...x.", .5, .75, vezes=4)
    couro.bate(c, "mao", "..o.o.", .5, .6, vezes=8)
