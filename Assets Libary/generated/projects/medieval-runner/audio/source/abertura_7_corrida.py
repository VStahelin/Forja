"""A corrida até Corvalto. O passo da luta continua e o tema entra por cima. Repete sem emenda.

Parte da trilha da abertura: todas em ré menor, a 60 ou 120 batidas, para passar de uma à outra em fusão.
"""
from musica import Musica, acorde

m = Musica("Abertura 7: Corre", bpm=120, compassos=32, tom="d menor", sala="aberto", loop=True, volume_lufs=-18, semente=57,
           tags="abertura, cutscene, sombria, corrida, rápida")
cellos = m.trilha("violoncelos", "violoncelos", volume=-3, pan=.15, sala=.15, articulacao="curta")
baixo = m.trilha("contrabaixo", "contrabaixo", volume=-5, sala=.2)
tambor = m.trilha("tambor_gigante", "tambor_gigante", camada="tambores", volume=1, sala=.25)
tronco = m.trilha("tronco", "tronco", camada="tambores", volume=4, pan=-.3, sala=.15)
trompas = m.trilha("trompas", "trompa", camada="tema", volume=-2, pan=-.2, sala=.4)
violas = m.trilha("violas", "violas", camada="tema", volume=-6, pan=.3, sala=.4)


def galope(c, vezes, forca):
    """O passo seco da luta. A corrida usa o mesmo, por isso uma entra na outra sem susto."""
    for i in range(vezes):
        raiz = ["d2", "d2", "eb2", "d2"][i % 4]
        cellos.toca(c + i, f"{raiz}:.5! d3 {raiz} {raiz} {raiz}! d3 {raiz} a2 |", forca)


# Blocos de 8: passo, tema na trompa, respiro, tema com violas.
galope(1, 32, .75)
TEMA = "d3:4~ | a3:4 | bb3:4~ | bb3:2~ a3:2 | f3:4~ | g3:2~ e3:2 | d3:4~ | d3:4 |"
for k in range(4):
    c = 1 + 8 * k
    baixo.toca(c, "d2:4 | d2:4 | eb2:4 | d2:4 | d2:4 | d2:4 | eb2:4 | d2:4 |", .7)
    tambor.bate(c, "baqueta", "X..xX...X..xX.x." if k != 2 else "X.......x.......", .25, .75, vezes=8)
    if k != 2:
        tronco.bate(c, "grave", "..x...x...x...xx", .25, .65, vezes=8)
trompas.toca(9, TEMA, .75)
violas.toca(17, "a3:4~ | a3:4 | bb3:4~ | a3:4 | f3:4~ | f3:4 | g3:4~ | a3:4 |", .55)
trompas.toca(25, TEMA, .8)
violas.toca(25, TEMA, .7, oitava=1)
