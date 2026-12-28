"""A luta curta com o goblin e o ogro. Seca e rápida.

Parte da trilha da abertura: todas em ré menor, a 60 ou 120 batidas, para passar de uma à outra em fusão.
"""
from musica import Musica, acorde

m = Musica("Abertura 6: A Emboscada", bpm=120, compassos=8, tom="d menor", sala="aberto", loop=True, volume_lufs=-18, semente=56,
           tags="abertura, cutscene, sombria, luta, rápida")
cellos = m.trilha("violoncelos", "violoncelos", volume=-3, pan=.15, sala=.15, articulacao="curta")
baixo = m.trilha("contrabaixo", "contrabaixo", volume=-4, sala=.15, articulacao="curta")
tambor = m.trilha("tambor_gigante", "tambor_gigante", camada="tambores", volume=2, sala=.25)
tronco = m.trilha("tronco", "tronco", camada="tambores", volume=6, pan=-.3, sala=.15)
metais = m.trilha("trombone", "trombone_marcado", camada="metais", volume=-5, pan=-.15, sala=.3)


def galope(c, vezes, forca):
    """O passo seco da luta. A corrida usa o mesmo, por isso uma entra na outra sem susto."""
    for i in range(vezes):
        raiz = ["d2", "d2", "eb2", "d2"][i % 4]
        cellos.toca(c + i, f"{raiz}:.5! d3 {raiz} {raiz} {raiz}! d3 {raiz} a2 |", forca)


galope(1, 8, .8)
baixo.toca(1, "d2:1! r:1 d2:1 r:1 | d2:1! r:1 d2:1 r:1 | eb2:1! r:1 eb2:1 r:1 | d2:1! r:1 d2:1 a1:1 |", .8, vezes=2)
tambor.bate(1, "baqueta", "X..xX...X..xX.x.", .25, .85, vezes=8)
tronco.bate(1, "grave", "..x...x...x...xx", .25, .7, vezes=8)
metais.toca(3, "eb3:1! r:3 | d3:1! r:3 | r:4 | r:4 | eb3:1! r:1 eb3:1 r:1 | d3:1! r:3 |", .8)
