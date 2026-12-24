# Forja de assets

A forja tem três geradores programáticos de assets para jogos e aplicativos: 2D, 3D e áudio. Use o [README](README.md) para abrir o painel e localizar a biblioteca central.

## O que a Forja tem

Levantado em 22/12/2026. Rode os comandos na raiz da Forja. Skill nova ou comando novo entra aqui com uma linha.

### Habilidades

Abra o `SKILL.md` antes de começar o trabalho.

| Skill | Use quando | Caminho |
| --- | --- | --- |
| `ciclo-de-vida` | Criar, refazer ou revisar um asset de um jogo, ou criar o perfil de estilo de um jogo novo | [abrir](.agents/skills/ciclo-de-vida/SKILL.md) |
| `alinhar-pixel-art` | Uma imagem de IA vai virar pixel art de grade real e poucas cores | [abrir](.agents/skills/alinhar-pixel-art/SKILL.md) |
| `instalar-kit-godot` | Levar skills de jogo e verificador para um projeto Godot | [abrir](.agents/skills/instalar-kit-godot/SKILL.md) |
| `forja-audio` | Música, trilha, som, voz ou editar um arquivo de áudio, inclusive com Suno e ElevenLabs | [abrir](.agents/skills/forja-audio/SKILL.md) |
| `noct-asset-forge` | Desenhar em código sprites, texturas, ícones e UI (2D) | [abrir](noct-asset-forge-v2.5/.agents/skills/noct-asset-forge/SKILL.md) |
| `noct-review` | Conferir um PNG exportado ou uma tela montada (2D) | [abrir](noct-asset-forge-v2.5/.agents/skills/noct-review/SKILL.md) |
| `noct-setup` | Preparar o PC para a Forja 2D, ou algo do ambiente falhou | [abrir](noct-asset-forge-v2.5/.agents/skills/noct-setup/SKILL.md) |
| `forge-3d-orchestrator` | Pedido 3D com várias etapas, ou dúvida de por onde começar | [abrir](noct-asset-forge-3d-bb-v2/.agents/skills/forge-3d-orchestrator/SKILL.md) |
| `forge-3d-model` | Criar ou mudar geometria, hierarquia e rig | [abrir](noct-asset-forge-3d-bb-v2/.agents/skills/forge-3d-model/SKILL.md) |
| `forge-3d-texture` | Abrir UV e pintar a textura | [abrir](noct-asset-forge-3d-bb-v2/.agents/skills/forge-3d-texture/SKILL.md) |
| `forge-3d-animation` | Criar ou mudar clipes de animação | [abrir](noct-asset-forge-3d-bb-v2/.agents/skills/forge-3d-animation/SKILL.md) |
| `forge-3d-visualize` | Tirar prints do modelo de vários ângulos ou abrir no visualizador | [abrir](noct-asset-forge-3d-bb-v2/.agents/skills/forge-3d-visualize/SKILL.md) |
| `forge-3d-visual-conformance` | Dar opinião sobre a forma e as proporções, sem textura | [abrir](noct-asset-forge-3d-bb-v2/.agents/skills/forge-3d-visual-conformance/SKILL.md) |
| `forge-3d-export` | Entregar GLB, PNG ou BBModel, inteiro ou em partes | [abrir](noct-asset-forge-3d-bb-v2/.agents/skills/forge-3d-export/SKILL.md) |
| `forge-3d-manual-edits` | O modelo foi mexido à mão no Blockbench, ou veio um `.bbmodel` de fora | [abrir](noct-asset-forge-3d-bb-v2/.agents/skills/forge-3d-manual-edits/SKILL.md) |
| `forge-3d-setup` | Preparar o PC para a Forja 3D, ou falta alguma dependência | [abrir](noct-asset-forge-3d-bb-v2/.agents/skills/forge-3d-setup/SKILL.md) |

### Ferramentas

`<jogo>` é o ID do projeto. Nos comandos 3D, acrescente `--asset <id>`. Em outro PC, rode `npm install` na raiz antes dos comandos de GLB, prints e som.

| Para fazer | Comando | O que sai |
| --- | --- | --- |
| Abrir o [painel](README.md#abrir-o-painel) com o acervo e os visualizadores | `npm start` | http://127.0.0.1:8780 |
| Começar um projeto ou uma peça [2D](noct-asset-forge-v2.5/README.md) | `npm run forge -- 2d new-project <jogo>` e `2d new-asset <jogo> <pasta/nome> --engine pixel` | Receita `.ts` em `2d/source/` |
| Conferir e exportar 2D | `npm run forge -- 2d check <jogo>` e `2d export <jogo> <pasta/nome>` | Erros da receita e PNG em `2d/assets/` |
| Listar os projetos 2D, ou medir um PNG | `npm run forge -- 2d list` e `2d inspect <arquivo.png>` | Lista de peças, ou medidas do PNG |
| Começar uma peça 3D | `npm run forge -- 3d init <jogo>` | Receitas `.py` em `3d/scripts/<id>/` |
| Rodar as [etapas 3D](noct-asset-forge-3d-bb-v2/docs/pipeline.md), uma por vez | `npm run forge -- 3d model <jogo>`, depois `uv`, `texture` e `animation` | `model.bbmodel` e `texture.png` em `3d/assets/<id>/` |
| Exportar para o jogo ([opções](noct-asset-forge-3d-bb-v2/docs/exports.md)) | `npm run forge -- 3d export <jogo>` | GLB, PNG ou BBModel em `3d/assets/` |
| Ver o que já existe de uma peça e os números dela | `npm run forge -- 3d status <jogo>` e `3d inspect <jogo>` | Etapas prontas, medidas e erros de malha |
| Fotografar o modelo sem abrir janela | `npm run forge -- 3d capture <jogo> --turnaround` | PNG com quatro vistas |
| Usar uma opção avançada do 3D | `npm run forge -- 3d raw --help` | Lista de todos os comandos |
| Checar o ambiente 3D | `npm run forge -- 3d doctor` | O que falta instalar |
| [Validar](.agents/skills/ciclo-de-vida/SKILL.md) um arquivo contra o perfil do jogo | `npm run validar -- <jogo> <arquivo> --tipo <tipo>` | Regras que falharam, com o número medido |
| Conferir se um GLB está correto, ou todos de uma pasta | `npm run validar-glb -- <arquivo.glb ou pasta>` | Erros e avisos do formato. Não confere o estilo do jogo |
| Ver por dentro de um GLB | `npm run inspecionar-glb -- <arquivo.glb>` | Materiais, texturas, clipes, tamanho em metros, triângulos e malha aberta |
| Comparar dois prints | `npm run comparar-prints -- <antes.png> <depois.png> <diferenca.png>` | Quanto mudou e uma imagem com a mudança em vermelho. Use a mesma câmera, luz e instante |
| Criar e gerar uma [música por código](noct-music-forge/AGENTS.md) | `npm run forge -- audio novo <jogo> <nome>` e `audio tocar <jogo> <nome>` | OGG, uma faixa por camada, MIDI e conferência |
| [Modificar um áudio](noct-music-forge/docs/editar.md) ou fazer variações | `npm run forge -- audio editar <entrada> <saida> --tom -3 --variacoes 4` | Áudio novo e a receita. O original fica igual |
| [Dirigir](noct-music-forge/docs/direcao-de-voz.md) e fazer uma [voz de teste](noct-music-forge/docs/vozes.md) | `npm run forge -- audio direcao "texto" --salvar <ficha.json>` e `audio atuar <lote.json> <pasta>` (inglês, placa de vídeo) ou `audio falar` (rascunho) | Como cada frase é dita, texto para o ElevenLabs, áudio e receita |
| Guardar áudio do Suno ou do ElevenLabs | `npm run forge -- audio registrar <jogo> <nome> <arquivo> <receita.json>` | Arquivo em `audio/assets/`, com pedido e licença |
| Testar e medir a Forja de Áudio | `npm run forge -- audio testar` e `audio bench` | Passou ou falhou, e o que mudou nas músicas de referência |
| Gerar um som retrô | `npm run gerar-som -- <som.json> <saida.wav>`, ou um modelo como `pickupCoin`, `hitHurt` ou `explosion` no lugar do JSON | WAV. Com modelo, sai também o JSON para repetir o mesmo som |
| Alinhar pixel art de IA | `npm run alinhar -- <entrada> <saida> --cores 24` | PNG na grade, com poucas cores |
| Instalar o [kit Godot](kits/godot/README.md) num jogo | `npm run kit-godot -- <pasta do projeto> --simular` | Lista do que seria copiado. Sem `--simular`, copia e verifica |
| Trazer projetos antigos para a biblioteca | `npm run adopt` | Cópias em `generated/projects/` |
| Testar os geradores e o painel | `npm test` | Passou ou falhou |

### Acervo pronto

Procure aqui antes de gerar. Fica em `Assets Libary/` e aparece no painel.

| Pasta | O que tem |
| --- | --- |
| `Animations/` | Universal Animation Library 1 e 2, com rig humanoide, em GLB e FBX |
| `Models/`, `Textures/`, `Masks/` | Kits medievais e de masmorra, texturas retrô, botões de controle e máscaras de luz |
| `FX/`, `VFX/`, `Smokes/` | Efeitos para Godot, sequências de quadros e fumaça |
| `Sounds/`, `Voices/` | Efeitos sonoros, vozes e os instrumentos da Forja de Áudio. Para um efeito retrô novo, use `gerar-som` |
| `generated/projects/<jogo>/` | Peças e receitas de cada jogo. Perfil de estilo: [medieval-runner](<Assets Libary/generated/projects/medieval-runner/perfil/perfil.md>) e [penumbra](<Assets Libary/generated/projects/penumbra/perfil/perfil.md>) |

Ferramentas pesquisadas, com as que já estão instaladas: [ferramentas candidatas](docs/ferramentas-candidatas.md).

### Ferramentas que ficam no jogo

Teste, balanceamento e chefes do Medieval Runner Battle: `../Medieval Runner Battle/docs/pipeline/ferramentas.md` e as skills em `../Medieval Runner Battle/.claude/skills`. O gate de arte também roda de lá, com `node tools/arte/gate.mjs`.

## Escolha o projeto e o gerador

1. Use o projeto indicado no pedido ou o projeto já estabelecido na conversa. Se houver ambiguidade, confirme qual projeto deve receber o asset. Na raiz, use `npm run forge -- 2d ...`, `3d ...` e `audio ...` para trabalhar na biblioteca central.
2. Abra o guia do gerador antes de editar. Para um pedido misto, siga o guia de cada etapa.

   | Pedido | Gerador | Guia para agentes |
   | --- | --- | --- |
   | Sprites, texturas, tiles, decals, ícones e UI | NoctAssetForge 2D | [AGENTS.md do 2D](noct-asset-forge-v2.5/AGENTS.md) |
   | Modelos, UV, pintura, rig, animação e exportação GLB | NoctAssetForge 3D | [AGENTS.md do 3D](noct-asset-forge-3d-bb-v2/AGENTS.md) |
   | Música, voz, efeito sonoro e edição de áudio | Forja de Áudio | [AGENTS.md do áudio](noct-music-forge/AGENTS.md) |

3. Abra `Assets Libary/generated/projects/<projeto>/`. Use `2d/source/` para receitas 2D, `audio/source/` para partituras e `3d/project.json` para localizar as receitas 3D. Leia o `AGENTS.md` e a direção de arte do projeto, quando presentes. Confira o inventário antes de criar outra peça.

## Ciclo de vida e estilo do jogo

Todo asset feito para um jogo passa pela skill [`ciclo-de-vida`](.agents/skills/ciclo-de-vida/SKILL.md): ficha, geração, validação por script, validação visual, loop de até 5 correções e revisão do Vitor. As regras de estilo de cada jogo ficam no perfil em `Assets Libary/generated/projects/<jogo>/perfil/` (`perfil.md` e `regras.json`). Sem perfil, crie um antes de gerar. Valide com `npm run validar -- <jogo> <arquivo> --tipo <tipo>`. Visão geral em [docs/ciclo-de-vida](docs/ciclo-de-vida/README.md).

## Imagem de IA que vira pixel art

Para textura, ícone ou moldura gerada por IA, use a skill [`alinhar-pixel-art`](.agents/skills/alinhar-pixel-art/SKILL.md) antes do ciclo de vida. Ela coloca a imagem numa grade real e reduz as cores: `npm run alinhar -- <entrada> <saida> --cores 24`.

## Produção e entrega

- Mantenha fontes, paletas, referências e saídas separadas por projeto. Use referências de outro projeto quando o pedido autorizar. Alterações no código compartilhado (`core/`, `Tools/`, `lib/`) fazem parte da manutenção dos geradores.
- Guarde produtos oficiais em `2d/assets/`, `3d/assets/` ou `audio/assets/` dentro do projeto escolhido. Áudio e arquivos importados podem ficar nas pastas por tipo da biblioteca compartilhada, fora de `generated/projects/`.
- Gere apenas as etapas e os formatos solicitados. Valide a saída com os comandos e critérios visuais do gerador e com as regras do projeto.
- Entregue a receita e os arquivos gerados. Se o pedido ou o projeto definir integração com uma engine, siga o destino, a nomenclatura e as verificações do projeto. Atualize seu inventário quando houver um definido.
