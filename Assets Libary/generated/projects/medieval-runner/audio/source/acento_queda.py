"""Um golpe, e as cordas descem até não sobrar nada em 4 s.

Trilha da abertura. A 60 batidas por minuto, 1 tempo é 1 segundo: cada acento cai no segundo marcado em T.
TEMA e DRAGAO são os mesmos em todas as cenas.
"""
from musica import Musica

m = Musica("Acento: Queda para o Silêncio", bpm=60, compassos=4, compasso="1/4", tom="d menor", sala="salao", loop=False, volume_lufs=-19,
           semente=83, tags="abertura, cutscene, acento, queda, silêncio")
TEMA = "d3:2~ a3:2 d4:3~ e4:1 f4:2~ e4:1 d4:1 a3:4 bb3:2~ d4:2 c4:2~ a3:2 g3:1~ a3:1 bb3:1 c4:1 d4:4"
MAIOR = "d3:2~ a3:2 d4:3~ e4:1 f#4:2~ e4:1 d4:1 a3:4 b3:2~ d4:2 c#4:2~ a3:2 b3:1~ c#4:1 d4:1 e4:1 d4:4"
DRAGAO = "d2:3~ eb2:1 ab2:3~ g2:1 eb2:2~ d2:2"
gigante = m.trilha("tambor_gigante", "tambor_gigante", volume=1, sala=.4)
cellos = m.trilha("violoncelos", "violoncelos", volume=-3, pan=.2, sala=.35)
violas = m.trilha("violas", "violas", volume=-6, pan=-.3, sala=.35)
gigante.golpe(0, "macete", .8)
cellos.em(0, "a3:.6~ ab3:.6~ g3:.7~ eb3:.8~ d3:1.3", .75)
violas.em(0, "[d4 f4]:.6~ [d4 f4]:.6~ [c4 eb4]:.7~ [bb3 db4]:.8~ [a3 d4]:1.3", .65)
for t in (cellos, violas):
    t.dinamica((0, 0), (1.5, -6), (4, -50))
