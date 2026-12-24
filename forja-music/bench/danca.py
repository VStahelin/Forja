"""Bench: dança de taverna curta. Exercita percussão, dedilhado, flauta com enfeite e segunda voz."""
from musica import Musica
from musica.medieval import acompanhar, enfeitar, percussao, segunda_voz

m = Musica("Bench: dança", bpm=170, compassos=8, compasso="6/8", tom="d dorico", sala="taverna", semente=5)
acompanhar(m.trilha("alaude", "cordas_dedilhadas", volume=-9, pan=-.3), ["Dm", "C", "Dm", "Am", "F", "C", "G", "Dm"], "rasgueado")
flauta = m.trilha("flauta", "flauta_doce_soprano", camada="melodia", volume=-6)
flauta.toca(1, "d5:1 e5:.5 f5:1 a5:.5 | g5:1 e5:.5 c5:1.5 | d5:1 f5:.5 a5:1 d6:.5 | c6:1 b5:.5 a5:1.5 |"
               "a5:1 c6:.5 a5:1 f5:.5 | g5:1 e5:.5 c5:1.5 | b5:1 g5:.5 e5:1 f5:.5 | d5:3 |")
segunda_voz(flauta, m.trilha("rabeca", "violino_solo", camada="melodia", volume=-9, pan=.2), -2)
enfeitar(flauta, .5)
percussao(m, "jiga")
