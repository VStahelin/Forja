"""O tema heroico na corrida até o portão. Repete sem emenda, e as camadas entram e saem.

Trilha da abertura. A 60 batidas por minuto, 1 tempo é 1 segundo: cada acento cai no segundo marcado em T.
TEMA e DRAGAO são os mesmos em todas as cenas.
"""
from musica import Musica

m = Musica("Abertura: A Corrida", bpm=60, compassos=64, compasso="1/4", tom="d menor", sala="aberto", loop=True, volume_lufs=-16,
           semente=77, tags="abertura, cutscene, corrida, heroica, rápida")
TEMA = "d3:2~ a3:2 d4:3~ e4:1 f4:2~ e4:1 d4:1 a3:4 bb3:2~ d4:2 c4:2~ a3:2 g3:1~ a3:1 bb3:1 c4:1 d4:4"
MAIOR = "d3:2~ a3:2 d4:3~ e4:1 f#4:2~ e4:1 d4:1 a3:4 b3:2~ d4:2 c#4:2~ a3:2 b3:1~ c#4:1 d4:1 e4:1 d4:4"
DRAGAO = "d2:3~ eb2:1 ab2:3~ g2:1 eb2:2~ d2:2"
passo = m.trilha("violoncelos_curtos", "violoncelos", camada="base", volume=-3, pan=.15, sala=.15, articulacao="curta")
baixo = m.trilha("contrabaixo", "contrabaixo", camada="base", volume=-5, sala=.25)
tambor = m.trilha("tambor_gigante", "tambor_gigante", camada="percussao", volume=2, sala=.25)
tronco = m.trilha("tronco", "tronco", camada="percussao", volume=2, pan=-.3, sala=.15)
trompetes = m.trilha("trompetes", "trompete", camada="tema", volume=-1, pan=-.15, sala=.4)
violinos = m.trilha("violinos", "violinos", camada="cordas", volume=1, pan=-.3, sala=.4)
dragao = m.trilha("tuba", "tuba", camada="dragao", volume=-4, pan=.1, sala=.4)
RAIZES = ["d2", "d2", "bb2", "f2", "bb2", "f2", "g2", "a2"]
QUINTAS = {"d2": "a2", "bb2": "f3", "f2": "c3", "g2": "d3", "a2": "e3"}
# Quatro blocos de 16 s: tema na trompa; tema com violinos; o dragão no encalço; tudo.
for b in range(4):
    for i, r in enumerate(RAIZES if b != 2 else ["d2", "eb2"] * 4):
        s, q = 16 * b + 2 * i, QUINTAS.get(r, "bb2")
        passo.em(s, f"{r}:.25! {r} {q} {r} {r}! {r} {q} {q}", .75)
        baixo.em(s, f"{r}:2", .65, tom=0 if r in ("d2", "eb2", "f2") else -12)
        for k, f in ((0, .9), (.75, .5), (1, .8), (1.5, .5), (1.75, .6)):
            tambor.golpe(s + k, "baqueta", f if b != 2 else f * .8)
        for k in (.5, 1.25):
            tronco.golpe(s + k, "grave", .55)
trompetes.em(0, TEMA, .8, passo=.5)
trompetes.em(16, TEMA, .75, passo=.5)
violinos.em(16, "a4:4 f4:4 f4:4 a4:4 bb4:2~ d5:2 c5:2~ a4:2 bb4:4 a4:4", .6, passo=.5)
dragao.em(32, DRAGAO, .8).em(40, DRAGAO, .9, passo=.66, tom=1)
violinos.em(40, "d4:1 eb4 f4 g4 ab4 bb4 c5 c#5", .65)
trompetes.em(48, TEMA, .9, passo=.5)
violinos.em(48, TEMA, .7, passo=.5, tom=12)
