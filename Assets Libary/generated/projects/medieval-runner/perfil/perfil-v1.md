# Perfil de estilo · Medieval Run Battle (`medieval-runner`)

## 1. Fonte e versão
v1 · 19/12/2026. Fonte: `C:\Users\Dicks\projects\Medieval Runner Battle\docs\arte\decupagem-referencia-mestra.md` (a referência-mestra 01, "The Accursed Pass", aprovada pelo Vitor como a atmosfera do jogo) e `direcao-de-arte.md`.

## 2. Em uma frase
Blocos estilo Blockbench/Minecraft com textura de pixel grande (32 px/m), iluminados por luz moderna: poças quentes de tocha e lampião no breu azul-petróleo, e névoa de distância de PS1 que engole o fundo. Forma e textura antigas, luz nova.

## 3. Prompt-âncora
```
Style: blocky low-poly model built only from boxes like a Blockbench / Minecraft model, big chunky pixel-art texture (about 32 pixels per meter, each texel clearly visible), crisp box edges, flat faces, detail painted in the texture and not in the geometry, slight tone variation inside each block, dark 1-texel seams on block edges. Dark medieval fantasy, gritty, slightly caricatured proportions (about 6 heads tall). Palette: cold dark steel and stone grays, worn leather and wood browns, dirty cloth. No pure black, no pure white. Background: flat neutral mid-gray, no floor, no scene. No text, no letters, no numbers, no watermark.
```

## 4. Conceito: externo, opcional
As imagens da série A/C e a referência-mestra já dão a direção. Para peças novas, o Vitor pode gerar a folha de modelo com o prompt-âncora (frente, 3/4, lado, costas) e salvar em `3d/references/<id>_A.png`. O lote 01 foi feito direto da decupagem, sem conceito novo.

## 5. Gerador
Forja 3D em **modo box** (cubos nativos, como o Blockbench), 16 unidades = 1 m, **`--uv-scale 2`** (2 px por unidade = 32 px/m), `texture_filter: nearest`. Biblioteca compartilhada do projeto: `3d/mr_lib/` (`blocks.py` para montar, `paint.py` para pintar). Forja 2D (`@core/pixel`, sem anti-aliasing) para tufos, sombra, superfície de portal, ícones e HUD.

## 6. Regras V (o olho da IA)
- **V-01 · Pixel grande e uniforme.** 32 px/m em tudo que é 3D: uma pedra da rua de 0,5 m tem ~16 texels, o elmo do herói ~12. Nada mais fino nem mais grosso.
- **V-02 · Só caixas.** Geometria de cubos e planos, faces planas, arestas retas, sem bisel, sem cilindro. Curvas viram degraus.
- **V-03 · Textura com variação.** Cada texel varia um pouco de tom dentro do bloco (o "não exatamente quadrado"); junta escura de 1 texel nas bordas dos blocos e das pedras.
- **V-04 · Fosco.** Sem brilho, sem PBR: roughness 1, metallic 0. Só olhos e chamas emitem.
- **V-05 · Duas famílias de cor.** Tudo é neutro-escuro e pega a cor da luz: aço e pedra frios, couro e madeira quentes. Laranja de fogo só nas chamas 2D. Vermelho saturado só nos olhos.
- **V-06 · Silhueta.** De costas e de longe (câmera do jogo, baixa e atrás) o asset se lê pela silhueta: chifres do elmo, ombreiras grandes, capa; elmo enorme do goblin; escudo de torre do orc.
- **V-07 · Proporção.** ~6 cabeças no herói; botas, ombreiras, mãos e elmo levemente grandes. Goblin atarracado, cabeça enorme.
- **V-08 · Medieval sombrio com humor ácido.** Nada moderno, nada limpo demais. Ferrugem, couro gasto, pano rasgado.
- **V-09 · Sem texto pintado.** Números dos portais são 2D no Godot.
- **V-10 · Chama não se pinta.** Tocha e lampião têm só o corpo; a chama é sprite 2D no Godot.

## 7. Regras VX (lições do Vitor)
- **VX-01 · 2026-12-19 · A imagem "The Accursed Pass" é a régua: pixel grande (32 px/m, não 128), bordas nítidas em resolução cheia, luz moderna · decupagem-referencia-mestra.md.**

## 8. Padrões D
- **D1 · Escala.** 1 unidade = 1 m na engine; na Forja 3D 16 unidades = 1 m. Grade de 2 m. Estrada de 7 m de largura (portal de 7 m).
- **D2 · Tamanhos.** Herói 1,70 m (com chifres até ~1,78). Goblin 1,1 m. Esqueleto 1,75 m. Orc 1,9 m. Poste 3,2 m. Meio-fio 0,19 m. Calçada 2 × 2 m.
- **D3 · Orçamento (triângulos).** Herói 150 a 1.500. Inimigo 100 a 1.200 (horda: tente ficar abaixo de 600). Cenário 2 a 600. Prop 12 a 800. Arma/projétil 12 a 400.
- **D4 · Material.** Um atlas por asset, albedo só. Olhos e chamas emissivos no Godot (nome com `Eye`/`flame`).
- **D5 · Pivô.** Na base, centrado. Kit da estrada na base, no centro da peça de 2 m. Projétil que gira (machado) no centro.
- **D6 · Nome.** `SM_`/`SK_` + `Env`/`Prop`/`Char`/`Weapon`/`Light` + nome + variação. ID na Forja em snake_case (`char_warrior_01`).
- **D7 · Rig.** Sem esqueleto: cada parte é um nó (transform group) com o pivô na junta, e o código Godot anima os nós. Nomes fixos: `Body`, `Head`, `Hip_L`, `Hip_R`, `Shoulder_L`, `Shoulder_R`, `Cape`; inimigos também `Eye_L`, `Eye_R`. Lado `_L` = +X (esquerda do personagem olhando para +Z).
- **D8 · Frente.** A Forja usa frente em +Z. O Godot usa −Z como frente: girar 180° no Y ao instanciar (como no Penumbra).
- **D9 · Textura.** 32 px/m, atlas até 512 × 512, potência de 2. 6 a 16 cores por asset.

## 9. Vistas de revisão
Frente, costas, 3/4 e lado; e a câmera do jogo: ~2,5 m atrás, ~2,8 m de altura, inclinada ~18°, FOV 55°, luz de tocha `#f5a63a` alcance 6 m e ambiente `#12232c`.

## 10. Destino na engine
- Godot 4.7, projeto `C:\Users\Dicks\projects\Medieval Runner Battle\godot`.
- 3D em `res://assets/models/`, 2D em `res://assets/textures/`.
- Import: filtro Nearest, `root_scale = 1.0`; nunca escalar o nó na cena.
- Cena de teste: `scenes/main.tscn` (corredor procedural + referência por cima).
