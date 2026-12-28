# Retomada da refatoração

## Local de trabalho desde 28/12/2026

A refatoração saiu do worktree 1328 do Codex e continua em `C:\Users\Dicks\projects\forja`, um clone independente no branch `reestruturacao`, criado a partir de 59d2d841. O primeiro commit do branch é o trabalho do agente anterior como estava. O worktree 1328 fica só como referência, sem novas alterações.

`Assets Libary` está no histórico, mas fora da pasta por sparse-checkout, para não duplicar o acervo antes da migração (E6). Por isso, os comandos que dependem do acervo ainda não mostram dados aqui. Não apontar `ASSET_LIBRARY_ROOT` para o acervo original em comandos que gravam. Para trazer o acervo do Git, usar `git sparse-checkout disable`.

As menções ao worktree nos demais documentos descrevem o ambiente anterior.

## Estado em 28/12/2026 no Windows

Todas as suítes passam. Situação de cada tarefa em [backlog](backlog.md#situação-verificada-em-28122026).

| Área | Código | Comando |
| --- | --- | --- |
| Temporários | `hub/runtime/` | `node --test hub/runtime/descarte.test.mjs` e `node hub/runtime/suite.mjs isolamento` |
| Projetos e migração | `hub/projetos/` | `node --test hub/projetos/projetos.test.mjs` |
| Entradas de projeto | `hub/projetos/{servico,http,mcp,cli}.mjs` | `node --test hub/projetos/entradas.test.mjs` |
| Catálogo | `hub/catalogo/` | `node --test hub/catalogo/catalogo.test.mjs hub/catalogo/http.test.mjs hub/catalogo/volume.test.mjs` |
| Painel e MCP atuais | `hub/` | `node hub/runtime/suite.mjs hub quadro quadro-ui imagem imagem-ui audio` |
| Rede e geradores | `hub/runtime/rede/` e `hub/runtime/geradores.mjs` | `node hub/runtime/suite.mjs rede estudio gerador-2d gerador-3d` |
| Motores, geradores, imagens e conectores | `hub/engines.mjs`, `hub/imagem-operacoes.mjs` | `node hub/runtime/suite.mjs motores` |
| Ponta a ponta | `hub/runtime/integration.test.mjs` | `node hub/runtime/suite.mjs integracao` |
| Front novo | `hub/estudio/` | `node hub/runtime/suite.mjs front` |
| Troca | `hub/transicao/` | `node --test hub/transicao/ensaio.test.mjs` |
| Dados e portas próprios | `hub/ambiente.mjs` | `node --test hub/ambiente.test.mjs` |
| Levantamento da original | `hub/levantamento/` | Ver [LEV](testes/levantamento.md) |

A base está fechada. Os critérios de [equivalência](equivalencia.md) foram aprovados pelo Vitor em 28/12/2026.

### Front único, em andamento

O front novo é a única tela da Forja. As 170 funções da antiga foram conferidas na [tabela de paridade](paridade-front.md) e testadas em [PAR-08](testes/paridade-front.md#par-08-rodada-única), e o código antigo saiu. Há um servidor só, em http://127.0.0.1:8790/, na pasta oficial. Cada correção entra na pasta `forja-front`, no branch `front-unico`, e vai para o `main` local por avanço direto. Reiniciar o servidor só é preciso quando muda código dele. Antes de apagar `forja-front`, desfazer as junções `node_modules` e `forja-2d/node_modules`.

Próximo passo:

A [troca](testes/troca.md) foi feita em 28/12/2026. Esta pasta é a oficial, e a de teste pode ser apagada quando o Vitor confirmar.

1. Repetir `node hub/transicao/quadros.mjs "$HOME/.forja/kanban" --gravar` depois que as janelas antigas do Claude e do Codex fecharem.
2. Ajudar na troca de nome da pasta. Vários scripts do Medieval Runner citam `forja de assets`.

Pendente, sem travar a troca: abrir o kit Godot e o complemento do Blender nos programas reais. Os testes usam dublês, porque o bloqueio de rede recusa os dois.

## Decisões fáceis de desfazer

O Vitor pediu para ser chamado só no que for muito importante. As escolhas abaixo foram minhas e podem ser trocadas.

| Decisão | Motivo |
| --- | --- |
| O registro fica ao lado dos quadros, em `.dados/`, ou em `FORJA_REGISTRO_HOME` | Uma pasta só para guardar e recuperar |
| Pasta antiga sem registro continua recebendo gerações | Nenhum jogo atual trava antes da migração |
| Arquivado some dos seletores do painel e recusa gerações, mas os arquivos seguem na Biblioteca | Arquivar não pode parecer perda |
| 3D e áudio pedem a primeira peça ao ativar | Os inicializadores existentes exigem isso |
| Os motores 2D e 3D ligam só quando alguém abre a bancada | O painel abre mais rápido e sem depender do Python |
| Pedido de imagem sem resposta trava os iguais até alguém liberar | Um reenvio poderia cobrar duas vezes |
| O complemento do Blender desta pasta não abre porta nem procura atualização sozinho | Nada inicia sem um clique. O que está instalado no Blender não mudou |
| O front anterior foi apagado. As portas dos motores mostram só um aviso | O Vitor pediu uma tela só. O código antigo segue no Git, na tag `antes-do-servidor-unico` |
| `npm start` com a porta ocupada pela Forja mostra o endereço aberto e sai | Duas instâncias confundiam o Vitor |
| Visualizadores e geração de imagem só trabalham no projeto aberto | Evita gravar no jogo errado |
| Imagem paga pede um segundo clique com o valor máximo | Nenhuma cobrança por engano |
| Texto não salvo do Kanban fica na aba do navegador | Fechar ou recarregar não perde o que foi escrito |
| A porta continua 8790 depois da troca | O painel antigo ainda pode estar aberto na 8780 |
| Outra Forja é reconhecida pelo conteúdo da pasta, não pelo nome | O código precisa valer na original e depois de renomeada |
| Com as duas pastas de acervo, ler funciona e gravar é recusado | Evita gravar na errada |

## Regras herdadas

Base do worktree 1328 em 59d2d841 com alterações de assets preexistentes. Não restaurar ou limpar a árvore. O piloto da porta 8796 está em uso para leitura do worktree. Não alterar a instalação original, quadros pessoais, MCP instalado ou jogos. Não trocar, publicar ou cobrar. [Índice de execução](testes/README.md) e [tarefas](backlog.md).

## Frentes em curso

- Integração mantém este guia, ambientes, servidores e testes de ponta a ponta.
- Catálogo, Projetos e Interface mantêm cada qual seu registro ligado no índice, inclusive seção de retomada com arquivos e próximo passo. Consultar os registros antes de repetir uma execução.
- A fase de corte depende de autorização coordenada, paridade e comprovação de restauração. Nenhum ensaio vale como corte.
