# Paridade do front

Levantamento de 28/12/2026 do que a Forja antiga fazia e de onde cada função fica no front novo. O Vitor recusou a tela antiga embutida: toda função precisa existir na interface de `hub/estudio`, com lista à esquerda, palco no centro e inspetor à direita. Uma função que só abre dentro da tela antiga conta como não feita.

**Regra de encerramento:** a coluna Final só aceita Mantida, Feita ou Decisão do Vitor. O front antigo sai quando não houver nenhuma linha A fazer.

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
| Pastas em árvore, abrir e fechar, busca abre os ramos | Parcial | Filtro Pasta da coluna | Existe o filtro de pasta, sem árvore nem contagem por pasta | A fazer |
| Galeria da pasta com miniaturas | Parcial | Modo grade da coluna | Só há lista fora da Biblioteca | A fazer |
| Lista e modelo aberto se atualizam sozinhos quando o arquivo muda | Perdida | Toda a área | Hoje só com o botão de atualizar. O antigo conferia a cada 3 s | A fazer |
| Manter câmera, clipe, tempo e seleção quando o modelo é refeito | Só na tela antiga | Palco |  | A fazer |
| Situação da atualização e nova tentativa após falha | Parcial | Barra de cima | Há aviso de falha, sem situação permanente | A fazer |
| Trocar entre BBModel e GLBs da mesma peça | Só na tela antiga | 3D, inspetor › Textura e versão | Hoje cada arquivo é um item separado | A fazer |
| Variantes de textura, com aviso das não geradas | Só na tela antiga | 3D, inspetor › Textura e versão |  | A fazer |
| Aviso de textura ausente, peça removida ou modelo ainda não gerado | Só na tela antiga | Palco |  | A fazer |
| Órbita, zoom e mover com o botão direito | Nativa | Palco |  | Mantida |
| Enquadrar | Nativa | Palco | Botão Recentrar | Mantida |
| Capturar a imagem em PNG | Só na tela antiga | Barra do palco |  | A fazer |
| Foco e recolher painéis | Nativa | Barra do palco | Expandir e Alternar inspetor | Mantida |
| Lista de animações com duração e busca | Parcial | 3D, inspetor › Animações | Há um seletor simples, sem duração nem busca | A fazer |
| ▶ em cada animação | Só na tela antiga | 3D, inspetor › Animações |  | A fazer |
| Tocar e pausar | Parcial | 3D, inspetor › Animações | A escolha toca, mas o controle é mínimo | A fazer |
| Voltar ao início e pose base | Só na tela antiga | 3D, inspetor › Animações |  | A fazer |
| Linha do tempo arrastável, com tempo e duração | Só na tela antiga | Barra de tempo do palco |  | A fazer |
| Velocidade de 0,25× a 2× | Só na tela antiga | Barra de tempo do palco |  | A fazer |
| Repetição do arquivo, contínua ou uma vez | Só na tela antiga | Barra de tempo do palco |  | A fazer |
| Posição em segundos e passos de 0,05 s, também por setas | Só na tela antiga | Barra de tempo do palco | Somo o passo por quadro | A fazer |
| Espaço toca e pausa | Só na tela antiga | Palco |  | A fazer |
| Hierarquia: árvore, abrir, fechar, setas, Enter e blocos de 75 | Só na tela antiga | 3D, inspetor › Hierarquia |  | A fazer |
| Buscar na hierarquia | Só na tela antiga | 3D, inspetor › Hierarquia |  | A fazer |
| Olho mostra e esconde cada parte | Só na tela antiga | 3D, inspetor › Hierarquia |  | A fazer |
| Seleção com caixa no palco, posição e rotação ao vivo | Só na tela antiga | 3D, inspetor › Hierarquia | Somo a seleção clicando no palco | A fazer |
| Mostrar esqueleto e pivôs | Só na tela antiga | 3D, inspetor › Hierarquia |  | A fazer |
| Rig: contagem, busca e árvore de juntas | Só na tela antiga | 3D, inspetor › Rig |  | A fazer |
| Juntas desenhadas no palco e clicáveis | Só na tela antiga | 3D, inspetor › Rig |  | A fazer |
| Pose: deslocar, girar com régua e escalar a junta | Só na tela antiga | 3D, inspetor › Rig |  | A fazer |
| Repouso: pivô, rotação, comprimento e encaixe na ponta do pai | Só na tela antiga | 3D, inspetor › Rig |  | A fazer |
| Setas no campo somam 0,1 ou 1 grau | Só na tela antiga | 3D, inspetor › Rig |  | A fazer |
| Restaurar junta, zerar pose e usar o quadro da animação | Só na tela antiga | 3D, inspetor › Rig |  | A fazer |
| Salvar, aplicar e remover poses com nome | Só na tela antiga | 3D, inspetor › Rig |  | A fazer |
| Rascunho do rig guardado, com aviso se o modelo mudou | Só na tela antiga | 3D, inspetor › Rig |  | A fazer |
| Baixar BBModel com as edições | Só na tela antiga | 3D, inspetor › Rig |  | A fazer |
| Junta bloqueada e rig de GLB só para ver | Só na tela antiga | 3D, inspetor › Rig |  | A fazer |
| Perspectiva ou ortográfica | Só na tela antiga | 3D, inspetor › Visual |  | A fazer |
| Sete vistas prontas | Só na tela antiga | 3D, inspetor › Visual |  | A fazer |
| Ligar iluminação, texturas e filtro suave | Só na tela antiga | 3D, inspetor › Visual |  | A fazer |
| Malha em linhas | Só na tela antiga | 3D, inspetor › Visual |  | A fazer |
| Grade e eixos | Parcial | 3D, inspetor › Visual | A grade aparece sempre, sem desligar | A fazer |
| Imagem de referência com modo, opacidade, escala e posição | Só na tela antiga | 3D, inspetor › Visual | No antigo só abria por endereço. Ganha botão | A fazer |
| Geometria e topologia: vértices, arestas, polígonos, triângulos | Só na tela antiga | 3D, inspetor › Medidas |  | A fazer |
| Dimensões, centro, mínimo e máximo | Só na tela antiga | 3D, inspetor › Medidas |  | A fazer |
| Estrutura: malhas, cubos, grupos, nós, armações, ossos | Parcial | 3D, inspetor › Medidas | Só malhas, materiais e clipes | A fazer |
| Arquivo: nome, versão, gerador, autor, tamanho, data | Parcial | 3D, inspetor › Medidas | Só formato, tamanho e data | A fazer |
| Materiais e texturas com tamanhos | Só na tela antiga | 3D, inspetor › Medidas |  | A fazer |
| Metadados originais em JSON | Só na tela antiga | 3D, inspetor › Medidas |  | A fazer |
| Abrir por endereço em uma peça ou pasta | Nativa | Endereço |  | Mantida |
| Endereço com vista, câmera, filtro, malha, variante e órbita | Só na tela antiga | Endereço | A captura do terminal continua usando a página de render por baixo | A fazer |
| Cenas montadas (sandboxes) do projeto | Só na tela antiga | 3D, inspetor › Gerar e exportar | São páginas do projeto, não a tela antiga. Viram atalho | A fazer |
| Etapas do gerador, verificação e exportação | Parcial | 3D, inspetor › Gerar e exportar | Existem na janela Comandos. Vão para o inspetor, com destino à vista. Aviso de edição manual é novo | A fazer |

## 2D

| Função da Forja antiga | Hoje | Onde fica no front novo | Observação | Final |
| --- | --- | --- | --- | --- |
| Lista com busca e contagem | Nativa | Coluna da esquerda |  | Mantida |
| Pastas em árvore, abrir e recolher todas | Parcial | Filtro Pasta da coluna | Filtro sem árvore | A fazer |
| Grade com três tamanhos de miniatura | Parcial | Modo grade da coluna | Só há lista. A régua de largura substitui os três tamanhos | A fazer |
| Lista e imagem aberta se atualizam sozinhas | Perdida | Toda a área | Provado: peça nova em disco não apareceu em 9 s | A fazer |
| Outros arquivos da mesma pasta no inspetor | Só na tela antiga | 2D, inspetor › Arquivo |  | A fazer |
| Fundo quadriculado, escuro, claro e preto | Parcial | 2D, inspetor › Visual | Só quadriculado ou nada | A fazer |
| Filtro Auto e Nítido | Só na tela antiga | 2D, inspetor › Visual |  | A fazer |
| Filtro Blur | Só na tela antiga | Sugiro não trazer | Embaça a imagem de propósito, sem medir nada | Decisão do Vitor |
| Zoom por botões | Nativa | Barra do palco |  | Mantida |
| Zoom com régua, roda, valores de 10% a 800% e ajustar | Parcial | Barra do palco | Há só dobro, metade e ajustar | A fazer |
| Arrastar a imagem e centralizar | Só na tela antiga | Palco |  | A fazer |
| Duplo clique alterna 100% e ajustar | Só na tela antiga | Palco |  | A fazer |
| Atalhos + − 0 F R B | Só na tela antiga | Palco | B alterna só Auto e Nítido se o Blur sair | A fazer |
| Dimensões, formato e tamanho | Nativa | 2D, inspetor › Arquivo |  | Mantida |
| Copiar o caminho completo do disco | Parcial | 2D, inspetor › Arquivo | Copia o caminho dentro da biblioteca | A fazer |
| Comando de terminal pronto para exportar | Só na tela antiga | 2D, inspetor › Gerar e exportar | Vira “copiar comando” | A fazer |
| Lembrar seleção, zoom e fundo ao recarregar | Parcial | Toda a área | A seleção fica no endereço, o resto não | A fazer |
| Cenas montadas (sandboxes) do projeto | Só na tela antiga | 2D, inspetor › Gerar e exportar |  | A fazer |
| Foco e painéis | Nativa | Barra do palco |  | Mantida |
| Abrir por endereço em uma peça | Nativa | Endereço |  | Mantida |
| Verificar e exportar receita | Parcial | 2D, inspetor › Gerar e exportar | Na janela Comandos | A fazer |

## Biblioteca

| Função da Forja antiga | Hoje | Onde fica no front novo | Observação | Final |
| --- | --- | --- | --- | --- |
| Busca por vários termos, também no caminho | Nativa | Barra de cima |  | Mantida |
| Categorias | Nativa | Filtros | Menu em vez de abas | Mantida |
| Pasta ou pacote, formato e ordem | Nativa | Filtros |  | Mantida |
| Origem: comuns, projeto ou os dois | Nativa | Barra da área |  | Mantida |
| Ver peças de todos os projetos misturadas | Perdida | Sugiro não trazer | O isolamento por projeto foi uma das sete regras aprovadas | Decisão do Vitor |
| Grade e lista | Nativa | Barra da área |  | Mantida |
| Lembrar categoria e modo ao voltar outro dia | Parcial | Barra da área | Lembra só enquanto a aba existe | A fazer |
| Arquivos auxiliares | Nativa | Filtros |  | Mantida |
| Rolagem que carrega mais | Nativa | Lista |  | Mantida |
| Juntar formatos repetidos do mesmo modelo | Parcial | Lista | Mostra cada arquivo. Falta escolher o formato preferido | A fazer |
| Metadados de imagem, som e modelo | Nativa | Inspetor |  | Mantida |
| Quem fala, nas vozes | Perdida | Inspetor | A linha Voz não foi levada | A fazer |
| Canais escritos como Mono ou Estéreo | Parcial | Inspetor | Aparece só o número | A fazer |
| Dependências e recurso Godot | Nativa | Inspetor |  | Mantida |
| Prévia de texto | Nativa | Inspetor |  | Mantida |
| Aviso de prévia de texto cortada | Perdida | Inspetor |  | A fazer |
| Forma de onda | Nativa | Inspetor |  | Mantida |
| Tocar direto na linha da lista | Perdida | Lista | Hoje precisa abrir a peça | A fazer |
| Som que segue tocando ao trocar de peça ou de área | Perdida | Tocador no rodapé | Provado: ao sair, zero sons tocando. Só para ao trocar de projeto | A fazer |
| Repetir textura | Nativa | Inspetor |  | Mantida |
| Fundo da máscara | Nativa | Inspetor |  | Mantida |
| Baixar e copiar caminho | Nativa | Inspetor |  | Mantida |
| Importar arquivos ou pasta, com andamento e recusados | Nativa | Janela Importar |  | Mantida |
| Mover ou renomear arquivo e pasta | Nativa | Janela Mover |  | Mantida |
| Modelo grande com duplo clique | Nativa | Abre na Forja 3D |  | Mantida |
| Recarregar sozinho quando a Forja muda de versão | Perdida | Toda a Forja | Fica um aviso com botão, para não perder texto | A fazer |
| Endereços antigos #2d, #3d, #audio | Nativa | Endereço |  | Mantida |

## FX, atlas, sequências e rigs

| Função da Forja antiga | Hoje | Onde fica no front novo | Observação | Final |
| --- | --- | --- | --- | --- |
| Atlas e TGA animados | Só na tela antiga | Palco da peça, na Biblioteca e no 2D | Módulo antigo dentro do inspetor | A fazer |
| Sequência numerada | Só na tela antiga | Palco da peça, na Biblioteca e no 2D |  | A fazer |
| Tocar, pausar e FPS de 1 a 60 | Só na tela antiga | Barra de tempo do palco |  | A fazer |
| Lista de cenas de efeito por grupo, com busca | Parcial | Biblioteca › tipo FX | Existe embutida, mas abre com 0 cenas na origem padrão | A fazer |
| Gravação do Godot | Só na tela antiga | Palco do FX |  | A fazer |
| Órbita 3D aproximada | Só na tela antiga | Palco do FX |  | A fazer |
| Tocar, reiniciar, repetir, velocidade e tempo | Só na tela antiga | Barra de tempo do palco |  | A fazer |
| Recentrar | Só na tela antiga | Palco do FX |  | A fazer |
| Emissores, malhas, shaders e duração | Só na tela antiga | Inspetor |  | A fazer |
| Baixar cena | Só na tela antiga | Inspetor |  | A fazer |
| Clipes da biblioteca por pacote, com busca | Parcial | Biblioteca › tipo Rigs | Existe embutido, mas abre com 0 clipes na origem padrão | A fazer |
| Rig original no palco | Só na tela antiga | Palco 3D |  | A fazer |
| Clipe anterior, próximo e avanço automático | Só na tela antiga | Inspetor › Animações |  | A fazer |
| Posição e tempo do clipe | Só na tela antiga | Barra de tempo do palco |  | A fazer |
| Ficha do clipe com movimento de raiz | Só na tela antiga | Inspetor › Animações |  | A fazer |
| Baixar pacote | Só na tela antiga | Inspetor |  | A fazer |

## Music

| Função da Forja antiga | Hoje | Onde fica no front novo | Observação | Final |
| --- | --- | --- | --- | --- |
| Lista e busca | Nativa | Coluna da esquerda |  | Mantida |
| Pastas em árvore com contagem | Só na tela antiga | Filtro Pasta da coluna |  | A fazer |
| Tipos Músicas, Vozes e Efeitos | Só na tela antiga | Filtros |  | A fazer |
| Etiquetas | Só na tela antiga | Filtros |  | A fazer |
| Capa desenhada para cada música | Só na tela antiga | Modo grade da coluna |  | A fazer |
| Selos: só partitura, partitura mudou, conferir, em andamento | Só na tela antiga | Coluna da esquerda |  | A fazer |
| Tocar na linha | Só na tela antiga | Coluna da esquerda |  | A fazer |
| Partitura desenhada por instrumento, com cursor | Só na tela antiga | Palco |  | A fazer |
| Camadas ligadas e desligadas tocando em sincronia | Só na tela antiga | Palco |  | A fazer |
| Etapas: partitura, instrumentos e conferência | Só na tela antiga | Music, inspetor › Gerar |  | A fazer |
| Gerar de novo, com situação ao vivo | Só na tela antiga | Music, inspetor › Gerar |  | A fazer |
| Nova partitura e renderizar | Parcial | Music, inspetor › Gerar | Na janela Comandos | A fazer |
| Baixar áudio | Nativa | Music, inspetor |  | Mantida |
| Baixar MIDI | Parcial | Music, inspetor | O arquivo aparece só entre os auxiliares da Biblioteca | A fazer |
| Instrumentos, andamento, tom, LUFS e pico | Só na tela antiga | Music, inspetor › Ficha |  | A fazer |
| Pedido, voz, plano e licença de áudio gerado | Só na tela antiga | Music, inspetor › Ficha |  | A fazer |
| Avisos da conferência | Só na tela antiga | Music, inspetor › Ficha |  | A fazer |
| Partitura em código | Só na tela antiga | Music, inspetor › Partitura |  | A fazer |
| Outras faixas da pasta | Nativa | Music, inspetor | Função do front novo, mantida | Mantida |
| Tocador com anterior, próxima, repetir, posição e avanço automático | Só na tela antiga | Tocador no rodapé |  | A fazer |
| Volume lembrado | Só na tela antiga | Tocador no rodapé |  | A fazer |
| Andamento das últimas gerações | Só na tela antiga | Operações | Um lugar só para tudo que está rodando | A fazer |
| Bench medieval | Só na tela antiga | Sugiro não trazer | Medida interna das músicas de referência, disponível em audio bench | Decisão do Vitor |
| Atualização ao vivo durante a geração | Só na tela antiga | Toda a área |  | A fazer |
| Endereço da música aberta | Nativa | Endereço |  | Mantida |

## Imagens

| Função da Forja antiga | Hoje | Onde fica no front novo | Observação | Final |
| --- | --- | --- | --- | --- |
| Galeria do que foi gerado | Nativa | Coluna da esquerda |  | Mantida |
| Pedido: descrição, pasta e nome, proporção, tamanho, transparência | Só na tela antiga | Inspetor › Gerar |  | A fazer |
| Até 14 referências, 30 MB, com remover | Só na tela antiga | Inspetor › Gerar |  | A fazer |
| Usar uma imagem gerada como referência | Só na tela antiga | Inspetor da imagem |  | A fazer |
| Estimativa e aviso de cobrança, com tabela de preços | Só na tela antiga | Inspetor › Gerar |  | A fazer |
| Confirmação antes de cobrar | Só na tela antiga | Inspetor › Gerar |  | A fazer |
| Operação incerta e liberação | Só na tela antiga | Inspetor › Gerar |  | A fazer |
| Repetir um pedido | Só na tela antiga | Inspetor da imagem |  | A fazer |
| Custo de cada imagem e receita | Só na tela antiga | Inspetor da imagem |  | A fazer |
| Rascunho do pedido por projeto | Só na tela antiga | Inspetor › Gerar |  | A fazer |
| Esperar uma geração em andamento | Só na tela antiga | Inspetor › Gerar |  | A fazer |
| Baixar | Nativa | Inspetor da imagem |  | Mantida |

## Kanban

| Função da Forja antiga | Hoje | Onde fica no front novo | Observação | Final |
| --- | --- | --- | --- | --- |
| Trocar e criar projeto | Nativa | Barra lateral e Projetos |  | Mantida |
| Tudo, Épicos, Tarefas e Subtarefas com contagem | Só na tela antiga | Barra do Kanban |  | A fazer |
| Busca, épico e responsável | Só na tela antiga | Barra do Kanban | A busca passa a ser a da barra de cima | A fazer |
| Faixa de épicos com progresso | Só na tela antiga | Quadro |  | A fazer |
| Progresso geral | Só na tela antiga | Barra do Kanban |  | A fazer |
| Quatro colunas e subtarefas aninhadas | Só na tela antiga | Quadro |  | A fazer |
| Arrastar com posição | Só na tela antiga | Quadro |  | A fazer |
| Criar card com todos os campos | Só na tela antiga | Quadro |  | A fazer |
| Card: título, situação, prioridade, responsável, tipo e pai | Só na tela antiga | Janela do card |  | A fazer |
| Descrição em Markdown, duplo clique e Ctrl+Enter | Só na tela antiga | Janela do card |  | A fazer |
| Lista de itens, com esconder feitos | Só na tela antiga | Janela do card |  | A fazer |
| Comentários com assinatura lembrada | Só na tela antiga | Janela do card |  | A fazer |
| Arquivar, restaurar e ver arquivados | Só na tela antiga | Barra do Kanban |  | A fazer |
| Backups: salvar e restaurar | Só na tela antiga | Barra do Kanban |  | A fazer |
| Rascunho por card e aviso de conflito | Só na tela antiga | Janela do card |  | A fazer |
| Atualizar a cada 3 s sem apagar texto | Só na tela antiga | Quadro |  | A fazer |
