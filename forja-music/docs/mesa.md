# Misturar uma cena

Salve como `cena.json` ao lado dos áudios. Os caminhos na receita partem da pasta dela. Neste exemplo o escriba fecha o livro enquanto o narrador fala ao ar livre, sem reverberação.

```json
{
  "segundos": 6,
  "lufs": -18,
  "barramentos": {
    "voz": {"chiado": 4, "comprimir": [-20, 3]},
    "musica": {"volume": -5, "abaixa_com": "voz", "abaixa_db": 8}
  },
  "faixas": [
    {"arquivo": "narrador.wav", "em": 1, "barramento": "voz"},
    {"arquivo": "patio.ogg", "ate": 6, "barramento": "musica", "curva": [[0,-15],[1,0],[5,0],[6,-50]]},
    {"arquivo": "livro.wav", "em": 3, "volume": -3, "pan": -0.3, "edicao": {"tom": -2}}
  ]
}
```

```powershell
npm run forge -- audio mesa cena.json cena.ogg
npm run forge -- audio conferir cena.ogg --sem-loop
npm run forge -- audio conferir cena__voz.ogg --sem-loop --camada
```

- `em` e `ate` são segundos da cena. O segundo repete ou corta o áudio. Sem barramento, a faixa entra em `efeitos`.
- `volume` e `curva` somam ganhos em dB. `pan` vai de −1 (esquerda) a 1 (direita). Ambos os controles de curva e panorama aceitam pontos [segundo da cena, valor]. Em `edicao`, use as [opções de edição](editar.md) com sublinhados, como `corta_graves`, e `entrada` ou `saida` para fades.
- `chiado` limita a redução dos agudos em dB. `comprimir` recebe [limiar em dB, razão]. O abaixamento pela voz só entra na mistura final.
- Saem a mistura, `cena__<barramento>.ogg` e `cena.mesa.json` com níveis e cortes. Com `voz` e outro grupo sai também `cena__cama.ogg`, sem voz e sem o abaixamento, para outra dublagem. Reserve o nome `cama`.
- Use `--forcar` para substituir saídas. Confira a mistura completa e envie ao Vitor para ouvir. Use `--camada` só nas pistas isoladas com pausas intencionais.
