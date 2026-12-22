# Perfil de estilo · Penumbra

## 1. Fonte e versão
v2 · 07/12/2026. Fonte: `C:\Users\Dicks\projects\Penumbra\docs\arte\guia-de-estilo.md` (v2) e `prompts-personagens.md`. A v2 traz a direção de arte do Cleaners (`C:\Users\Dicks\projects\Limpadores\docs\arte\direcao-de-arte.md`) para o Penumbra. A v1 (low poly chanfrado sem pixel) está em `perfil/v1/`.

## 2. Em uma frase
Catacumba da Era do Gás em 3D low poly com cara de PS1, texturas em pixel art de alta densidade (128 px/m), vista de cima: pedra fria no breu, uma poça de luz quente em volta do velador, e coisas do abismo que brilham em ciano.

## 3. Prompt-âncora
```
Style: crisp, dense hand-pixelled pixel art like a high-resolution game texture painted on a PS1-era low-poly 3D model, no anti-aliasing, ordered dithering for shading, dark 1-2 px outlines on seams and plate edges, small limited palette, soft painted ambient occlusion, no strong directional cast shadows. Simple chunky silhouette with flat planar volumes, designed to be rebuilt as a low-poly 3D model with the detail in the texture, not in the geometry. Cold desaturated palette: slate blue-grays, cast iron, dark navy cloth, old leather browns, bone and wax off-whites. No pure black, no pure white. Background: flat neutral mid-gray, no floor, no scene, no other characters. No text, no title, no labels, no letters, no numbers, no watermark.
```

## 4. Conceito: externo
O Vitor gera a imagem no Higgsfield ou no Nano Banana. A IA entrega **2 variações** por asset, em blocos separados. Molde (folha de modelo, como no Cleaners):
```
Character model sheet / turnaround for Penumbra, an original dark isometric shooter set in gas-lit catacombs around 1895, with Lovecraftian cosmic horror. The character is <NOME>: <descrição, altura em metros>. Pose and layout: strict T-pose (ou neutral standing pose para criatura), SAME character four times side by side, same scale: front, three-quarter front, side, back. Proportions: stylized, slightly caricatured, about 5.5 heads tall. <prompt-âncora>, com a paleta do asset e "glowing cyan only in <onde>".
```
Para prop: objeto sozinho, vistas frente, 3/4, lado e cima, mesmo fundo cinza. Imagens vão para `Assets Libary/generated/projects/penumbra/3d/references/<id>_A.png` e `_B.png`.

## 5. Gerador
Forja 3D, modelagem livre, **modo pixel**: 16 unidades = 1 m, `--uv-scale 8` (128 px/m) em todas as partes, `texture_filter: nearest`. Forja 2D para texturas tileáveis, decals, chamas e HUD, com o motor `@core/pixel`, `antialiasing: 'none'`, `scale: 1`.

## 6. Regras V (o olho da IA)
- **V-01 · Pixel uniforme.** Os pixels da textura têm o mesmo tamanho que os do piso de pedra ao lado (128 px/m). Nenhuma parte mais grossa ou mais fina.
- **V-02 · Pixel art de verdade.** Sem anti-aliasing, sem gradiente liso, transição por dithering ordenado, junta escura de 1 a 2 px entre blocos e placas.
- **V-03 · Low poly PS1.** Faces planas à vista, arestas duras, sem bevel arredondado. Detalhe na textura, não na malha.
- **V-04 · Fosco.** Nada brilha, exceto o que emite luz. Sem PBR.
- **V-05 · Papel das cores.** Laranja (`fogo`) só em chama da Ordem e no clarão. Ciano (`abissal`) só em olho, projétil, runa e órgão de inimigo. Verde-claro (`gas`) só em lampião a gás. Vermelho (`sangue`) só em ferida e decal. O resto é frio.
- **V-06 · Silhueta.** Na câmera do jogo e em cinza, o asset se reconhece só pela silhueta.
- **V-07 · Proporção.** ~5,5 cabeças, levemente caricato: cabeça, mãos e pés um pouco grandes. Velador 1,70 m. Lampião e revólver levemente exagerados.
- **V-08 · Era do Gás.** Conteúdo de ~1890 a 1905: latão, ferro fundido, vidro, gás, cera, sobretudo, cartola, revólver de época. Nada de fantasia medieval (armadura, espada mágica) e nada moderno.
- **V-09 · Horror sério.** Sem piada visual, sem gore cômico, sem slime verde. Gore contido e pixelado.
- **V-10 · Clima na cena.** Na sala de teste, a maior parte da tela é quase preta azulada; onde há luz, a imagem fica nítida.
- **V-11 · Sem texto.** Nenhuma letra ou número pintado. Símbolos da Ordem e runas são formas abstratas.
- **V-12 · Sujeira separada.** Sangue, cera derramada, icor e fuligem que mudam no jogo são decals, não pintura na textura base.

## 7. Regras VX (lições do Vitor)
- **VX-01 · 2026-12-07 · O Penumbra segue a direção de arte do Cleaners (PS1 + pixel art a 128 px/m) e não mais o low poly chanfrado sem pixel da v1 · as peças de cripta do Cleaners que entraram no protótipo.**

## 8. Padrões D
- **D1 · Escala.** 1 unidade = 1 m (na Forja 3D, 16 unidades = 1 m). Grade de 2 m.
- **D2 · Tamanhos.** Velador 1,70 m. Enxame 0,3 a 0,5 m. Rastejante 0,6 m de altura. Corredor 1,6 m. Cuspidor 1,9 m. Sombra e Apagador 1,8 a 2,2 m. Brutamontes 2,6 m. Piso 2 × 2 m. Parede 2 × 4 × 0,5 m. Porta 1,2 × 2,4 m.
- **D3 · Orçamento (triângulos).** Velador 1.500 a 3.000. Inimigo 800 a 2.500. Enxame 150 a 600. Brutamontes e chefe 2.000 a 4.500. Arma 150 a 600. Prop 20 a 800 conforme o tamanho; prop grande (1 a 3,5 m, cobertura ou obstáculo, tipo `prop_grande`) 60 a 1.500. Módulo de pedra 2 por face (até 200 com recorte). Cenário simples 20 a 300.
- **D4 · Material.** Sem PBR: roughness 1, metallic 0. Só albedo, mais emissivo em chama, clarão e abissal (nome do material com `eye`, `flame`, `bullet`, `orb`, `glow` ou `emis`). Normal map + AO só no kit de pedra de piso e parede.
- **D5 · Pivô.** Na base, centrado. Portas e alavancas na dobradiça. Peças modulares também com pivô na base, no centro (como as do Cleaners). Prop preso na parede (tocha, grilhão) tem o pivô no ponto de fixação; a falha de PV-02 nele é esperada.
- **D6 · Nome.** Padrão do Cleaners: `Prefixo_Categoria_Nome_Variação`. Prefixos `SM_`, `SK_`, `T_` (`_D`, `_E`, `_N`), `M_`, `P_`, `AN_`, `FX_`. Categorias `Env`, `Prop`, `Char`, `Weapon`, `Light`, `Decal`. Ex.: `SK_Char_Velador_01`, `SM_Weapon_Revolver_01`. ID na Forja em snake_case: `char_velador_01`.
- **D7 · Tema por padrão.** Sem indicação, o asset é do andar 1: catacumbas da catedral.
- **D8 · Textura.** 128 px/m. Atlas de prop ou personagem até 1024 × 1024. Tileáveis em potência de 2 (piso 1024 × 1024 para 8 × 8 m, parede 1024 × 512 para 8 × 4 m). 8 a 16 cores por asset.
- **D9 · Animação.** Fluida, chaves `linear` ou `catmullrom`, nunca `constant`.

## 9. Vistas de revisão
Frente, lado, 3/4, cinza sem textura, um close de 1 m para conferir o tamanho do pixel ao lado do piso, e a câmera do jogo (ortográfica, tamanho 16, inclinada ~40°, girada 45°) com luz ambiente `#0a1430` fraca e o lampião `#f5a63a` de alcance ~5 m.

## 10. Destino na engine
- Godot 4.7, projeto `C:\Users\Dicks\projects\Penumbra`.
- Formato `.glb`. Pastas `res://assets/environment/`, `res://assets/characters/`, `res://assets/props/`, `res://assets/vfx/`.
- Import: filtro Nearest com mipmaps, sem perda, sRGB, `root_scale = 1.0`. Nunca escalar o nó na cena.
- Cena de teste: a sala de cripta do protótipo (`scenes/main.tscn`).
