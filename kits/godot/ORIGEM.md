# Origem e licenças

Copiado de `Medieval Runner Battle/.claude/skills` e `Medieval Runner Battle/tools/qa` em 22/12/2026.

| Item | Origem | Versão | Licença |
|---|---|---|---|
| ability-system, godot-optimization, godot-ui, limboai, particles-vfx, resource-pattern, shader-basics | [GodotPrompter](https://github.com/jame581/GodotPrompter) | commit 27fb5b2 | MIT, em `LICENSE` de cada pasta |
| game-feel, roguelike | [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) | commit 2edd54a | Apache 2.0, em `LICENSE` e `NOTICE` de cada pasta |
| `qa/` e `mcp.json` | Medieval Runner Battle | 22/12/2026 | do próprio Vitor |
| godot-mcp-runtime (baixado pelo npx, não incluído) | [godot-mcp-runtime](https://github.com/Erodenn/godot-mcp-runtime) | 4.0.1 | MIT |

As 9 skills são cópias idênticas às instaladas no jogo. Os commits foram anotados na instalação, em `Medieval Runner Battle/docs/pipeline/ferramentas.md`.

Mudou no verificador, em relação ao do jogo: aceita o projeto na raiz ou em `godot/`, escolhe o Godot pela versão do `project.godot` e para se ela não bater, importa o projeto na primeira vez, usa também `python -m gdtoolkit.linter` e não falha sem `run-tests/`.
