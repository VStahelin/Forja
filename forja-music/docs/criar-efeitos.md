# Criar efeitos locais

Na raiz da Forja, procure primeiro em `Assets Libary/Sounds/` e com `npm run forge -- audio lista medieval-runner`. Para o que faltar, descreva a ação em inglês. O [earshot incluído](../externos/earshot/ORIGEM.md) usa o processador e um catálogo local.

```powershell
npm run forge -- audio criar --procurar "book"
npm run forge -- audio criar "a thick book slamming shut" livro.wav
npm run forge -- audio criar "large bird wings flapping" asa.ogg --variacoes 3 --semente 12
npm run forge -- audio editar livro.wav pesado.wav --tom -3 --pico -3
npm run forge -- audio conferir pesado.wav --sem-loop
```

Use WAV, OGG ou FLAC. Várias tomadas geram `asa_1.ogg`, `asa_2.ogg` e assim por diante. Indique a quantidade na opção, pois números no pedido também podem pedir várias tomadas. Cada `.criar.json` registra pedido, som escolhido, sementes, versão, licença e lacunas. Para repetir o lote, use o pedido, a semente inicial e o total de variações. Só use `--forcar` para substituir resultados.

Confira o som escolhido. Por exemplo, o pedido de pena no papel retornou lápis, e o de marcha na terra retornou passos em madeira. Procure outra gravação quando o material importar. [Edite](editar.md), [misture](mesa.md), confira e envie ao Vitor para escuta.

Para [sonoplastia por código](sonoplastia.md), use `editar --earshot` sobre gravações, `remodelar` para ressíntese, `construir` para efeitos compostos e `comparar` para medir diferenças. A escuta de `analisar` exige modelos opcionais locais.
