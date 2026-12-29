---
name: forja-video
description: Edita vídeo por código com Remotion e FFmpeg, a partir de um arquivo de edição. Faz cortes, zoom, transições, legenda palavra por palavra, textos na tela, mistura de som e conferência de defeitos. Use para trailer, teaser, vídeo curto ou para revisar um vídeo pronto.
---

# Forja de vídeo

Rode na raiz da Forja. O [README](../../../forja-video/README.md) tem o formato completo do arquivo de edição.

1. **Roteiro antes de gravar.** Escreva fala, imagem e duração de cada trecho e confirme com o Vitor.
2. **Grave as cenas** no jogo. Não gere vídeo por IA sem o pedido dele.
3. **Olhe cada cena bruta** com `npm run video -- folha <video> <folha.jpg> --passo 0.25` e anote onde começa a ação e onde cai cada impacto.
4. **Escreva `edicao.mjs`** com planos, vozes, sons, textos e efeitos. Tudo em segundos.
5. **Teste barato.** `quadro` mostra instantes soltos e `montar --rascunho` sai em 960x540. Só os planos que mudaram são refeitos.
6. **Confira** o vídeo inteiro com `conferir --edicao` e com folhas de 0,25 s ou menos. Abra as folhas e olhe: o aviso de piscada marca também golpes e faíscas, e não vê pé atravessando o chão.
7. **Monte em 1080p** e entregue. Diga que os volumes foram medidos, porque você não ouve.

## Ritmo

- O corte cai na palavra ou no impacto. Ache o instante com `falas` e com a folha, não no olho.
- Piada: pausa antes, corte seco na resposta. O corte vem de 0,1 a 0,2 s antes da fala que responde.
- Efeito forte só em impacto ou virada. Chicote, zoom e giro perdem a graça se aparecem em todo corte.
- Movimento de `camera` lento em plano parado. Em partida com HUD, quase nada, para o HUD não sair da tela.
- Toda transição e todo carimbo pedem um som no mesmo instante.
