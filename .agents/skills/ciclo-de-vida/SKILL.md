---
name: ciclo-de-vida
description: Leva um pedido de asset de qualquer jogo da Forja do pedido até a aprovação do Vitor, validando contra o perfil de estilo daquele jogo (regras S por script, regras V pelo olho da IA, loop de até 5 correções). Use sempre que alguém pedir para criar, refazer ou revisar um asset para um jogo que tenha perfil em generated/projects/<jogo>/perfil/, ou para criar o perfil de um jogo novo.
---

# Ciclo de vida de um asset

A Forja é a mesma para todos os jogos. O que muda é o **perfil de estilo** do jogo. Esta skill nunca guarda regra de estilo: ela só lê o perfil e aplica. Visão geral e fluxograma: [docs/ciclo-de-vida/README.md](../../../docs/ciclo-de-vida/README.md).

## Antes de começar

1. Descubra o jogo pelo pedido ou pela conversa. Se houver dúvida, pergunte.
2. Abra `Assets Libary/generated/projects/<jogo>/perfil/`. Leia **só** `perfil.md` e `regras.json`. Não abra o guia de estilo inteiro do jogo: o perfil já é o resumo dele.
3. Sem pasta `perfil/`: o ciclo não começa. Crie o perfil seguindo [references/perfil-de-estilo.md](references/perfil-de-estilo.md) a partir do guia do jogo e mostre ao Vitor antes de gerar qualquer asset.
4. Confira `perfil/estados.md` para não refazer uma peça que já existe.

## As etapas

| # | Etapa | O que fazer | Sai |
| :- | :--- | :--- | :--- |
| 1 | Pedido | Aceite texto livre. Vários assets viram um lote em `perfil/lotes/AAAA-MM-DD-<nome>.md`. | lista de assets |
| 2 | Ficha | Preencha [references/ficha.md](references/ficha.md). Escolha um `tipo` que exista em `regras.json → tipos`. O que faltar vem dos padrões **D** do `perfil.md`; liste tudo o que foi assumido. | ficha |
| 3 | Conceito | Só se o perfil tiver `conceito: externo`. Escreva 2 variações de prompt com o prompt-âncora do perfil. O Vitor gera a imagem e salva em `<jogo>/3d/references/`. Cheque a imagem contra as regras **V** antes de modelar. Estado: **Conceito**. | imagem aprovada |
| 4 | Geração | Siga o `AGENTS.md` do gerador (2D ou 3D) e o `AGENTS.md` do projeto. Reaproveite o código compartilhado do projeto. | arquivo |
| 5 | Script | `npm run validar -- <jogo> <arquivo> --tipo <tipo>` na raiz da Forja. | IDs que falharam |
| 6 | Visual | Renders pequenos nas vistas do perfil. Compare com a ficha, as regras **V** e **VX**, e no máximo 3 itens do `conjunto-ouro.md` do mesmo tipo. | IDs que falharam |
| 7 | Loop | Corrija usando só os IDs e números das falhas e volte à etapa 4. Máximo de **5 tentativas**. Na 5ª sem convergir, pare e pergunte ao Vitor com o relatório. | — |
| 8 | Engine | Exporte no destino, formato e nome do perfil. Coloque na cena de teste do perfil. Estado: **Na cena**. | asset na engine |
| 9 | Revisão | Entregue ao Vitor o relatório ([references/relatorio.md](references/relatorio.md)), os renders e o que foi assumido. | aprovado ou comentário |
| 10 | Aprendizado | Aprovado: estado **Testado** e entra no `conjunto-ouro.md`. Reprovação que vale para tudo: nova linha `VX-NN` no `perfil.md`, com data. Reprovação pontual: volta para a ficha. | perfil melhor |

Atualize a linha do asset em `perfil/estados.md` a cada mudança de estado, na hora, não no final.

## Validação por script (regras S)

```powershell
npm run validar -- penumbra "Assets Libary/generated/projects/penumbra/3d/assets/engine/SK_Hero_Acolyte_01.glb" --tipo personagem
npm run validar -- penumbra caminho/da/cena.png --tipo cena --json
```

- Lê `.glb` (triângulos, medidas com escala e skin, pivô, materiais, texturas PNG embutidas) e `.png` (tamanho, paleta, fração escura).
- Saída 0 passou, 1 falhou, 2 uso errado. `--json` para o relatório.
- O que o script não consegue medir sai como **não rodada**, com o motivo. Não trate "não rodada" como aprovada: cubra na etapa 6.
- As checagens disponíveis estão em [references/perfil-de-estilo.md](references/perfil-de-estilo.md#checagens-do-validador). Uma checagem nova entra no `validar.mjs` (genérico) e o número entra no `regras.json` do jogo, nunca o contrário.

## Validação visual (regras V)

- Vistas padrão, salvo se o perfil disser outras: frente, lado, 3/4, cinza sem textura e a câmera do jogo com a luz do jogo.
- Para cada regra V e VX do perfil, responda passou ou falhou com uma frase concreta ("bevel ausente nas quinas do pilar").
- Use o gerador para renderizar (3D: `forge-3d-visualize` e `forge-3d-visual-conformance`; 2D: `forja-review`).

## Economia de tokens

- Leia perfil e ficha, nunca o guia inteiro.
- O loop recebe só IDs e números. Não reenvie o relatório completo a cada tentativa.
- Renders em resolução baixa. No máximo 3 imagens do conjunto ouro por revisão.

## Registro

Cada etapa concluída de um trabalho de ciclo (perfil novo, lote, regra VX) é anotada em `docs/ciclo-de-vida/diario.md` da Forja e nos docs do jogo, quando o jogo pedir. Não deixe para o final.
