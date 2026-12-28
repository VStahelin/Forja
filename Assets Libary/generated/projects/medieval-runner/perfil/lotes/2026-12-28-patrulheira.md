# Patrulheira refeita (28/12/2026)

Receitas em `mr_lib/armas_herois.py` (arcos, besta, adaga e aljava), `mr_lib/itens3d.py` (as oito peças de vestir) e `mr_lib/batalha_anima.py` (animações). `validar-glb` sem erros nas 14 peças. O personagem repete o aviso de quadro-chave dobrado que todos os heróis já tinham. Revisão visual pendente do Vitor.

| Nome | Triângulos | Uso |
|---|---|---|
| SM_Weapon_ArcoVigilia_01 | 396 | Arma, arco longo |
| SM_Weapon_ArcoGalhada_01 | 444 | Arma, arco de chifre |
| SM_Weapon_BestaPatrulha_01 | 296 | Arma, besta |
| SM_Weapon_Dagger_01 | 228 | Adaga Corta-Coleira, fixa, na bainha e na mão |
| SM_Weapon_Longbow_01 | 216 | Arco inicial, repintado |
| SM_Prop_Quiver_01 | 192 | Aljava das costas, repintada |
| SM_Prop_Item_CapuzOrla_01 | 456 | Cabeça, aparece nela |
| SM_Prop_Item_MascaraLoba_01 | 408 | Cabeça, aparece nela por cima do capuz |
| SM_Prop_Item_MantoPenas_01 | 912 | Corpo, só ícone e bigorna |
| SM_Prop_Item_GibaoMatilha_01 | 732 | Corpo, só ícone e bigorna |
| SM_Prop_Item_LuvasSeiva_01 | 408 | Mãos, só ícone e bigorna |
| SM_Prop_Item_BracadeiraMordida_01 | 360 | Mãos, só ícone e bigorna |
| SM_Prop_Item_ApitoOsso_01 | 324 | Amuleto, só ícone e bigorna |
| SM_Prop_Item_DenteBarao_01 | 324 | Amuleto, só ícone e bigorna |

O `SK_Char_Patrulheira_01` tem agora 24 clipes: tiros, puxar a corda, três golpes de adaga e rolagens próprias.

Ícones em `godot/assets/ui/loja/UI_Icon_Item_<Nome>.png`, fotografados dos modelos por `art-work/interiores/fotografar.gd`. Os do HUD (arco e adaga) saem de `art-work/patrulheira/icones.gd`. As regras ficam em `godot/scripts/meta/dados.gd` e os efeitos em `godot/scripts/run/pecas_classe.gd`.
