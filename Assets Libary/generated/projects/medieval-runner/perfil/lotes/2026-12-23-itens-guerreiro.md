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
