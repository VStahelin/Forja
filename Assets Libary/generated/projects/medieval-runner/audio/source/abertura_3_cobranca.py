"""O dragão cobra. Peso até 8 s, a hora de luz de 8 a 12 s, e a noite daí em diante.

Parte da trilha da abertura: todas em ré menor, a 60 ou 120 batidas, para passar de uma à outra em fusão.
"""
from musica import Musica, acorde

m = Musica("Abertura 3: A Noite da Cobrança", bpm=60, compassos=8, tom="d menor", sala="salao", loop=True, volume_lufs=-18, semente=53,
           tags="abertura, cutscene, sombria, dragão, queda")
baixo = m.trilha("contrabaixo", "contrabaixo", volume=-4, sala=.3)
metais = m.trilha("trombone", "trombone", camada="dragao", volume=-4, pan=-.15, sala=.45)
cellos = m.trilha("violoncelos", "violoncelos", camada="dragao", volume=-6, pan=.2, sala=.4)
tambor = m.trilha("tambor_gigante", "tambor_gigante", camada="dragao", volume=2, sala=.45)
luz = m.trilha("violinos", "violinos", camada="luz", volume=-7, pan=-.25, sala=.55)
harpa = m.trilha("harpa", "harpa", camada="luz", volume=-4, pan=.3, sala=.5)
gongo = m.trilha("gongo", "gongo", camada="noite", volume=-8, sala=.5)
noite = m.trilha("violas", "violas", camada="noite", volume=-12, pan=.3, sala=.5)
baixo.toca(1, "d2:4 | eb2:4 | f2:4 | d2:4~ | d2:4~ | d2:4 | bb1:4 | d2:4 |", .75)
# Cada queda desce um degrau: castelos, campos, sol.
metais.toca(1, "d3:2~ eb3:2 | bb2:2~ a2:2 |", .8)
cellos.toca(1, "d3:2~ eb3:2 | bb2:2~ a2:2 |", .8)
tambor.bate(1, "macete", "X...x...|X.x.X.xx", .5, .85)
luz.toca(3, "[f4 a4]:2~ [f4 c5]:2 |", .55)
harpa.toca(3, "f3:.5 c4 f4 a4 c5:2 |", .55)
gongo.bate(4, "normal", "X", 4, .6)
noite.toca(4, "[d3 a3]:4 | [d3 bb3]:4 | [d3 a3]:4 | [d3 f3]:4 | [d3 a3]:4 |", .5)
harpa.toca(6, "d4:2 a3:2 | r:4 | r:4 |", .4)
