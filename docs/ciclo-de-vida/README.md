# Ciclo de vida de um asset (genérico da Forja)

Versão 1 · 26/11/2026. Origem: o ciclo que o Vitor desenhou para o Cleaners em 20/11/2026, agora separado do jogo. A Forja guarda o **ciclo** e o **validador**. Cada jogo entrega só o seu **perfil de estilo**. Assim todo asset de um jogo sai na mesma linha de design, e um jogo novo não precisa reinventar o processo.

Quem executa: a skill [`ciclo-de-vida`](../../.agents/skills/ciclo-de-vida/SKILL.md).
Formato do perfil: [perfil-de-estilo.md](../../.agents/skills/ciclo-de-vida/references/perfil-de-estilo.md).
Registro das etapas deste trabalho: [diario.md](diario.md).

## O que é da Forja e o que é do jogo

| Da Forja (igual para todo jogo) | Do jogo (o perfil) |
| :--- | :--- |
| As 10 etapas e o loop de até 5 tentativas | Identidade visual em uma frase e o prompt-âncora |
| Os estados do asset | Regras **S** com números (`regras.json`) |
| O validador por script e o formato do relatório | Regras **V** para o olho da IA (`perfil.md`) |
| O formato da ficha | Padrões **D** para o que o pedido não diz |
| As regras de economia de tokens | Conjunto ouro, inventário e destino na engine |

Perfil fica em `Assets Libary/generated/projects/<jogo>/perfil/`. Perfis existentes: [penumbra](../../Assets%20Libary/generated/projects/penumbra/perfil/perfil.md).

## Fluxograma

```mermaid
flowchart TD
    A[Pedido do Vitor<br/>texto livre] --> B[Ficha do asset<br/>tipo, medidas, orçamento<br/>+ padrões D + o que foi assumido]
    B --> C{Perfil pede conceito?}
    C -- sim --> C1[Prompts do conceito<br/>2 variações com o prompt-âncora]
    C1 --> C2[Vitor gera a imagem<br/>Higgsfield / Nano Banana]
    C2 --> C3[Checagem visual do conceito<br/>regras V]
    C3 -- reprovado --> C1
    C3 -- ok --> D
    C -- não --> D[Geração<br/>Forja 2D ou 3D + receita do projeto]
    D --> E[Validação por script<br/>regras S do perfil]
    E --> F[Validação visual da IA<br/>regras V + 2–3 do conjunto ouro]
    F --> G{Passou?}
    G -- "não (até 5x)" --> H[Correção guiada<br/>só IDs e números que falharam]
    H --> D
    G -- "não converge" --> X[Para e pergunta ao Vitor]
    G -- sim --> I[Entrada na engine<br/>destino e nomes do perfil]
    I --> J[Revisão do Vitor<br/>renders + relatório + cena]
    J -- reprovado --> B
    J -- aprovado --> K[Testado → conjunto ouro]
    J -. "vale para tudo" .-> L[Regra VX-NN nova no perfil]
    L -.-> E
    K -.-> F
```

## Etapa por etapa

0. **Perfil.** Antes de tudo, a IA lê o perfil do jogo: `perfil.md` e `regras.json`. Sem perfil, o ciclo não começa: cria-se um a partir do guia de estilo do jogo.
1. **Pedido.** O Vitor escreve do jeito dele. Mais de um asset vira um lote em `perfil/lotes/`.
2. **Ficha.** A IA transforma o pedido numa ficha curta (id, tipo do perfil, gerador, medidas em metros, orçamento). O que faltar vem dos padrões **D** do perfil, e a ficha lista o que foi assumido.
3. **Conceito** (só se o perfil pedir). A IA escreve 2 variações de prompt com o prompt-âncora do perfil. O Vitor gera as imagens e salva em `3d/references/`. A IA checa a imagem contra as regras **V** antes de modelar: reprovar no conceito é mais barato que reprovar no modelo.
4. **Geração.** A ficha vai para o gerador (2D ou 3D) seguindo as skills dele e reaproveitando o código do projeto.
5. **Validação por script.** `npm run validar -- <jogo> <arquivo> --tipo <tipo>` roda as regras **S** e devolve só o que falhou, com o número medido (ex.: `GE-01: 7.412 tri (máx. 6.000)`).
6. **Validação visual.** A IA olha renders pequenos nas vistas que o perfil define, contra a ficha, as regras **V** e 2 ou 3 assets do conjunto ouro do mesmo tipo.
7. **Loop.** Se algo falhou, a correção usa só os IDs e números das falhas e volta para a etapa 4. No máximo 5 tentativas. Se não convergir, para e pergunta.
8. **Entrada na engine.** Exporta no formato e no destino do perfil e coloca na cena de teste do jogo.
9. **Revisão do Vitor.** Ele recebe renders, o relatório, o que foi assumido e a cena. Aprova ou reprova com comentário.
10. **Aprendizado.** Aprovado vira **Testado** e entra no conjunto ouro. Uma reprovação que vale para tudo vira uma regra `VX-NN` no perfil, com data.

## Estados de um asset

Ficam na coluna **Estado** do inventário do perfil (`perfil/estados.md`).

| Estado | Quando |
| :--- | :--- |
| A fazer | Precisa ser criado do zero. |
| Conceito | Prompts entregues, esperando ou checando a imagem. |
| A adaptar | Existe uma base reaproveitável. |
| Gerado | Passou nas etapas 5 a 7 e tem arquivo pronto para importar. |
| Na cena | Está na engine, com material, na cena de teste. |
| Testado | O Vitor aprovou. Faz parte do conjunto ouro. |

## Famílias de regras

| Prefixo | O que cobre | Quem checa |
| :--- | :--- | :--- |
| FO | Formato do arquivo | script |
| NO | Nome do arquivo | script |
| GE | Triângulos | script |
| ES | Escala e altura | script |
| GR | Encaixe na grade | script |
| PV | Pivô | script |
| MA | Material (fosco, emissivo, normal map) | script |
| TX | Tamanho de textura | script |
| CO | Paleta e quanto da imagem é escuro | script |
| V | Forma, silhueta, proporção, clima | IA olhando |
| VX | Lições de reprovação do Vitor | IA olhando |
| D | Padrões quando o pedido não diz | ficha |

## Economia de tokens

- A IA lê o perfil e a ficha, nunca o guia de estilo inteiro.
- O script faz as checagens exatas, sem gastar token.
- O loop recebe só IDs e números das falhas.
- Renders pequenos; no máximo 2 ou 3 imagens do conjunto ouro por revisão.
