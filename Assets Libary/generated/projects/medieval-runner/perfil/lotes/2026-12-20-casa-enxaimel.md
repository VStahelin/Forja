# Lote 2026-12-20 · Casa enxaimel da Vila do Portão

Pedido do Vitor: modelo 3D da casa enxaimel da imagem de referência, na direção v3 (low poly angular PS1, texturas pixeladas nearest, 16 texels/m nas paredes, sem linhas pretas).

| Campo | Valor |
|---|---|
| ID na Forja | `env_vila_casa_enxaimel_01` (novo) |
| GLB | `3d/assets/engine/SM_Env_Vila_CasaEnxaimel_01.glb` |
| Receitas | `3d/scripts/env_vila_casa_enxaimel_01/` (modelo, UV, textura, exports) |
| Medidas | pegada 5 × 6 m no térreo, balanço frontal de 0,45 m, empena com mais 0,15 m, cumeeira a 9 m |
| Densidade | 16 texels/m em tudo (UV escala 1) |
| Atlas | `texture.png` 512² (madeira, pedra, ferro, vidro), `texture_plaster.png` 512×256, `texture_roof.png` 512×256 |
| Custo | 415 peças, 4.972 triângulos, 3 materiais |
| Renders | `3d/renders/env_vila_casa_enxaimel_01/` (frente, iso, fundos, lateral) |

## Gate

- Geometria da Forja: PASS (0 erros, sem faces coplanares).
- `node tools/arte/gate.mjs muro`: BLOQUEADO em GE-01 (4.972 tri, teto 600) e GR-01 (pegada 6,48 × 7,49 m fora da grade de 2 m).
- `node tools/arte/gate.mjs prop`: BLOQUEADO só em GE-01 (teto 800).
- O perfil não tem categoria para um prédio inteiro. Decisão pendente do Vitor: criar um tipo `casa`/`predio` com teto próprio, ou reduzir a casa para caber num teto existente.
- Revisão visual V1–V6 ainda não registrada. Falta a captura na câmera do jogo (não mexemos em `godot/`).

Estado: **pendente de revisão do Vitor**.
