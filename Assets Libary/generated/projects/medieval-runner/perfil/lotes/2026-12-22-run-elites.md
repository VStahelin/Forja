# Peças das elites da run (22/12/2026)

Receita `mr_lib/run_elites.py` na Forja, GLB em `godot/assets/run`. Triângulos: armadura do javali 570, fronte do javali 90, estandarte 486, máscara do piche 348, marreta 180, totem 404.

- Menos o totem, a peça é modelada nas coordenadas do corpo do inimigo e entra como filha da junta com escala 16 (`godot/scripts/run/elite_peca.gd`). Por isso o gate avisa que o pivô está fora do centro.
- A marreta engloba a clava do brutamonte, então nada precisa ser escondido.
- O javali tem duas peças, porque a cabeça mexe separada do corpo.
- O totem é centrado na origem; `totem.gd` o usa em escala 2,2.
- `ver.gd` fotografa os modelos e `pista.gd` fotografa as cinco elites na run (fotos em `user://`).

Gate `prop`: técnica OK nas seis. Revisão visual pendente do Vitor.
