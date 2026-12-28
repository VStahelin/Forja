# O que a nova Forja precisa ter para valer como a original

[Mapa](README.md) · [Levantamento medido](testes/levantamento.md) · [Conciliação](conciliacao.md)

Matriz da tarefa 0.3. **Critérios aprovados pelo Vitor em 28/12/2026, às 16:01.** A aprovação vale só para os critérios, que ainda podem mudar antes da troca. Ela não autoriza migrar dados reais, apagar nada nem trocar a instalação.

## Critérios aprovados

| # | Critério | Diferença aceita |
| --- | --- | --- |
| 1 | Todo arquivo que a Biblioteca de hoje mostra aparece na nova, no mesmo projeto | Nenhuma |
| 2 | O conteúdo é igual ao do disco da original, conferido por SHA-256 | Nenhuma. Não ajustar quebra de linha nem regravar |
| 3 | O que a Biblioteca não mostra também vem: receitas, bibliotecas de código, perfis, referências, renders e fontes de áudio | Nenhuma |
| 4 | Backups `.bak` vêm junto e ficam fora da galeria, visíveis só em auxiliares | Nenhum backup é apagado |
| 5 | Não vêm: `__pycache__`, travas `.lock`, `.DS_Store` e o `.gitignore` e afins ocultos de pacotes | Só esta lista. A exportação temporária `.export-bdk3rp5j` tem um GLB que não existe em outro lugar e vem como backup |
| 6 | O Penumbra 2D, hoje fora do acervo, entra no projeto Penumbra: 57 arquivos, 25 deles imagens | Penumbra passa a mostrar 25 imagens a mais |
| 7 | As cópias antigas de `cleaners` e `dark-fantasy` nas pastas dos geradores não são trazidas em dobro. Os 190 backups que só existem lá vêm como no critério 4 | As duas cópias iguais viram uma |
| 8 | A comparação é por arquivo, não pelo número na tela, porque a nova agrupa os arquivos de uma peça | Contadores diferentes, com a lista de arquivos igual |
| 9 | As [109 amostras](testes/amostras.json) abrem nas duas com mesmas dimensões, duração, clipes e malhas | Nenhuma |
| 10 | Comandos do terminal, ferramentas do MCP e quadros aceitam os mesmos pedidos e devolvem os mesmos campos | Só acréscimos. O MCP novo se chama `a-forja` |
| 11 | Todo arquivo que mudou nos dois lados é decidido caso a caso | Nada é escolhido por data |

Os totais não são metas fixas: a original continua em uso. O levantamento é repetido no dia da réplica e vale o número desse dia.

## Matriz por superfície

Contratos lidos do código no commit 59d2d841, o mesmo da original e da cópia do Codex. "Provado" quer dizer que a suíte indicada passa nesta pasta com dados sintéticos.

| Superfície | Entrada | Saída | Estado aqui |
| --- | --- | --- | --- |
| Biblioteca | `GET /api/library`, `/api/metadata?path=`, `/media/<caminho>` com Range, `PUT /api/import`, `POST /api/move` | Arquivos com dono, motor, formato, tamanho e data. Detalhe por formato | Provado em `hub`. `hub/library.mjs` é igual ao da original |
| Forja 2D | `GET /api/workbench`, `POST /api/job`, tela em quadro | Projetos, receitas, resultado do comando | Provado em `hub` e `gerador-2d` |
| Forja 3D | `GET /api/workbench`, `POST /api/job`, visualizador em porta própria | Modelos, variantes, clipes, GLB, PNG, BBModel | Provado em `hub` e `gerador-3d` |
| Music | `GET /api/audio`, `POST /api/job` | Partituras, fichas, camadas, MIDI, histórico | Provado em `hub` e `audio` |
| Imagens | `GET` e `POST /api/images` | Galeria, receita, estimativa e custo | Provado em `imagem` e `imagem-ui`, sem chamada paga |
| Projetos (Kanban) | `POST /api/kanban` com ação, projeto e revisão | Quadro e revisão nova. Conflito 409 | Provado em `quadro` e `quadro-ui`. O backup passou a recusar arquivo feito por outra instalação |
| Terminal | `npm run forge -- 2d`, `3d`, `audio`, e os scripts do `package.json` | Saída e código do motor | Provado em `hub`, `audio` e nos geradores. Recusa destino na original |
| MCP | 8 ferramentas `kanban_*` e 3 `imagem_*` | JSON em texto e estruturado | Iguais, mais 4 de consulta. Provado em `quadro` e no catálogo |
| Abas do front novo | As sete áreas do estúdio | Só leitura | Provado em `estudio`. Escrita ainda sem teste |

## Contagem por dono em 28/12/2026, 15:46

| Dono | Arquivos no disco | Listados pela Biblioteca | Na galeria sem filtros | Peças no índice novo |
| --- | ---: | ---: | ---: | ---: |
| Comuns | 10.373 | 10.368 | 7.763 | 10.368 |
| medieval-runner | 6.344 | 3.174 | 2.487 | 1.445 |
| cleaners | 1.147 | 570 | 550 | 301 |
| penumbra | 248 | 176 | 144 | 122 |
| forge-assets | 16 | 6 | 5 | 3 |
| dark-fantasy | 15 | 4 | 4 | 3 |
| wallbox | 12 | 5 | 5 | 5 |
| **Total** | **18.155** | **14.303** | **10.958** | **12.247** |

Todo arquivo listado pela Biblioteca está no índice novo, sem exceção. Ficam fora do índice 362 arquivos que a Biblioteca também não lista: perfis, bibliotecas de código dos jogos, renders, referências, manifestos, receitas auxiliares, três travas e cinco arquivos ocultos. Eles precisam ser copiados mesmo assim, pelo critério 3.
