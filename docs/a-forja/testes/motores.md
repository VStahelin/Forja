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
