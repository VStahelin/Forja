# Estados dos assets · Penumbra

Atualize a linha a cada mudança de estado. Estados: A fazer, Conceito, A adaptar, Gerado, Na cena, Testado.

07/12/2026: perfil v2 (direção de arte do Cleaners). Os conceitos de personagem foram refeitos em `C:\Users\Dicks\projects\Penumbra\docs\arte\prompts-personagens.md`. Os prompts de cripta e props da v1 saíram: o cenário usa as peças do Cleaners.

## Personagens

| Asset | Tipo | Nome na engine (D6) | Estado | Observação |
| :--- | :--- | :--- | :--- | :--- |
| Velador (herói) | personagem | SK_Char_Velador_01 | Na cena | 1.536 tri, textura 512, peças rígidas no esqueleto do UAL (43 animações), 1,70 m. Malha: `penumbra_lib/velador.py`; rig: `Penumbra/tools/build_velador_rig.py` |
| Enxame | enxame | SK_Char_Swarm_01 | Na cena | 232 tri, rato de osso de 0,6 m com coração ciano; esqueleto próprio de 10 ossos e 5 animações feitas por código |
| Rastejante | inimigo | SK_Char_Crawler_01 | Pronto | 856 tri, esqueleto de quatro patas (14 ossos), 5 animações por código. Ainda sem tipo no teste de inimigos |
| Corredor | inimigo | SK_Char_Runner_01 | Na cena | 896 tri, 1,60 m, crânio de lobo e lâmina no braço; UAL (andar de zumbi, sprint) |
| Cuspidor | inimigo | SK_Char_Spitter_01 | Na cena | 1.036 tri, 1,90 m, papo ciano num osso próprio (Throat) que incha no Spit. Substitui o `cuspidor_rigged.glb` (v1) |
| Brutamontes | brutamontes | SK_Char_Brute_01 | Na cena | 2.048 tri, 2,60 m, corcunda de lápide e punhos de pedra; Ground_Slam próprio (golpe em 0,8 s). Substitui o `brutamontes.glb` (v1) |
| Sombra | inimigo | SK_Char_Shade_01 | Pronto | 876 tri, 2,10 m, cartola e fraque. Ainda sem tipo no teste de inimigos |
| Apagador | inimigo | SK_Char_Snuffer_01 | Pronto | 840 tri, 2,20 m, cabeça de apagador de vela. Ainda sem tipo no teste de inimigos |

## Cenário e props (vindos do Cleaners)

| Asset | Tipo | Nome na engine | Estado | Observação |
| :--- | :--- | :--- | :--- | :--- |
| Kit de cripta (piso, paredes, porta, coluna, pilastra, entulho) | cenario | SM_Env_* | Testado | conjunto ouro |
| Tochas, tocheiro, velas | prop | SM_Light_* | Testado | conjunto ouro |
| Crânios, ossos, altar, estandarte, grilhões, corrente, caixote, grade | prop | SM_Prop_* | Na cena | |
| Chamas em pixel art | vfx | vfx_wall_flame_01, vfx_candle_flame_01 | Testado | |
| Lampião de mão | prop | SM_Light_HandLantern_01 | A fazer | hoje é primitiva no Godot |
| Revólver | arma | SM_Weapon_Revolver_01 | A fazer | hoje é placeholder |
| Props da Era do Gás (lampião a gás, canos, poste) | prop | SM_Prop_* | A fazer | próxima leva |
| Bala abissal, clarão, lascas | vfx | FX_* | A fazer | |
| Sarcófago com tampa deslocada | prop_grande | SM_Prop_Sarcophagus_01 | Na cena | lote 01, 80 tri |
| Candelabro votivo | prop_grande | SM_Light_VotiveStand_01 | Na cena | lote 01, 968 tri, luz e chamas no Godot |
| Estante de ossário | prop_grande | SM_Prop_OssuaryShelf_01 | Na cena | lote 01, 1.416 tri |
| Estátua do velador sem cabeça | prop_grande | SM_Prop_WardenStatue_01 | Na cena | lote 01, 528 tri |
| Cano de gás com válvula | prop_grande | SM_Prop_GasMainValve_01 | Na cena | lote 01, 604 tri |
| Pilha de caixões | prop_grande | SM_Prop_CoffinStack_01 | Na cena | lote 01, 352 tri |
| Poste caído, vagonete, pia batismal, portão da cripta | prop_grande | ver props-cenario.md | A fazer | lote 02 |

## Histórico (v1, 26/11)
O kit de teste da v1 (herói chibi, ghoul, enxame, cripta chanfrada, props) ficou em Conceito e foi substituído. A tabela antiga está em `v1/estados.md`.
