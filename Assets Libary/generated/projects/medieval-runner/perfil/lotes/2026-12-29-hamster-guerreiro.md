# Hamster guerreiro novo (29/12/2026)

Aprovado pelo Vitor em 29/12 e no jogo (commit 7c3b70d). Substitui o hamster de elmo com crista vermelha, espada e escudo (`char_hamster_cavaleiro_01`), que segue na Forja e saiu do jogo.

| Peça | ID | Triângulos |
|---|---|---|
| Hamster | char_hamster_cavaleiro_02 | 7.932 |
| Espada | prop_hamster_espada_02 | 520 |
| Escudo | prop_hamster_escudo_aco_02 | cerca de 900 |

- Clipes: Cheer, Idle, Look, Scare, Sleep, Walk, Work (guarda, golpe e saudação).
- Encaixe na mão, na escala 16 das cenas: espada em Wrist_R, giro (24, 0, 24), posição (0, 0, 0.35); escudo em Wrist_L, giro (-4, 24, 0), posição (0.25, 0.1, 0.35).
- Depois de exportar o personagem de novo, rode `node 3d/mr_lib/hamsters2_junta.mjs <glb>`.
- `validar-glb`: 3 arquivos sem erros. O perfil do jogo reclama da altura (feita para pessoas), do pivô na mão e dos triângulos do escudo.
- Folha e vídeo: `Assets Libary/Outros/quadro-medieval-runner/hamster-guerreiro-novo-20261229.png` e `.mp4`.

## Viking de machado e malhado

Aprovados pelo Vitor em 29/12 e no jogo. Os `_01` seguem na Forja e saíram do jogo.

| Peça | ID | Triângulos |
|---|---|---|
| Viking | char_hamster_guerreiro_02 | 7.924 |
| Machado | prop_hamster_machado_02 | 656 |
| Escudo de tábuas | prop_hamster_escudo_madeira_02 | 824 |
| Malhado, de quatro patas | char_hamster_malhado_02 | 3.204 |

- Clipes do viking: Cheer, Idle, Look, Scare, Sleep, Walk, Work (bate no escudo e solta o brado). A capa tem junta própria, `Cape`.
- Clipes do malhado: Cheer, Idle, Look, Scare, Sleep, Walk.
- Encaixe na mão: machado como a espada, escudo de tábuas como o de aço.
- `validar-glb`: 4 arquivos sem erros. O perfil reclama da altura, do pivô na mão e do escudo (824 de 800).
- Folha e vídeo: `hamster-viking-e-malhado-novos-20261229.png` e `.mp4`, na mesma pasta.

Trailer, adiado pelo Vitor em 29/12 até o jogo mudar menos. Tomadas a regravar: `heroi` (guerreiro antigo), `hamsters` (os três), `vila` (guerreiro na fogueira e viking na porta; também é o fundo do letreiro final) e `cartas` (viking na calçada, depois de escolher a carta). Nos quadros olhados dos outros trechos não aparece nenhum dos três.
