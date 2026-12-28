# A Forja · Estúdio em teste

[Abrir o acervo local](http://127.0.0.1:8797/) · [Abrir demonstração](http://127.0.0.1:8797/?demo) · [Índice](README.md) · [Especificação de destino](interface.md)

![Biblioteca no desktop](biblioteca.png)

## Acesso e fronteiras

Para reabrir depois de encerrar o servidor, usar Node 20+ na raiz deste worktree. Nenhuma instalação npm é necessária para navegar. A porta padrão é 8797. Se ocupada, definir `$env:ESTUDIO_PORT='8798'` apenas na nova janela do PowerShell e usar o endereço impresso. Encerrar com Ctrl+C no terminal que iniciou essa instância.

```powershell
node hub/estudio/server.mjs
```

Abrir diretamente o [HTML](../../hub/estudio/index.html) inicia a mesma interface com exemplos ilustrados fictícios, sem servidor. Manter os arquivos vizinhos juntos. O modo `/?demo` é equivalente. Os modelos de exemplo são ilustrações estáticas e o player de exemplo é silencioso. O projeto Caderno demonstra o estado vazio. A persistência de localStorage em file:// depende do navegador.

O [servidor independente](../../hub/estudio/server.mjs) usa apenas módulos nativos e os leitores de [library.mjs](../../hub/library.mjs). Fixa Assets Libary ao lado do código deste checkout mesmo que o terminal tenha outra ASSET_LIBRARY_ROOT. Só GET e HEAD em loopback com validação de Host, origem e lista fechada de arquivos da aplicação. Mantém `/api/library`, `/api/metadata` e `/media/` nesta porta. Não sobe Vite, Python, MCP ou adaptadores de escrita. Não lê o diretório pessoal de quadros. A [interface](../../hub/estudio/app.js) reutiliza o visualizador de modelos (`hub/ui/model.js`, retirado) e os scripts locais de Three e Blockbench.

O painel anterior permanece disponível pelo comando original em sua instalação. Esta versão experimental não é uma substituição operacional. O isolamento de projeto filtra a interface, não constitui controle de acesso entre usuários. O catálogo de toda a biblioteca deste checkout chega ao navegador. Use em máquina local confiável. Não servir na rede.

## Composição e identidade

Clicar na marca abre três alternativas renderizadas pelo [módulo gráfico](../../hub/estudio/arte.js). A escolha é temporária.

| Assinatura | Construção e decisão |
| --- | --- |
| Bigorna e faísca | Padrão. Base horizontal, duas pontas e estrela de quatro raios no eixo. Lê-se em 28 px com contraste cobre sobre grafite. A estrela também identifica a simulação de imagens. |
| Monograma A | Diagonais separadas e contragrafismo triangular. Alternativa mais abstrata para barra recolhida. |
| Bloco modular | Três faces separadas por espaço negativo. Favorece a leitura 3D, por isso não foi a primeira escolha para uma ferramenta multidisciplinar. |

O [CSS](../../hub/estudio/estilo.css) define tokens no :root. Barras, painéis e comandos compartilham cor, altura, bordas e foco. A ação principal usa cobre sólido, seleção usa superfície escura com borda cobre e a área ativa tem também uma linha vertical. Verde identifica a origem local. O selo do projeto usa duas letras e o nome completo continua no cabeçalho. Sem fontes ou ícones remotos.

| Região | Regra observável no piloto |
| --- | --- |
| Estrutura | Janela inteira em 100dvh, sem contêiner central ou banner. Cabeçalho de 49 px, ferramentas em torno de 41 px e rodapé de 24 px no desktop. As regiões internas rolam de forma independente. |
| Navegação | 186 px, 164 px em notebooks menores, 54 px recolhida. Projeto, Biblioteca, ferramentas e planejamento permanecem em ordem. Ícones com título e nome acessível. |
| Arquivos | Grade de largura fluida com mínimo de 152 px ou 135 px em telas menores. Lista compacta nas bancadas. Rolagem contínua, sem páginas: só as linhas próximas da tela ficam no DOM. Miniaturas de malhas entram na fila perto da tela e saem quando a peça se afasta. |
| Bancada | Lista lateral entre 205 e 340 px. Centro flexível. Expandir ocupa a janela até Esc. Inspetor entre 248 e 350 px no desktop, 235 px em notebook menor, sobreposto quando faltar espaço. |
| Celular | Até 760 px, menu recolhido, busca na segunda linha, lista e detalhe alternados. Use a seta para retornar ou o X para fechar. Tabela de projetos e quadro têm rolagem interna. |
| Teclado | Tab percorre comandos. Barra / leva à busca fora de campos. Setas percorrem arquivos. Enter na seleção da Biblioteca abre a bancada. Esc fecha o diálogo ou sai do foco ampliado. Atalho para conteúdo no primeiro Tab. |

![Demonstração com ilustrações originais](demo.png)

## O que testar por área

| Área e captura | Implementado | Pendente no piloto |
| --- | --- | --- |
| [Projetos](projetos.png) | Projetos reais da raiz e contagem por tipo de prévia. Abrir pela linha ou diretamente pela contagem do motor. | Cadastro, vínculos, perfis e arquivamento. |
| [Biblioteca](biblioteca.png) | Busca por palavras sem distinção de caixa e acento, caminho, categoria, tipo, origem, formato, auxiliares, favoritos, ordem, grade/lista, download e cópia do caminho. | Importar, mover, apresentações especializadas de FX, atlas, rigs e TGA. |
| [2D no notebook](notebook.png) | Ajuste à área, zoom de 25% a 800% relativo ao ajuste, fundo quadriculado e leitura X/Y e hexadecimal RGBA sob o ponteiro. | Alteração de receita, check, exportação e timeline. |
| [3D](bancada.png) | GLB, glTF e BBModel compatíveis, miniaturas, câmera, grade, recentrar, seleção de clipes e metadados disponíveis. | Alterar geometria, pipeline de exportação, edição de rig e paridade completa com viewer nativo. Requer WebGL. |
| [Music](music.png) | Player HTML local, busca, avanço por clique na onda e navegação pelas faixas da pasta. Forma de onda calculada do primeiro canal pelo navegador para arquivos até 16 MB quando decodificáveis. | Mixagem sincronizada, partitura, conferência e renderização. Cada camada é um arquivo independente. |
| [Imagens](imagem-mobile.png) | Galeria real em 2d/assets/ia, inspeção e formulário de simulação de uma operação. A descrição nunca sai do formulário. | Referências, estimativa de produção e geração. O custo zero se aplica apenas à simulação. |
| [Kanban de exemplo](kanban.png) | Quatro colunas, criar e editar rascunhos, mudar coluna e prioridade, filtro e verificação de revisão local. | Dados do quadro ativo, sincronização compartilhada, hierarquia, comentários, drag-and-drop e backups. |

### Como interpretar os números

O servidor entregou 13.656 entradas neste worktree durante o teste. O filtro inicial inclui somente o projeto escolhido e os formatos com prévia principal. Imagens em `2d/assets/ia` ficam na área Imagens. As demais imagens, inclusive texturas 3D, entram em 2D. Malhas compatíveis entram em 3D e formatos de som reconhecidos em Music. Ative Auxiliares para os demais. “Destaques por pasta” intercala diretórios para reduzir repetições. Esses critérios diferem do [painel original](conciliacao.md). Contagens de arquivos não medem o número de peças lógicas nem a prontidão dos motores.

### Persistência, estados e recuperação

- Projeto anterior, favoritos e cards usam prefixos distintos para worktree e demo no navegador. Favoritar um comum é uma preferência do projeto atual. Rascunhos ficam na origem e no perfil do navegador. Não inserir segredos. Mudar porta ou perfil muda o armazenamento. Uma edição com revisão defasada mantém o formulário aberto. Não há transação entre abas simultâneas.
- Busca, ordem, seleção e zoom são independentes por área e projeto durante a sessão. Trocar de tela cancela a leitura anterior e encerra a prévia. Abrir a peça em outra aba ajusta os filtros de destino para torná-la visível. Atualizar relê o diretório, sem watcher. A página não compra, envia ou gera nada.
- Vazio oferece limpar filtros ou consultar comuns. Metadado indisponível não impede baixar. Falha do WebGL mantém a navegação. Operações guarda até 40 eventos da sessão. Erro simulado é reversível com “Tentar novamente”. Simulação tardia mantém o projeto de origem.
- O acervo é listado integralmente em cada atualização. O índice e o [MCP de consulta](catalogo.md) permanecem no backlog. Mudanças de sessão não são gravadas em arquivos do jogo.

## Roteiro único de ponta a ponta

Em perfil de teste limpo, abrir a porta do worktree. As referências abaixo correspondem aos dados encontrados nesta cópia. Se o acervo mudar, usar peças equivalentes e registrar a diferença.

1. Em Projetos, abrir Medieval Runner pela contagem 2D. Conferir o ID no rodapé. Passar sobre a imagem, alternar transparência, ampliar, recentrar pelo percentual e testar foco expandido com Esc.
2. Ir à Biblioteca. Alternar lista e grade, rolar até o fim e voltar. Ativar auxiliares e comparar quantidade. Em Origem escolher Só comuns e conferir o dono. Retornar a Projeto, buscar `uma_vila_medieval`, selecionar, favoritar e filtrar por estrela.
3. Abrir em Imagens. Simular um pedido sem custo. Trocar imediatamente para Penumbra. Em Operações o evento final deve continuar identificado como Medieval Runner. Nenhum arquivo é adicionado.
4. Voltar a Medieval Runner. Em 3D buscar `char_inimigo_breu_01 model.bbmodel`, girar, recentrar e selecionar Idle. Recolher barra e inspetor, confirmar que o centro cresce e reabrir os dois.
5. Em Music abrir uma faixa local, conferir a onda, avançar e alternar entre arquivos da pasta. Mudar de tela deve encerrar a reprodução. Nenhuma trilha nova é criada.
6. Em Kanban criar um rascunho de teste, marcar Fazendo, reabrir e trocar para Em revisão. Trocar para Penumbra e verificar ausência. Voltar e conferir persistência no contexto original. Usar perfil descartável se não quiser manter rascunhos.
7. Na Biblioteca verificar o filtro anterior. Buscar um termo inexistente, limpar e simular erro em Operações. Tentar novamente deve restaurar a lista. Em 390 px abrir a peça, conferir [inspetor móvel](celular.png) e voltar.
8. Abrir a demonstração. Testar as três marcas e o projeto Caderno vazio. Ver comuns deve trazer quatro exemplos. Confirmar que os dados da sessão real não aparecem.

## Verificação reproduzível

```powershell
node hub/estudio/estudio.test.mjs
```

O [teste automatizado](../../hub/estudio/estudio.test.mjs) requer Playwright e Chromium disponíveis ao 2D. Nesta execução, o pacote foi resolvido via NODE_PATH para a dependência já instalada e o browser pelo cache local. Nenhum serviço original foi iniciado. A suíte usa processo filho com porta aleatória, perfil efêmero e bloqueio de tráfego não local da página. Verifica as sete áreas, leitura por Range, negação de POST, caminho inválido, origem externa, busca, favoritos, filtros, visualizador, seleção de clipe, duração e onda, isolamento do rascunho, erro, recuperação, detalhe móvel e HTML offline. Mede largura externa em 1440, 1280, 1024, 768, 390 e 360 px.

Resultado observado em Chromium com WebGL por software: passou. As capturas são evidências de revisão manual da composição. A suíte não compara pixels, não atesta todos os navegadores ou leitores de tela e não mede sincronismo auditivo. Os passos do roteiro que envolvem julgamento visual, áudio e interação manual continuam pertinentes.
