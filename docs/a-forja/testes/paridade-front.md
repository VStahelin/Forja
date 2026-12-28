# Testes da paridade do front

## PAR-01 · Levantamento da Forja antiga · concluído

28/12/2026. Etiqueta `antes-da-reestruturacao` na porta 8801 e front atual na 8802, cada um em sessão isolada (`hub/runtime/session.mjs`), com cópia de modelos, imagens, sons e efeitos reais. Nada foi escrito no acervo nem nos quadros reais.

Esperado: cada controle antigo exercitado e classificado em [paridade](../paridade-front.md). Obtido: 170 funções. Quadro e Imagens foram conferidos com `node hub/runtime/suite.mjs quadro-ui` e `imagem-ui`, que passaram.

Ajustes do próprio teste: dois seletores errados na primeira passada (olho da hierarquia e campo de rotação da junta). O olho passou na repetição. Na junta, o campo aceitou o valor e Restaurar respondeu, mas a comparação de volta ao valor inicial não bateu, porque a junta já vinha com a pose do quadro tocado. O teste da função nova deve partir da pose zerada.

Conferido só por leitura: a linha Voz das vozes, o aviso de texto cortado, o recarregamento por versão e a atualização automática do 3D. Os demais itens perdidos foram reproduzidos.

Capturas em [paridade](paridade/).

### Visualizador 3D antigo

| Função | Resultado | Obtido |
| --- | --- | --- |
| reproduzir e pausar | ok | {"de": 0, "ate": 0.5665999999999999} |
| clicar no ▶ do clipe já toca | ok | ["Walk", true] |
| buscar animação | ok | [38, 2] |
| velocidade | ok | 2 |
| repetição uma vez/loop/do arquivo | ok | ["original", "loop", "once"] |
| linha do tempo arrastável | ok | 0.30 s / 0.90 s |
| passo de 0,05 s por botão, campo e setas | ok | [0.3, 0.35, 0.39999999999999997, 0.1] |
| voltar ao início e pose base | ok | Pose base |
| espaço reproduz | ok | true |
| árvore, busca e expandir | ok | [2, 5] |
| selecionar na árvore mostra nome e posição | ok | root (group) Pos: [0.0, 0.0, 0.0] / Rot: [0.0°, 0.0°, 0.0°] |
| teclas da árvore (seta abre/fecha, Enter seleciona) | ok | [2, 1] |
| olho esconde a parte | não passou | ERRO locator.click: Timeout 8000ms exceeded. |
| esqueleto e pivôs | ok | [537, 538, 555] |
| rig abre com contagem de juntas | ok | 15 juntas |
| escolher junta mostra campos | ok | Head · campos 12 |
| girar junta em Pose e desfazer | não passou | false |
| setas no campo somam 0,1 e 1 com Shift | ok | ["0", "1", "2"] |
| salvar, aplicar, zerar e remover pose | ok | [1, "2", "Pose “teste” aplicada."] |
| usar quadro da animação | ok | Pose copiada do quadro da animação. |
| modo Repouso com pivô, comprimento e encaixe | ok | Pivô local X Y Z Rotação de repouso (°) X Y Z |
| baixar BBModel do rig | ok | char_inimigo_breu_01-rig.bbmodel |
| rascunho do rig fica ao recarregar | ok |  |
| clicar na junta na tela seleciona | ok | Ankle_R · 15 juntas |
| perspectiva/ortográfica | ok | ["PerspectiveCamera", "OrthographicCamera"] |
| sete vistas prontas | ok | 7 |
| iluminação, texturas, filtro suave, malha e grade | ok | shading:true→false texture:true→false smooth:false→true wireframe:false→true grid:true→false |
| detalhes e medidas | ok | Geometria Vértices 1.984 Arestas 2.976 Polígonos 1.488 Triângulos renderizados 2.976 As arestas seguem o contorno dos polígonos de cada malha. Topologia Faces triangulare |
| variante de textura e BBModel | ok | BBMODEL · 24.4 × 43.1 × 41.9 http://127.0.0.1:57159/?project=medieval-runner&asset=char_inimigo_breu_01&variant=default |
| capturar imagem | ok | char_inimigo_breu_01_render.png |
| foco, biblioteca e inspector escondem | ok | ["global-mode focus-mode", "global-mode properties-hidden"] |
| voltar à pasta e galeria com miniaturas | ok | char_inimigo_breu_01 1 modelo miniaturas 1 |
| buscar modelo | ok | ▾ medieval-runner ▾ assets ▾ char_hamster_branco_01 model.bbmodel |
| atualizar catálogo e estado | ok | Atualizado |
| endereço: vista, malha, câmera, filtro | ok | true,false,OrthographicCamera,linear |
| endereço: órbita e captura | ok | medieval-runner · Forja 3D global-mode |
| endereço: imagem de referência | ok | painel aberto |
| erro: peça que não existe | ok | ◇ Asset removido O asset selecionado não está mais disponível neste projeto./ |

### Visualizador 3D antigo, repetição

| Função | Resultado | Obtido |
| --- | --- | --- |
| olho esconde a parte | ok | true |
| girar junta e desfazer | não passou | FALHOU Deslocamento local X=0 Deslocamento local Y=0 Deslocamento local Z=0 Rotação (°) X=-5.4382766 Rotação (°) Y=0 Rotação (°) Z=0 Escala X=1 Escala Y=1 Escala Z=1/Desl |
| poses ficam ao recarregar | ok | ["x"] |

### Visualizador 2D antigo

| Função | Resultado | Obtido |
| --- | --- | --- |
| grade por pasta e três tamanhos de miniatura | ok | [157, 273, 368] |
| contagem da pasta | ok | 131 assets |
| expandir e recolher todas as pastas | ok | [1, 1, 141] |
| busca por nome ou caminho, Esc limpa | ok | 2 |
| abas Arquivos, Visual e Detalhes | ok | ["Arquivos medieval-runner / icon icon_sword_01.png icon_throwing_axe_01.png", "Visual FILTRO: Auto Nítido Blur Ajustar 100% ⌖ Centro Fit (100%) 25% 50% 100% 200% 400% 80 |
| quatro fundos | ok | ["rgb(15, 23, 42)", "rgb(15, 23, 42)", "rgb(255, 255, 255)", "rgb(0, 0, 0)"] |
| filtro Auto, Nítido e Blur, e tecla B | ok | ["pixelated/none", "auto/blur(1.2px)", "auto/none", "Nítido "] |
| zoom: botões, régua, atalhos + - 0 F, lista até 800% | ok | ["Fit (100%)", "150%", "300%", "100%", "150%", "100%", "Fit (100%)", "800%"] |
| roda dá zoom, arrastar move, R centraliza | ok | ["115%", "translate(60px, 30px)", "translate(0px, 0px)"] |
| duplo clique alterna 100% e ajustar | ok | ["Fit (100%)", "100%"] |
| copiar caminho completo do disco | ok | ry\generated\projects\medieval-runner\2d\assets\icon\icon_sword_01.png |
| comando de exportar pronto | ok | npm run forge -- 2d export medieval-runner icon/icon_sword_01 |
| sessão guarda seleção, zoom e pastas | ok | icon_sword_01.png |
| foco esconde painéis | ok | focus-mode |
| atualiza sozinho | ok | Atualizado |

### Biblioteca, FX e rigs antigos

| Função | Resultado | Obtido |
| --- | --- | --- |
| busca por vários termos, também no caminho | ok | [60, 60] |
| origem e pasta | ok | [14, 1] |
| grade e lista | ok | true |
| arquivos auxiliares | ok | 30 |
| rolagem carrega mais | ok | [60, 120] |
| ficha com medidas e caminho | ok | Metadados ICO_Icon_Sword_01.png Repetir textura Tipo Texturas Formato PNG Tamanho 383 B Origem medieval-runner · 2D Dimensões 32 × 32 px Profundidade 8 bits Modificado 28 |
| repetir textura | ok | true |
| fundo da máscara | ok | 1 |
| copiar caminho | ok | Masks/kenney_light-masks-1.0/Default/circle_c_streaks_noise.png |
| sequência numerada com FPS | ok | ["", ""] |
| atlas TGA quadro a quadro | ok | Metadados explosion_01_8x8.tga Reproduzir FPS Tipo VFX Formato TGA Tamanho 4.0 MB Origem Acervo compartilhado Atlas 8 × 8 · 64 quadros Dimensões 1024 × 1024 px Profundida |
| modelo: detalhe com clipes por duplo clique | ok | Biblioteca de assets Acervo compartilhado e arquivos gerados por projeto. Importar Todos Texturas Modelos 3D Rigs e animações Máscaras Fumaça Sons Vozes VFX Textos Outros |
| importar arquivo | ok | 1 importados. |
| mover ou renomear | ok | Destino atualizado. 0 |
| mover pasta inteira | ok | 1 |
| ouvir som e fechar o player | ok | switch15.ogg fechado true |
| categoria lembrada | ok | Sons |
| clipes: contar, buscar, escolher | ok | [43, 2, "Sword Attack"] |
| clipe: anterior, próximo, tocar, posição, avanço automático | ok | ["Sword Idle", "Sword Attack", "0:00.05 / 0:01.53"] |
| clipe: ficha e baixar pacote | ok | Arquivo UAL1_Standard.glb Clipe Sword_Attack Duração 0:01.53 Modelo Rig original do pacote Movimento de raiz Sem variante RM Animations/Universal Animation Library[Standa |
| FX: buscar e escolher cena | ok | [49, 1, "vfx_zap_lightning_01"] |
| FX: gravação, órbita 3D, pausa, recomeço, repetir, velocidade | ok | ["capture:", "orbit:Arraste para orbitar · scroll para aproximar", "Reproduzir"] |
| FX: ficha e baixar cena | ok | FX/BinbunVFX_Vol2/ElectricFX/effects/zap/vfx_zap_lightning_01.tscn Baixar cena A órbita usa uma representação simplificada dos materiais. Emissores 6 Malhas 0 Shaders 5 C |
| versão nova recarrega sozinha | ok | ["version"] |

### Music antigo

| Função | Resultado | Obtido |
| --- | --- | --- |
| projeto, árvore por pasta e contagem | ok | [43, 3] |
| tipos, busca e etiquetas | ok | [":43", "musica:3", "voz:0", "efeito:40", "busca:1", "etiqueta:3"] |
| mostrar mais | ok | [43, 54] |
| capa, selos e etiquetas nos cartões | ok | Abertura 1: A Assinatura medieval-runner · 0:24 abertura cutscene sombria tensa íntima Por código em camadas loop pode vender |
| abrir música: partitura, camadas, ficha, etapas | ok | Voltar à biblioteca Abertura 1: A Assinatura medieval-runner · 0:24 abertura cutscene sombria tensa íntima Por código em camadas loop pode vender Baixar MIDI Gerar de nov |
| endereço da música aberta | ok | http://127.0.0.1:8801/#audio/medieval-runner%2Fabertura_1_assinatura |
| silenciar camada tocando | ok | [2, "0:00"] |
| player: anterior, próxima, repetir, posição, volume lembrado | ok | ["Abertura 2: A Estrada abertura, cutscene, sombria", "true", "0.4"] |
| partitura-fonte, MIDI e downloads | ok | [["Baixar", "MIDI"], 1] |
| gerar de novo | ok | ["Voltar à biblioteca", "", "Gerar de novo", "base", "dragao"] |
| andamento e bench | ok | Andamento e bench Andamento Nada rodou neste computador ainda. Bench medieval batalha -16 LUFS · afinação até 0 cents fora · 0:13 canto -18 LUFS · afinação até 5 cents fo |

### Front atual, controles nativos

| Função | Resultado | Obtido |
| --- | --- | --- |
| N música player e faixas da pasta | ok | Inspetor abertura_1_assinatura.ogg Áudio · Medieval Runner PROPRIEDADES Formato OGG Tamanho 468 KB Origem Medieval Runner Alterado em 28/12/2026 CAMINHO generated/project |
| N atlas toca | ok | Inspetor explosion_01_8x8.tga 2D · Comum Abrir em Forja 2D PROPRIEDADES Formato TGA Tamanho 4.0 MB Origem Comum Alterado em 28/12/2026 Largura 1024 Altura 1024 Bits 32 Qu |
| N máscara muda fundo | ok | 1 |
| N rigs só no painel antigo | ok | [true, 43] |
| N busca termos e caminho | ok | ["886 arquivos", "456 arquivos"] |
| N FX só no painel antigo | ok | [true, 0] |
| N 2D zoom, grade e pixel | ok | ["200%", "viewport checker", "X 11 Y 8 · #00000000 · 32 × 32 px"] |
| N grade/lista | ok | ["files rows", "files tiles"] |
| N filtros pasta/categoria/formato/ordem/auxiliares | ok | ["format", "category", "folder", "sort", "aux"] |
| N mesa só no painel antigo | ok | [true, 3] |
| N 3D clipe e tocar | ok | ["Recentrar\nEscolher animação\nIdle\nWalk\nStunned\nWindup\nStrike\nSweep_Windup\nSweep\nThrow\nShoot\nFall\nDeath\nCut_R\nCut_L\nSmash\nShove\nGuard\nGuard_Hit\nGuard_B |
| N 3D ficha | ok | Inspetor char_inimigo_breu_01 · model.bbmodel 3D · Medieval Runner PROPRIEDADES Formato BBMODEL Tamanho 6.1 MB Origem Medieval Runner Alterado em 28/12/2026 Malhas 248 Ma |

### Front atual, funções suspeitas

| Função | Resultado | Obtido |
| --- | --- | --- |
| MIDI na lista | ok | 3 arquivos |
| copiar caminho | ok | generated/projects/medieval-runner/2d/assets/icon/icon_sword_01.png |
| som continua ao trocar de peça ou área | ok | 0 tocando |
| endereço antigo #3d/#audio/#projetos | ok | ["A Forja · Estúdio", "Projetos · A Forja", "Projetos · A Forja"] |
| FX pelo botão, com a origem padrão | ok | 0 cenas |
| Rigs pelo botão, com a origem padrão | ok | 0 clipes · Clipes da biblioteca 0 clipes Nenhum clipe encontrado. Rigs e animações Rig original Selecione um clipe para abrir o r |
| visualizador 2D embutido abre no projeto | ok | true |
| peça nova em disco aparece sozinha | ok | ["122 arquivos", "122 arquivos"] |
| visualizador 3D embutido abre no projeto | ok | true |

## PAR-02 3D nativo, grade e lista

Execução em 28/12/2026, no branch `front-unico`.

| Comando | Esperado | Obtido |
| --- | --- | --- |
| `node --test hub/estudio/tres.test.mjs` | Animações, hierarquia, rig, textura, visual, medidas, geração, atualização sozinha, grade e lista | 6 de 6 |
| `node --test hub/estudio/bancadas.test.mjs hub/estudio/brilho.test.mjs` | Visualizador 2D ainda preso ao projeto, comandos 2D, 3D sem motor e cor correta | 4 de 4 |
| `node --test hub/estudio/rolagem.test.mjs` | 1.250 itens sem repetir, memória estável e até dois contextos WebGL | passou |
| `node --test hub/estudio/paridade.test.mjs` | Contraste, toque e sobra lateral, com as oito abas em quatro formatos | passou |
| `node hub/estudio/estudio.test.mjs` e `node hub/runtime/suite.mjs hub` | Servidor de leitura e painel atual sem regressão | passou |
| Prova com quatro modelos reais copiados e um GLB | Mesmos comandos em modelo de 248 malhas e 19 animações | 21 conferências, sem erro na página |

Falhas achadas e corrigidas:

- Cliques rápidos antes de o palco existir criavam dois contextos WebGL. A camada das juntas procurava o elemento pelo documento. Agora recebe o elemento.
- O resultado de Exportar sumia quando a lista era relida. Agora volta com a aba.
- Espaço não tocava depois de clicar no palco, porque o foco ficava no último botão.
- A peça escolhida logo depois de rolar voltava para a posição anterior.
- No celular o inspetor escondia o palco, e os botões da barra de tempo eram estreitos.

Trocas de teste: o quadro embutido do 3D saiu de `bancadas.test.mjs` e virou `tres.test.mjs`. A queda do motor 3D continua coberta em `hub/engines.test.mjs`, e a tela nova não depende dele. Com quatro suítes juntas, UI-07 e a importação passaram do tempo. Sozinhas passaram.

Falta no 3D: árvore de pastas, situação da atualização, aviso de textura ausente no palco e atalho para cenas montadas.

Próximo passo: 2D nativo.

## PAR-03 2D nativo, pastas em árvore e pendências do 3D

Execução em 28/12/2026, no branch `front-unico`.

| Comando | Esperado | Obtido |
| --- | --- | --- |
| `node --test hub/estudio/dois.test.mjs` | Zoom, roda no ponteiro, arrasto, fundos, filtro, atalhos, quadros, textura, exportar, folha da pasta, disco, vizinhos, árvore e atualização sozinha | 3 de 3 |
| `node --test hub/estudio/tres.test.mjs` | Clique na linha toca e pausa, cenas montadas, peça sem modelo, textura ausente, peça apagada e queda da ligação | 7 de 7 |
| `node --test hub/estudio/paridade.test.mjs` | Contraste, toque e sobra lateral, agora com árvore e quatro abas do 2D | passou |
| `node --test hub/estudio/replica.test.mjs hub/estudio/bancadas.test.mjs hub/estudio/brilho.test.mjs hub/estudio/rolagem.test.mjs` | Sem regressão | passou |
| `node hub/estudio/estudio.test.mjs` | Servidor só de leitura | passou |

Falhas achadas e corrigidas:

- Ajustar uma peça de 8 pixels passa de 800%, e o botão de ampliar encolhia a imagem. O limite agora sobe até o tamanho ajustado.
- A árvore parava na sexta pasta do caminho. Agora usa a pasta real de cada arquivo.
- Com uma pasta só no resultado da busca, a árvore sumia.
- `rolagem` passou do tempo uma vez, com três suítes juntas. Sozinha passou.

Trocas de teste: os dois casos do visualizador 2D embutido saíram de `bancadas.test.mjs`. O isolamento por projeto do quadro não existe mais, porque não há quadro. `dois.test.mjs` garante que não há `iframe` e cobre cada comando na tela nova.

## PAR-04 Music nativa e as três funções que Vitor mandou trazer

Execução em 28/12/2026, no branch `front-unico`. Vitor respondeu "Trazer tudo" às 19:17, então nenhuma das 170 funções fica de fora.

| Comando | Esperado | Obtido |
| --- | --- | --- |
| `node --test hub/estudio/musica.test.mjs` | Partitura, geração real, camadas em sincronia, cursor, tocador, fila, tipos, etiquetas e isolamento ao trocar de projeto | 2 de 2 em 15 s |
| `node --test hub/estudio/dois.test.mjs` | 2D, suavização, todos os projetos e medidas de referência | 4 de 4, o quarto repetido sozinho depois da correção |
| `node --test hub/estudio/paridade.test.mjs` | Contraste, toque e sobra lateral, com as cinco abas da Music e o tocador aberto | 2 de 2 em 48 s, antes dos três extras |

Falhas achadas e corrigidas: a tela quebrava se a leitura do áudio chegasse antes do palco, e o controle de força do filtro usava o nome do controle de zoom. Conferido também com as 31 músicas reais do Medieval Runner, em cópia: A Ponte, com três camadas, começou a tocar em 1,5 s.

O teste antigo da mesa embutida saiu de `midia.test.mjs`. `musica.test.mjs` cobre as mesmas garantias na tela nova.

Próximo passo: Biblioteca, FX e rigs.

## PAR-05 FX, rigs e o que faltava na Biblioteca

Execução em 28/12/2026, no branch `front-unico`.

| Comando | Esperado | Obtido |
| --- | --- | --- |
| `node --test hub/estudio/tipos.test.mjs` | FX com órbita e gravação do Godot, rigs com busca por clipe e avanço entre pacotes, atlas TGA, sequência, formatos, texto cortado, filtro lembrado e aviso de versão | 3 de 3, os dois últimos repetidos em separado depois das correções |
| `node --test hub/estudio/tres.test.mjs` | 3D sem regressão | 7 de 7 em 40 s |
| `node --test hub/estudio/paridade.test.mjs` | Contraste, toque e sobra lateral, agora com FX e rigs de verdade na tela | 2 de 2 em 53 s |

FX e Rigs viraram tipos da Biblioteca, com palco no centro. Como costumam ser do acervo comum, o tipo já abre com os comuns e a origem anterior volta ao sair. O avanço automático não disparava porque o tocador pausa um instante antes de marcar o fim. As peças de outro projeto não se atualizavam sozinhas em Todos os projetos, e agora se atualizam.

Formatos repetidos: a lista mostra o preferido (GLB, BBModel, GLTF, FBX, OBJ, BLEND) e o inspetor oferece os outros para baixar. Em peças de projeto nada é escondido, porque BBModel e GLB são entregas diferentes.

Próximo passo: Imagens e Kanban.

## PAR-06 Imagens nativa

Execução em 28/12/2026, com um Google falso. Nenhuma chamada paga.

| Comando | Esperado | Obtido |
| --- | --- | --- |
| `node --test hub/estudio/midia.test.mjs` | Pedido no inspetor, referências, estimativa, confirmação, rascunho por projeto, resultado tardio, espera em outra janela, receita, repetição, recusa e envio incerto | 1 de 1 em 8,5 s |

O teste achou um defeito: ao sair de um campo de texto, o formulário se redesenhava e o primeiro clique num botão se perdia. Só o tamanho redesenha agora. O aviso no canto também deixou de cobrir o botão de confirmar.

As referências não cabem no rascunho da aba, então ficam só enquanto a página estiver aberta. O rascunho guarda um resumo do pedido, para a repetição não cobrar duas vezes. Pedidos sem resposta vêm do servidor e aparecem mesmo depois de fechar o navegador.

Próximo passo: Kanban.

## PAR-07 Kanban nativo

Execução em 28/12/2026.

| Comando | Esperado | Obtido |
| --- | --- | --- |
| `node --test hub/estudio/quadro.test.mjs` | Teclado, hierarquia, rascunho, conflito, backup e restauração; visões, filtros, Markdown, itens, comentários, arraste com posição, arquivo e card com todos os campos | 2 de 2, cada um em processo próprio |
| `node --test hub/estudio/paridade.test.mjs` | Contraste, toque e sobra lateral em três larguras e zoom de 200%, com receita, pedido, quadro, card aberto e card novo | Primeira parte reprovou em dois alvos de toque, corrigida e repetida; segunda parte aprovada |

O quadro deixou de usar Shadow DOM e os estilos antigos. A busca é a da barra de cima e ignora acento. As perguntas saíram das janelas do navegador e usam a janela da Forja. A visão fica no endereço, como em `?ver=subtarefas`.

Próximo passo: conferir a tabela e remover o front antigo.

## PAR-08 Rodada única

Execução em 28/12/2026. Primeira passagem com o front novo completo, segunda depois de apagar o antigo.

| Passagem | Comando | Obtido |
| --- | --- | --- |
| Front completo | `node hub/runtime/suite.mjs` com cada suíte | Passaram front-3, quadro-ui, imagem, catalogo, integracao, hub, quadro, imagem-ui, gerador-2d, motores, audio, isolamento e rede. Falhas de front-1, front-2 e estudio corrigidas e repetidas até passar. gerador-3d 83 de 84, com um tempo esgotado sob carga que passou sozinho |
| Sem o front antigo | As mesmas suítes atingidas pela retirada, mais `node --test hub/runtime/descarte.test.mjs` e `node --test hub/transicao/ensaio.test.mjs` | Passaram hub, imagem-ui, quadro-ui, estudio, front-1, front-2, front-3, integracao, motores, gerador-2d, gerador-3d, rede, isolamento, descarte, ensaio e projetos |

### Conferência das 170 funções antes de apagar

A tabela tem 135 linhas Testada, 35 Mantida e nenhuma A fazer. Antes da retirada, os textos de botões, rótulos, atalhos e parâmetros de endereço foram extraídos do código antigo e comparados com ela. Nenhuma função ficou sem lugar.

Falhas desta passagem, todas nos testes: o ensaio criava uma etiqueta que hoje existe de verdade no repositório, `hub/test.mjs` procurava as camadas pelo nome de classe errado e `imagem-ui` esperava visível um título que fica em outra aba. Corrigidas e repetidas.

### Retirada

Saíram `hub/ui`, as páginas dos visualizadores 2D e 3D, as rotas `/antigo/` e `/legacy/` e os testes que só abriam essas telas. Cada teste retirado tem equivalente:

| Teste antigo | Equivalente |
| --- | --- |
| `hub/kanban-ui.test.mjs` | `hub/estudio/quadro.test.mjs` |
| Telas em `hub/test.mjs` e `hub/imagem-ui.test.mjs` | Os mesmos arquivos, agora na tela nova |
| Rig, hierarquia, galeria e atualização nos testes do 3D | UI-15 em `hub/estudio/rig.test.mjs` e `hub/estudio/tres.test.mjs` |
| Página em `forja-2d/tests/viewer.test.ts` | `hub/estudio/dois.test.mjs`. O arquivo antigo confere catálogo, aviso e sandbox |

Ficam o servidor 2D, a página `/render` do 3D e os sandboxes, usados pelo terminal, pela captura e pelo HTML avulso.

### Servidor único

| Verificação | Obtido |
| --- | --- |
| MOT-05: segundo `npm start` na mesma porta | Mostra o endereço aberto e sai sem tocar nos dados |
| Antes e depois, na 8790 | 14.332 itens, 6 projetos e 276 cards iguais. Quadros iguais por hash |
| Outras instâncias | 8780, 5174, 8796, 8797 e 8802 encerradas, com autorização do Vitor para as que esta frente não abriu |
| Volta | Etiqueta `antes-do-servidor-unico` e cópia em `.dados/provas-da-troca/servidor-unico/` |
