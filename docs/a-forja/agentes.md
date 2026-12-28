# Guias de execução para agentes | Proposta

[Backlog documental](backlog.md) · [Arquitetura](README.md)

Este arquivo é um guia de trabalho futuro. Não instala instruções em diretórios ativos. Começar pelo [AGENTS da raiz](../../AGENTS.md), [README atual](../../README.md) e status da cópia escolhida. Ler também o guia local antes de tocar em cada gerador. Registrar na tarefa documental o ID, base, caminhos afetados, validação, evidência e reversão. Não criar projeto de manutenção. Não misturar entrega de assets com manutenção dos geradores.

## Árvore proposta do código

```text
<repo>/
  docs/a-forja/                 decisões, guias, backlog
  hub/
    server.mjs cli.mjs kanban-mcp.mjs    entradas compatíveis
    domain/                     identidades, papéis, estados, erros
    application/                projetos, consultas, comandos, recuperação
    contracts/v1/               schemas e exemplos de contrato
    adapters/
      fs/ catalog/              caminhos, diário, SQLite, reconciliação
      engines/                  2d, 3d, music
      integrations/             imagem, quadros, jogos
      http/ mcp/ cli/           transporte e serialização
    ui/
      shell/ design/            contexto, rotas, tokens, componentes
      features/                 projetos, biblioteca, 2d, 3d, music, imagens, kanban
    tests/
      fixtures/                 entradas sintéticas pequenas e versionadas
      contracts/ integration/ e2e/
  forja-2d/ forja-3d/ forja-music/ kits/    manter entradas
  temp/                         só execuções descartáveis, ignorado
```

A árvore de dados é [independente](projetos.md). As linhas com vários nomes representam irmãos. Mover responsabilidades gradualmente atrás das entradas antigas. Não fazer reorganização em massa junto com uma mudança de comportamento.

## Roteiros por épico

| Etapa | Ler primeiro | Alterar no futuro | Validar antes de avançar |
| --- | --- | --- | --- |
| E0 | [Conciliação](conciliacao.md), [workspace](../../hub/workspace.mjs), [adopt](../../hub/adopt.mjs) | Relatório de raízes e ferramenta de inventário somente leitura em adapters/fs. Registrar exclusões. | Repetir sobre cópia estável e árvore concorrente. Plano determinístico e instáveis separados. Conferir filtro do painel com caminhos reais. |
| E1 | [Isolamento](isolamento.md), [teste integrado](../../hub/test.mjs), [imagens](../../hub/imagem-ui.test.mjs), [quadro](../../hub/estudio/quadro.test.mjs) | Inicializador de testes, guardas de caminho, .gitignore e wrappers das suítes. | Primeiro provar isolamento com sentinelas, incluindo interrupção e concorrência. Só depois executar suítes antigas no ambiente isolado. |
| E2 | [Projetos](projetos.md), [servidor](../../hub/server.mjs), [biblioteca](../../hub/library.mjs), [Kanban](../../hub/kanban.mjs) | domain, contratos, registro e adaptadores de caminhos. Preservar idPattern, projectPath e assinaturas existentes. | Casos pasta sem registro, quadro sem pasta, ID duplicado, comum, arquivo fora da raiz, revisão vencida e arquivamento em curso. |
| E3 | [Catálogo](catalogo.md), [áudio](../../hub/audio.mjs), [MCP](../../hub/kanban-mcp.mjs) | Leitores de metadados sem execução, índice, eventos e adaptadores v1. Comparar em paralelo antes de ligar ao painel. | Cliente stdio sem painel, consultas instrumentadas, índice perdido, atualização externa, cursor inválido e limite de bytes. |
| E4 | [CLI](../../hub/cli.mjs), [engines](../../hub/engines.mjs), [2D](../../forja-2d/AGENTS.md), [3D](../../forja-3d/AGENTS.md), [Music](../../forja-music/AGENTS.md) | Extrair um adaptador por vez, primeiro leitura e saúde, depois comandos. Migrar validação de job, trava e eventos. | Comandos legados em fixtures, timeout de viewer, CLI simultânea, ausência de Python, perda de rede simulada. Comparar arquivos e códigos de saída. |
| E5 | [Interface](interface.md), app (`hub/ui/app.js`, retirado), estilos (`hub/ui/styles.css`, retirado), imagens (`hub/ui/images.js`, retirado), quadros (`hub/ui/kanban.js`, retirado) | Primeiro shell e tokens, depois cada área e frames sob opção de retorno. Atualizar nomes visíveis e documentação pública ao final. | Matriz de telas e tamanhos, navegação por teclado, restauração de foco, projetos A/B, tarefas pendentes e links antigos. |
| E6 | [Migração](projetos.md) e [troca de instalação](conciliacao.md) | Plano de cópia seletiva, configuração da réplica, journal e roteiro de troca. Separar ensaio e operação autorizada. | Restaurar em cópia, verificar delta tardio nos dois sentidos, demonstrar volta sem perda. Sem autorização de corte, encerrar no ensaio documentado. |

## Matriz de regressão para a fase de implementação

Rodar somente no ambiente isolado de E1, a partir da raiz, com provedores simulados. Os comandos são existentes. Não representam resultados desta documentação.

| Comando | Prova esperada |
| --- | --- |
| `npm test` | Painel integrado, catálogo, operações e visualizadores. Atualizar o reconhecimento da linha de prontidão antes de trocar a marca. |
| `npm run quadro:testar` e `node hub/runtime/suite.mjs quadro-ui` | Contrato, revisão conflitante, backup e restauração exclusivamente em jogo fictício. |
| `npm run imagem:testar` | Endpoint local, chaves fictícias, validação e UI sem serviço externo. |
| `npm run forge -- audio testar` | Suíte Python em diretórios exclusivos, sem alterar histórico oficial. |
| `npm run forge -- 2d list --json` e `npm run forge -- 3d doctor` | Descoberta de fixtures e diagnóstico local. Conferir se o ambiente efetivo é o isolado antes de iniciar. |

Cada entrega futura inclui testes negativos do limite alterado, comparação com contrato legado, arquivos tocados e como desativar o novo caminho. Se uma validação falhar, manter o adaptador anterior habilitado, registrar reprodução sanitizada e reabrir a subtarefa correspondente nesta documentação.
