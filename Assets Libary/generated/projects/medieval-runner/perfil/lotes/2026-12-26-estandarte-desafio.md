# Estandarte do desafio refeito (26/12/2026)

Pedido do Vitor: o conjunto inteiro estava com poucos polígonos e pouco detalhe. Substitui `prop_run_estandarte_desafio_01`, com o mesmo nome no jogo.

- Receita: `3d/mr_lib/estandarte_desafio.py`, 64 px/m na madeira, pedra e metal e 256 px/m com contorno suavizado nos panos e no escudo, 5.948 triângulos, atlas de 1024 mais o da chama.
- Conjunto: base de pedras em cunha com musgo, duas espadas, escudo encostado, mastro com ferragens e pegada de corda, travessa com correntes, dois fogaréus, pano com dobras e brasão, flâmulas e borlas.
- Os sólidos são agrupados em poucas malhas, sem se cruzarem dentro da mesma malha, para a praça não ganhar nós. A pintura acha o material pelo nome da face.
- No Godot, a textura do pano fica sem compressão (`compress/mode=0`). A compressão VRAM borrava o bordado em blocos de quatro pixels.

Gate `prop`: técnica OK, com avisos de triângulos e base 3 cm abaixo do chão, de propósito. Aguardando a revisão do Vitor.
