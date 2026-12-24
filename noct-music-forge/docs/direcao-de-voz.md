# Direção de voz

Toda fala gerada por IA passa por uma ficha de direção antes de gerar. A IA lê a pontuação mal. A ficha é a instrução que ela recebe antes de gerar, e diz como cada frase começa, como termina, o que se alonga e quanto dura a pausa.

## Passo a passo

1. Escreva a fala como gente fala, não como texto lido. Corte palavra, deixe frase incompleta, use "né", "ó", "ah" se o personagem falar assim.
2. Gere a ficha e leia a direção em voz alta. Está errada em algum ponto? Ajuste só aquela frase.

   ```powershell
   npm run forge -- audio direcao "Ah... Então você voltou. Quem segura o portão agora?" --salvar .runtime/rei.json
   ```

3. Gere **uma** fala e mostre antes de fazer as outras. Use uma IA que atua: ElevenLabs v4 ou VoxCPM2. A voz local não segue direção.
4. Guarde a ficha na receita, no campo `direcao`.

A direção entra **antes** de gerar, nunca depois. Em 23/12/2026 testamos aplicar começo, fim, alongamento e pausa no som já pronto, frase por frase: ficou artificial e com pausas soltas, e o Vitor recusou. Não refaça. Gere a fala inteira de uma vez, porque separar em frases quebra o ritmo.

## O que cada pontuação pede

É o ponto de partida. O que estiver na ficha vale mais.

| Pontuação | Começo | Fim | Alonga | Pausa |
| --- | --- | --- | --- | --- |
| `.` | natural | cai, com certeza | pouco | 0,45 s |
| `,` | natural | segura no ar, porque continua | pouco | 0,16 s |
| `:` e `;` | natural | segura | pouco | 0,3 s |
| `?` de sim ou não ("você vem?") | natural | sobe | um pouco | 0,5 s |
| `?` com quem, qual, onde, como, por que | forte | cai | um pouco | 0,5 s |
| `!` | forte | cai | um pouco | 0,4 s |
| `...` | natural | some, perde o ar | bastante | 0,8 s |
| `-` no fim | natural | corta, alguém interrompe | nada | 0,08 s |

## A ficha

Exemplo completo: [rei_na_muralha.json](exemplos/rei_na_muralha.json).

| Campo da frase | Valores |
| --- | --- |
| `texto` | A frase, com a pontuação |
| `como` | A intenção em poucas palavras: "alívio escondido", "ordem seca" |
| `comeco` | `normal`, `baixo`, `forte`, `arrastado` |
| `fim` | `cai`, `sobe`, `segura`, `some`, `corta`, `livre` |
| `alonga` | 1 a 4: quanto estica a última vogal forte. 1.5 já se nota, 2.5 é drama |
| `pausa` | Segundos aproximados. No ElevenLabs, 0,7 ou mais vira `[pause]` |
| `ritmo` | 0.5 a 2: menor é mais lento |
| `volume` | dB a mais ou a menos |
| `marca` | Marca de atuação do ElevenLabs v4, em inglês: `sighs`, `whispers`, `shouting`, `tired` |

Na ficha ficam também `quem` (a descrição do personagem), `personagem` ou `voz`, e `idioma`.

## O que dá humanidade

- **Não termine duas frases seguidas do mesmo jeito.** É o que mais denuncia a IA.
- Alongue uma ou duas palavras por fala, as que carregam a emoção. Tudo alongado vira caricatura.
- Pausa antes da palavra importante vale mais que volume.
- Suspiro, riso e fôlego: só o ElevenLabs e as IAs de placa de vídeo fazem. A voz local não.
- Frase cansada começa baixa. Ordem começa forte e é curta.

## Em cada IA

| IA | Como a ficha chega |
| --- | --- |
| Voz local (`falar`) | Não chega. Ela lê só o texto da ficha, como rascunho de tempo e legenda |
| ElevenLabs v4 | O texto de `direcao`: marca entre colchetes, vogal repetida, reticências e `[pause]`. Em modelo v2 ou mais antigo, tire as marcas, porque ele as lê em voz alta |
| VoxCPM2 (`atuar`) | `quem` vira a descrição da voz e a fala vai inteira, com as reticências e a pontuação. Os outros campos ficam só na receita |

A marca vale até a próxima. Ponha uma quando a atuação muda, e não em toda frase.
