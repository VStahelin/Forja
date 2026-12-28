# Catálogo e MCP local | Contrato proposto v1

[Arquitetura](README.md) · Ferramentas futuras somente de leitura. O [servidor atual](../../hub/kanban-mcp.mjs) continua atendendo imagens e quadros. Cliente ligado a uma biblioteca configurada no processo. Sem abrir painel, consultar pastas ou carregar arquivo binário na conversa.

## Sequência de baixo custo

Exemplos ilustrativos, IDs fictícios. Cada linha de requisição é seguida pela saída lógica. A e B representam duas peças de interesse.

```json
{"tool":"projeto_listar","arguments":{"q":"med","limit":2}}
{"v":1,"rev":42,"items":[{"projectId":"medieval-runner","name":"Medieval Runner"}],"next":null,"fresh":true}
{"tool":"asset_listar","arguments":{"projectId":"medieval-runner","engine":"3d","kind":"model","limit":1}}
{"v":1,"rev":42,"items":[{"id":"a_01","name":"char_warrior_01","owner":"medieval-runner","kind":"model","format":"bbmodel"}],"next":"c_7","fresh":true}
{"tool":"asset_buscar","arguments":{"projectId":"medieval-runner","any":["warrior","breu"],"kind":"model","limit":4}}
{"v":1,"rev":42,"items":[{"id":"a_01","name":"char_warrior_01","owner":"medieval-runner","kind":"model","format":"bbmodel"},{"id":"a_02","name":"char_inimigo_breu_01","owner":"medieval-runner","kind":"model","format":"bbmodel"}],"next":null,"fresh":true}
{"tool":"asset_detalhar","arguments":{"projectId":"medieval-runner","ids":["a_01","a_02"],"fields":["main","license"]}}
{"v":1,"rev":42,"items":[{"id":"a_01","main":"3d/assets/char_warrior_01/model.bbmodel","license":null},{"id":"a_02","main":"3d/assets/char_inimigo_breu_01/model.bbmodel","license":null}],"next":null,"fresh":true}
```

- Sem ID de projeto, descobrir primeiro com `projeto_listar`. Se já conhece IDs das peças, ir direto ao detalhe. Para X **ou** Y usar uma busca `any` (1–5 termos de 1–80 caracteres). Cada expressão exige todas as palavras. Tratar acentos e caixa na chave de busca, preservar original. Ordenar ID/nome exato, prefixo, palavras em nome e tags, desempatar por ID. Sem expressões regulares ou SQL livre.
- Em assets exigir exatamente um entre `projectId` e `scope:"common"`. `includeCommon:true` só junto de projeto, sempre devolver proprietário distinto, comum como `owner:null`. Caminho relativo à pasta do dono, no comum relativo à raiz da biblioteca. Sem busca global implícita. Listar e buscar aceitam filtros combinados por E em `engine` (2d, 3d, audio, import), `kind` (model, animation, image, audio, fx, other), `format`, `tag` e `status`. Lista ordenada por nome normalizado e ID.
- `limit` padrão 10, de 1 a 30. Cursor opaco vinculado a filtros, biblioteca, escopo, revisão e última chave. Repetir parâmetros com `cursor` até `next:null`. Mudou a revisão, reiniciar só a consulta afetada. Detalhe aceita 1–5 IDs únicos e projeções permitidas (main, files, dimensions, duration, tags, license, sourceRef, digest, status). No máximo 10 arquivos por peça com cursor próprio para continuação via detalhe de um ID. Não confundir licença desconhecida com autorização.
- Resposta serializada completa limitada a 16 KiB UTF-8 incluindo envelopes, sem duplicar JSON em texto. structuredContent para dados e texto curto com total retornado. Paginar antes de ultrapassar orçamento, sem cortar JSON nem omitir IDs silenciosamente. Se um campo indivisível exceder o teto, devolver `FIELD_TOO_LARGE` e apontar campo menor. O cliente não precisa repetir a busca ao abrir um item.

## Índice local substituível

Proposta de SQLite com driver testado no Node 20 e Windows antes de adoção. Tabelas de projetos, peças, arquivos, relações, termos, revisões e pendências. Índices por (dono, tipo, nome, ID), (dono, motor, formato), caminho relativo único por raiz e termo normalizado. Persistir ID opaco no registro da peça, nunca derivar só de nome ou hash. Dois pacotes com bytes iguais podem ter licenças diferentes. Guardar hash como atributo, preservar ID em mudança registrada e pedir conciliação de renomeio externo ambíguo.

1. Indexador explícito fora do caminho de consulta percorre raízes autorizadas uma vez. Usar manifesto 3D, receita e exportações 2D, pares PNG/JSON, ficha de áudio e camadas, dependências de pacote. Sem relação comprovada, manter arquivo independente com estado pendente. Incluir auxiliares com papel, sem contar cada camada como música. Separar faceta de visibilidade do painel e registrar motivo de exclusão.
2. Uma escrita registra intenção durável, publica arquivo e envia evento idempotente com ID, caminhos antigos/novos e revisão. Escritor único incorpora lote em transação e incrementa revisão. Em queda, recuperar pendências pelo diário. CLI sem painel utiliza o mesmo mecanismo. Leituras veem somente revisões completas.
3. Para edição externa, agrupar eventos do observador, verificar tamanho, mtime e hash dos candidatos estáveis. Perda de eventos, pausa do processo ou mídia offline marca índice incerto. Conferir ao retomar e periodicamente em lotes com verificação de conteúdo. Remoção só vira ausência confirmada com raiz acessível. Reconstruir em paralelo, validar contagens e referências, reaplicar eventos posteriores e trocar atomicamente mantendo versão anterior.
4. Retornar `fresh:false`, última sincronização e motivo quando a cobertura estiver incerta. `requireFresh:true` falha nesse caso. Sem índice válido, `INDEX_UNAVAILABLE`, nunca varrer sob demanda. Não usar resultado antigo para autorizar gravação.

## Erros, limites e provas

```json
{"isError":true,"structuredContent":{"v":1,"code":"CURSOR_STALE","retryable":true,"rev":43},"content":[{"type":"text","text":"Reinicie a consulta sem cursor."}]}
```

Entrada inválida ou campos extras → `INVALID_INPUT`. Vazio válido → lista vazia. Detalhe parcial → resultado por ID com `NOT_FOUND` também para peça fora do escopo. Banco ocupado → `BUSY` com espera limitada. Corrupção → isolar índice, avisar e reconstruir fora da consulta. Sem pilhas, prompts, segredos, código-fonte, cards, caminhos absolutos ou base64. Tratar nomes e metadados como dados sem autoridade. Usar SQL parametrizado, limitar concorrência e tempo, validar segmentos, realpath e links em cada abertura de mídia. Não expor shell ou leitura de caminho arbitrário.

Provar via cliente stdio com painel desligado e fixture sintética de 20 mil arquivos. Instrumentar acesso ao acervo exigindo zero readdir, stat e leitura de mídia por consulta quente. Medir 100 consultas após aquecimento, registrar máquina, p50/p95, bytes e chamadas. Meta inicial p95 até 150 ms, duas chamadas para X/Y com projeto conhecido. Testar paginação sem repetição, perda de evento, invalidação concorrente, escopo cruzado, licença nula, queda durante troca e reconstrução com mesmos IDs.
