# LEV · levantamento da instalação original

[Índice das suítes](README.md) · [Retomada geral](../retomada.md) · [Critérios de equivalência](../equivalencia.md)

Só leitura de `C:\Users\Dicks\projects\forja de assets` e da cópia do Codex (worktree 1328). O painel da original não foi iniciado nem consultado. Nenhuma chave e nenhum quadro foi aberto.

```powershell
node hub/levantamento/levantar.mjs "C:\Users\Dicks\projects\forja de assets" "C:\Users\Dicks\.codex\worktrees\1328\forja de assets"
node hub/levantamento/medir-catalogo.mjs "C:\Users\Dicks\projects\forja de assets\Assets Libary" .dados\levantamento\catalogo
```

Os manifestos completos, com SHA-256 de cada arquivo, ficam em `.dados/levantamento/<instante>/`, fora do Git.

| Caso | Esperado | Obtido em 28/12/2026 |
| --- | --- | --- |
| LEV-01 origem | Processos, portas e variáveis sem segredos. Cada contador com escopo, filtro e instante | Passou, com os limites abaixo |
| LEV-02 inventário | Duas passagens iguais, saldo explicado | Passou. As passagens de 15:44 e 15:45 deram o mesmo caminho, hash, dono e papel nas sete raízes, sem arquivo instável. 42 s cada |
| LEV-03 sem alteração | Mesma lista, tamanho e data antes e depois, e mesmo índice do Git | Passou nas duas passagens e na medição do catálogo |
| LEV-04 primeira leitura do catálogo | Tempo medido com o índice só nesta pasta | 7,5 s para 17.920 arquivos e 12.247 peças. Repetir sem mudança leva 2,6 s, e a primeira consulta, 6 ms. Pico de 211 MB de memória, índice de 18 MB |

LEV-04 leu 2,25 GB com o disco possivelmente em cache, porque o acervo está em uso. Depois de reiniciar o PC, pode demorar mais.

## Origem (0.1)

| O que | Medido |
| --- | --- |
| Painel da original | Aberto desde 12:44, portas 8780 e 5174, com visualizador 3D em porta variável |
| Conectores de quadro | 11 processos do MCP da original, um por conversa aberta |
| Piloto do Codex | Porta 8796, na cópia 1328 |
| Raiz do acervo | `Assets Libary`. Não existe `Assets Library`, então não há raiz dupla |
| Variáveis da Forja no usuário e na máquina | Nenhuma |

Contagem do painel, feita com o próprio código de listagem da original, sem busca, pacote, origem ou categoria:

| Raiz | Instante | Listados | Galeria | Gerados |
| --- | --- | ---: | ---: | ---: |
| Original | 15:45:32 | 14.303 | 10.958 | 3.195 |
| Cópia 1328 | 15:45:34 | 13.656 | 10.950 | 3.190 |

Leituras indisponíveis: a janela do navegador de Vitor e seus filtros salvos, e as variáveis internas dos processos já abertos. A raiz do painel é inferida do visualizador que ele abriu, porque a linha de comando dele não traz o caminho.

## Inventário (0.2)

No disco da original há 18.169 arquivos, 2,25 GB: 18.155 no inventário e 14 fora dele (12 `.pyc`, o histórico de áudio e uma exportação temporária).

**Original contra a cópia 1328.** 16.521 iguais, 886 só com quebra de linha diferente, 92 com conteúdo diferente e 656 só na original. Nada existe só na cópia.

- Os 656 são 639 backups `.bak`, 3 travas e 14 arquivos novos: três da pasta `Outros/quadro-medieval-runner`, o espantalho (modelo, textura, GLB e receitas), duas texturas das casas em fileira e o lote dos hamsters.
- Os 92 são trabalho feito na original depois da cópia, quase todo nos hamsters, casas em fileira, braseiro e dragão. Um é do Penumbra: `cuspidor/pre-conexao.bbmodel`.

**Original contra o Git dela.** 4 arquivos alterados e 489 novos sem commit, todos do medieval-runner. Outros 645 são ignorados pelo Git, a maioria backup. Um clone não traz esses arquivos, então a migração precisa partir do disco. O código não tem mudança local.

**Pastas antigas dos geradores.**

| Pasta | Contra o acervo central |
| --- | --- |
| `forja-2d/projects/penumbra` | 57 arquivos que não existem no acervo: 25 imagens, 30 receitas, `AGENTS.md` e `STYLE.md`. As receitas só dependem do núcleo da Forja 2D (`@core` e `@core/pixel`) e de arquivos da própria pasta |
| `forja-2d/projects/cleaners` e `dark-fantasy` | 224 e 4, todos iguais |
| `forja-3d/projects/cleaners` | 923 iguais, 188 backups e 1 trava |
| `forja-3d/projects/dark-fantasy` | 11 iguais, 2 backups e 1 trava |

**Dependências.** 6 arquivos citam outros que não existem: o `project.json` do medieval-runner aponta 77 `texture.png` ausentes, e cinco fichas de áudio citam uma camada `base` sem arquivo. Já é assim na original e não deve ser corrigido na migração. Há 7.874 itens comuns sem licença na própria pasta, a conferir.

## Próximo passo

Vitor aprovar os [critérios de equivalência](../equivalencia.md). Repetir o levantamento no dia da réplica.
