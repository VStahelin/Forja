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
| Dados e portas próprios | `hub/ambiente.mjs` | `node --test hub/ambiente.test.mjs` |
| Levantamento da original | `hub/levantamento/` | Ver [LEV](testes/levantamento.md) |

A base está fechada. Os critérios de [equivalência](equivalencia.md) foram aprovados pelo Vitor em 28/12/2026.

Próximo passo:

1. E5, na ordem do backlog, com os testes UI-02 a UI-05.
2. Repetir INT-03 sobre o front novo.

Pendente, sem travar o E5: abrir o kit Godot e o complemento do Blender nos programas reais. Os testes usam dublês, porque o bloqueio de rede recusa os dois.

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
| Com as duas pastas de acervo, ler funciona e gravar é recusado | Evita gravar na errada |

## Regras herdadas

Base do worktree 1328 em 59d2d841 com alterações de assets preexistentes. Não restaurar ou limpar a árvore. O piloto da porta 8796 está em uso para leitura do worktree. Não alterar a instalação original, quadros pessoais, MCP instalado ou jogos. Não trocar, publicar ou cobrar. [Índice de execução](testes/README.md) e [tarefas](backlog.md).

## Frentes em curso

- Integração mantém este guia, ambientes, servidores e testes de ponta a ponta.
- Catálogo, Projetos e Interface mantêm cada qual seu registro ligado no índice, inclusive seção de retomada com arquivos e próximo passo. Consultar os registros antes de repetir uma execução.
- A fase de corte depende de autorização coordenada, paridade e comprovação de restauração. Nenhum ensaio vale como corte.
