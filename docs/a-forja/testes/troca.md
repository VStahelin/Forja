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
