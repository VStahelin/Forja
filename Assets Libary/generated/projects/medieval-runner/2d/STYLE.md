# Estilo 2D: medieval-runner

Fonte da direção: `../perfil/perfil.md` e `../perfil/regras.json`. Este arquivo só resume o tema e o que ele não expressa.

## Resumo do tema (`source/_theme.ts`)

- `PALETTES`: cores do perfil por papel (breu, névoa, metal, madeira, couro, palha, fogo, portal ouro, portal sangue).
- `RAMPS`: rampas da sombra para o brilho de cada papel.
- `ALPHAS` + `comAlpha()`: níveis discretos de alpha para sombra e superfície do portal.
- `RULES`: lados em px (tufo 16, sombra 32, portal 64, ícone 32).

## Especificações que o tema não expressa

- Resolução e escala: motor pixel (`@core/pixel`), `scale: 1`, tamanhos em potência de 2.
- Bordas: sem anti-aliasing. Sprites opacos usam `antialiasing: 'none'`. Assets com alpha parcial (sombra, portal) não usam esse modo (ele forçaria alpha 0/255) e fazem a suavidade com dither Bayer 4 × 4.
- Contorno de ícone: 1 px de `breu0` (`addOutline`), silhueta clara na diagonal de 45°.
- Tufos: base na última linha (pivô no chão, dois planos em X no Godot).
- Portal: tileável na vertical (frequências inteiras sobre 64 px); borda lateral mais clara.
- Fogo só em chamas 2D; ouro e sangue só nos portais.
- Nome final no Godot segue NO-01 do perfil (`T_Decal_*`, `T_FX_*`, `ICO_Icon_*`); as fontes ficam em snake_case e o PNG exportado é copiado com o nome final.

## HUD em camadas · perfil v3
Para interface modular siga também docs/arte/hud-em-camadas.md no jogo. Dimensões nativas em escala 1, livres da exigência de potência de dois para permitir recortes precisos. Use PNG RGBA nas silhuetas. As bases e os preenchimentos retangulares totalmente opacos podem sair RGB. Use o grupo stonehud/_parts.ts para as rampas específicas da interface e o tema geral para cores compartilhadas. Valide cada PNG com o papel hud no gate v3 e confira a montagem no Godot.
