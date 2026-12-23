# Peças das novas mecânicas da run (23/12/2026)

Receita `mr_lib/run_mecanicas.py` na Forja, GLB em `godot/assets/run`, criados com `PecaRun.criar("<Nome>")`. Gate `prop`: técnica OK nas dez. Revisão visual pendente do Vitor. Nada está ligado no jogo.

| Nome | Triângulos | Como usar |
|---|---|---|
| PortalMaldito | 1.496 | Base no chão, frente +Z, abertura de 2,0 × 2,8 m, igual aos portais atuais. O véu não vem no modelo: use `gate_veil.gdshader` com `tint` 8f3dff e `family` 2 num quad de 2,0 × 2,8 m em y = 1,4, mais uma luz da mesma cor (exemplo em `pista.gd`) |
| EstandarteDesafio | 372 | Base no chão, frente +Z, 3,8 m de altura. Sem colisão. O pano são as peças `Bandeira`, mas hoje o PecaRun junta tudo em Corpo; para balançar, inclua Bandeira em `PIVOS` |
| BolaFogo | 150 | Centro na origem, voa para -Z, rastro em +Z |
| MarteloJulgamento | 280 | Origem logo abaixo da cabeça, cabo para baixo; gira em X durante o voo |
| PedraTrovao | 222 | Evolução de PedraRunica |
| BarrilIncendiario | 294 | Evolução de BombaPiche, em pé |
| MangualTriplo | 96 | Uma cabeça só: use três na órbita |
| LancaLuz | 152 | Evolução de LancaCeu, origem na ponta, virada para baixo |
| CorvoRevoada | 282 | Evolução de Corvo, com AsaL e AsaR nos mesmos pivôs |
| FrascoPraga | 424 | Evolução de FrascoVeneno |

Ícones das cartas, em `godot/assets/ui/cartas/UI_CartaIcone_<id>.png`: estopim, quebra_gelo, rastro_brasas, troco, mao_cobrador, fio_navalha, pacto_vidro, caca_marcado. Vêm de `mr_lib/cartas3d.py`. A raridade de cada uma entra em `RARIDADE`, em `skill_choice_cards.gd`.

`ver.gd` fotografa os modelos e `pista.gd` testa na run (fotos em `user://`).
