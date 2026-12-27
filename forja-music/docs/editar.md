# Modificar um áudio pronto

`editar` nunca grava por cima do original. Ao lado da saída fica um `.edicao.json` com as mudanças, e ele refaz o mesmo arquivo.

```powershell
npm run forge -- audio editar entrada.ogg saida.ogg --tom -4 --sala taverna .3 --pico -2
npm run forge -- audio editar passo.ogg passo_novo.ogg --variacoes 4 --pico -3
npm run forge -- audio editar outro.ogg novo.ogg --receita saida.edicao.json
```

| Quero | Opção |
| --- | --- |
| Tirar um pedaço | `--cortar 0.2 1.5` (segundos), `--aparar` tira o silêncio das pontas |
| Maior e mais pesado, ou menor | `--tom -4` ou `--tom 5`. Muda a duração junto, e soa natural |
| Mudar o tom e manter a duração | `--tom-fixo 3` |
| Mais rápido no mesmo tom | `--velocidade 1.2` |
| Mais corpo, menos brilho | `--graves 4 --agudos -3` (dB) |
| Som de rádio, de trás da porta | `--corta-graves 300 --corta-agudos 2500` (Hz) |
| Gasto, com raiva | `--sujeira .3` |
| Longe | `--distancia .6` |
| Dentro de um lugar | `--sala catedral .35` |
| Juntar outro som | `--misturar outro.ogg -6 0.05` (volume em dB, atraso em s). Pode repetir |
| Repetir sem emenda | `--loop 1.5` (segundos de emenda) |
| Começar ou acabar suave | `--entrada-s .5 --saida-s 1` |
| Volume | `--lufs -16` para música e voz, `--pico -2` para som curto |
| De trás para frente, ou mono | `--inverter`, `--mono` |
| Não repetir sempre igual no jogo | `--variacoes 4`: muda um pouco tom, grave e agudo de cada uma |

- `--forcar` grava por cima de uma saída que já existe.
- Entrada em MP3, OGG, WAV ou FLAC. Saída em OGG, WAV ou FLAC.
- `--tom` passa bem até uns 7 semitons. `--tom-fixo` e `--velocidade` começam a borrar antes, principalmente em batida seca.
- O som mudado herda a licença do original.
- Efeito que muda durante a partida, como abafar embaixo d'água, continua no jogo. Aqui entra o que é sempre igual.

Para [sonoplastia por código](sonoplastia.md), use `editar --earshot` sobre gravações, `remodelar` para ressíntese, `construir` para efeitos compostos e `comparar` para medir diferenças. A escuta de `analisar` exige modelos opcionais locais.
