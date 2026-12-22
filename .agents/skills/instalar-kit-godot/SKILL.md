---
name: instalar-kit-godot
description: Instala num projeto Godot 4 o kit da Forja com 9 skills de jogo (habilidades, game feel, UI, partículas, shaders, desempenho), o verificador e o servidor que joga e tira prints. Use quando o Vitor começar um jogo Godot novo ou pedir para levar as ferramentas do Medieval Runner para outro projeto.
---

# Instalar o kit Godot

Rode na raiz da Forja:

```powershell
npm run kit-godot -- "C:\caminho\do\projeto" --simular
npm run kit-godot -- "C:\caminho\do\projeto"
npm run kit-godot -- "C:\caminho\do\projeto" --skills godot-ui,shader-basics
```

1. A pasta é a raiz do repositório. O `project.godot` pode estar nela ou em `godot/`.
2. Comece com `--simular` e confira a lista.
3. O script compara a versão do Godot com a do projeto. Se forem diferentes, ele para sem copiar. Defina `GODOT_PATH` com a versão certa.
4. Ele cria só o que falta. O que já existe aparece como `mantido`. Um `.mcp.json` existente não é alterado: o script mostra o trecho para juntar.
5. No fim roda `tools/qa/verificar.mjs`. Na primeira vez isso importa o projeto e cria a pasta `.godot/`. Uma falha aqui pode ser anterior ao kit: relate, não corrija sem pedido.
6. Se o projeto tiver `AGENTS.md`, proponha ao Vitor uma linha sobre as skills e o verificador. O script não mexe nesse arquivo.

Conteúdo, licenças e o que ficou de fora: [kits/godot](../../../kits/godot/README.md).
