# ISO · isolamento

ISO-01 deve comprovar raízes por execução, recusa de alvo externo e preservação de execução ativa. ISO-02 deve executar suítes herdadas com fixtures isoladas e registrar limites de ambiente. Comandos e histórico abaixo.

ISO-00 · Preparação. `npm ci --offline --ignore-scripts --no-audit --no-fund` na raiz e `npm ci --prefix forja-2d --offline --ignore-scripts --no-audit --no-fund`. Esperado instalar SDK, validador e Playwright do lockfile no worktree sem usar rede ou modificar instalações vizinhas.

ISO-00 execução 1 falhou. ENOTCACHED em zod-to-json-schema e vite no cache efêmero do sandbox, avisos de limpeza EPERM. Reteste dos dois comandos com `--cache C:/Users/Dicks/AppData/Local/npm-cache` para ler pacotes já instalados localmente.

ISO-00 execução 2 passou. 278 pacotes na raiz e 24 no 2D com lockfiles, sem lifecycle scripts. Aviso de depreciação do glob 10.5.0. Próximo passo testar os módulos instalados.

ISO-01 e ISO-02 · Execução 1. `node hub/runtime/suite.mjs isolamento imagem audio hub`. Esperado recusar alvo inválido, proteger segundo processo, descartar órfão, aprovar imagens sem crédito, áudio com amostra técnica e pipeline legado completo.

ISO-01 · Execução 2. `node --test hub/runtime/session.test.mjs` em 28/12/2026, no clone novo, Node 22.24.0 em Linux. Obtido 1/1. O resultado da execução 1 não foi registrado pelo agente anterior. ISO-02 continua sem resultado. Próximo passo: repetir ISO-01 e ISO-02 no Windows, com `node hub/runtime/suite.mjs isolamento imagem audio hub`.

## Rodada no Windows em 28/12/2026

Clone `C:\Users\Dicks\projects\forja`, branch `reestruturacao`, a partir de 36599f36, Node 20.20.2. `node_modules` da raiz e de `forja-2d`, copiados do worktree 1328, funcionaram sem `npm ci`.

ISO-01 · Execução 3 passou. `node --test hub/runtime/session.test.mjs`. Esperado e obtido 1/1.

ISO-02 · Execução 2. `node hub/runtime/suite.mjs <suíte>`, uma suíte por comando. Esperado que todas passassem, exceto `quadro` (ferramentas de catálogo ausentes) e `integracao` (arquivo ausente).

| Suíte | Obtido | Motivo da falha |
| --- | --- | --- |
| isolamento | passou, 1/1 | |
| imagem | passou, 6/6 | |
| audio | passou | |
| hub | passou, com 2D, 3D, áudio e navegador | |
| quadro-ui | passou | |
| imagem-ui | falhou | `Rode com npm run imagem:testar`: a sessão retira `npm_execpath` do ambiente e o teste passa pelo npm de verdade |
| quadro | falhou, 0/1 | `projeto_listar` não está registrada no MCP. Ver CAT-05 em [catálogo](catalogo.md) |
| estudio | falhou | `Assets Libary` ausente. Ver UI-01 em [interface](interface.md) |
| integracao | falhou | `hub/runtime/integration.test.mjs` não existe. Ver [integração](integracao.md) |

Correção: `session()` em `hub/runtime/session.mjs` informa em `npm_execpath` o npm herdado ou o que acompanha o Node. Nenhum teste foi alterado.

ISO-02 · Execução 3, reteste após a correção. imagem-ui passou. isolamento, imagem, audio, hub e quadro-ui passaram de novo, e quadro falhou no mesmo ponto. estudio e integracao não foram repetidas, pois a correção não muda o motivo delas. Nenhuma sessão ficou em `temp/` e nenhum processo do clone continuou aberto.

Limite: as suítes trocam chaves e o endereço do Google por valores fictícios, mas não há bloqueio de rede no sistema. A regra de bloquear saída externa em [isolamento](../isolamento.md) segue sem implementação.

Próximo passo: concluir a [prova de descarte](../isolamento.md) da tarefa 1.3. Faltam casos para link dentro da execução, marcador adulterado com órfã válida, interrupção durante exportação e duas suítes simultâneas com comparação de hashes.

## ISO-03 · prova de descarte (tarefa 1.3)

`node --test hub/runtime/descarte.test.mjs`. Rodar direto, fora do `suite.mjs`, porque a réplica do código não pode ficar dentro do repositório. Ela é criada na pasta temporária do sistema e removida no fim.

| Passo | Esperado |
| --- | --- |
| Duas suítes `hub` completas ao mesmo tempo | A primeira é derrubada durante uma exportação 3D e a segunda termina normalmente |
| Coleta de execução ativa ou recente | Recusa |
| Junction dentro da órfã, junction no lugar da execução, marcador vazio, com outra pasta ou outro ID, lease de outro dono, ID inválido | Recusa sem mudança nos arquivos nem na sentinela |
| Simular, aplicar e repetir | Simular não muda nada, aplicar remove só a órfã e repetir não tem efeito |
| Coleta derrubada no meio da remoção | `resume` recusa link na quarentena e depois termina a remoção |
| Remover todo o `temp` da réplica e reabrir | Painel, CLI e MCP abrem o projeto e o quadro sintéticos com a mesma revisão |
| Comparação final | Mesmos hashes fora de `temp`, mesmo estado Git, `/temp/` ignorado e nenhum processo da réplica |

Mudanças que a prova exigiu em `hub/runtime/`:

- `guarda.mjs`, pré-carregado por `suite.mjs`, encerra a suíte e seus filhos quando o inicializador cai ou é cancelado. No Windows os filhos continuariam abertos.
- O lease de uma queda abrupta nunca era solto, então a órfã nunca poderia ser coletada. Agora ele vence quando pertence ao próprio dono, o processo não existe e o último sinal tem mais de 24 h. O texto original pedia ausência de lease.
- A coleta grava `plano.json` antes de mover o alvo e pode ser retomada com `node hub/runtime/session.mjs .collect-<id> --aplicar`. Sem `--aplicar`, só simula.

Execução 1 em 28/12/2026, Windows, Node 20.20.2: passou, 1/1 em 55 s. Execução 2: passou, 1/1 em 68 s, com a checagem extra de que a busca de processos encontra a suíte viva antes da queda. Reteste das suítes afetadas: isolamento, audio, imagem-ui e quadro-ui passaram. A suíte hub passou dentro da réplica, com o novo inicializador.

Limites: o prazo de 24 h foi simulado alterando o horário do marcador e do sinal. Se o Windows reutilizar o PID de uma execução morta, a coleta recusa até esse PID ficar livre. Resíduos antigos de `.runtime` não foram tocados.
Retestes em 28/12/2026 após ligar o catálogo ao painel e ao MCP: ISO-03, quadro, quadro-ui, imagem-ui e hub passaram. Na primeira execução de PRO-04, uma falha deixou uma junction na sessão e a coleta recusou, como esperado. A junction e a sessão foram removidas à mão, e o teste agora solta a junction antes de terminar.

## AMB · dados e portas próprios (tarefa 1.1)

`hub/ambiente.mjs` define o lugar dos dados e as portas. Sem nenhuma variável, tudo fica em `.dados/` na pasta da Forja, ignorado pelo Git: quadros, índices do catálogo e chave de imagem. Portas: painel 8790, 2D 5184, estúdio 8797, Vite avulso 5183 e 5209, visualizadores 3D 8775 e 8090.

Painel, terminal, MCP, catálogo, registro de projetos e migração recusam, com o código `DADOS_DA_ORIGINAL`, qualquer raiz ou destino em `~/.forja`, `~/.codex/worktrees` ou `forja de assets`, mesmo por variável, pasta acima, maiúsculas ou junction.

`node --test hub/ambiente.test.mjs`. A original dos testes é sintética, informada por `FORJA_PROTEGIDAS`, que só acrescenta pastas à lista. As reais só têm o caminho comparado, sem leitura nem gravação.

| Teste | Esperado |
| --- | --- |
| AMB-01 | Padrões dentro da pasta, original real recusada, pastas parecidas aceitas, portas diferentes |
| AMB-02 | Painel, MCP, quadro, 2D e catálogo param antes de gravar em 5 combinações de raiz. Destino da original em argumento é recusado. Hashes iguais antes e depois |
| AMB-03 | Backup do quadro feito no jogo por outra instalação não é sobrescrito até ser restaurado aqui |
| AMB-04 | Sem `FORGE_PORT`, o painel abre em 8790 com 8780 e 5174 ocupadas |

Execução 1 em 28/12/2026: 3 de 4. AMB-04 esperava a porta 2D exata, mas as suítes em paralelo ocupavam 5184 e o Vite passa para a próxima livre, por desenho. O teste agora aceita a faixa 5184 a 5193. Execução 2: 4 de 4, com a Forja original aberta em 8780 e 5174.

Reteste: hub, quadro, quadro-ui, imagem, imagem-ui, audio, isolamento, ISO-03, catálogo e visualizador 3D (25 de 25) passaram. PRO-05 falhou uma vez com `BUSY`: o `proper-lockfile` arredonda a data da trava para o segundo seguinte, então ela vence entre 2 e 3 s depois da queda, e o teste esperava 2,3 s. Com 3,3 s, passou 7 de 7. O código da migração não mudou por isso.

Limites: caminhos escritos dentro de um JSON de lote ou de cena do áudio não são conferidos. `git clean -fdx` apaga `.dados/`. O MCP registrado neste PC continua sendo o da original.

## REDE · bloqueio de rede nos testes (tarefa 1.2)

`hub/runtime/rede/rede.cjs` entra em todo Node da execução por `NODE_OPTIONS`, e `sitecustomize.py` em todo Python por `PYTHONPATH`. Cada filho recebe os dois de novo, mesmo com ambiente montado do zero. Só passa o que fica neste computador. Uma tentativa recusada recebe `REDE_BLOQUEADA`, vai para `logs/rede.log` da sessão e reprova a suíte, mesmo que o código engula o erro. Firewall e sistema não mudam.

`node hub/runtime/suite.mjs rede`. Os destinos da prova são endereços reservados para documentação (`192.0.2.1`, `2001:db8::1` e `example.invalid`).

| Processo | Provado |
| --- | --- |
| Node, filho com ambiente limpo, filho do npm e worker | fetch, TCP, TLS, HTTPS, IPv6, UDP e DNS recusados. Local continua funcionando |
| Python e filho do Python | TCP, UDP, DNS, urllib e asyncio recusados. Local funciona |
| Chromium aberto pelo Node e pelo Python | IP e nome recusados por proxy morto, sem candidato UDP de WebRTC. Local funciona |
| Git | HTTPS e SSH recusados por `GIT_ALLOW_PROTOCOL=file` |
| Programa fora da lista, como `curl` | Não abre a partir do Node |

Execuções em 28/12/2026: a 1 falhou porque o erro chegava antes de o chamador escutar e porque o teste travava o próprio servidor com uma chamada síncrona. A 2 falhou por falta de `SystemRoot` no ambiente limpo do teste. A 3 mostrou uma fuga real: com `--import`, um worker podia tentar conectar antes de o bloqueio carregar. O módulo virou CommonJS com `--require`, e o worker foi recusado em 8 de 8. Execução 4: 2 de 2. Uma suíte de prova que engole o erro terminou com código 1, como esperado.

Reteste com o bloqueio ligado: hub, quadro, quadro-ui, imagem, imagem-ui, audio, estudio, isolamento, ISO-03, projetos, ambiente, catálogo e volume passaram. Nenhuma tentou sair para a rede.

**Limite exato.** Sem mexer no sistema, não há bloqueio de socket dentro de programas nativos que não são Node, Python nem Chromium: `powershell`, `cmd`, `sh`, `bash`, `ffmpeg`, `ffprobe`, `esbuild`, `taskkill`, `tasklist` e `ps`. Eles recebem só o proxy morto nas variáveis, que podem ignorar. O mesmo vale para um programa qualquer aberto por um desses ou pelo Python, porque a lista de programas só é conferida no Node. Tentativas do Chromium são recusadas, mas não aparecem em `rede.log`. O bloqueio evita saída acidental, não contém código hostil.

## GER · testes próprios dos geradores na sessão (tarefa 1.2)

`node hub/runtime/suite.mjs gerador-2d gerador-3d`. Os testes gravam na pasta do gerador, por isso `hub/runtime/geradores.mjs` os roda numa cópia do código dentro da sessão, com o bloqueio de rede. Quatro arquivos por vez, cerca de 2 minutos no 3D, por causa de `test_api_reference`.

| Execução em 28/12/2026 | Obtido | Causa e correção |
| --- | --- | --- |
| 1 | 2D 5 de 6, 3D 79 de 84 | Três testes 3D precisam de `tests/` no caminho: passou a usar `unittest discover`. Um lê a saída do `cmd` na codificação do Windows: a suíte 3D não força `PYTHONUTF8`. A referência gerada `docs/api/cli.md` já estava desatualizada antes desta rodada (faltava `--project-id`) e foi gerada de novo. `cli.test.ts` testa o modo avulso, com `projects/` na pasta do gerador: daí a cópia |
| 2 | 2D 6 de 6, 3D 84 de 84 | Nenhum teste foi alterado. Repositório sem mudança depois da execução, nenhuma tentativa de rede. Quatro casos de `test_asset_exports` são pulados pelo próprio teste quando falta o validador de GLB do 3D |

## AMB-05 · caminhos dentro de lote, cena e receita do áudio

Fecha a brecha registrada na rodada anterior: `hub/ambiente.mjs` só confere o que foi digitado no comando. Agora `forja-music/musica/limites.py` aplica a mesma regra a cada arquivo lido ou gravado pela Forja Music, antes de gravar, inclusive com o motor chamado direto pelo Python.

| Execução | Esperado | Obtido em 28/12/2026 |
| --- | --- | --- |
| `node hub/runtime/suite.mjs audio` | Cena, mistura e voz de referência que apontam para a original são recusadas, por caminho absoluto, relativo ou com outra grafia. Id de fala, nome de voz e semente não saem da pasta de saída. Nada é gravado | Passou, com a classe nova `Limites` e as anteriores |

Limite: uma partitura `.py` é código e pode abrir qualquer arquivo. Só rode partitura de origem conhecida.
