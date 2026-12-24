"""Bench: canto lento de igreja. Exercita notas longas, organum, bordão e catedral."""
from musica import Musica
from musica.medieval import acompanhar, bordao

m = Musica("Bench: canto", bpm=66, compassos=8, compasso="4/4", tom="d dorico", sala="catedral", semente=5, volume_lufs=-18)
acompanhar(m.trilha("orgao", "orgao_renascenca", volume=-8, sala=.5), ["Dm", "Dm", "C", "Dm", "F", "C", "Am", "Dm"], "organum")
bordao(m.trilha("violoncelos", "violoncelos", volume=-14, sala=.4), "d2 a2")
m.trilha("flauta", "flauta_doce_contralto", camada="melodia", volume=-7, sala=.5).toca(
    1, "a4:3 g4:1 | f4:2 g4 | e4:3 g4:1 | a4:4 | c5:3 a4:1 | g4:2 e4 | e4:1.5~ f4:.5 g4:2 | d5:4 |")
m.trilha("sinos", "sinos", camada="melodia", volume=-18, sala=.6).toca(1, "d4:4", .5)
m.trilha("monges", "coro_o", camada="melodia", volume=-12, sala=.6).toca(1, "d3:4~ | d3 | c3 | d3 | f3 | e3 | c3 | d3 |", .6)
