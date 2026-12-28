# A Forja | Especificação da interface

**Direção consolidada** · IDE de ponta a ponta, com divisórias finas, abas compactas e área de trabalho elástica. O [piloto e roteiro de validação](estudio.md) detalham a versão disponível. O restante desta página registra o alvo de paridade, inclusive ações ainda exclusivas do painel antigo.

[Escopo de dados](projetos.md) · Proposta para todas as telas, incluindo os dois visualizadores. A barra atual (`hub/ui/app.js`, retirado) procura a marca dentro do catálogo de forge-assets. Na nova versão servir marca estática própria da aplicação, com texto de reserva, sem depender de um projeto aberto.

## Estrutura persistente

```text
A Forja    [Penumbra · penumbra ▾]    [Buscar neste projeto]    [Operações 2]
Projetos   Biblioteca / Modelos / Torre                 [Importar em Penumbra]
Biblioteca [Projeto] [Incluir comuns] [Formato] [Limpar]       24 resultados
2D         ┌──────────────────────────────────┬─────────────────────────────┐
3D         │ Grade ou lista                   │ Inspetor · Penumbra         │
Music      │ Torre · GLB · Penumbra           │ Prévia, arquivos e licença │
Imagens    │ Pedra · PNG · Comum              │ Abrir no 3D · Baixar       │
Kanban     └──────────────────────────────────┴─────────────────────────────┘
           Destino · Penumbra / 3d / assets                 Índice atualizado
```

- Projeto ativo em todas as abas, diálogos, players, navegação reduzida e tela cheia. “Comum” representa o acervo compartilhado. “Todos” é somente consulta. Em ambos, pedir um projeto antes de criar peça, gerar ou editar quadro. Importação comum só no fluxo específico. Sem seleção iniciar em Projetos, sem assumir o último ID de uma aba.
- Rota proposta `#/p/penumbra/biblioteca?tipo=model`. URL válida precede último contexto válido por biblioteca e sessão. Links antigos `#2d`, `#3d`, `#audio`, `#imagens` e `#projetos` continuam abrindo a função anterior, inclusive quadro no último caso. Desambiguar preferências antigas conflitantes por escolha. Voltar e avançar restauram filtros, seleção, rolagem e foco por projeto.
- Ao trocar, oferecer salvar, descartar ou cancelar se há rascunho. Invalidar respostas antigas por geração de contexto, abortar leituras, parar áudio, descartar cenas WebGL e assinaturas. Job em curso mantém destino original e aparece em Operações com dono. Nunca redirecionar resultado ao novo projeto. Outra janela pode ter projeto distinto.
- Iframe recebe escopo e tema no handshake versionado `ready → context → acknowledged`. Conferir origin exata fornecida pelo servidor, source, nonce e versão. Sem confirmação bloquear comandos e oferecer reabrir. Remover segundo seletor independente, inclusive atalhos de escrita. Validar projeto novamente no manipulador do motor.

## Direção visual e componentes

Nome público **A Forja** em título, ícone, barra, tela de início, nomes acessíveis, ajuda, erros, documentação, mensagens CLI e descrição MCP. Preservar nomes técnicos de pacotes, scripts, caminhos, IDs, URIs e registro `forja-projetos`. Desacoplar parsers de stdout antes de mudar a frase de inicialização. Manter logo antigo como arquivo histórico. Usar símbolo simples de bigorna e palavra legível, sem gerar arte nesta etapa.

Base grafite #101115, barras #17191F, superfícies #20232B, texto #EDF0F7, secundário #A1A8B8, ação cobre #FFAD72 com texto escuro, foco azul #83CDFF, erro #FF9393. Segoe UI ou fonte do sistema 13/19, títulos 15/20, monoespaçada para IDs e caminhos. Espaçamento de 4, 8, 12 e 16 px, raio 5 px. Ícones lineares 16 px com rótulo ou nome acessível. Pixel art com interpolação desligada na prévia. Validar contraste 4,5:1 no texto normal e 3:1 em controles. Cor sempre acompanhada de forma e texto.

Uma folha de tokens compartilhada pelo hub e frames. Componentes comuns para seletor, navegação, filtros, campo com erro, cartão, lista virtualizada, inspetor, diálogo, confirmação de custo, progresso, toast e estado vazio. Cada componente documenta teclado, foco, loading, disabled com motivo, erro e desmontagem. Sem HTML arbitrário. Em 1280 px usar três regiões, em 768 recolher barra e sobrepor inspetor, em 360 empilhar e abrir detalhe em tela inteira. Alvos de toque de 44 px, Escape fecha e devolve foco, status anunciado sem roubar foco, movimento reduzido e zoom 200%.

| Área | Fluxo e estado específico a preservar |
| --- | --- |
| Projetos | Criar, abrir, configurar motores, vínculo e arquivados. Mostrar legado, só planejamento, indisponível e conflito de ID. |
| Biblioteca | Categorias e Gerados, origem, pacote, auxiliares, prévia, download, importar, mover. Rolagem contínua, sem páginas, com o total sempre à vista e só as linhas próximas da tela no DOM. Distinguir zero resultados de acervo vazio. Preservar rig, atlas, TGA, sons, vozes, FX e dependências. |
| 2D | Receita, sandbox, grade, escala inteira, quadros, check e exportação. Erro aponta etapa e arquivo. |
| 3D | Hierarquia, rig, variantes, animação, câmera e pipeline. Sinalizar edição manual e prévia incompatível. Exportar com formato e destino visíveis. |
| Music | Busca e tags, player, partitura, MIDI, camadas sincronizadas, conferência e andamento. Identificar fonte alterada ou faixa sem receita. |
| Imagens | Galeria, referência e destino, estimativa, quantidade e custo antes da confirmação. Invalidar estimativa quando parâmetros mudarem. Bloquear duplo envio entre processos por ID de operação. Timeout de cobrança incerta exige conciliação, sem retry automático. |
| Kanban | Épicos, tarefas e subtarefas, filtros, comentários, arquivamento e backup. Alternativa por teclado ao arraste. Em revisão conflitante preservar rascunho e exibir diferenças antes de salvar. |

Toda tela distingue carregando, sucesso, vazio, filtrado sem resultado, parcial, índice atrasado, falha recuperável, permissão negada e serviço indisponível. Exibir último dado seguro com horário e desabilitar escrita insegura. Ensaiar cada linha nas três larguras com teclado e capturas determinísticas. Conferir troca A → B durante busca e exportação, recarga, link antigo, motor ausente e falha de rede simulada sem cobrança.
