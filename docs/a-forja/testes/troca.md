# TRO · entrada na pasta original

[Índice](README.md) · [Roteiro](../troca.md)

## TRO-01 · pull, quadros, troca de nome e volta

Comando: `node --test hub/transicao/ensaio.test.mjs`. Rodar direto, fora do inicializador, porque o clone precisa ficar numa pasta temporária fora da Forja. Usa o último commit deste branch, então confirmar as mudanças antes.

Monta uma Forja antiga em `59d2d841` numa pasta chamada `forja de assets`, com um commit só dela, um arquivo mudado sem commit, arquivos novos, um `.bak` ignorado, quadro, vínculo e backup dentro de um jogo falso.

| Etapa | Esperado |
| --- | --- |
| Pull local | Nenhuma colisão, nenhum arquivo some ou muda |
| Quadros | Simular não grava. A cópia confere, acompanha a origem e recusa quando os dois lados mudaram |
| MCP e terminal | Projeto criado, peças listadas, quadro na revisão certa, backup gravado no jogo |
| Pasta renomeada para `forja` | Mesmos projetos, mesmos IDs de peça, mesmo quadro, sem sincronizar de novo |
| Volta por `git revert` | Código igual ao da tag, todos os arquivos presentes, inclusive um criado depois da troca |

28/12/2026: primeira execução falhou por um filtro errado no próprio teste. A segunda falhou porque a mudança do importador ainda não tinha commit. Depois disso, passou.

Falhas do código achadas ao preparar o ensaio e corrigidas:

- A proteção citava a pasta `forja de assets` pelo nome e recusaria a própria Forja depois do pull. Agora reconhece outra Forja pelo conteúdo.
- A identidade da biblioteca e o índice guardavam o caminho completo e quebrariam ao renomear. Agora usam o caminho relativo.

Não coberto: troca de nome com o painel aberto e registro real do MCP.

## TRO-02 · troca real na pasta original · passou

28/12/2026, das 18:04 às 18:15, com autorização do Vitor. Nenhum arquivo do acervo ou quadro tinha mudado na meia hora anterior. Havia janelas antigas abertas, paradas, e o painel antigo seguia na porta 8780.

| Conferência | Resultado |
| --- | --- |
| Colisões antes do pull | 0 fora do Git, 0 nos dois lados, 154 arquivos de código entrando |
| Pull local | Commit `29c1832e`, sem conflito e sem push. Volta pela tag `antes-da-reestruturacao` |
| Arquivos por hash, antes e depois | 22.564 iguais, 0 sumiram, 0 mudaram: 17.512 do acervo, 5.047 ignorados, 5 de quadros e backup |
| Quadros | 4 arquivos copiados e conferidos. Medieval Runner na revisão 628 com 241 cards, forge-assets na 4 com 1 card, iguais aos de `~/.forja` |
| Penumbra 2D | 57 arquivos copiados e iguais por hash, receitas sem erro de tipo. A origem ficou |
| Catálogo | 6 projetos, 12.272 peças, 17.975 arquivos |
| Painel na 8790 | Biblioteca, bancada 3D e Kanban abrem com o acervo real, sem erro na página. `/antigo/` respondia nesta data e saiu depois, em [PAR-08](paridade-front.md#par-08-rodada-única) |
| MCP | Lista os 6 projetos, acha peças do Medieval Runner e do Penumbra e lê os quadros |

`hub`, `integracao` e `projetos` passam nesta pasta. AMB-04, de `projetos`, usa a porta 8790: feche o painel antes de rodar. Ele também supunha que a pasta não tinha quadros, e agora confere que os existentes não mudam. Às 18:08 uma janela antiga criou um card em `~/.forja`, e a importação foi repetida: revisão 629, 242 cards.

O catálogo deixou de fora 11 itens com nome reservado ou oculto. Eles continuam no disco, e a lista deles não foi levantada.

Pendente: gerar imagem com a chave real, Godot e Blender reais, troca de nome da pasta.
