# Sonoplastia por código

Execute na raiz da Forja. Use gravações próprias ou licenciadas e mantenha os créditos. Os exemplos usam arquivos de entrada no diretório atual. Guarde as saídas e fichas junto do projeto.

## Acrescentar sons a uma gravação

```powershell
npm run forge -- audio criar --procurar "horse"
npm run forge -- audio editar cavalo.wav agitado.wav --earshot horse/trot -5 0.05 --earshot cloth/rustle -8 0.6 --pico -3
npm run forge -- audio editar cavalo.wav repeticao.wav --receita agitado.edicao.json
```

Cada `--earshot` recebe ID do catálogo, ganho em dB e atraso em segundos. O tempo parte do início da gravação já cortada e processada. Na [mesa](mesa.md), use `"edicao": {"earshot": [["horse/trot", -5, 0.05]]}` dentro da faixa. Para controlar cada camada separadamente na cena, crie arquivos individuais com [criar](criar-efeitos.md). Para juntar arquivos prontos, use [editar --misturar](editar.md).

## Remodelar um efeito curto

```powershell
npm run forge -- audio remodelar livro.wav pesado.wav --tipo modal --ajuste size 1.22
npm run forge -- audio remodelar pesado.modelo.json seco.wav --ajuste damping 1.3
npm run forge -- audio comparar livro.wav pesado.wav
```

O earshot estima parâmetros da gravação e sintetiza outro som. Use `modal` para impactos, `spectral` para ruídos ou deixe a seleção automática. O ajuste padrão é rápido. Use `--completo` para uma análise mais demorada. O modelo JSON guarda a base antes dos ajustes. A ficha `.sonoplastia.json` lista controles, intervalos, ajustes e semente. Reaplique os ajustes desejados ao reutilizar o modelo. Preserve a licença da fonte.

## Construir com partes ou uma receita

```powershell
npm run forge -- audio construir "a horse in panic" patio.wav --parte "horse hooves trotting fast" --parte "a horse neighing"
npm run forge -- audio construir "a horse in panic" versao.wav --receita patio.recipe.json
npm run forge -- audio conferir versao.wav --sem-loop
```

Edite as camadas de `patio.recipe.json` antes de gerar outra versão. Exemplo de receita completa para o segundo comando:

```json
{"name":"patio","layers":[{"sound":"horse/trot","pitch":2},{"sound":"horse/neigh","at":0.4,"gain":-3}]}
```

Sem partes, o motor propõe a composição. `--rodadas 4` testa ajustes por medidas acústicas. A opção padrão é zero. [Referência das camadas](../externos/earshot/earshot/recipe.py). Tanto construir como remodelar aceitam `--semente`, `--forcar` e saídas WAV, OGG ou FLAC.

## Conferir o resultado

`comparar` mede diferenças de espectro (`mel_db`, menor indica mais proximidade), evolução do volume (`env_corr`, mais próximo de 1 indica maior semelhança), ataque e duração. Entregue as versões ao Vitor para ouvir.

`npm run forge -- audio analisar patio.wav --pedido "horse neighing"` compara áudio e texto. Sem pedido, descreve o áudio. Requer os extras de escuta e modelos locais compatíveis, ausentes na instalação básica. A Forja bloqueia o download automático nesse comando. A edição, a construção, a ressíntese e a comparação acústica funcionam sem esses extras.
