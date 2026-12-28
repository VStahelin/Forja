# Paridade do front

Levantamento de 28/12/2026 do que a Forja antiga fazia e de onde cada função fica no front novo. O Vitor recusou a tela antiga embutida: toda função precisa existir na interface de `hub/estudio`, com lista à esquerda, palco no centro e inspetor à direita. Uma função que só abre dentro da tela antiga conta como não feita.

**Regra de encerramento:** a coluna Final só aceita Mantida, Feita ou Decisão do Vitor. O front antigo sai quando não houver nenhuma linha A fazer.

**Feita, a testar** é o que está construído e abre sem erro. **Testada** só depois da rodada única do fim, com todas as suítes, combinada em 28/12/2026. As Mantidas passam pela mesma rodada.

## Como foi conferido

- Versão antiga exata da etiqueta `antes-da-reestruturacao`, extraída para uma pasta temporária e aberta com cópia de cinco modelos, sons, efeitos e imagens reais.
- Cada tela foi aberta no Chromium e os controles foram exercitados. Resultado por função em [testes](testes/paridade-front.md).
- Leitura completa de `hub/ui`, `forja-3d/Tools/viewer` e `forja-2d/viewer`, para achar atalhos, endereços, preferências e estados de erro. Não há menu de contexto. O botão direito só move a câmera 3D.
- A diferença entre a etiqueta e o front atual, nessas três pastas, não removeu função. O que se perdeu na troca foi o que o front novo não chamou.

## Totais

| Área | Funções | Nativa | Só na tela antiga | Parcial | Perdida |
| --- | --- | --- | --- | --- | --- |
| 3D | 53 | 5 | 38 | 9 | 1 |
| 2D | 21 | 5 | 8 | 7 | 1 |
| Biblioteca | 27 | 18 | 0 | 3 | 6 |
| FX, atlas, sequências e rigs | 16 | 0 | 14 | 2 | 0 |
| Music | 25 | 4 | 19 | 2 | 0 |
| Imagens | 12 | 2 | 10 | 0 | 0 |
| Kanban | 16 | 1 | 15 | 0 | 0 |
| **Total** | **170** | **35** | **104** | **23** | **8** |

## Defeito da troca

Os botões FX e Rigs e animações abrem vazios na origem padrão, porque filtram pelo projeto e os efeitos ficam no acervo comum. Com Projeto + comuns aparecem 49 cenas e 43 clipes.

## Regras do front único

- Nenhum iframe, painel, janela ou link mostra uma tela antiga. O servidor 2D e a página de render do 3D continuam por baixo, para o terminal e os exportadores.
- Expandir só aumenta o palco novo.
- Hierarquia e palco conversam: selecionar em um marca no outro.
- Grade e lista existem em Biblioteca, 2D, 3D, Music e Imagens, com os mesmos botões no mesmo lugar. A escolha fica guardada por área, e a troca preserva seleção e posição. Nas áreas de ferramenta, a coluna pode ser alargada.

## Aguardam decisão do Vitor

Recomendo não trazer: o filtro Blur do 2D, a lista com todos os projetos misturados e o quadro Bench medieval do Music.

## 3D

| Função da Forja antiga | Hoje | Onde fica no front novo | Observação | Final |
| --- | --- | --- | --- | --- |
| Lista de peças com miniatura, busca e contagem | Nativa | Coluna da esquerda |  | Mantida |
| Pastas em árvore, abrir e fechar, busca abre os ramos | Parcial | Filtro Pasta da coluna | Existe o filtro de pasta, sem árvore nem contagem por pasta | Feita, a testar |
| Galeria da pasta com miniaturas | Parcial | Modo grade da coluna | Só há lista fora da Biblioteca | Feita, a testar |
| Lista e modelo aberto se atualizam sozinhos quando o arquivo muda | Perdida | Toda a área | Hoje só com o botão de atualizar. O antigo conferia a cada 3 s | Feita, a testar |
| Manter câmera, clipe, tempo e seleção quando o modelo é refeito | Só na tela antiga | Palco |  | Feita, a testar |
| Situação da atualização e nova tentativa após falha | Parcial | Barra de cima | Há aviso de falha, sem situação permanente | Feita, a testar |
| Trocar entre BBModel e GLBs da mesma peça | Só na tela antiga | 3D, inspetor › Textura e versão | Hoje cada arquivo é um item separado | Feita, a testar |
| Variantes de textura, com aviso das não geradas | Só na tela antiga | 3D, inspetor › Textura e versão |  | Feita, a testar |
| Aviso de textura ausente, peça removida ou modelo ainda não gerado | Só na tela antiga | Palco |  | Feita, a testar |
| Órbita, zoom e mover com o botão direito | Nativa | Palco |  | Mantida |
| Enquadrar | Nativa | Palco | Botão Recentrar | Mantida |
| Capturar a imagem em PNG | Só na tela antiga | Barra do palco |  | Feita, a testar |
| Foco e recolher painéis | Nativa | Barra do palco | Expandir e Alternar inspetor | Mantida |
| Lista de animações com duração e busca | Parcial | 3D, inspetor › Animações | Há um seletor simples, sem duração nem busca | Feita, a testar |
| ▶ em cada animação | Só na tela antiga | 3D, inspetor › Animações |  | Feita, a testar |
| Tocar e pausar | Parcial | 3D, inspetor › Animações | A escolha toca, mas o controle é mínimo | Feita, a testar |
| Voltar ao início e pose base | Só na tela antiga | 3D, inspetor › Animações |  | Feita, a testar |
| Linha do tempo arrastável, com tempo e duração | Só na tela antiga | Barra de tempo do palco |  | Feita, a testar |
| Velocidade de 0,25× a 2× | Só na tela antiga | Barra de tempo do palco |  | Feita, a testar |
| Repetição do arquivo, contínua ou uma vez | Só na tela antiga | Barra de tempo do palco |  | Feita, a testar |
| Posição em segundos e passos de 0,05 s, também por setas | Só na tela antiga | Barra de tempo do palco | Somo o passo por quadro | Feita, a testar |
| Espaço toca e pausa | Só na tela antiga | Palco |  | Feita, a testar |
| Hierarquia: árvore, abrir, fechar, setas, Enter e blocos de 75 | Só na tela antiga | 3D, inspetor › Hierarquia |  | Feita, a testar |
| Buscar na hierarquia | Só na tela antiga | 3D, inspetor › Hierarquia |  | Feita, a testar |
| Olho mostra e esconde cada parte | Só na tela antiga | 3D, inspetor › Hierarquia |  | Feita, a testar |
| Seleção com caixa no palco, posição e rotação ao vivo | Só na tela antiga | 3D, inspetor › Hierarquia | Somo a seleção clicando no palco | Feita, a testar |
| Mostrar esqueleto e pivôs | Só na tela antiga | 3D, inspetor › Hierarquia |  | Feita, a testar |
| Rig: contagem, busca e árvore de juntas | Só na tela antiga | 3D, inspetor › Rig |  | Feita, a testar |
| Juntas desenhadas no palco e clicáveis | Só na tela antiga | 3D, inspetor › Rig |  | Feita, a testar |
| Pose: deslocar, girar com régua e escalar a junta | Só na tela antiga | 3D, inspetor › Rig |  | Feita, a testar |
| Repouso: pivô, rotação, comprimento e encaixe na ponta do pai | Só na tela antiga | 3D, inspetor › Rig |  | Feita, a testar |
| Setas no campo somam 0,1 ou 1 grau | Só na tela antiga | 3D, inspetor › Rig |  | Feita, a testar |
| Restaurar junta, zerar pose e usar o quadro da animação | Só na tela antiga | 3D, inspetor › Rig |  | Feita, a testar |
| Salvar, aplicar e remover poses com nome | Só na tela antiga | 3D, inspetor › Rig |  | Feita, a testar |
| Rascunho do rig guardado, com aviso se o modelo mudou | Só na tela antiga | 3D, inspetor › Rig |  | Feita, a testar |
| Baixar BBModel com as edições | Só na tela antiga | 3D, inspetor › Rig |  | Feita, a testar |
| Junta bloqueada e rig de GLB só para ver | Só na tela antiga | 3D, inspetor › Rig |  | Feita, a testar |
| Perspectiva ou ortográfica | Só na tela antiga | 3D, inspetor › Visual |  | Feita, a testar |
| Sete vistas prontas | Só na tela antiga | 3D, inspetor › Visual |  | Feita, a testar |
| Ligar iluminação, texturas e filtro suave | Só na tela antiga | 3D, inspetor › Visual |  | Feita, a testar |
| Malha em linhas | Só na tela antiga | 3D, inspetor › Visual |  | Feita, a testar |
| Grade e eixos | Parcial | 3D, inspetor › Visual | A grade aparece sempre, sem desligar | Feita, a testar |
| Imagem de referência com modo, opacidade, escala e posição | Só na tela antiga | 3D, inspetor › Visual | No antigo só abria por endereço. Ganha botão | Feita, a testar |
| Geometria e topologia: vértices, arestas, polígonos, triângulos | Só na tela antiga | 3D, inspetor › Medidas |  | Feita, a testar |
| Dimensões, centro, mínimo e máximo | Só na tela antiga | 3D, inspetor › Medidas |  | Feita, a testar |
| Estrutura: malhas, cubos, grupos, nós, armações, ossos | Parcial | 3D, inspetor › Medidas | Só malhas, materiais e clipes | Feita, a testar |
| Arquivo: nome, versão, gerador, autor, tamanho, data | Parcial | 3D, inspetor › Medidas | Só formato, tamanho e data | Feita, a testar |
| Materiais e texturas com tamanhos | Só na tela antiga | 3D, inspetor › Medidas |  | Feita, a testar |
| Metadados originais em JSON | Só na tela antiga | 3D, inspetor › Medidas |  | Feita, a testar |
| Abrir por endereço em uma peça ou pasta | Nativa | Endereço |  | Mantida |
| Endereço com vista, câmera, filtro, malha, variante e órbita | Só na tela antiga | Endereço | A captura do terminal continua usando a página de render por baixo | Feita, a testar |
| Cenas montadas (sandboxes) do projeto | Só na tela antiga | 3D, inspetor › Gerar e exportar | São páginas do projeto, não a tela antiga. Viram atalho | Feita, a testar |
| Etapas do gerador, verificação e exportação | Parcial | 3D, inspetor › Gerar e exportar | Existem na janela Comandos. Vão para o inspetor, com destino à vista. Aviso de edição manual é novo | Feita, a testar |

## 2D

| Função da Forja antiga | Hoje | Onde fica no front novo | Observação | Final |
| --- | --- | --- | --- | --- |
| Lista com busca e contagem | Nativa | Coluna da esquerda |  | Mantida |
| Pastas em árvore, abrir e recolher todas | Parcial | Filtro Pasta da coluna | Filtro sem árvore | Feita, a testar |
| Grade com três tamanhos de miniatura | Parcial | Modo grade da coluna | Só há lista. A régua de largura substitui os três tamanhos | Feita, a testar |
| Lista e imagem aberta se atualizam sozinhas | Perdida | Toda a área | Provado: peça nova em disco não apareceu em 9 s | Feita, a testar |
| Outros arquivos da mesma pasta no inspetor | Só na tela antiga | 2D, inspetor › Arquivo |  | Feita, a testar |
| Fundo quadriculado, escuro, claro e preto | Parcial | 2D, inspetor › Visual | Só quadriculado ou nada | Feita, a testar |
| Filtro Auto e Nítido | Só na tela antiga | 2D, inspetor › Visual |  | Feita, a testar |
| Filtro Blur | Só na tela antiga | Inspetor › Visual, Suavizado | Desligado por padrão, com força ajustável. Vitor escolheu trazer em 28/12 | Feita, a testar |
| Zoom por botões | Nativa | Barra do palco |  | Mantida |
| Zoom com régua, roda, valores de 10% a 800% e ajustar | Parcial | Barra do palco | Há só dobro, metade e ajustar | Feita, a testar |
| Arrastar a imagem e centralizar | Só na tela antiga | Palco |  | Feita, a testar |
| Duplo clique alterna 100% e ajustar | Só na tela antiga | Palco |  | Feita, a testar |
| Atalhos + − 0 F R B | Só na tela antiga | Palco | B alterna só Auto e Nítido se o Blur sair | Feita, a testar |
| Dimensões, formato e tamanho | Nativa | 2D, inspetor › Arquivo |  | Mantida |
| Copiar o caminho completo do disco | Parcial | 2D, inspetor › Arquivo | Copia o caminho dentro da biblioteca | Feita, a testar |
| Comando de terminal pronto para exportar | Só na tela antiga | 2D, inspetor › Gerar e exportar | Vira “copiar comando” | Feita, a testar |
| Lembrar seleção, zoom e fundo ao recarregar | Parcial | Toda a área | A seleção fica no endereço, o resto não | Feita, a testar |
| Cenas montadas (sandboxes) do projeto | Só na tela antiga | 2D, inspetor › Gerar e exportar |  | Feita, a testar |
| Foco e painéis | Nativa | Barra do palco |  | Mantida |
| Abrir por endereço em uma peça | Nativa | Endereço |  | Mantida |
| Verificar e exportar receita | Parcial | 2D, inspetor › Gerar e exportar | Na janela Comandos | Feita, a testar |

## Biblioteca

| Função da Forja antiga | Hoje | Onde fica no front novo | Observação | Final |
| --- | --- | --- | --- | --- |
| Busca por vários termos, também no caminho | Nativa | Barra de cima |  | Mantida |
| Categorias | Nativa | Filtros | Menu em vez de abas | Mantida |
| Pasta ou pacote, formato e ordem | Nativa | Filtros |  | Mantida |
| Origem: comuns, projeto ou os dois | Nativa | Barra da área |  | Mantida |
| Ver peças de todos os projetos misturadas | Perdida | Origem › Todos os projetos | É opção do seletor e cada peça mostra o projeto. Comandos só no projeto da peça. Vitor escolheu trazer em 28/12 | Feita, a testar |
| Grade e lista | Nativa | Barra da área |  | Mantida |
| Lembrar categoria e modo ao voltar outro dia | Parcial | Barra da área | Lembra só enquanto a aba existe | Feita, a testar |
| Arquivos auxiliares | Nativa | Filtros |  | Mantida |
| Rolagem que carrega mais | Nativa | Lista |  | Mantida |
| Juntar formatos repetidos do mesmo modelo | Parcial | Lista | Mostra cada arquivo. Falta escolher o formato preferido | Feita, a testar |
| Metadados de imagem, som e modelo | Nativa | Inspetor |  | Mantida |
| Quem fala, nas vozes | Perdida | Inspetor | A linha Voz não foi levada | Feita, a testar |
| Canais escritos como Mono ou Estéreo | Parcial | Inspetor | Aparece só o número | Feita, a testar |
| Dependências e recurso Godot | Nativa | Inspetor |  | Mantida |
| Prévia de texto | Nativa | Inspetor |  | Mantida |
| Aviso de prévia de texto cortada | Perdida | Inspetor |  | Feita, a testar |
| Forma de onda | Nativa | Inspetor |  | Mantida |
| Tocar direto na linha da lista | Perdida | Lista | Hoje precisa abrir a peça | Feita, a testar |
| Som que segue tocando ao trocar de peça ou de área | Perdida | Tocador no rodapé | Provado: ao sair, zero sons tocando. Só para ao trocar de projeto | Feita, a testar |
| Repetir textura | Nativa | Inspetor |  | Mantida |
| Fundo da máscara | Nativa | Inspetor |  | Mantida |
| Baixar e copiar caminho | Nativa | Inspetor |  | Mantida |
| Importar arquivos ou pasta, com andamento e recusados | Nativa | Janela Importar |  | Mantida |
| Mover ou renomear arquivo e pasta | Nativa | Janela Mover |  | Mantida |
| Modelo grande com duplo clique | Nativa | Abre na Forja 3D |  | Mantida |
| Recarregar sozinho quando a Forja muda de versão | Perdida | Toda a Forja | Fica um aviso com botão, para não perder texto | Feita, a testar |
| Endereços antigos #2d, #3d, #audio | Nativa | Endereço |  | Mantida |

## FX, atlas, sequências e rigs

| Função da Forja antiga | Hoje | Onde fica no front novo | Observação | Final |
| --- | --- | --- | --- | --- |
| Atlas e TGA animados | Só na tela antiga | Palco da peça, na Biblioteca e no 2D | Módulo antigo dentro do inspetor | Feita, a testar |
| Sequência numerada | Só na tela antiga | Palco da peça, na Biblioteca e no 2D |  | Feita, a testar |
| Tocar, pausar e FPS de 1 a 60 | Só na tela antiga | Barra de tempo do palco |  | Feita, a testar |
| Lista de cenas de efeito por grupo, com busca | Parcial | Biblioteca › tipo FX | Existe embutida, mas abre com 0 cenas na origem padrão | Feita, a testar |
| Gravação do Godot | Só na tela antiga | Palco do FX |  | Feita, a testar |
| Órbita 3D aproximada | Só na tela antiga | Palco do FX |  | Feita, a testar |
| Tocar, reiniciar, repetir, velocidade e tempo | Só na tela antiga | Barra de tempo do palco |  | Feita, a testar |
| Recentrar | Só na tela antiga | Palco do FX |  | Feita, a testar |
| Emissores, malhas, shaders e duração | Só na tela antiga | Inspetor |  | Feita, a testar |
| Baixar cena | Só na tela antiga | Inspetor |  | Feita, a testar |
| Clipes da biblioteca por pacote, com busca | Parcial | Biblioteca › tipo Rigs | Existe embutido, mas abre com 0 clipes na origem padrão | Feita, a testar |
| Rig original no palco | Só na tela antiga | Palco 3D |  | Feita, a testar |
| Clipe anterior, próximo e avanço automático | Só na tela antiga | Inspetor › Animações |  | Feita, a testar |
| Posição e tempo do clipe | Só na tela antiga | Barra de tempo do palco |  | Feita, a testar |
| Ficha do clipe com movimento de raiz | Só na tela antiga | Inspetor › Animações |  | Feita, a testar |
| Baixar pacote | Só na tela antiga | Inspetor |  | Feita, a testar |

## Music

| Função da Forja antiga | Hoje | Onde fica no front novo | Observação | Final |
| --- | --- | --- | --- | --- |
| Lista e busca | Nativa | Coluna da esquerda |  | Mantida |
| Pastas em árvore com contagem | Só na tela antiga | Filtro Pasta da coluna |  | Feita, a testar |
| Tipos Músicas, Vozes e Efeitos | Só na tela antiga | Filtros |  | Feita, a testar |
| Etiquetas | Só na tela antiga | Filtros |  | Feita, a testar |
| Capa desenhada para cada música | Só na tela antiga | Modo grade da coluna |  | Feita, a testar |
| Selos: só partitura, partitura mudou, conferir, em andamento | Só na tela antiga | Coluna da esquerda |  | Feita, a testar |
| Tocar na linha | Só na tela antiga | Coluna da esquerda |  | Feita, a testar |
| Partitura desenhada por instrumento, com cursor | Só na tela antiga | Palco |  | Feita, a testar |
| Camadas ligadas e desligadas tocando em sincronia | Só na tela antiga | Palco |  | Feita, a testar |
| Etapas: partitura, instrumentos e conferência | Só na tela antiga | Music, inspetor › Gerar |  | Feita, a testar |
| Gerar de novo, com situação ao vivo | Só na tela antiga | Music, inspetor › Gerar |  | Feita, a testar |
| Nova partitura e renderizar | Parcial | Music, inspetor › Gerar | Na janela Comandos | Feita, a testar |
| Baixar áudio | Nativa | Music, inspetor |  | Mantida |
| Baixar MIDI | Parcial | Music, inspetor | O arquivo aparece só entre os auxiliares da Biblioteca | Feita, a testar |
| Instrumentos, andamento, tom, LUFS e pico | Só na tela antiga | Music, inspetor › Ficha |  | Feita, a testar |
| Pedido, voz, plano e licença de áudio gerado | Só na tela antiga | Music, inspetor › Ficha |  | Feita, a testar |
| Avisos da conferência | Só na tela antiga | Music, inspetor › Ficha |  | Feita, a testar |
| Partitura em código | Só na tela antiga | Music, inspetor › Partitura |  | Feita, a testar |
| Outras faixas da pasta | Nativa | Music, inspetor | Função do front novo, mantida | Mantida |
| Tocador com anterior, próxima, repetir, posição e avanço automático | Só na tela antiga | Tocador no rodapé |  | Feita, a testar |
| Volume lembrado | Só na tela antiga | Tocador no rodapé |  | Feita, a testar |
| Andamento das últimas gerações | Só na tela antiga | Operações | Um lugar só para tudo que está rodando | Feita, a testar |
| Bench medieval | Só na tela antiga | Music › Operações, Músicas de referência | Vitor escolheu trazer em 28/12 | Feita, a testar |
| Atualização ao vivo durante a geração | Só na tela antiga | Toda a área |  | Feita, a testar |
| Endereço da música aberta | Nativa | Endereço |  | Mantida |

## Imagens

| Função da Forja antiga | Hoje | Onde fica no front novo | Observação | Final |
| --- | --- | --- | --- | --- |
| Galeria do que foi gerado | Nativa | Coluna da esquerda |  | Mantida |
| Pedido: descrição, pasta e nome, proporção, tamanho, transparência | Só na tela antiga | Inspetor › Gerar |  | Feita, a testar |
| Até 14 referências, 30 MB, com remover | Só na tela antiga | Inspetor › Gerar |  | Feita, a testar |
| Usar uma imagem gerada como referência | Só na tela antiga | Inspetor da imagem |  | Feita, a testar |
| Estimativa e aviso de cobrança, com tabela de preços | Só na tela antiga | Inspetor › Gerar |  | Feita, a testar |
| Confirmação antes de cobrar | Só na tela antiga | Inspetor › Gerar |  | Feita, a testar |
| Operação incerta e liberação | Só na tela antiga | Inspetor › Gerar |  | Feita, a testar |
| Repetir um pedido | Só na tela antiga | Inspetor da imagem |  | Feita, a testar |
| Custo de cada imagem e receita | Só na tela antiga | Inspetor da imagem |  | Feita, a testar |
| Rascunho do pedido por projeto | Só na tela antiga | Inspetor › Gerar |  | Feita, a testar |
| Esperar uma geração em andamento | Só na tela antiga | Inspetor › Gerar |  | Feita, a testar |
| Baixar | Nativa | Inspetor da imagem |  | Mantida |

## Kanban

| Função da Forja antiga | Hoje | Onde fica no front novo | Observação | Final |
| --- | --- | --- | --- | --- |
| Trocar e criar projeto | Nativa | Barra lateral e Projetos |  | Mantida |
| Tudo, Épicos, Tarefas e Subtarefas com contagem | Só na tela antiga | Barra do Kanban |  | Feita, a testar |
| Busca, épico e responsável | Só na tela antiga | Barra do Kanban | A busca passa a ser a da barra de cima | Feita, a testar |
| Faixa de épicos com progresso | Só na tela antiga | Quadro |  | Feita, a testar |
| Progresso geral | Só na tela antiga | Barra do Kanban |  | Feita, a testar |
| Quatro colunas e subtarefas aninhadas | Só na tela antiga | Quadro |  | Feita, a testar |
| Arrastar com posição | Só na tela antiga | Quadro |  | Feita, a testar |
| Criar card com todos os campos | Só na tela antiga | Quadro |  | Feita, a testar |
| Card: título, situação, prioridade, responsável, tipo e pai | Só na tela antiga | Janela do card |  | Feita, a testar |
| Descrição em Markdown, duplo clique e Ctrl+Enter | Só na tela antiga | Janela do card |  | Feita, a testar |
| Lista de itens, com esconder feitos | Só na tela antiga | Janela do card |  | Feita, a testar |
| Comentários com assinatura lembrada | Só na tela antiga | Janela do card |  | Feita, a testar |
| Arquivar, restaurar e ver arquivados | Só na tela antiga | Barra do Kanban |  | Feita, a testar |
| Backups: salvar e restaurar | Só na tela antiga | Barra do Kanban |  | Feita, a testar |
| Rascunho por card e aviso de conflito | Só na tela antiga | Janela do card |  | Feita, a testar |
| Atualizar a cada 3 s sem apagar texto | Só na tela antiga | Quadro |  | Feita, a testar |
