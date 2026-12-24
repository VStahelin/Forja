# Usar o ElevenLabs pelo conector

Bom para voz de personagem, efeito sonoro e ambiente. Precisa do conector ligado ([README](../README.md#conectar-o-suno-e-o-elevenlabs)). Confira os parâmetros na descrição de cada ferramenta, porque mudam.

## Regras de gasto

- **`account_get_usage`** primeiro. `estimate_only: true` mostra o custo.
- **Nunca repita uma geração para tentar de novo**: cobra outra vez. Consulte `creative_get_flow_run_status`.
- Use `generations_count: 1`. No grátis, uma geração por vez: "busy" não cobra, espere e siga.
- Os links vencem em cerca de um dia. Baixe logo.
- No grátis, é rascunho: não pode ser vendido, nem assinando depois.

## Efeito sonoro

`creative_generate_in_flow` com `node_type: sfx`. Um som por geração. Descreva material, ação e distância, e termine com o que evita música:

> Heavy axe chopping into a thick wooden shield, wood cracking, close, dry, game sound effect, no music

Duração e loop entram nos parâmetros do nó. Para batida física, procure antes uma gravação CC0: costuma convencer mais. Depois faça as repetições com `audio editar ... --variacoes 4` em vez de gastar crédito em cada uma.

## Voz de personagem

1. Faça a [ficha de direção](direcao-de-voz.md) e use o texto que `audio direcao` imprime.
2. `creative_list_voices` para usar uma pronta, ou `creative_design_voice` com a descrição e uma fala de exemplo, e `creative_save_designed_voice` na escolhida.
3. `creative_generate_speech` com o `voice_id`. O modelo v4 aceita marcas como `[whispers]` e `[shouting]`.
4. Mostre uma fala antes de gerar todas.
5. Guarde voz, modelo, ajustes, texto exato e a ficha. Sem isso, não dá para repetir a mesma voz depois.

Voz nova soa limpa, de estúdio. Trate no barramento do jogo.

## Guardar

```json
{"origem": "elevenlabs", "tipo": "voz", "modelo": "eleven_v4", "voz": "<nome e voice_id>",
 "ajustes": {"stability": 0.5}, "pedido": "[shouting] Segurem a linha!", "plano": "grátis", "pode_vender": false}
```

Acrescente `"titulo"` e `"tags": ["guerreiro", "grito"]`: são o nome e os filtros da biblioteca no painel. Para efeito, use `"tipo": "efeito"`, sem `voz` e `ajustes`.

```powershell
npm run forge -- audio registrar meu-jogo guerreiro_grito_01 baixado.mp3 receita.json
```
