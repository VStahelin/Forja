# Diário · skill de ciclo de vida

Registro etapa por etapa da criação da skill genérica. Mais recente embaixo.

## 26/11/2026

**Etapa 1 · Leitura.** O ciclo de vida anexado veio do Cleaners (20/11): pedido → ficha → geração → script → visual → loop de 5 → Godot → revisão → aprendizado. Tudo nele apontava para arquivos do Cleaners (`motor-de-decisao.md`, `regras.json`, skill `criar-asset`, `cleaners-godot/`). A Forja tinha skills de geração (2D `forja-review`, 3D `forge-3d-visual-conformance`), mas nenhuma que soubesse do estilo de um jogo.

**Etapa 2 · Desenho.** Decisão: separar em duas camadas.
- Forja: o ciclo, os estados, o validador e o formato do relatório. Arquivo: [README.md](README.md).
- Jogo: um perfil em `Assets Libary/generated/projects/<jogo>/perfil/` com `perfil.md` (regras V, padrões D, prompt-âncora), `regras.json` (regras S com números), `conjunto-ouro.md` e `estados.md`.
- Entrou uma etapa nova, **Conceito**, porque no Penumbra o Vitor gera a imagem de referência fora (Higgsfield / Nano Banana) antes da modelagem.

**Etapa 3 · Skill e validador.** Criados em `.agents/skills/ciclo-de-vida/`:
- `SKILL.md`: as 10 etapas, o loop de 5, quando parar e perguntar.
- `references/perfil-de-estilo.md` (formato do perfil e lista de checagens), `ficha.md` e `relatorio.md`.
- `scripts/validar.mjs`: validador genérico em Node, sem dependências. Lê `.glb` (triângulos, medidas com escala e skin, pivô, materiais, texturas PNG) e `.png` (tamanho, paleta, fração escura). Comando: `npm run validar -- <jogo> <arquivo> --tipo <tipo>`.
- Teste: o paladino do Cleaners contra o perfil do Penumbra deu `GE-01: 2.628 tri (mín. 3.000)`, `ES-01: altura 1,75 m (esperado 1,00 a 1,20 m)` e `TX-01: 1024×1024 (máx. 512)`, que é o esperado para um asset de outro jogo. PNGs de teste confirmaram `CO-01` (paleta) e `CO-02` (fração escura).
- Limites: cor por vértice, JPG e WebP não são lidos pelo script; ficam para a validação visual.

**Etapa 4 · Perfil do Penumbra.** Criado em `Assets Libary/generated/projects/penumbra/perfil/` a partir do `guia-de-estilo.md` v1:
- `perfil.md`: prompt-âncora, conceito externo (Higgsfield / Nano Banana, 2 variações), regras V-01 a V-11, padrões D1 a D8, vistas de revisão e destino no Godot.
- `regras.json`: 9 tipos (personagem, inimigo, enxame, cenario, prop, vfx, textura, conceito, cena), paleta de 21 cores e 14 regras S.
- `estados.md`: o kit de teste já listado, em **Conceito**. `conjunto-ouro.md` vazio; a régua provisória é a referência 01.
- Assumido, para o Vitor confirmar: convenção de nomes `SK_/SM_/FX_/T_` (D6), faixa do enxame (D2, D3), 4 cores de material (latão na sombra, ferro, osso, couro) e a pasta `res://assets/<categoria>/` no Godot.

**Etapa 5 · Ligação.** `AGENTS.md` da raiz ganhou a seção "Ciclo de vida e estilo do jogo", e o `package.json` ganhou `npm run validar`. Rodado no PC: o goblin do Cleaners como `inimigo` do Penumbra passa em quase tudo e falha só em `PV-02` (pivô 8 cm fora do centro em z), o que confirma que o comando funciona da raiz.

## 07/12/2026

**Perfil do Penumbra v2.** O Vitor pediu a direção de arte do Cleaners no Penumbra. `perfil.md` e `regras.json` subiram para v2 (a v1 está em `perfil/v1/`): pixel art a 128 px/m, arestas duras, sem PBR, 5,5 cabeças, nomes do Cleaners (`SK_Char_…`), paleta do Cleaners sem `magia` e `slime` e com `noite`, `latao`, `carne_morta`, `abissal` e `gas` (71 cores). Pivô de cenário passou para o centro, como nas peças do Cleaners. Validado: parede, crânio e tocha do Cleaners passam (a tocha falha só PV-02, esperado em prop de parede); o brutamontes e o cuspidor atuais falham (triângulos, textura 2048), por isso ficaram "A adaptar".

## 19/12/2026

**Perfil do Medieval Run Battle (`medieval-runner`) v1 e lote 01.** Perfil novo a partir da decupagem da referência-mestra "The Accursed Pass": cubos estilo Blockbench (modo box), 32 px/m (`--uv-scale 2`), paleta de 2 famílias (azul-petróleo frio e âmbar quente), nós de pivô com nomes fixos para o Godot animar. Lote 01: 16 GLB (herói, 3 inimigos, kit da estrada, poste, moldura de portal, machado, barril) e 8 PNG 2D. Validação: 14 GLB passam; esqueleto e orc falham só em PV-02 (arma e escudo à frente, esperado). Loop: 1 correção (muretas sem o bloco caído, PV-02). Relatório: `C:\Users\Dicks\projects\Medieval Runner Battle\docs\pipeline\lote-01-relatorio.md`.
