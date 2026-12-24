"""Vésperas: fundo da igreja no alto do morro. Órgão, cordas graves, flautas e sino."""
from musica import Musica
from musica.medieval import bordao

m = Musica("Vésperas", bpm=63, compassos=16, compasso="4/4", tom="d dorico", sala="catedral", volume_lufs=-19, semente=4,
           tags="igreja, calma, solene, fundo")
CANTO = "d3:2~ f3:1~ g3 | a3:3 g3:1 | f3:1~ g3 a3:2~ | g3:4 | a3:2~ c4:1~ b3 | a3:3 g3:1 | f3:1~ e3 d3:1~ c3 | d3:4 |"
QUINTA = "a3:2~ c4:1~ d4 | e4:3 d4:1 | c4:1~ d4 e4:2~ | d4:4 | e4:2~ g4:1~ f4 | e4:3 d4:1 | c4:1~ b3 a3:1~ g3 | a3:4 |"
orgao = m.trilha("orgao", "orgao_renascenca", camada="base", volume=-5, sala=.5)
orgao.toca(1, CANTO, .6, oitava=1).toca(9, CANTO, .7, oitava=1)
cellos = m.trilha("violoncelos", "violoncelos", camada="base", volume=-8, pan=.2, sala=.5)
cellos.toca(1, CANTO, .5).toca(9, CANTO, .6)
bordao(m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-13, sala=.45), "d2", forca=.45)
# Na volta, a flauta canta em quintas paralelas, como nos cantos mais antigos.
m.trilha("flauta", "flauta_doce_tenor", camada="melodia", volume=-6, pan=-.2, sala=.55).toca(9, QUINTA, .6, oitava=1)
m.trilha("sinos", "sinos", camada="base", volume=-15, pan=.4, sala=.7).toca(1, "d4:4", .5).toca(9, "d4:4", .5)
