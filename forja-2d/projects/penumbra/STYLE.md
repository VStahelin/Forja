# Style: penumbra

Regras do Penumbra no gerador 2D. A direção de arte é a v2 (herdada do Cleaners) e fica em `C:\Users\Dicks\projects\Penumbra\docs\arte\guia-de-estilo.md`. O perfil numérico é o mesmo da Forja 3D (`Assets Libary/generated/projects/penumbra/perfil/regras.json`).

## Summary of the theme

- Paleta em `source/_theme.ts`, em rampas da sombra para o brilho: abismo, pedra, pedra_verde, ferro, musgo, noite, madeira, osso, couro_tecido, ferrugem, latao, carne_morta, fogo, abissal, gas, sangue.
- Base fria (pedra, ferro, noite) domina. Restritas: fogo só em chama da Ordem e clarão do tiro; abissal só em olho, projétil, runa e órgão de inimigo; gas só em lampião a gás; sangue só em ferida e decal.
- `RULES.pxPerMeter` = 128 e `RULES.tileSize` = 256 (2 x 2 m).

## Specifications the theme cannot express

- Motor `@core/pixel`, `scale: 1`, `antialiasing: 'none'`, 128 px por metro.
- Texturas de material (tileáveis) em 256 x 256 e decalques em 256 x 256 com fundo transparente. Use `surface` e `decal` de `source/_surface.ts`.
- 8 a 16 cores por asset, todas da paleta. Sem `#000` nem `#fff`.
- Sem gradiente suave: transições só por dithering Bayer 4 x 4 (`rampPick`, `bayer`).
- Junta escura de 1 a 2 px entre peças, realce de 1 px em cima. Sem sombra direcional pintada.
- Tileável fecha nos dois eixos: todo ruído e todo layout são periódicos no tile.
- Sujeira (fuligem, cera, sangue, cacos) nunca vai na textura base: é decalque separado.
- Sem texto. Runas são formas abstratas.
