# Música medieval

Leia antes [musica.md](musica.md). As peças abaixo saem de `musica.medieval` e poupam escrever ritmo e acompanhamento à mão. É som de trilha de jogo inspirado em danças e modos antigos, sem compromisso de reconstituição histórica.

```python
from musica import Musica
from musica.medieval import acompanhar, bordao, enfeitar, percussao, segunda_voz

m = Musica("Feira", bpm=170, compassos=16, compasso="6/8", tom="d dorico", sala="taverna")
acompanhar(m.trilha("alaude", "cordas_dedilhadas"), ["Dm", "C", "Dm", "Am"] * 4, "rasgueado")
percussao(m, "jiga")
flauta = m.trilha("flauta", "flauta_doce_soprano", camada="melodia")
flauta.toca(1, "d5:1 e5:.5 f5:1 e5:.5 | d5:1 c5:.5 a4:1.5 |", vezes=8)
enfeitar(flauta)
segunda_voz(flauta, m.trilha("rabeca", "violino_solo", camada="melodia", volume=-7), -2, inicio=9)
```

## Climas para começar

| Cena | Dança | Tom | Sala | Instrumentos |
| --- | --- | --- | --- | --- |
| Vila à noite | cantiga | dorico | aberto | harpa, flauta doce tenor, violas, sinos |
| Taverna | jiga | dorico | taverna | cordas dedilhadas, flauta soprano, violino solo, adufe, pandeiro |
| Mercado | branle | mixolidio | aberto | cravo, flauta contralto, saltério, adufe |
| Igreja | pavana | dorico | catedral | órgão renascença, violoncelos, flauta doce tenor, sinos |
| Castelo | pavana | menor | salao | cravo, violoncelos, trompa, tímpanos |
| Estrada | marcha | menor | salao | violoncelos, contrabaixo, adufe, darbuca, trompa |
| Chefe | marcha | frigio | salao | violoncelos, trombone, tímpanos, bumbo, violinos |
| Mistério | cantiga | frigio | catedral | saltério de arco, violoncelos, sinos, harpa |

O nome exato de cada instrumento sai de `npm run forge -- audio instrumentos`.

## Danças de `percussao(m, danca)`

| Dança | Compasso | Bpm | Clima |
| --- | --- | --- | --- |
| jiga | 6/8 | 150 a 185 | Festa rápida |
| saltarelo | 6/8 | 165 a 200 | Salto, feira |
| tordion | 6/8 | 120 a 150 | Alegre sem correr |
| estampida | 3/4 | 110 a 145 | Pé batido, rústica |
| cantiga | 3/4 | 70 a 100 | Balada, saudade |
| branle | 4/4 | 95 a 125 | Roda de aldeia |
| pavana | 4/4 | 55 a 75 | Corte, cerimônia |
| marcha | 4/4 | 90 a 150 | Estrada, batalha |

## Peças

- `acompanhar(trilha, acordes, estilo)`: um acorde por compasso. Estilos `harpa`, `dedilhado`, `rasgueado` e `organum` (só fundamental e quinta, som de canto antigo).
- `bordao(trilha, "d3 a3")`: nota presa por baixo, como gaita de foles.
- `segunda_voz(origem, destino, -2)`: copia a melodia em terças. `-3` é quarta e `-4` é quinta, que soam mais antigas.
- `enfeitar(trilha, .4)`: notinhas antes das notas longas.
- `PROGRESSOES["dorico"]`: caminhos de acordes que soam antigos. Também `menor`, `mixolidio` e `frigio`.

## O que dá o som antigo

Modo dórico ou mixolídio, quinta sem terça, bordão, poucas vozes, melodia que anda por vizinhos com um salto por frase. Evite acorde com sétima, bateria reta e mudança de acorde a cada tempo.

Exemplos prontos em `Assets Libary/generated/projects/medieval-runner/audio/source/`: praça, taverna, estrada e vésperas.
