# CAT · catálogo e MCP v1

[Índice de verificação](README.md) · [Contrato](../catalogo.md)

## Casos e resultados esperados

| Caso | Resultado esperado |
| --- | --- |
| CAT-01 | Persistir e reconstruir projetos, peças e papéis de arquivo com identidades estáveis e escopos distintos. |
| CAT-02 | Listar, buscar X ou Y e detalhar por ID com filtros, limites e cursor de revisão sem reabrir o acervo. |
| CAT-03 | Incorporar eventos e edições externas sem expor publicação parcial. Preservar última revisão em falha. |
| CAT-04 | Recusar entrada inválida, links e escopo cruzado. Não enviar segredos, caminhos pessoais ou prompts. |
| CAT-05 | Consultar MCP por cliente stdio sem painel, inclusive indisponibilidade, e validar compatibilidade dos contratos. |
| CAT-06 | Medir consultas quentes e bytes com 20 mil arquivos fictícios. Meta p95 até 150 ms. |

## Histórico

- Preparação. Node 20.20.2 no Windows. A primeira composição do patch do contrato falhou na interpolação do gerador de texto antes de escrever o arquivo. Refeito sem interpolação externa. Nenhum teste executado nessa tentativa.

- CAT-05, execução 1, falhou em 28/12/2026. `node hub/runtime/suite.mjs quadro`, Windows, Node 20.20.2. Esperadas 15 ferramentas no MCP. Obtido erro na primeira ausente, `projeto_listar`. `hub/kanban-mcp.mjs` também não registra `asset_listar`, `asset_buscar` e `asset_detalhar`. É parte não implementada (3.3), e o teste foi mantido como está. Como a falha ocorre no início, o restante do teste não roda. Em cópia temporária sem esses quatro nomes, já apagada, todo o restante passou, 1/1. Próximo passo: índice (3.1) e atualização (3.2) antes de registrar as ferramentas. `contract.mjs` e `scan.mjs` só tiveram a sintaxe conferida e ainda não são usados por nenhum módulo do hub.
- CAT-01 a CAT-06, execução 1, passou em 28/12/2026. `node --test hub/catalogo/catalogo.test.mjs hub/catalogo/volume.test.mjs`, Windows, Node 20.20.2. Obtidos 7/7. CAT-06: 20 mil arquivos sintéticos, Ryzen 7 5700X, indexar 5,4 s, reconferir 1,4 s, p50 2,6 ms, p95 5,7 ms, maior resposta 4.236 bytes.
- Execução 2, passou, 7/7, com casos a mais: pasta movida inteira, conteúdo trocado com o mesmo tamanho e a mesma data. Rodou junto com outras cinco suítes: p50 4,1 ms, p95 8,6 ms.
- CAT-05 na suíte quadro, reteste. `node hub/runtime/suite.mjs quadro` passou, 1/1, sem mudança no teste. Fecha a falha da execução 1 acima.

CAT-06 carrega no servidor MCP um registro de toda operação de arquivo dentro do acervo. Nas 100 consultas medidas, nenhuma apareceu.

- CAT-07, execução 1, passou em 28/12/2026. `node --test hub/catalogo/http.test.mjs`, com painel e MCP de verdade e 97 arquivos sintéticos. Mesmos itens no HTTP e no MCP, paginação sem repetir nem pular, cursor vencido após mudança (409) e entradas inválidas recusadas (400). `/api/library` continua funcionando.

### Diferenças de agrupamento entre a leitura antiga e o índice (3.4)

`node hub/catalogo/comparar.mjs <endereço do painel>` compara as duas arquivo por arquivo e termina com erro se faltar algum, ou se dono ou tamanho divergir.

| Assunto | Leitura antiga, `/api/library` | Índice, `/api/v1/assets` |
| --- | --- | --- |
| Unidade | Um item por arquivo | Um item por peça, com os arquivos em `details?fields=files` |
| Receita, textura, camada, MIDI e backup | Itens soltos | Arquivos da peça, com papel `recipe`, `texture`, `layer`, `midi` ou `backup` |
| Dependência de GLTF usada por duas peças | Uma vez | Uma vez em cada peça, com papel `dependency` |
| Fontes em `source/` e `scripts/`, e `imports/` | Não aparecem | Aparecem. São os únicos arquivos a mais |
| Temas e manifestos sem peça (`_theme.ts`, `project.json`) | Não aparecem | Não aparecem |
| Ordem | Mais recente primeiro | Nome e ID, estável entre páginas |
| Página | Tudo de uma vez | Até 30 itens, com cursor |

## Decisões

- **Formato.** SQLite não foi adotado. O Node 20 não traz o módulo e um driver externo exigiria instalar binário. O índice é um JSON por revisão, com hash, trocado por um ponteiro, e a revisão anterior fica guardada. As medidas acima cumprem a meta. Reavaliar se o acervo passar muito de 20 mil arquivos.
- **Local.** `FORJA_CATALOG_HOME`, ou `.dados/catalogos` na pasta da Forja, em uma pasta por raiz de acervo. `identidade.json` guarda o que faz os IDs sobreviverem à reconstrução. Apagar a pasta inteira perde os IDs de peças renomeadas.
- **Renomeio sem aviso** fica `pending` com ID novo. `notify` com origem e destino confirma e devolve o ID anterior.
- **Atraso.** `fresh:false` traz o motivo: `PENDING_CHANGES`, `SYNC_OLD` (15 min), `EVENTS_LOST`, `LIBRARY_OFFLINE`, `LIBRARY_CONFLICT` ou `INDEX_DAMAGED`.

## Retomada

Índice, atualização e MCP prontos em `hub/catalogo/` (`store.mjs`, `scan.mjs`, `contract.mjs`, `cli.mjs`). O painel acompanha o acervo e avisa importações e movimentações. Jobs, imagens e comandos de terminal ainda não avisam: entram pelo observador ou pela próxima sincronização. A primeira sincronização do acervo real lê todos os arquivos e ainda não foi medida. O MCP registrado no computador aponta para a instalação original e ainda não tem estas ferramentas. As consultas por HTTP estão em `http.mjs`. Jobs e comandos de terminal já avisam o índice, por `hub/projetos/servico.mjs`.
