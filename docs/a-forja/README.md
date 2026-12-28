# A Forja | Topologia e arquitetura

**Front em teste** · [Abrir o estúdio local](http://127.0.0.1:8797/) · [Demonstração offline](../../hub/estudio/index.html) · [Roteiro, capturas e limites](estudio.md)

Após o levantamento, a primeira implementação em [hub/estudio](../../hub/estudio/) passou a consultar o acervo do worktree diretamente. Os diagramas abaixo continuam descrevendo o painel original e a arquitetura de destino. O piloto não substitui a entrada pública da porta 8780.

Levantamento de 28/12/2026 sobre a árvore de trabalho baseada em `59d2d841`, com alterações locais prévias. O diagrama inicial descreve o código lido. O segundo e os contratos seguintes são propostas para manutenção deste repositório por agentes. O único backlog desta remodelação fica [nesta pasta](backlog.md).

## Como funciona hoje

```mermaid
flowchart LR
  Browser[Painel JS] -->|HTTP local 8780| Hub[server.mjs]
  Hub -->|startEngines| V[Vite 2D]
  Hub -->|processo filho| P[Viewer Python 3D]
  Browser -->|iframe| V
  Browser -->|iframe| P
  Hub -->|job| W[workspace.launch]
  CLI[cli.mjs] --> W
  W --> T[tsx ou Tools.forge ou musica]
  T --> L[(Biblioteca)]
  Hub --> L
  Hub --> K[kanban.mjs]
  Hub --> I[imagem.mjs]
  Agent[Cliente MCP] -->|stdio| M[kanban-mcp.mjs]
  M --> K
  M --> I
  K --> H[(Estado local do usuário)]
  I --> G[Google]
  I --> L
```

O painel é simultaneamente servidor de arquivos, agregador de catálogos e supervisor de processos. CLI e MCP funcionam com o painel fechado. Compartilham módulos e disco, mas cada processo mantém sua própria memória. O [mapa de evidências](levantamento.md) detalha fluxos, dependências e resíduos.

## Arquitetura proposta

```mermaid
flowchart TB
  UI[Interface e visualizadores] --> HTTP[HTTP local]
  HTTP --> A[Casos de uso]
  C[CLI] --> A
  M[MCP stdio] -->|operações permitidas| A
  A --> R[Projetos e escopo]
  A --> Q[Consulta paginada]
  A --> X[Comandos com revisão e trava]
  R --> D[(Registro e arquivos)]
  Q --> DB[(Índice local)]
  X --> E[Adaptadores de geradores e serviços]
  E --> D
  E --> B[(Quadros externos)]
  E --> G[Google sob confirmação]
  D -->|reconciliação| F[Indexador]
  X -->|alterações confirmadas| F
  F --> DB
```

Manter um núcleo modular local, importável pelos três processos, sem exigir um daemon para consultar. Arquivos e registros têm autoridade sobre o índice. Leituras baratas não iniciam Python, Chromium ou Vite. O painel inicia primeiro e solicita cada visualizador ao abrir sua área. Falha de um adaptador afeta só sua área, com diagnóstico e opção de tentar novamente.

| Ordem de leitura | Decisão a tomar antes de programar |
| --- | --- |
| [Levantamento](levantamento.md) | Que contratos e dados precisam sobreviver? |
| [Painel original, cópias e conciliação](conciliacao.md) | Como explicar os números e trabalhar sem interromper a instalação em uso? |
| [Equivalência](equivalencia.md) | O que a nova precisa ter para valer como a original? |
| [Projetos e migração](projetos.md) | Quem é dono da peça e onde se pode gravar? |
| [Catálogo e MCP](catalogo.md) | Como encontrar uma peça com pouco contexto? |
| [Interface](interface.md) | Como saber onde uma ação terá efeito? |
| [Isolamento](isolamento.md) | O que é comprovadamente descartável? |
| [Guias por etapa](agentes.md) e [backlog](backlog.md) | Onde intervir e que prova encerra cada tarefa? |

## Limites de engenharia propostos

- Preservar ESM no hub, TypeScript no 2D e Python nos motores existentes. Separar validação estrita de entrada, caso de uso e acesso a disco. Domínio não importa HTTP, SDK MCP, DOM nem executáveis. Adaptadores traduzem o mesmo erro tipado em status HTTP, saída CLI ou erro MCP. Nenhuma regra de escopo só no cliente.
- Um contrato versionado por operação, com exemplos de entrada, saída e erro testados em todos os transportes aplicáveis. JSON em stdout para CLI estruturada, protocolo reservado no stdio MCP, diagnóstico sanitizado em stderr. Injetar raiz, relógio e conectores nos testes.
- Travar no disco por biblioteca, projeto e recurso, nessa ordem, com prazo e liberação garantida. Conferir revisão após adquirir a trava. Gravar em estágio, verificar e publicar atomicamente quando possível. Registrar operação pendente para recuperar publicações de múltiplos arquivos. Não manter trava global durante rede ou render.
- Adaptador declara capacidades, versão mínima, verificação de saúde, timeout, cancelamento e efeito externo. Usar executável fixo e argv validado, ambiente mínimo por filho e limite de saída. Receitas são código local confiável apenas após revisão. Nunca executar material importado para listar ou visualizar. Manter `raw` restrito à CLI explícita.
- Medir duração, bytes, revisão, código de erro e ID de operação sem texto de cards, prompts, caminhos pessoais ou chaves. Priorizar compatibilidade das entradas de [package.json](../../package.json), [README](../../README.md) e [AGENTS.md](../../AGENTS.md). Não renomear diretórios como efeito da marca.

[Trazer a Forja nova para a pasta original](troca.md)
