# MOT, EXE, IMG e CON · motores e integrações (E4)

Tudo em sessão isolada, com biblioteca sintética e sem rede. [Índice](README.md) · [Tarefas](../backlog.md)

## MOT · supervisão (4.1)

`node --test hub/engines.test.mjs`, cerca de 12 s. Código em `hub/engines.mjs`.

| Teste | Esperado | Obtido em 28/12/2026 |
| --- | --- | --- |
| MOT-01 | Biblioteca, projetos, índice e quadros abrem sem Python e sem Vite. A falta do Python só atinge o 3D, com o motivo na resposta | Passou |
| MOT-02 | Três pedidos juntos sobem um motor só. Morto por fora, ele sobe de novo no próximo uso | Passou |
| MOT-03 | Fechar o painel, ou derrubá-lo à força, não deixa processo. Outro painel aberto continua com os motores dele | Passou |
| MOT-04 | Três falhas em um minuto param as tentativas. Fechar durante a subida encerra o motor | Passou |

Falhas encontradas no reteste das outras suítes:

- `gerador-3d`: a referência de comandos estava sem a opção nova `--exit-with-parent`. Regerada com `Tools.api_reference`. O arquivo de teste que falhou foi repetido e passou.
- `descarte`: o teste procurava os processos da suíte uma vez só e contava com o visualizador 3D sempre aberto. Agora ele só sobe quando pedido. O teste espera até enxergar um processo e segue exigindo que exista. Passou.

## EXE · execução unificada (4.2)

`node --test --test-concurrency=1 hub/execucao.test.mjs`, cerca de 90 s, com os geradores reais.

| Teste | Esperado | Obtido em 28/12/2026 |
| --- | --- | --- |
| EXE-01 | PNG, JPG, GLB, BBModel, OGG, MIDI e ficha nos mesmos lugares pelo painel e pelo terminal. PNG 2D e GLB idênticos byte a byte. Tudo aparece no índice | Passou na segunda execução |
| EXE-02 | No mesmo projeto e motor, um passa e os outros recebem recusa. Projetos e motores diferentes correm juntos. Receita editada à mão não é sobrescrita | Passou |
| EXE-03 | Derrubado no meio, preserva a música anterior. A trava vence sozinha em 15 s | Passou |
| EXE-04 | Partitura quebrada não muda nenhum arquivo pronto | Passou |

EXE-01, execução 1, falhou: o teste esperava que o terminal trocasse um GLB pronto sem pedir. O gerador 3D exige `--overwrite`, e o teste passou a conferir essa recusa.

Correções no código: o áudio apagava os OGG antes de gravar os novos, e o 2D gravava direto no destino. Os dois agora gravam ao lado e trocam no fim. Reteste de `audio`, `gerador-2d` e `hub`: passaram.

Limite: matar só o terminal à força pode deixar o gerador em Python terminar sozinho. Como a troca é por arquivo inteiro, nada fica pela metade.

## IMG · imagens pagas (4.3)

`node --test hub/imagem-operacoes.test.mjs`, com um Google falso em `127.0.0.1` e chave fictícia. Nenhuma chamada real.

| Teste | Esperado | Obtido em 28/12/2026 |
| --- | --- | --- |
| IMG-01 | Clique duplo no painel e o mesmo ID pelo MCP fazem um envio só. Valor acima do confirmado, referência inválida e projeto arquivado param antes do envio | Passou |
| IMG-02 | Sem resposta, queda da conexão, erro 500 e desvio de endereço ficam pendentes. Nada é reenviado, por nenhuma entrada, até alguém liberar | Passou na segunda execução |
| IMG-03 | Recusa 429 e resposta sem imagem encerram o pedido. Painel derrubado com o pedido no ar deixa a pendência visível para o próximo. Chave e prompt não ficam no diário | Passou na segunda execução |

A execução 1 falhou por dois erros do teste, sem mudança no código: um ID com menos de 8 caracteres e a porta 1, que o `fetch` do Node recusa antes de conectar. O teste passou a usar um ID válido e uma porta livre fechada.

Reteste de `imagem`, `imagem-ui` e `quadro`: passaram.

Limite: pedidos sem `operationId`, como os do terminal, ganham um ID novo a cada comando. Dois comandos iguais são dois pedidos, exceto quando o anterior ficou sem resposta.
