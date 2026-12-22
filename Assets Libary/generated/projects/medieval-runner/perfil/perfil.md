# Perfil v3 · Medieval Run Battle

Padrão de produção solicitado para novas peças de medieval-runner. A referência-mestra define luz e atmosfera. Use o lote Stonepass como referência de construção. Os testes do laboratório e as versões antigas de densidade são históricos.

## Direção por função

### Mundo 3D · Vila do Portão

Stonepass art direction — Gate Village. Original dark medieval fantasy with a first-generation PlayStation look. Build the silhouette from large squared masses, broad flat faces, deep joints, dry chamfers and stepped wedges. Give beams real thickness, masonry distinct planes and arches individual wedge stones. Within each face, use smaller crisp square texels in irregular connected patches. A half-metre wall stone spans about eight texels with two or three tonal groups. Use 16 texels per metre for walls and rocks, 20 for paving, 32 for characters, equipment and close props. Nearest-neighbor textures follow the surface and shrink in perspective. Soft light on hard geometry, matte iron and slate, dark oak, cool blue-green shadows, local amber light and contact shadows at joints. Avoid uniform cubes, a global pixel filter, ink outlines, brushwork, isolated noise, glossy surfaces and heavy bloom.

Inclua fundos em perspectiva, interiores, estruturas, personagens, mapas de material e efeitos inseridos no cenário. Para texturas planas, preserve a escala dos texels em luz neutra sem gravar reflexos, sombras ou luz de cena no albedo.

### Interface 2D · Menus de Stonepass

Use os menus de Stonepass como referência de toda a interface 2D. Grade nativa 1×, ampliação inteira, vista frontal, cantos em degraus, contorno escuro de 1 px lógico e silhueta clara. Carvalho, couro, ferro grafite e latão fosco. Luz âmbar no alto à esquerda, sombra azul-petróleo e filete frio discreto na base direita. Desgaste agrupado nas bordas e áreas de conteúdo calmas. Separe moldura, preenchimento, estado, ícone e texto. Em ícones, priorize a leitura do objeto sem acrescentar uma moldura obrigatória.

Aplique aos controles, cartas, retratos, ícones e HUD. Um fundo de vila em PNG usa o padrão do mundo. Um botão nesse fundo usa o padrão 2D.

## Produção

- Forja 3D com 16 unidades por metro, frente +Z, chão no zero, pivôs funcionais e base centrada. Godot em metros, frente −Z. Grade modular de 2 m. Modo box ou free com faces planas. O contorno do objeto decide. Sem teto ou piso de triângulos para heróis. Meça custo em cena.
- 32 px/m em personagens e acessórios próximos, 20 na fonte de rua, calçada e meio-fio, 16 nos muros e rochas. UV em escala inteira 2 ou 1. O piso amostra 20 px/m antes da reamostragem do atlas. Filtro nearest, albedo fosco, modelos com atlas até 512 px por lado. Use tons próximos e evite contorno preto sistemático.
- Herói de cerca de seis cabeças. Ombros, mãos e botas legíveis de costas. Em humanoides, use Body, Head, Shoulder, Elbow, Wrist, Hip, Knee e Ankle, com sufixos _L e _R nos pares. Para o cavaleiro, Wrist_R → Torch → FlameSocket e Cape → Hem. Pegada presa à mão, chama separada na engine. Teste Idle, Run e Sprint e a troca de ritmo.
- Forja 2D em pixel, escala 1, PNG RGBA, camadas separadas. Molduras e enchimentos independentes. Texto e estado montados em tempo real. Sem recortes de screenshot no HUD. Contorno de ícone pode usar breu. Rubro de vida e marfim de leitura são próprios da interface.
- Gere cada variante sob ID novo, com receita, saída e cartão em Gerados. Preserve originais de outras frentes. Confira os arquivos no painel e na cena do jogo.
- Conceito externo opcional. Frente, costas, perfil, ¾ e captura em corrida. Câmera real em godot/scenes/main.tscn. FOV 55°. Rejeite falta de contraste mesmo se aparecer em uma captura antiga.

## Gate antes da entrega

Use o guia e o script do repositório do jogo. O comando inclui o validador nativo da Forja. A validação nativa sozinha não aprova o visual.

- Guia vigente em `C:/Users/Dicks/projects/Medieval Runner Battle/docs/arte/direcao-de-arte.md`.
- Procedimento em `C:/Users/Dicks/projects/Medieval Runner Battle/docs/pipeline/gate-de-arte.md`.
- Da raiz do jogo execute `node tools/arte/gate.mjs cavaleiro "caminho/SK_Char_Warrior_Square.glb"`. Escolha a categoria pelo papel do asset. Consulte o procedimento para as evidências.
- V1 silhueta angular. V2 material. V3 repetição ao longo de 16 m. V4 profundidade e oclusão. V5 movimento e pegada. V6 leitura na câmera do jogo. V7 HUD montado em camadas e estados. Registre falhas, corrija e repita. Aprovação final e promoção ao conjunto ouro pelo Vitor.

## Exemplos de construção

`char_warrior_square`, `env_stonepass_wall_2m_h2`, `env_stonepass_ridge_01` e `env_stonepass_road_2x2_01`. As montanhas precisam continuar distinguíveis do céu. Os cartões de piso são amostras. Exija prova de emenda para módulos que serão repetidos.


## Edifícios completos

Use o tipo edificio para uma construção de porte variável. Registre largura, profundidade e altura, escala da entrada, número de triângulos, materiais e custo em cena com a câmera de uso. Sem teto fixo por casa. A grade de 2 m continua própria do kit modular da estrada. As contagens de triângulos do perfil são avisos, não barram a peça (22/12/2026). Fachada e cobertura usam 16 texels/m, ferragens próximas usam 32. Confira V1, V2 e V6.
