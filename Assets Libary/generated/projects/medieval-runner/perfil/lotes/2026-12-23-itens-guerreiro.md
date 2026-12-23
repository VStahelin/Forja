# Peças do Guerreiro, leva 1 (23/12/2026)

Receitas em `mr_lib/armas_herois.py` (as duas armas) e `mr_lib/itens3d.py` (elmo, peitoral e manoplas). `validar-glb` sem erros nem avisos nas cinco. Revisão visual pendente do Vitor. A sexta peça, Machado da cancela, usa o `SM_Weapon_HandAxe_01`, que já existia.

| Nome | Triângulos | Uso |
|---|---|---|
| SM_Weapon_RachaCancela_01 | 224 | Arma de duas mãos, 1,3 m, pivô na pegada |
| SM_Weapon_MachadoCorrente_01 | 276 | Arma de uma mão, lâmina de gancho e corrente presa ao pomo |
| SM_Prop_Item_ElmoMeiaLegua_01 | 468 | Cabeça. No Guerreiro entra no lugar do elmo de chifres (`ModeloHeroi.CABECAS`) |
| SM_Prop_Item_PeitoralSargento_01 | 360 | Corpo. Só ícone e bigorna: o corpo do herói não muda |
| SM_Prop_Item_ManoplasPancada_01 | 408 | Mãos. Só ícone e bigorna |

Ícones em `godot/assets/ui/loja/UI_Icon_Item_<Nome>.png`, fotografados dos próprios modelos por `art-work/interiores/fotografar.gd`. As regras de cada peça ficam em `godot/scripts/meta/dados.gd` e os efeitos em `godot/scripts/run/pecas_classe.gd`. `art-work/itens_guerreiro_ver.gd` fotografa o herói com cada arma e cada elmo.

## Textura dos machados (23/12/2026)

O Vitor achou os três machados lisos: o kit de armas pintava metal e couro em cor única (`muralha_pinta.mjs`, 32 px/m). Machado da cancela (`SM_Weapon_HandAxe_01`), Racha-cancela e Machado de corrente passaram para a pintura dos itens vestidos (`mr_lib/pinta2.py`, `arma=True`) em 64 px/m: metal manchado com borda gasta, couro enrolado e veio na madeira. Peça nova de arma já deve nascer assim. As armas das outras quatro classes ainda usam a pintura lisa.
