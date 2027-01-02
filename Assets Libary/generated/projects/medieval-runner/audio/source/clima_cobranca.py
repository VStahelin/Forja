"""O dragão leva tudo. Pesado, sem parar, cada compasso mais fundo.

Trecho em laço da trilha por gatilhos da abertura: 16 s, ré menor, encaixa com os outros clima_*.
"""
from musica import Musica

m = Musica("Clima: Cobrança", bpm=120, compassos=8, tom="d menor", sala="aberto", loop=True, volume_lufs=-16,
           semente=106, tags="abertura, gatilho, clima, dragão, perda")
fuga = m.trilha("violoncelos_curtos", "violoncelos", camada="base", volume=-3, pan=0.15, sala=0.2, articulacao="curta")
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-4, sala=0.3)
dragao = m.trilha("tuba", "tuba", camada="tema", volume=-3, pan=0.1, sala=0.4)
metais = m.trilha("trombone", "trombone", camada="tema", volume=-4, pan=-0.15, sala=0.4)
perda = m.trilha("violinos", "violinos", camada="perda", volume=-3, pan=-0.3, sala=0.45)
gigante = m.trilha("tambor_gigante", "tambor_gigante", camada="percussao", volume=1, sala=0.35)

for c, (r, q) in enumerate((("d2", "ab2"), ("d2", "ab2"), ("eb2", "a2"), ("eb2", "a2"), ("f2", "b2"), ("f2", "b2"), ("eb2", "a2"), ("d2", "ab2"))):
    fuga.toca(1 + c, f"{r}:.5! {r} {q} {r} {r}! {r} {q} {q} |", .7)
baixo.toca(1, "d2:4 | c2:4 | bb1:4 | ab1:4 | g1:4 | ab1:4 | bb1:4 | a1:4 |", .75)
for voz, oitava in ((dragao, 0), (metais, 1)):
    voz.toca(1, "d2:3~ eb2:1 | ab2:3~ g2:1 | eb2:3~ d2:1 | a2:3~ ab2:1 | f2:3~ g2:1 | b2:3~ bb2:1 | eb2:2~ f2:2 | d2:4 |", .75, oitava=oitava)
perda.toca(1, "r:4 | ab4:1~ g4:3 | r:4 | bb4:1~ a4:3 | r:4 | c5:1~ b4:3 | bb4:2~ a4:2 | ab4:2~ g4:2 |", .65)
gigante.bate(1, "macete", "X.....xx", .5, .8, vezes=8)
