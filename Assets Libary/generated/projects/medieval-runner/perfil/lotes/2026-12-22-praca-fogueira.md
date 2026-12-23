# Lote 2026-12-22 · Roda da fogueira na praça

Pedido do Vitor: fogueira de chão no meio da graminha, bancos em círculo (uns vazios, outros com gente), o bardo cantando e o herói sentado de costas para a câmera. Os postes altos novos viraram postes baixos.

| Asset | Nome na engine | Estado |
| :--- | :--- | :--- |
| `prop_praca_fogueira_01` | SM_Prop_Praca_Fogueira_01 | Na cena |
| `prop_praca_toco_01` | SM_Prop_Praca_Toco_01 | Na cena |
| `prop_praca_poste_baixo_01` | SM_Prop_Praca_PosteBaixo_01 | Na cena |

- Receita: `3d/mr_lib/praca_fogueira.py`. Chama, fagulhas e luz ficam em `godot/scenes/fogueira.tscn` e `godot/scenes/poste_baixo.tscn`; `godot/scripts/lenha_acesa.gd` acende o material `fire`.
- O herói sentado usa o ciclo Sit_Watch da plateia, copiado para as juntas dele em `heroi_vitrine.gd` (campo `sentado`). Vale para as cinco classes.
- Gate `prop`: técnica OK nas três. Revisão visual do Vitor pendente.
