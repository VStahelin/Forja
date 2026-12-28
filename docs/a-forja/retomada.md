# Retomada da refatoração

## Local de trabalho desde 28/12/2026

A refatoração saiu do worktree 1328 do Codex e continua em `C:\Users\Dicks\projects\forja`, um clone independente no branch `reestruturacao`, criado a partir de 59d2d841. O primeiro commit do branch é o trabalho do agente anterior como estava. O worktree 1328 fica só como referência, sem novas alterações.

`Assets Libary` está no histórico, mas fora da pasta por sparse-checkout, para não duplicar o acervo antes da migração (E6). Por isso, os comandos que dependem do acervo ainda não mostram dados aqui. Não apontar `ASSET_LIBRARY_ROOT` para o acervo original em comandos que gravam. Para trazer o acervo do Git, usar `git sparse-checkout disable`.

As menções ao worktree nos demais documentos descrevem o ambiente anterior.

## Estado em 28/12/2026 no Windows

Todas as suítes passam, menos integracao, que ainda não foi escrita. Situação de cada tarefa em [backlog](backlog.md#situação-verificada-em-28122026).

| Área | Código | Comando |
| --- | --- | --- |
| Temporários | `hub/runtime/` | `node --test hub/runtime/descarte.test.mjs` e `node hub/runtime/suite.mjs isolamento` |
| Projetos e migração | `hub/projetos/` | `node --test hub/projetos/projetos.test.mjs` |
| Catálogo | `hub/catalogo/` | `node --test hub/catalogo/catalogo.test.mjs hub/catalogo/volume.test.mjs` |
| Painel e MCP atuais | `hub/` | `node hub/runtime/suite.mjs hub quadro quadro-ui imagem imagem-ui audio` |
| Rede e geradores | `hub/runtime/rede/` e `hub/runtime/geradores.mjs` | `node hub/runtime/suite.mjs rede estudio gerador-2d gerador-3d` |
| Dados e portas próprios | `hub/ambiente.mjs` | `node --test hub/ambiente.test.mjs` |
| Levantamento da original | `hub/levantamento/` | Ver [LEV](testes/levantamento.md) |

A base está fechada, menos um ponto: os critérios de [equivalência](equivalencia.md) aguardam aprovação do Vitor.

Próximo passo:

1. Com os critérios aprovados, marcar 0.3 e seguir para 2.1 e 2.2: raiz dupla, e o registro de projetos ligado ao painel, ao terminal e ao MCP. Isso libera 2.3, 2.4 e 3.1 a 3.3, que já cumprem o próprio aceite.
2. 3.4: consultas do catálogo por HTTP.
3. Escrever a suíte integracao e os testes UI-02 a UI-05.

## Regras herdadas

Base do worktree 1328 em 59d2d841 com alterações de assets preexistentes. Não restaurar ou limpar a árvore. O piloto da porta 8796 está em uso para leitura do worktree. Não alterar a instalação original, quadros pessoais, MCP instalado ou jogos. Não trocar, publicar ou cobrar. [Índice de execução](testes/README.md) e [tarefas](backlog.md).

## Frentes em curso

- Integração mantém este guia, ambientes, servidores e testes de ponta a ponta.
- Catálogo, Projetos e Interface mantêm cada qual seu registro ligado no índice, inclusive seção de retomada com arquivos e próximo passo. Consultar os registros antes de repetir uma execução.
- A fase de corte depende de autorização coordenada, paridade e comprovação de restauração. Nenhum ensaio vale como corte.
