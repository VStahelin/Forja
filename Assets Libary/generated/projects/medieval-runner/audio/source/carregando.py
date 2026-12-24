"""Carregando: ciclo curto de estrada para a tela de carregamento. Repete sem emenda, em ré, como o menu e a run."""
from musica import Musica
from musica.medieval import acompanhar

m = Musica("Carregando", bpm=104, compassos=8, compasso="4/4", tom="d dorico", sala="salao", volume_lufs=-19, semente=3,
           tags="carregamento, transicao, estrada, leve")
CAMINHO = ["Dm", "C", "Dm", "Am", "F", "C", "G", "Dm"]
acompanhar(m.trilha("alaude", "cordas_dedilhadas", camada="base", volume=-4, pan=-.2, sala=.25), CAMINHO, estilo="dedilhado", faixa=(50, 61), forca=.6)
baixo = m.trilha("violoncelos", "violoncelos", camada="base", volume=-11, pan=.15, sala=.4)
baixo.toca(1, "d2:4 | c2:4 | d2:4 | a2:4 | f2:4 | c2:4 | g2:4 | d2:4 |", .45)
harpa = m.trilha("harpa", "harpa", camada="melodia", volume=-3, pan=.25, sala=.4)
harpa.toca(1, "d5:1.5 e5:.5 f5:1 a4:1 | g4:1.5 a4:.5 c5:2 | d5:1.5 e5:.5 f5:1 g5:1 | e5:3 r:1 |"
              "a5:1.5 g5:.5 f5:1 c5:1 | e5:1.5 d5:.5 c5:2 | b4:1 d5:1 g4:1 b4:1 | d5:3 r:1 |", .6)
m.trilha("adufe", "adufe", camada="base", volume=-11, pan=.1, sala=.3).bate(1, "grave", "x.....o.", .5, .55, vezes=8).bate(1, "abafado", "..o...oo", .5, .45, vezes=8)
