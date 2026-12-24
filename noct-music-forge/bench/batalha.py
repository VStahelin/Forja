"""Bench: marcha de batalha. Exercita cordas picadas, metais, tambores e o limitador."""
from musica import Musica
from musica.medieval import acompanhar, percussao

m = Musica("Bench: batalha", bpm=140, compassos=8, compasso="4/4", tom="d menor", semente=5)
H = ["Dm", "Dm", "Bb", "C", "Dm", "Gm", "C", "Am"]
acompanhar(m.trilha("violoncelos", "violoncelos", camada="estrada", volume=-6, articulacao="curta"), H, "dedilhado", faixa=(41, 52), forca=.8)
percussao(m, "marcha", camada="horda", volume=-5)
m.trilha("bumbo", "bumbo", camada="horda", volume=-5, sala=.3).bate(1, "normal", "X.......X..x....", vezes=8)
m.trilha("trompa", "trompa", camada="batalha", volume=-3, sala=.4).toca(
    1, "d3:3 a3:1 | g3:1.5~ f3:.5 e3:1 f3 | d3:3 f3:1 | e3:2 c3 | d3:3 a3:1 | bb3:1.5~ a3:.5 g3:1 a3 | g3:2 e3 | a3:4 |", .9)
