# Perfil de estilo · Penumbra

## 1. Fonte e versão
v1 · 26/11/2026. Fonte: `C:\Users\Dicks\projects\Penumbra\docs\arte\guia-de-estilo.md` (v1, decupagem da referência 01) e `prompts-kit-teste.md`. O guia ainda está sendo fechado: quando mudar, este perfil e o `regras.json` sobem de versão juntos.

## 2. Em uma frase
Diorama low poly estilizado, à noite, iluminado só pelo jogador. Formas grandes e chanfradas, cores chapadas com gradiente suave, quase sem textura, e uma luz quente pequena num mar de azul-marinho quase preto. Família visual: Death's Door, Tunic, Ravenswatch.

## 3. Prompt-âncora
```
stylized low poly 3D game asset, chunky beveled shapes, flat colors with soft hand-painted gradients, minimal texture detail, matte materials, no pixel art, no photorealism, style of Death's Door and Tunic
```

## 4. Conceito: externo
O Vitor gera a imagem no Higgsfield ou no Nano Banana. A IA entrega **2 variações** por asset, em blocos separados. Molde:
```
Single <objeto>, 3/4 front view, full body, neutral pose, plain mid-grey background, soft even studio lighting. <descrição com cores em hex do regras.json>. <prompt-âncora>
```
Objeto sozinho, fundo cinza neutro e luz neutra. A escuridão vem depois, na engine. Imagens vão para `Assets Libary/generated/projects/penumbra/3d/references/<id>_A.png` e `_B.png`.

## 5. Gerador
Forja 3D, modelagem livre (não voxel, não Minecraft). Textura como atlas de gradiente 256 ou 512 px. A Forja 2D só para HUD e ícones, e mesmo assim **sem pixel art**: vetorial plano.

## 6. Regras V (o olho da IA)
- **V-01 · Bevel.** Toda quina tem chanfro pequeno que pega um fio de luz. Nenhuma aresta viva perfeita.
- **V-02 · Forma grande.** Formas simples e grandes. Detalhe vem de lascas e rachaduras grandes, não de geometria miúda.
- **V-03 · Quase sem textura.** Cor chapada com gradiente suave (mais claro em cima, mais escuro embaixo). Sem foto, sem pixel, sem ruído fino.
- **V-04 · Fosco.** Nada brilha, exceto o que emite luz.
- **V-05 · Emissivo no lugar certo.** Só olhos (vermelho), chamas e lampião (âmbar e creme) e projéteis inimigos (ciano).
- **V-06 · Papel das cores.** Quente só perto do jogador e das luzes da Ordem. Ciano só em projétil e magia inimiga. Vermelho só em olho e vida. O resto é azul.
- **V-07 · Silhueta.** Na câmera do jogo e em cinza, o asset se reconhece só pela silhueta.
- **V-08 · Proporção.** Herói chibi de ~2,5 cabeças, capuz enorme que esconde o rosto, manto em sino. Inimigos corcundas e pontudos, com olhos vermelhos, do tamanho do herói ou maiores. Armas e lampião levemente exagerados. O herói tem ~1/8 da altura da parede.
- **V-09 · Era do Gás.** Conteúdo de ~1890 a 1910: latão, ferro fundido, vidro, gás, cartola, sobretudo, revólver de época. Nada de fantasia medieval (armadura de cavaleiro, espada mágica) e nada moderno.
- **V-10 · Clima na cena.** Na cena de teste: ~65% da tela quase preta azulada, grão só no escuro, onde há luz a imagem fica nítida e saturada.
- **V-11 · Sem exagero simbólico.** Simbologia (tarô, runas) é pontual e pequena. Nunca vira o tema do asset.

## 7. Regras VX (lições do Vitor)
_Nenhuma ainda. Formato: `VX-01 · AAAA-MM-DD · regra · asset que originou`._

## 8. Padrões D
- **D1 · Escala.** 1 unidade = 1 m. Grade de 2 m.
- **D2 · Tamanhos.** Herói 1,1 m. Inimigo comum 1,0 a 1,6 m. Enxame 0,2 a 0,5 m (assumido). Piso 2 × 2 m. Parede 2 m de largura × 4 m de altura.
- **D3 · Orçamento.** Herói 3 a 6 mil tri. Inimigo 1,5 a 4 mil. Enxame 300 a 1.500 (assumido). Cenário e prop até 1.500. VFX até 800.
- **D4 · Material.** Roughness 0,9, metallic 0. Emissivo só nos casos da V-05, com o nome do material contendo `eye`, `flame`, `bullet`, `orb` ou `emis`. Sem normal map.
- **D5 · Pivô.** Na base, centrado. Peças modulares de cenário com pivô no canto da grade.
- **D6 · Nome (assumido).** `SK_` com rig, `SM_` estático, `FX_` efeito, `T_` textura, depois categoria e nome em PascalCase em inglês e número: `SK_Hero_Acolyte_01`, `SM_Crypt_Wall_Arch_01`, `FX_Bullet_Cyan_01`.
- **D7 · Tema por padrão.** Sem indicação, o asset é do andar 1: catedral e catacumbas góticas.
- **D8 · Bevel.** 2 a 5 cm.

## 9. Vistas de revisão
Frente, lado, 3/4, cinza sem textura, e a câmera do jogo (perspectiva, FOV 28°, rotação X −42°, Y 45°) com luz ambiente `#0a1430` fraca e o lampião `#ffa060` de alcance ~4 m.

## 10. Destino na engine
- Godot 4.7, projeto `C:\Users\Dicks\projects\Penumbra`.
- Formato `.glb`. Pasta `res://assets/<categoria>/` (assumido, confirmar quando o jogo tiver a pasta).
- Cena de teste: a sala de cripta do protótipo (`main.tscn`), só para conferir estética. Ela não é argumento de design.
