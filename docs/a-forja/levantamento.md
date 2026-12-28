# Evidências da arquitetura atual

[Mapa](README.md) · Inspeção estática. As consequências abaixo são inferências de código, sem medições de latência nem execução de geradores.

| Superfície e evidência | Fluxo efetivo | Consequência para a transição |
| --- | --- | --- |
| [Servidor](../../hub/server.mjs) e [engines](../../hub/engines.mjs) | Node 20+, HTTP em loopback, Host permitido e Origin verificado quando presente em POST/PUT. Antes de escutar, sobe Vite do 2D (prefere 5174), Python 3D em porta dinâmica, lê `Direct link` do stdout com limite de 20 s e confere saúde. | Dependência de texto e dos dois ambientes até para consultar arquivos. Preservar verificações de origem e criar handshake estruturado. |
| Interface (`hub/ui/app.js`, retirado), HTML (`hub/ui/index.html`, retirado) | JS modular, templates HTML, CSS e diálogo nativo. `refresh` reúne biblioteca e bancada. `/api/workbench` combina CLI 2D JSON, catálogo HTTP 3D e diretórios. Iframes com `embed=1`. Consulta `/api/version` a cada 2,7 s mede início e arquivos servidos da UI. | A versão da UI não representa revisão do acervo. A montagem dos frames não passa projeto em `renderWorkbench`. |
| [Biblioteca](../../hub/library.mjs) | `GET /api/library` descobre categorias fixas e extras, percorre comuns e `assets` dos três motores, classifica por formato/caminho e ordena por mtime. `/api/metadata` e `/media/` atendem detalhe e streaming com Range. `PUT /api/import` e `POST /api/move` tratam importados. | Custo proporcional ao conjunto para obter a lista. Unidade é arquivo, inclusive auxiliares. Renomear pacote exige preservar referências internas. |
| Modelos (`hub/ui/model.js`, retirado), animações (`hub/ui/animations.js`, retirado), mídia (`hub/ui/media-tools.js`, retirado) | Three, GLTFLoader e parsers vêm do viewer 3D. Inspetor em frame, clipes no rig, atlas e sequências, cenas FX aproximadas em WebGL. [Captura Godot](../../hub/capture-fx.gd) é separada. | Alterar vendor ou URL pode quebrar a Biblioteca. Não prometer paridade com shaders nativos. |
| [CLI](../../hub/cli.mjs), [workspace](../../hub/workspace.mjs) | `npm run forge` traduz argumentos, herda stdio e propaga saída. Injeta `FORGE_PROJECTS_ROOT`. `FORGE_PYTHON` ou py -3.12 no Windows. Jobs HTTP validam ações e usam Set por motor/projeto. | Trava do servidor não coordena outra CLI. Herança de ambiente merece redução. |
| [2D](../../forja-2d/tools/forge.ts) e [exportação](../../forja-2d/tools/export.ts) | tsx, receitas TS, `source/_theme.ts` como marcador do hub, check e export via servidor e Chromium, PNG/JPEG e folhas de quadros. | Uma pasta 2D criada por Imagens não comprova motor inicializado. |
| [3D](../../forja-3d/Tools/forge.py), [manifesto](../../forja-3d/Tools/project_manifest.py), [exportador](../../forja-3d/Tools/asset_export.py) | `Tools.forge` recebe pasta, `project.json` liga scripts, modelo e variantes. Modelagem, UV, textura e animação operam em etapas. Pillow, NumPy, trimesh e Playwright constam dos [requisitos](../../forja-3d/requirements.txt). | Manter BBModel editado, GLB de engine e texturas distintos. Não regenerar para catalogar. |
| [Music](../../forja-music/musica/cli.py), [agregador](../../hub/audio.mjs), player (`hub/ui/audio.js`, retirado) | Python sob demanda com PYTHONPATH próprio, NumPy/SciPy, soundfile, soxr e numba. `/api/audio` reúne projetos, partituras, fichas, camadas, MIDI, referência de bench e histórico `.forja-audio.jsonl`. Player consulta periodicamente e dispara `tocar`. | Resposta ampla até para um item. Distinguir fonte desatualizada, importação sem partitura e saída ausente. |
| [Imagens](../../hub/imagem.mjs) e aba (`hub/ui/images.js`, retirado) | GET/POST `/api/images`, CLI e MCP. Google via HTTP, chave externa em `~/.forja/google-ai-studio.env`. PNG e JSON em `2d/assets/ia`. `forge-image-project` salvo separadamente. | Exclusão em memória de uma geração no painel não cobre outros processos. Preservar estimativa grátis, aviso de quantidade e custo antes de qualquer chamada paga. |
| [Quadros](../../hub/kanban.mjs), aba (`hub/ui/kanban.js`, retirado) | `POST /api/kanban`, Zod, proper-lockfile, revisão e conflito 409. Lista une pastas e quadros. `kb-project` tem fallback medieval-runner. Markdown-it, hierarquia e arquivo. JSON e vínculo .link.json em `~/.forja/kanban`, backup no jogo em `docs/planejamento`, restauração explícita com cópia anterior. | Lista não comprova existência de quadro. Seleções de Imagens e Projetos podem divergir. Manter dados ativos externos. |
| [MCP](../../hub/kanban-mcp.mjs) | SDK stdio registra ações de quadro e três ferramentas de imagem, retorna texto JSON e structuredContent. | Falta consulta geral de assets. Não acoplar busca à abertura do painel. |
| [Ferramentas](../../hub/ferramentas.mjs), [kit](../../kits/godot/README.md), [Music](../../forja-music/README.md) | glTF Transform, gltf-validator, odiff-bin e jsfxr na raiz. Kit instala no jogo. Suno e ElevenLabs entram pelo fluxo de registro de áudio. [Addon Blender](../../blender-mcp/addon.py) separado. | Tratar arquivos, licença e destino como fronteiras explícitas. Não presumir conexão automática de serviços externos ao hub. |

## Inventário observado

Contagem de arquivos regulares recursiva com `Get-ChildItem -File -Recurse -Force` por subpasta em `C:\Users\Dicks\projects\forja de assets\Assets Libary` e na cópia de trabalho. Inclui fontes, dependências de pacotes e auxiliares. Exclui arquivos soltos da raiz. Não mede peças únicas nem equivalência de conteúdo.

| Pasta | Original | Worktree |
| --- | ---: | ---: |
| generated | 7.784 | 7.130 |
| Outros | 65 | 63 |
| Textures | 5.486 | 5.486 |
| Sounds | 2.276 | 2.276 |
| Models | 855 | 855 |
| Voices | 546 | 546 |
| Masks | 456 | 456 |
| FX | 381 | 381 |
| VFX | 215 | 215 |
| Smokes | 80 | 80 |
| Animations | 12 | 12 |

`generated` soma 1.437.852.112 bytes no original e 1.076.026.055 na cópia. O saldo de 656 arquivos no conjunto não identifica ausências individuais. Comparar por caminho e hash antes de qualquer consolidação. `Outros` em disco e `Other` rotulado “Outros” no JS podem parecer a mesma categoria.

Ambas as árvores mostram `cleaners`, `dark-fantasy` e `forge-assets` com 2D e 3D, `medieval-runner` com os três motores e perfil, `penumbra` com 3D e perfil e `wallbox` com 2D. São pastas, não atestados de prontidão. `forge-assets/2d/assets/branding/forge-mark.png` já existe. O [adopt](../../hub/adopt.mjs) copia projetos legados 2D/3D para destinos livres via estágio, sem reconciliar versões divergentes. Ver [resíduos encontrados](isolamento.md).
