# Forja Music

Música por código, vozes de teste, edição de áudio e guias para usar o Suno e o ElevenLabs com um agente de IA. Agentes começam pelo [AGENTS.md](AGENTS.md).

## Instalar

Precisa de Node.js 20+ e Python 3.12. Na raiz da Forja:

```powershell
py -3.12 -m pip install -r forja-music/requirements.txt
npm run forge -- audio testar
npm run forge -- audio tocar medieval-runner taverna_de_corvalto
```

No Linux e no Mac, use `python3.12` no lugar de `py -3.12`. Os instrumentos já vêm no repositório. Uma música de um minuto leva cerca de 10 segundos para gerar, só com o processador.

O [criador de efeitos](docs/criar-efeitos.md) usa `soxr` e `numba` do requirements. O [earshot](externos/earshot/ORIGEM.md) vem no repositório sob [licença MIT](externos/earshot/LICENSE), com créditos das fontes CC0. Não instale o pacote homônimo do PyPI. A geração local dispensa modelos de escuta. A [mesa de som](docs/mesa.md) usa as dependências originais.

## Sonoplastia

Para [sonoplastia por código](docs/sonoplastia.md), use `editar --earshot` sobre gravações, `remodelar` para ressíntese, `construir` para efeitos compostos e `comparar` para medir diferenças. A escuta de `analisar` exige modelos opcionais locais.

## Voz local (opcional)

```powershell
py -3.12 -m pip install -r forja-music/requirements-voz.txt
npm run forge -- audio instalar-voz
npm run forge -- audio falar "Quem vem lá?" .runtime/teste.ogg --personagem ogro
```

Baixa cerca de 340 MB para `.runtime/voz-kokoro` e confere os arquivos. Funciona sem placa de vídeo.

### Com placa de vídeo (opcional)

A música por código não usa a placa. Ela ajuda em dois programas de IA que se instalam à parte: FireRedTTS3 para falas em inglês (8 GB de memória de vídeo) e ACE-Step 1.5 para música cantada (a partir de 6 GB, melhor com 12 GB ou mais). Os passos estão em [docs/vozes.md](docs/vozes.md#com-placa-de-vídeo). O FireRedTTS3 foi aprovado para inglês; o canto do ACE-Step foi recusado.

## Conectar o Suno e o ElevenLabs

A forja funciona sem os dois. Eles entram quando você quer canto, voz final ou efeito gerado, e quem usa é o agente, pelo conector.

1. Crie a conta no [Suno](https://suno.com) e no [ElevenLabs](https://elevenlabs.io).
2. No Claude, abra **Configurações > Conectores**, procure **Suno** e **ElevenLabs** e conecte cada um com a sua conta.
3. Em uma conversa nova, peça: "confira meu saldo no Suno e no ElevenLabs". Se o agente responder com os números, está pronto.

Nenhuma chave vai para o repositório: o login fica no conector.

| | Plano grátis | Para vender o jogo |
| --- | --- | --- |
| Suno | Rascunho. Poucos downloads | Gerar de novo com plano pago |
| ElevenLabs | Rascunho. Uma geração por vez | Gerar de novo com plano pago |
| Música por código | Pode vender | Pode vender |
| Voz local Kokoro | Pode vender | Pode vender |

Assinar depois não libera o que foi gerado no grátis. Confira os termos de cada serviço antes de lançar.

## Licenças

Instrumentos: [VCSL](https://github.com/sgossner/VCSL) e [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE), de Versilian Studios, em CC0. Voz local: modelo Kokoro-82M (Apache 2.0) com [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) (MIT). A instalação da voz traz o espeak-ng, que é GPL: ele roda como ferramenta no seu PC e não vai dentro do jogo.
