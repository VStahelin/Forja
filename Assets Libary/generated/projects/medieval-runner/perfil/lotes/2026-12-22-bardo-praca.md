# Lote 2026-12-22 · Apresentação do bardo na praça

Pedido do Vitor: um bardo cantando e balançando com um banjo na graminha da bifurcação, notas musicais saindo da cabeça dele e gente sentada nos bancos assistindo.

| Asset | Nome na engine | Triângulos | Estado |
| :--- | :--- | ---: | :--- |
| `prop_praca_banjo_01` | SM_Prop_Praca_Banjo_01 | 860 | Na cena |
| `char_praca_bardo_01` | SK_Char_Praca_Bardo_01 | 3.564 | Na cena |
| `char_praca_mulher_sentada_01` | SK_Char_Praca_MulherSentada_01 | 2.124 | Na cena |
| `char_praca_moca_sentada_01` | SK_Char_Praca_MocaSentada_01 | 2.124 | Na cena |
| `char_praca_homem_sentado_01` | SK_Char_Praca_HomemSentado_01 | 1.692 | Na cena |
| `char_praca_anao_sentado_01` | SK_Char_Praca_AnaoSentado_01 | 2.664 | Na cena |
| `2d/source/fx/fx_nota_musical_01` | T_FX_NotaMusical_01 | – | Na cena |

- Receitas: `3d/mr_lib/bardo_praca.py` (modelos) e `3d/mr_lib/bardo_praca_anima.py` (ciclos Sing_Banjo, Sit_Watch e Sit_Clap). As pessoas derivam de `herois2` e `aldeoes2`: o que não serve sentado é descartado e a saia é refeita sobre o colo.
- No jogo: `godot/scenes/apresentacao_bardo.tscn` e `godot/scripts/pessoa_apresentacao.gd`. O banjo é filho do nó Body do bardo; a posição e o giro são os de `BANJO_POS` e `BANJO_GIRO` da receita de animação.
- As chaves dos ciclos usam um número primo de divisões, para não coincidirem com as amostras do exportador (ACCESSOR_ANIMATION_INPUT_NON_INCREASING no validador de GLB).
- Gate do jogo com o tipo `prop`: técnica OK nas seis peças, com avisos de triângulos e pivô. O tipo `heroi` não se aplica, porque exige o ciclo Idle.
- Aguardando revisão visual do Vitor.
