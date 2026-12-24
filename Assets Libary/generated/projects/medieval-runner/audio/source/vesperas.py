"""Vésperas: canto da igreja no alto do morro. Coro sem palavras, órgão e sino."""
from musica import Musica
from musica.medieval import acompanhar, bordao

m = Musica("Vésperas", bpm=63, compassos=16, compasso="4/4", tom="d dorico", sala="catedral", volume_lufs=-19, semente=4)
CANTO = "d3:2~ f3:1~ g3 | a3:3 g3:1 | f3:1~ g3 a3:2~ | g3:4 | a3:2~ c4:1~ b3 | a3:3 g3:1 | f3:1~ e3 d3:1~ c3 | d3:4 |"
QUINTA = "a3:2~ c4:1~ d4 | e4:3 d4:1 | c4:1~ d4 e4:2~ | d4:4 | e4:2~ g4:1~ f4 | e4:3 d4:1 | c4:1~ b3 a3:1~ g3 | a3:4 |"
monges = m.trilha("monges", "coro_o", camada="base", volume=-5, pan=-.1, sala=.55)
monges.toca(1, CANTO, .6).toca(9, CANTO, .75)
# Na volta, a segunda voz canta em quintas paralelas, como nos cantos mais antigos.
m.trilha("quintas", "coro_a", camada="melodia", volume=-9, pan=.15, sala=.6).toca(9, QUINTA, .6)
bordao(m.trilha("orgao", "orgao_renascenca", camada="base", volume=-17, sala=.5), "d3 a3", inicio=9, forca=.5)
bordao(m.trilha("violoncelos", "violoncelos", camada="base", volume=-17, sala=.5), "d2 a2", forca=.45)
m.trilha("sinos", "sinos", camada="base", volume=-17, pan=.4, sala=.7).toca(1, "d4:4", .5).toca(9, "d4:4", .5)
