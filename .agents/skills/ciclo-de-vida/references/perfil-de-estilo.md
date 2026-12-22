# Formato do perfil de estilo

Um perfil é o que um jogo entrega para a Forja. Fica em `Assets Libary/generated/projects/<jogo>/perfil/`.

```text
perfil/
  perfil.md          # o que a IA lê: identidade, regras V, padrões D, prompt-âncora, destino
  regras.json        # o que o script lê: tipos, paleta e regras S com números
  conjunto-ouro.md   # assets aprovados que servem de régua visual
  estados.md         # inventário com o estado de cada asset
  lotes/             # pedidos com vários assets
```

## perfil.md

Seções obrigatórias, nesta ordem. Curto: a IA lê isso em todo asset.

1. **Fonte e versão.** Caminho do guia de estilo do jogo e a data. Quando o guia mudar, o perfil sobe de versão.
2. **Em uma frase.** A identidade visual.
3. **Prompt-âncora.** O trecho que vai em todo prompt de imagem e em toda descrição para o gerador.
4. **Conceito.** `externo` (o Vitor gera a imagem fora, ex.: Higgsfield ou Nano Banana) ou `nenhum`. Com `externo`, inclua o molde do prompt de conceito.
5. **Gerador.** Qual forja (2D, 3D ou ambas) e o modo (ex.: livre, não voxel).
6. **Regras V.** Lista numerada `V-01`, `V-02`… Cada regra é algo que dá para ver num render e responder sim ou não.
7. **Regras VX.** Lições das reprovações do Vitor, com data. Começa vazia.
8. **Padrões D.** `D1`… O que vale quando o pedido não diz: escala, tamanhos, orçamento, material, pivô, nome, tema.
9. **Vistas de revisão.** Quais renders a etapa 6 usa.
10. **Destino na engine.** Pasta, formato, nomes e cena de teste.

## regras.json

```json
{
  "projeto": "<jogo>",
  "versao": "1",
  "tipos": {
    "<tipo>": { "triangulos": [min, max], "altura_m": [min, max], "grade_m": 2, "pivo": "centro|canto", "formatos": ["glb"], "textura_livre": false }
  },
  "paleta": [ { "hex": "#rrggbb", "papel": "para que serve", "assumido": false } ],
  "regras": [ { "id": "GE-01", "checa": "triangulos", "so_tipos": [], "exceto_tipos": [] } ]
}
```

- `tipos`: o que a ficha pode escolher. Todos os campos são opcionais; o que faltar, o script não checa.
- `paleta`: as cores do jogo. `assumido: true` marca cor que não veio do guia e precisa de confirmação.
- `regras`: cada uma tem um `id` estável (é o que vai no relatório e no loop), o nome da checagem e os números. `so_tipos` e `exceto_tipos` limitam onde ela vale.

## Checagens do validador

| `checa` | Lê | Parâmetros | Falha quando |
| :--- | :--- | :--- | :--- |
| `formato` | todos | `permitidos` (ou `tipos.<t>.formatos`) | extensão fora da lista |
| `nome` | todos | `regex`, `exemplo` | nome do arquivo não casa |
| `triangulos` | glb | `tipos.<t>.triangulos` | fora da faixa |
| `altura` | glb | `tipos.<t>.altura_m` | altura fora da faixa |
| `grade` | glb | `tipos.<t>.grade_m`, `tolerancia_m` | pegada não fecha em múltiplos da grade (lados até meia grade ficam livres) |
| `pivo_base` | glb | `tolerancia_m` | base fora de y = 0 |
| `pivo_centro` | glb | `tolerancia_frac`, `tolerancia_m`, `tipos.<t>.pivo` | pivô fora do centro (ou do canto, se `pivo: canto`) |
| `roughness` | glb | `min` | material não emissivo mais brilhante que o mínimo |
| `metallic` | glb | `max` | material metálico demais |
| `emissivo_so_em` | glb | `nomes` | material emissivo com nome fora da lista |
| `sem_normal_map` | glb | — | algum material usa normal map |
| `tamanho_textura` | png, glb | `max`, `potencia_de_2` | textura maior ou fora de potência de 2 |
| `paleta` | png, glb | `tolerancia` (0 a 441), `fracao_min` | parte das cores longe da paleta abaixo do mínimo |
| `fracao_escura` | png | `luminancia_max` (0 a 1), `min` | imagem clara demais (para capturas de cena) |

Limites conhecidos: cor por vértice não é lida, JPG e WebP não são lidos (vão só para a etapa 6), e a medida de malha com skin usa a pose de bind da primeira junta.

## Criar o perfil de um jogo novo

1. Leia o guia de estilo do jogo uma vez.
2. Copie o perfil do Penumbra como molde e troque os valores. Não copie regras que o guia do jogo não sustenta.
3. Tudo que você deduziu e o guia não disse vai marcado como **assumido**.
4. Rode o validador num arquivo qualquer do jogo para ver se o JSON abre.
5. Mostre ao Vitor e anote no `docs/ciclo-de-vida/diario.md`.
