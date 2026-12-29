# Forja de Assets

Painel local para navegar pelo acervo e usar as forjas 2D, 3D e de áudio. As peças 3D e 2D, os efeitos e as músicas abrem na própria tela, com os comandos no inspetor à direita.

> [!WARNING]
> **Gerar imagens por prompt é pago por uso.** A aba Imagens, `npm run imagem` e a ferramenta `imagem_gerar` do MCP cobram cada imagem na conta do Google AI Studio do dono da chave. Com a fonte ElevenLabs, gastam créditos do plano de quem entrou. Veja os valores em [Imagens por prompt](#imagens-por-prompt).

## Abrir o painel

Na raiz do workspace, execute:

```powershell
npm start
```

Abra [A Forja](http://127.0.0.1:8790/). Há um servidor só: rodar `npm start` de novo mostra o endereço que já está aberto. Com `npm start -- --abrir`, o navegador abre junto. O serviço liga os geradores 2D e 3D em loopback, quando são necessários, e usa as dependências dos geradores. Em outra máquina, prepare primeiro o [2D](forja-2d/README.md) com Node.js 20+ e Chromium e o [3D](forja-3d/README.md) com Python 3.12. Para a aba **Forja Music**, siga o [README da Forja Music](forja-music/README.md), que também explica como conectar o Suno e o ElevenLabs. O painel lê as mudanças da biblioteca e permite atualizar o catálogo. A geração de assets usa os comandos da raiz, descritos abaixo.

## Onde ficam os arquivos

```text
Assets Libary/
  Animations/          # Rigs e animações na interface
  FX/
  Masks/
  Models/
  Smokes/
  Sounds/
  Textures/
  VFX/
  Voices/
  generated/
    projects/
      <id-do-projeto>/
        2d/
          source/
          assets/
        3d/
          project.json
          scripts/
          assets/
        audio/
          source/
          assets/
```

O painel usa a pasta existente `Assets Libary` e também reconhece `Assets Library`. A variável `ASSET_LIBRARY_ROOT` pode indicar outro caminho. As pastas do primeiro nível aparecem como abas. Os arquivos criados pelas forjas aparecem em **Gerados**, agrupados pelo ID compartilhado do jogo. O acervo permite importar arquivos e pastas, renomear ou mover itens importados e baixar o arquivo original. Use **Mostrar arquivos auxiliares** para mostrar itens como licenças e formatos associados.

Um clique em um cartão de modelo carrega a prévia e os metadados à direita. **Ver detalhes** ou clique duplo abre o inspetor da Forja 3D, com texturas registradas, animações, hierarquia, rig, visual e detalhes. **Rigs e animações** organiza os clipes por GLB ou glTF e os reproduz no rig original do pacote. **Sons** e **Vozes** têm reprodução na lista. **Fumaça** e **VFX** reproduzem sequências e atlas reconhecidos pelo nome.

**FX** abre as cenas de efeitos Godot em um palco WebGL com câmera orbital, repetição e velocidade ajustável. A prévia lê emissores, malhas e parâmetros dos materiais das cenas. Shaders e scripts do pacote têm sua execução original no Godot. Use **Mostrar arquivos do pacote** para consultar a cena e suas dependências.

**Forja Music** é um player com as músicas, vozes e efeitos dos jogos e do acervo. Busque ou filtre por tag, como taverna, calma ou Suno. Clique no nome de uma música para ver o detalhe: partitura, conferência e camadas, que ligam e desligam com ela tocando. **Andamento** mostra o que o agente está gerando naquele momento.

## Sonoplastia e serviços locais

O `npm start` inicia o painel. Os serviços 2D e 3D ligam na primeira vez que uma peça precisa deles. A biblioteca, o quadro de projetos, as imagens e a aba Music usam o servidor do painel. Os comandos de áudio executam o Python sob demanda e funcionam com o painel fechado. O [MCP de projetos](#agentes-via-mcp) é iniciado pelo cliente de agentes. O Blender e seu complemento são independentes.

Após [instalar a Forja Music](forja-music/README.md#instalar), procure no acervo, [crie o efeito](forja-music/docs/criar-efeitos.md), [edite a gravação](forja-music/docs/sonoplastia.md) e [misture a cena](forja-music/docs/mesa.md). Os controles avançados ficam na linha de comando.

```powershell
npm run forge -- audio criar "a horse neighing" cavalo.wav
npm run forge -- audio editar cavalo.wav patio.wav --earshot horse/trot -5 0.05 --pico -3
npm run forge -- audio conferir patio.wav --sem-loop
```

## Comandos para agentes

A lista completa de skills, comandos e acervo está em [O que a Forja tem](AGENTS.md#o-que-a-forja-tem).

Use o mesmo ID no 2D e no 3D para juntar as duas partes do jogo em `generated/projects/<id>/`. Rode estes comandos na raiz do workspace:

```powershell
npm run forge -- 2d new-project meu-jogo --style
npm run forge -- 2d new-asset meu-jogo icons/chave --engine pixel
npm run forge -- 2d check meu-jogo
npm run forge -- 2d export meu-jogo icons/chave

npm run forge -- 3d init meu-jogo --asset luminaria
npm run forge -- 3d model meu-jogo --asset luminaria
npm run forge -- 3d uv meu-jogo --asset luminaria
npm run forge -- 3d texture meu-jogo --asset luminaria
npm run forge -- 3d export meu-jogo --asset luminaria

npm run forge -- audio novo meu-jogo tema_da_vila
npm run forge -- audio tocar meu-jogo tema_da_vila
```

Abra a receita registrada e edite a geometria ou o desenho antes de gerar. As etapas 3D são independentes e operam sobre o BBModel atual. Veja o [fluxo para agentes](AGENTS.md) e o [pipeline 3D](forja-3d/docs/pipeline.md). Para comandos 3D que recebem caminhos e argumentos próprios, use `npm run forge -- 3d raw <argumentos>`.

`npm run adopt` copia projetos antigos para a biblioteca central quando a pasta de destino está livre. Os projetos antigos permanecem disponíveis como cópias. `npm test` verifica os dois geradores e o painel com um projeto temporário.

O logo em pixel art tem uma receita de 64 × 64 no projeto `forge-assets` da biblioteca. O PNG aparece em **Gerados**.

## Imagens por prompt

> [!WARNING]
> **Pago por uso.** Cada imagem gerada é cobrada, inclusive as que você descartar. Não há nível gratuito.

| Tamanho | Estimativa por imagem |
| --- | --- |
| 1K | US$ 0,038 a 0,064 |
| 2K | US$ 0,054 a 0,080 |
| 4K | US$ 0,117 a 0,143 |
| 8K | US$ 0,344 a 0,370 |

A estimativa soma o [preço da imagem](https://ai.google.dev/gemini-api/docs/pricing), conferido em 26/12/2026, e de US$ 0,004 a 0,03 de raciocínio do modelo, a faixa medida nas primeiras gerações. Cada referência acrescenta perto de US$ 0,002, e pedidos com referência costumam ficar perto do valor maior. O painel mostra a estimativa antes de gerar e o custo depois, calculado pelo uso que o Google informa. O valor final é o da fatura do Google.

São grátis: o comando sem `--gerar`, `--conferir`, `npm run imagem:testar`, `imagem_estimar`, `imagem_listar` e ver ou baixar imagens prontas.

Abra [Imagens](http://127.0.0.1:8790/#imagens), escolha o projeto, descreva a imagem e use **Gerar imagem**. O PNG e a receita com o prompt ficam em `generated/projects/<projeto>/2d/assets/ia/` e aparecem também na Biblioteca. Um nome repetido ganha um número. Para editar uma imagem ou seguir um estilo, adicione referências ou use **Usar como referência** numa imagem já gerada.

O mesmo pelo terminal:

```powershell
npm run imagem -- meu-jogo icones/pocao "poção vermelha em frasco redondo, pixel art" --transparente --gerar
npm run imagem -- meu-jogo icones/pocao_azul "troque o líquido por azul" --referencia pocao.png
npm run imagem -- meu-jogo cenas/ponte --prompt-arquivo ponte.txt --gerar
```

Só cobra com `--gerar` no fim do comando. Sem ele, mostra o pedido e a estimativa. No Windows, o npm corta o comando na primeira quebra de linha: para um prompt com mais de uma linha, salve o texto e use `--prompt-arquivo`.

Agentes usam `imagem_estimar`, `imagem_gerar` (paga) e `imagem_listar` no [MCP `a-forja`](#agentes-via-mcp), com o painel aberto ou fechado.

O modelo é o Nano Banana 3 (`gemini-nano-banana-3`). As imagens saem com a marca invisível SynthID do Google.

A chave do [Google AI Studio](https://aistudio.google.com/api-keys) fica em `.dados/google-ai-studio.env`, ignorado pelo Git, na linha `GEMINI_API_KEY=<chave>`. Para trocar, abra o arquivo, cole a nova e salve. Não precisa reiniciar o painel. Confira sem custo com `npm run imagem -- --conferir`.

### Fonte ElevenLabs

> [!NOTE]
> **O login real ainda não foi testado.** Os testes usam um servidor falso. O ElevenLabs pode recusar o retorno em `127.0.0.1`.

Na aba Imagens, escolha a fonte **Google** ou **ElevenLabs**. O Google é o padrão. No ElevenLabs, a Forja usa o servidor MCP oficial (`https://api.elevenlabs.io/v1/mcp-creative`) com o seu login, sem chave, e cada imagem gasta créditos do seu plano.

1. Com o painel na porta 8790, escolha ElevenLabs e use **Entrar com ElevenLabs**. O site deles abre em outra aba.
2. Escolha o modelo, o tamanho e a proporção. O custo em créditos vem do ElevenLabs, sem gastar.
3. Confirme. Se as referências encarecerem o pedido, a Forja para e pede outra confirmação.

```powershell
npm run imagem -- meu-jogo icones/pocao "poção vermelha" --fonte elevenlabs --modelo flux-3-image
npm run imagem -- meu-jogo icones/pocao "poção vermelha" --fonte elevenlabs --maximo-creditos 200 --gerar
```

O primeiro só simula. `--maximo-creditos` impede a geração se a estimativa passar do valor. No MCP, use `fonte: "elevenlabs"` em `imagem_estimar` e `imagem_gerar`, com `maximo_creditos`.

- **Arquivo:** fica na mesma pasta, em PNG, JPG ou WebP, como o modelo devolver. A receita guarda a fonte, os créditos e o Flow.
- **Sem resposta:** a Forja nunca repete a geração sozinha. O pedido fica pendente, com o link do Flow quando ele existe. Confira a conta e libere.
- **Acesso:** fica em `.dados/elevenlabs.json`, fora do Git. Para sair, apague esse arquivo e revogue o acesso na conta do ElevenLabs.
- **Documento de identificação:** o [JSON público](https://vstahelin.github.io/Forja/oauth/elevenlabs.json), sem segredo, com o retorno fixo `http://127.0.0.1:8790/oauth/elevenlabs`. O `client_id` dentro dele é o próprio endereço, repetido em `hub/elevenlabs.json`. Com esse campo vazio, a tela mostra **ElevenLabs ainda não ligado** e nada é conectado.

Teste sem gastar com `npm run imagem:testar` ou `node hub/runtime/suite.mjs imagem-elevenlabs`.

## Projetos e Kanban local

Abra [Projetos](http://127.0.0.1:8790/#projetos) depois de iniciar a Forja com `npm start`. Na primeira instalação ou após atualizar as dependências, rode `npm ci` na raiz. Use o seletor para trocar de projeto ou o botão + para abrir um identificador novo. O primeiro card salva o quadro.

- Arraste cards para mudar de coluna ou reordenar. No teclado e no celular, abra o card e altere a coluna.
- Os épicos ficam na faixa acima das colunas, com o progresso das tarefas. O funil de um épico mostra só as tarefas dele.
- Em **Planejamento**, escolha ver tudo ou só épicos, tarefas ou subtarefas. Em **Tudo**, as subtarefas aparecem dentro da tarefa.
- Abra um épico e use **Adicionar tarefa**. Dentro de uma tarefa, use **Adicionar subtarefa**. Tarefas independentes também são aceitas.
- No card aberto, os campos são salvos ao mudar. A descrição e os comentários têm botão próprio.
- A descrição aparece em Markdown. Clique duas vezes nela para editar. Os comentários aceitam Markdown e registram o nome e a data. HTML incorporado e imagens remotas ficam desativados.
- Use **Arquivados** para recuperar um card. Antes de arquivar um pai, arquive ou mova os filhos ativos.

### Dados locais e backup

O quadro fica em `.dados/kanban/<projeto>.json`, ignorado pelo Git. O painel e o MCP compartilham o mesmo usuário do sistema. O histórico da própria máquina não acompanha um clone. O nome do responsável é texto livre.

Vincule a pasta local uma vez por máquina. Na raiz da Forja, para o Medieval Runner Battle na pasta vizinha, rode

```powershell
npm run quadro:vincular -- medieval-runner "../Medieval Runner Battle"
```

Em **Backups → Salvar JSON**, o quadro completo vai para `docs/planejamento/kanban-medieval-runner.json` dentro do jogo. Para versionar, faça o commit desse arquivo no repositório do jogo. Revise os comentários e demais dados pessoais antes de compartilhar. Em outra máquina, vincule a pasta e use **Restaurar JSON**. O arquivo precisa pertencer ao mesmo projeto. A restauração guarda a versão local anterior em `.dados/kanban/<projeto>.previous.json`. Um backup anterior substituído também é preservado em `<projeto>.previous-backup.json`.

### Agentes via MCP

O processo local usa stdio e funciona mesmo com o painel fechado. Para registrar no Codex pelo PowerShell na raiz da Forja

```powershell
codex mcp add a-forja -- node (Resolve-Path ./hub/kanban-mcp.mjs).Path
```

Em outros clientes, use o comando `node` com o caminho absoluto de `hub/kanban-mcp.mjs` como único argumento. As ferramentas são `kanban_list`, `kanban_read`, `kanban_create`, `kanban_update`, `kanban_move`, `kanban_comment`, `kanban_backup`, `kanban_restore`, `imagem_estimar`, `imagem_gerar` e `imagem_listar`. **`imagem_gerar` é paga por uso.** No `kanban_read`, use `status`, `parent` ou `ids` para receber só parte do quadro e `summary: true` para uma linha por card. Sem filtro, vem o quadro inteiro. Criar, editar, mover e comentar devolvem só o card alterado, resumido, e a revisão nova em `board.revision`. Use a revisão mais recente do quadro em cada escrita. Se houver conflito, releia o card antes de aplicar as mudanças. O servidor não executa comandos Git.

Para testar, rode `npm run quadro:testar` e `node hub/runtime/suite.mjs quadro-ui`. O segundo teste usa o Chromium do Playwright ou o executável indicado em `FORGE_BROWSER`. Ambos usam quadros temporários.
