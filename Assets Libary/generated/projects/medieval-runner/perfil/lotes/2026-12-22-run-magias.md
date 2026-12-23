# Magias, alma, posto de arqueiro e efeitos 3D da run (22/12/2026)

Receita `mr_lib/run_magias.py` na Forja, GLB em `godot/assets/run`. Triângulos: caveira do cultista 222, orbe do xamã 210, alma 20, estilhaço 32, cristal de gelo 42, raio 150, poeira 240, posto de arqueiro 1.080.

- Caveira e orbe: centrados, frente +Z, rastro em -Z.
- Posto: montado por cima do muro, que chega a 3,7 m. Usar em x = ±6,35, y = 0,2, girado para a pista; arqueiro em (0; 3,83; -0,2).
- `godot/scripts/run/efeitos_3d.gd` solta os pedaços junto da imagem 2D do RunVfx, com teto de 48 ao mesmo tempo. Não dá dano nem colide.
- `ver.gd` fotografa os modelos e `pista.gd` testa na run (fotos em `user://`).

Gate `prop`: técnica OK nas oito. Revisão visual pendente do Vitor.
