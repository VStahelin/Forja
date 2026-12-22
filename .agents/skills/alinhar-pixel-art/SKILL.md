---
name: alinhar-pixel-art
description: Transforma imagem de pixel art feita por IA, com pixels tortos e milhares de cores, em pixel art de grade real e poucas cores. Use quando o Vitor trouxer uma imagem gerada (textura, ícone, moldura, botão) para virar asset, ou para reduzir uma textura à grade certa.
---

# Alinhar pixel art

Rode na raiz da Forja:

```powershell
npm run alinhar -- "entrada.jpg" "saida.png" --cores 24
npm run alinhar -- "pasta de entrada" "pasta de saida" --cores 24
npm run alinhar -- "entrada.jpg" "saida.png" --jogo medieval-runner
```

1. Comece por `--cores 16` a `--cores 32`, que preserva o tom da imagem.
2. Para obrigar a paleta do jogo, use `--jogo <id>`. Evite `--papeis` com poucos tons: uma pedra cinza pode virar marrom, porque a ferramenta escolhe a cor mais próxima disponível.
3. Se a grade detectada ficar errada, informe o tamanho do pixel na entrada com `--pixel <n>`.
4. Compare a saída com o original, ampliada e na câmera do jogo.
5. Siga o [ciclo de vida](../ciclo-de-vida/SKILL.md): validação por script, visual e aprovação do Vitor.

A saída tem um pixel por célula da grade, então o tamanho varia (uma textura de 2048 px virou 72 px). Confira a densidade em px/m e a emenda entre repetições antes de usar em parede ou chão. A ferramenta corrige grade e cores. Ela não conserta desenho ruim.

O motor é o [spritefusion-pixel-snapper](https://github.com/Hugo-Dz/spritefusion-pixel-snapper) 1.0.0 (MIT), commit 02f9315, compilado para WASM em `scripts/snapper/`.
