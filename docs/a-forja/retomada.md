# Retomada da refatoração

## Local de trabalho desde 28/12/2026

A refatoração saiu do worktree 1328 do Codex e continua em `C:\Users\Dicks\projects\forja`, um clone independente no branch `reestruturacao`, criado a partir de 59d2d841. O primeiro commit do branch é o trabalho do agente anterior como estava. O worktree 1328 fica só como referência, sem novas alterações.

`Assets Libary` está no histórico, mas fora da pasta por sparse-checkout, para não duplicar o acervo antes da migração (E6). Por isso, os comandos que dependem do acervo ainda não mostram dados aqui. Não apontar `ASSET_LIBRARY_ROOT` para o acervo original em comandos que gravam. Para trazer o acervo do Git, usar `git sparse-checkout disable`.

As menções ao worktree nos demais documentos descrevem o ambiente anterior.

## Regras herdadas

Base do worktree 1328 em 59d2d841 com alterações de assets preexistentes. Não restaurar ou limpar a árvore. O piloto da porta 8796 está em uso para leitura do worktree. Não alterar a instalação original, quadros pessoais, MCP instalado ou jogos. Não trocar, publicar ou cobrar. [Índice de execução](testes/README.md) e [tarefas](backlog.md).

## Frentes em curso

- Integração mantém este guia, ambientes, servidores e testes de ponta a ponta.
- Catálogo, Projetos e Interface mantêm cada qual seu registro ligado no índice, inclusive seção de retomada com arquivos e próximo passo. Consultar os registros antes de repetir uma execução.
- A fase de corte depende de autorização coordenada, paridade e comprovação de restauração. Nenhum ensaio vale como corte.
