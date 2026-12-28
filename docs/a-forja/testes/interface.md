# UI · validação da interface

[Índice](README.md) · [Retomada geral](../retomada.md)

| Caso | Procedimento | Esperado |
| --- | --- | --- |
| UI-01 | `node hub/estudio/estudio.test.mjs` | Piloto em leitura, sem acesso externo ou gravação, sete áreas e HTML offline. |
| UI-02 | `node hub/estudio/replica.test.mjs` | Navegador com respostas de réplica sintética em memória. Criar projeto, configurar, importar, abrir prévias e verificar payloads por dono. |
| UI-03 | `node --test hub/estudio/bancadas.test.mjs` | Visualizadores presos ao projeto e à peça aberta, frame não confirmado escondido, queda de motor isolada e comandos 2D pela tela. |
| UI-04 | `node --test hub/estudio/midia.test.mjs` | Imagens com valor confirmado, dono do pedido, rascunho e envio incerto, com Google falso. Music com geração, camadas e parada ao trocar de projeto. |
| UI-05 | `node --test hub/estudio/quadro.test.mjs` | Quadro no front novo: hierarquia por teclado, rascunho, conflito, backup e restauração confirmada, em pasta de jogo temporária. |
| UI-10 | `node --test hub/estudio/paridade.test.mjs` | 13 telas em 1280, 768, 360 e zoom de 200%: sem sobra lateral, contraste, nomes, alvo de toque, foco e falhas. |
| UI-06 | `node --test hub/estudio/replica.test.mjs` | Identidade própria, todo botão com nome e nenhum texto do acervo ou da fase de testes. |
| UI-07 | Mesmo comando de UI-06 | Endereço, voltar e avançar, duas janelas, links antigos, rascunho e comando em segundo plano. |
| UI-08 | `node --test hub/estudio/brilho.test.mjs` | Cor de BBModel e GLB, claro, médio e escuro, na miniatura e na prévia, dentro da faixa da textura e sem estourar. |
| UI-14 | `node --test hub/estudio/ordem.test.mjs` | Ordenar 1.500 imagens por nome, data, tamanho e dimensões, nos dois sentidos, em grade e lista, sem repetir nem pular. Filtros por período e tamanho, escolha por área e peça aberta mantida. |
| UI-09 | `node --test hub/estudio/rolagem.test.mjs` | 1.250 modelos rolados até o fim e de volta, sem repetir nem pular, com memória estável, foco, teclado, posição ao voltar e nova tentativa de prévia. |

Desde 28/12/2026, UI-02 a UI-07 usam o painel de verdade (`hub/server.mjs`) em sessão isolada, no lugar das respostas em memória previstas antes. Assim o teste cobre também o servidor.

## Execuções

Registro aberto antes do primeiro teste. As entradas a seguir preservam falhas e correções na ordem.

### UI-01 · execução 1 no clone · falhou

`node hub/runtime/suite.mjs estudio` em 28/12/2026, Windows, Node 20.20.2. Esperado o piloto abrir em leitura. Obtido ENOENT em `hub/estudio/server.mjs`, linha 11, ao resolver `Assets Libary`, que está fora da pasta por sparse-checkout. O servidor fixa essa pasta e ignora `ASSET_LIBRARY_ROOT`, e o teste espera os projetos reais `medieval-runner` e `penumbra`. Nada foi contornado. Próximo passo: na integração do front (5.2 e 5.3), aceitar a raiz da sessão e criar uma amostra sintética com os mesmos casos. UI-02 a UI-05 dependem de `hub/estudio/replica.test.mjs`, que não existe.

### UI-01 · execução 2 · passou

`node hub/runtime/suite.mjs estudio` em 28/12/2026. O servidor do estúdio passou a respeitar `ASSET_LIBRARY_ROOT`, e `hub/estudio/acervo.mjs` gera 65 arquivos sintéticos com os casos que o teste usa: os projetos `medieval-runner` e `penumbra`, mais de uma página na Biblioteca, imagem de IA, áudio, modelo com o clipe `Idle` e itens comuns. Nenhuma verificação saiu. Entrou uma: a listagem tem exatamente os arquivos gerados. Obtido: sete áreas, seis larguras e modo offline em 4 s. UI-02 a UI-05 continuam sem teste.

### UI-01 · execução 3 · passou

28/12/2026. O piloto em leitura agora abre em Projetos quando não há endereço nem visita anterior. O teste acompanha essa regra.

### UI-06 e UI-07 · passaram na quarta execução

`node --test --test-concurrency=1 hub/estudio/replica.test.mjs` em 28/12/2026. O front novo abre em `/estudio/` no painel, ao lado do atual.

Falhas corrigidas antes de passar: projeto sem cadastro mostrava o ID no lugar do nome, e o rascunho de projeto novo ficava preso ao projeto aberto na hora, sem voltar depois de recarregar.

### UI-02 · Biblioteca · passou

28/12/2026. As 109 amostras do E0 foram recriadas com os mesmos caminhos e conteúdo sintético. 105 são achadas pela busca com auxiliares ligados. As outras quatro são três travas e um `.editorconfig`, que o critério 5 da [equivalência](../equivalencia.md) deixa de fora. O teste também cobre filtro por pasta, categoria e formato, prévia de TGA, fumaça em sequência, máscara, dependências, importação privada sem sobrescrever, mover, baixar e recusa de caminho fora do projeto.

Falhas e correções:

- 42 amostras não apareciam, porque a leitura antiga só lista `assets/`. Receitas, perfis, referências, renders e bibliotecas de código entram agora com `GET /api/library?apoio=1`, só para leitura e só em auxiliares. A resposta sem o parâmetro não inclui esses arquivos.
- A importação falhou porque o `project.json` da amostra não era JSON. Erro do teste, corrigido nele.
- CAT-07 esperava o importado do projeto só no índice novo. Ele agora aparece também na Biblioteca, e o teste acompanha.

### UI-08 · brilho dos modelos · passou

28/12/2026. Vitor viu modelos com o branco lavado. Causa: `hub/ui/model.js` tinha luz própria, com hemisfério 1,5 e direcional 1,7. O visualizador usa ambiente 0,7, principal 0,6 e preenchimento 0,3. Além disso, a saída de cor nunca mudava para sRGB no GLB, então o GLB ficava escuro e saturado enquanto o BBModel estourava. Os materiais já eram os mesmos.

Correção: a luz e a saída de cor ficam em `ForgeRender`, no `scene_setup.js` do visualizador, e miniatura, prévia e bancada usam essas funções. As miniaturas do catálogo do visualizador tinham uma luz um pouco mais forte (0,8 e 0,75) e passaram a usar a mesma. A miniatura também ganhou margem, porque cortava a base do modelo.

O teste reprova o código anterior, com 100% da face clara estourada, e passa no novo. Captura com cinco modelos do Vitor, copiados só para a pasta temporária:

![Antes, depois e visualizador atual](brilho-comparacao.png)

### UI-09 · rolagem contínua · passou

28/12/2026. Pedido do Vitor: sem páginas. O catálogo já chega inteiro numa resposta, então a lista é virtual em vez de buscar lotes. A barra tem o tamanho de todos os itens e só as linhas próximas da tela existem na página. Vale para a Biblioteca, em grade e lista, e para as colunas do 2D, 3D, Music e Imagens.

Medido com 1.250 modelos: no máximo 55 peças na página, 5,2 MB de memória antes e 5,5 MB depois de três idas e voltas, dois contextos WebGL (miniaturas e prévia aberta). Não há lote para falhar. A falha possível é a da leitura do catálogo, com “Tentar novamente”, ou a de uma miniatura, com “Tentar prévias de novo”.

Falha encontrada: ordenar por nome não separava os modelos, porque todos os arquivos se chamam `model.bbmodel`. A ordem passou a usar o nome mostrado na tela.

### UI-14 · ordem e filtros · escrito, a executar na rodada única

28/12/2026. Pedido do Vitor: ordenar por nome, data, tamanho e mais, em cima da lista. O controle fica na barra de cima da Biblioteca, 2D, 3D, Music e Imagens, com um botão para inverter. A ordem vale para a lista inteira, com desempate por nome e caminho. Quem não tem o dado fica no fim nos dois sentidos. Cada área lembra a própria escolha.

Dimensões e duração vêm do índice, em `GET /api/v1/medidas`. O índice passou a medir também OGG, JPG e TGA, então a primeira sincronização relê esses arquivos uma vez. MP3 e FLAC ainda não têm duração e vão para o fim.

Conferido só que as páginas abrem e ordenam sem erro, com acervo de exemplo e em 390 px de largura. Trocar a ordem levou de 80 a 430 ms com 1.503 arquivos.

### Demonstração

`node hub/estudio/vitrine.mjs` abre o painel com acervo e quadro de exemplo em `http://127.0.0.1:8797/estudio/`, sem biblioteca real e sem rede. Aceita uma pasta de modelos para juntar ao exemplo.

### UI-03 · bancadas 2D e 3D · passou

28/12/2026. O front novo esperava uma confirmação que os visualizadores nunca enviavam, e o botão “Visualizador completo” ficava em “Confirmando projeto”. A resposta entrou em `ForgeSession.studio()`, no código compartilhado `forge-session.js`, publicado nos dois com `npm run sync:viewer-runtime`. Aberto fora do front novo, cada visualizador continua como antes.

- O visualizador abre na peça escolhida, sem seletor de projeto, e só lista o projeto ativo. A sessão guardada do 2D passou a ser por projeto.
- O frame só aparece depois de confirmar origem, projeto e identificador da abertura. Falha mostra o motivo e “Tentar de novo”. Os visualizadores só leem, então nada é gravado por eles.
- Motor derrubado: Biblioteca e 2D seguem abertos e o 3D sobe de novo ao ser reaberto.
- Projeto sem motor 3D mostra como ativar, em vez de HTTP 404.

Falhas encontradas e corrigidas: ao confirmar, a página movia o frame e o recarregava sem fim; o painel do frame não ocupava a altura; um erro ao abrir o Kanban ficava escondido atrás de “Carregando…”.

Na primeira rodada, com seis suítes ao mesmo tempo, dois testes estouraram o tempo (um de UI-03 e `test_viewer_session.py`). Repetidos sozinhos, passaram: 3 de 3 e 84 de 84 arquivos. Não testado aqui: exportação para Godot e Blender reais.

Correção em 28/12/2026: dentro do front novo, o texto de “Reproduzir” ficava escuro sobre fundo escuro. O botão agora usa a cor de destaque, e o teste mede o contraste.

### UI-04 · Music e Imagens · passou

28/12/2026. A aba Imagens usa a mesma tela do painel anterior (`hub/ui/images.js`), presa ao projeto ativo. Gerar passou a pedir um segundo clique, com o projeto e o valor máximo. Clique duplo só abre a pergunta, e mudar tamanho, texto, referência ou projeto desfaz a pergunta. Nenhuma chamada real foi feita.

- O rascunho fica por projeto e guarda o ID do pedido. Sair, recarregar e repetir um envio sem resposta não gera segunda cobrança: só depois de “Já conferi a conta, liberar”. As imagens de referência não entram no rascunho.
- Pedido demorado com troca de projeto: o arquivo e o aviso ficam com o projeto que pediu.
- A lista de arquivos é relida em segundo plano ao fechar um painel que salvou algo, sem travar a tela.
- Música: gerar pela partitura, desligar camada tocando e parar ao trocar de projeto, no painel e na prévia simples.

Falha encontrada: a primeira versão da releitura bloqueava cliques por um instante. Passou a ser silenciosa.

### UI-05 · Kanban · passou

28/12/2026. O quadro usa a mesma tela do painel anterior (`hub/ui/kanban.js`), preso ao projeto ativo.

- Texto não salvo fica guardado por card, na aba do navegador. Aparece numa faixa acima do quadro depois de fechar, trocar de projeto ou recarregar. “Cancelar” é o que descarta, com pergunta.
- Se outra pessoa mudou a descrição, salvar avisa primeiro e só troca no segundo “Salvar”.
- Restaurar pede confirmação e é recusado quando há mudança que a tela ainda não leu.

Falhas encontradas e corrigidas: dentro do front novo, a atualização automática não percebia que alguém digitava e podia apagar o título em edição; depois de um conflito, o aviso aparecia duas vezes. `quadro-ui`, do painel anterior, continua passando.

### UI-10 · Paridade · passou

28/12/2026. Com `UI_CAPTURAS=<pasta>`, o teste salva as 52 capturas.

Primeira execução: contraste, nomes e largura já passavam. Falhavam alvos de toque menores que 44 px na barra, nos filtros, no Kanban, no Music e em Imagens. Corrigido só para telas de toque. Nas capturas, o botão de abrir projeto ficava fora da tela em 360 e 768: a tabela agora esconde as contagens em tela estreita.

Outra falha corrigida: com o catálogo fora do ar na abertura, “Tentar novamente” perdia o endereço pedido.

A raiz do painel passou a abrir o front novo, com os links antigos valendo. O anterior fica em `/antigo/`. A suíte `front` só executava o primeiro arquivo desde que foi criada. Corrigida, roda os sete, e nela apareceu uma importação faltando em UI-02.

O teste não mede contraste sobre imagem ou gradiente, nem dentro dos quadros 2D e 3D.

## Retomada

Implementação em curso no front de `hub/estudio`. Não iniciar a instalação original nem usar o quadro pessoal. Confirmar as capacidades da réplica antes de ensaiar escritas.

## UI-16 Barra sem rolagem lateral e leitura mais rápida

Execução em 28/12/2026, no branch `front-unico`.

| Comando | Esperado | Obtido |
| --- | --- | --- |
| `node --test --test-name-pattern=UI-16 hub/estudio/tres.test.mjs` | Em 1024, 1256, 1440 e 1920 px, nas áreas de peças e no Kanban, nenhuma barra rola para o lado. Ordem, inversão, grade, lista e inspetor ficam à vista e clicáveis com o inspetor aberto e fechado e com os filtros abertos | Passou |
| Suítes front-1, front-2, front-3, estudio, catalogo e hub | Sem regressão | Passaram, com UI-14 e UI-15 repetidos depois de corrigir o teste |

A barra não quebrava de linha e escondia o botão de lista em 1256 px. Agora quebra, e contagem, grade, lista e inspetor andam juntos à direita.

Cada área esperava 2,5 s pela leitura do acervo, que consultava os arquivos um por um. A leitura agora consulta os itens de cada pasta ao mesmo tempo. Os 6 s medidos antes vinham de abrir seis áreas de uma vez.

UI-14 parava no meio porque a atualização automática trocava a lista durante a varredura. O teste passou a seguir a lista atual. UI-15 comparava a câmera sem folga para 0,01 de arredondamento.
