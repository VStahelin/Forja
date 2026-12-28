# Trazer a Forja nova para a pasta original

[Mapa](README.md) · [Critérios](equivalencia.md) · [Ensaio](testes/troca.md) · [Conciliação](conciliacao.md)

O acervo já está na pasta original. A troca só traz o código, por pull local do branch `reestruturacao`. A pasta de teste não recebe acervo e pode ser apagada no fim, com a confirmação do Vitor. Quem muda o nome da pasta é ele.

Não usar `reset`, `clean`, `stash` nem `checkout` que descarte arquivos. Não fazer push.

## Antes

1. Fechar o painel da original (porta 8780) e as janelas do Claude e do Codex que usam o Kanban. Elas continuam com o código antigo na memória e gravam em `~/.forja`.
2. Conferir que ninguém grava: nenhum arquivo do acervo ou de `~/.forja/kanban` mudou nos últimos minutos.
3. Ter pelo menos 8 GB livres.

## Trazer o código

No Git Bash, a partir da pasta de teste:

```bash
NOVA="/c/Users/Dicks/projects/forja"
ORIG="/c/Users/Dicks/projects/forja de assets"
JOGO="/c/Users/Dicks/projects/Medieval Runner Battle/docs/planejamento"
QUADROS="$HOME/.forja/kanban"
cd "$NOVA"

node hub/transicao/manifesto.mjs "$ORIG" .dados/troca-antes.json "$QUADROS" "$JOGO"
git -C "$ORIG" fetch "$NOVA" reestruturacao
node hub/transicao/manifesto.mjs --colisoes "$ORIG" FETCH_HEAD
```

O último comando precisa mostrar `foraDoGit` e `nosDoisLados` vazios. Se não, parar. O Git troca arquivos ignorados sem avisar.

```bash
git -C "$ORIG" tag antes-da-reestruturacao
git -C "$ORIG" merge --no-ff -m "Forja reestruturada" FETCH_HEAD
```

Se der conflito: `git -C "$ORIG" merge --abort` e avisar.

```bash
node hub/transicao/manifesto.mjs "$ORIG" .dados/troca-depois.json "$QUADROS" "$JOGO"
node hub/transicao/manifesto.mjs --comparar .dados/troca-antes.json .dados/troca-depois.json
```

`sumiram` e `mudaram` precisam ser zero.

## Quadros

```bash
cd "$ORIG"
node hub/transicao/quadros.mjs "$QUADROS"
node hub/transicao/quadros.mjs "$QUADROS" --gravar
```

O primeiro só mostra. O segundo copia para `.dados/kanban` e confere por hash. `~/.forja` não muda. Se uma janela antiga gravar depois, repetir: o quadro que só andou lá é atualizado, e o que andou nos dois lados é recusado.

## Conferir

```bash
npm run catalogo -- sincronizar
npm run projeto -- listar
npm start
```

- O painel abre em http://127.0.0.1:8790 com os mesmos projetos, e o anterior em `/antigo/`.
- Uma leitura do Kanban pelo MCP mostra a mesma revisão de `~/.forja/kanban`.
- Penumbra 2D: copiar `forja-2d/projects/penumbra` para o projeto Penumbra do acervo, sem apagar a origem e sem sobrescrever (critério 6).

## O que fica com o Vitor

- **Chave do Google:** copiar `~/.forja/google-ai-studio.env` para `.dados/google-ai-studio.env`, dentro da Forja. Sem isso, a aba Imagens abre mas não gera.
- **Reabrir** as janelas do Claude e do Codex, para carregarem o código novo.
- **Depois de renomear a pasta para `forja`:** trocar o caminho do MCP `forja-projetos` para `C:\Users\Dicks\projects\forja\hub\kanban-mcp.mjs`, no Claude e no Codex, e refazer atalhos que apontem para o nome antigo. Índice, identidade, vínculos, quadros e dependências continuam valendo. A pasta de teste ocupa esse nome hoje e precisa sair antes.

## Voltar

```bash
git -C "$ORIG" revert --no-edit -m 1 HEAD
```

O código antigo volta num commit novo, e nenhum arquivo do acervo é tocado, nem o que foi criado depois. O código antigo lê os quadros de `~/.forja`, que ficaram como estavam. O que for feito no Kanban depois da troca está em `.dados/kanban` e precisa ser copiado de volta.
