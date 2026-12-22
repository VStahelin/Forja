# Kit Godot

Skills e verificador para qualquer projeto Godot 4, copiados do Medieval Runner Battle em 22/12/2026 e sem nada específico dele. Para instalar, use a skill [`instalar-kit-godot`](../../.agents/skills/instalar-kit-godot/SKILL.md).

| Pasta | No projeto vira | O que é |
|---|---|---|
| `skills/` | `.claude/skills/` | 9 guias: ability-system, game-feel, godot-optimization, godot-ui, limboai, particles-vfx, resource-pattern, roguelike, shader-basics |
| `qa/` | `tools/qa/` | `verificar.mjs` abre todos os scripts, cenas e shaders e lista o que quebrou. `godot-mcp.mjs` liga o servidor que joga e tira prints |
| `mcp.json` | `.mcp.json` | Registro do servidor `godot` para o Claude Code |

- As skills são referência geral. As regras e o código do projeto vencem. Elas citam outras skills das coleções de origem (`state-machine`, `save-load`) que não estão no kit.
- `limboai` só serve com o addon [LimboAI](https://github.com/limbonaut/limboai) instalado no projeto. O kit não traz o addon.
- O servidor `godot` baixa o `godot-mcp-runtime@4.0.1` pelo npx no primeiro uso e executa código no PC com o seu usuário.
- Ficaram no jogo, por dependerem dele: `criar-chefe` (Ogro e arena), `testar-jogo` (cenas e opções do jogo) e `tools/balanceamento` (o bot conhece o herói, as cartas e a estrada).

Origem, licenças e diferenças em relação ao original: [ORIGEM.md](ORIGEM.md).
