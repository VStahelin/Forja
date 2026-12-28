# PRO · Projetos, conciliação e migração

[Índice das suítes](README.md) · [Guia geral](../retomada.md)

## Retomada

Em implantação em `hub/projetos/`. Usar apenas raízes sintéticas em `temp/<uuid>/`. Nenhuma troca de dados em produção. Próximo passo inicial: implementar os contratos descritos em [Projetos](../projetos.md) e [Conciliação](../conciliacao.md).

## Casos e expectativas

Comando previsto na raiz: `node --test hub/projetos/projetos.test.mjs`.

| Caso | Resultado esperado |
| --- | --- |
| PRO-01 | Listagem de legados sem escrita, criação idempotente, edição com revisão, arquivo e restauração sem apagar dados. |
| PRO-02 | Bloquear colisões, caminhos externos, links e escrita concorrente perdida. |
| PRO-03 | Importação por escopo, referência e cópia com origem independente, vínculos externos validados. |
| PRO-04 | Inventário determinístico por caminho e SHA-256 distingue iguais, divergentes, ausentes e auxiliares. |
| PRO-05 | Ensaio incremental, retomada após interrupção e volta preservam conteúdos e detectam conflitos. |
| PRO-06 | Alterações concorrentes e instáveis impedem corte. Deduplicação não remove originais nem mistura papéis. |

## Execuções

Pendente de implementação. Registrar tentativas aqui na ordem em que ocorrerem.
### Preparação de PRO-01 a PRO-03

Registro e auxiliares em `hub/projetos/index.mjs` e `files.mjs`. O comando comum será filtrado por `--test-name-pattern="PRO-0[123]"` antes do nome do arquivo. Expectativas nas linhas correspondentes. Fixture local com pastas falsas de jogo, acervo e estado. Próximo passo: testar o registro e concluir o inventário.
### PRO-R01 · falhou

`node --test --test-name-pattern="PRO-0[123]" hub/projetos/projetos.test.mjs` em Node 20 no Windows. Esperados três passes. Obtidos 0/3 em 247 ms. O volume recusou a publicação via hardlink local com EPERM em files.mjs, linha 93, antes da criação do registro. Próximo passo: usar cópia exclusiva com COPYFILE_EXCL quando o volume não suportar link e integrar o inicializador compartilhado. Retestar o mesmo comando.
### PRO-R02 · correção parcial

Mesmo comando filtrado de R01. Publicação por cópia exclusiva quando o volume recusa link, sessões agora usam `hub/runtime/session.mjs`. Obtidos 2/3 em 1.880 ms. PRO-01 e PRO-03 passaram. PRO-02 comprovou a revisão concorrente, mas o sandbox recusou criar a junction de teste com EPERM em projetos.test.mjs:57. Reteste necessário com permissão de junction, somente diretórios sintéticos da execução.
### PRO-R03 · aprovado

Mesmo comando filtrado de R01, com permissão para a junction sintética no Windows. Obtidos 3/3 em 1.306 ms, sem skips. O bloqueio de links retornou status 403 e a pasta de jogo permaneceu vazia. Próximo passo: PRO-04 a PRO-06 com `node --test --test-name-pattern="PRO-0[456]" hub/projetos/projetos.test.mjs` na mesma sessão lógica de validação, cada caso em nova árvore temporária.
### PRO-R04 · aprovado em Linux

`node --test hub/projetos/projetos.test.mjs` em 28/12/2026, no clone novo, Node 22.24.0 em Linux. Obtidos 3/3 (PRO-01 a PRO-03). Não substitui R03, feito no Windows. PRO-04 a PRO-06 ainda não têm teste escrito, embora `inventario.mjs` já exista.

### PRO-R05 · aprovado no Windows

`node --test hub/projetos/projetos.test.mjs` em 28/12/2026, no clone novo, Node 20.20.2. Esperados e obtidos 3/3 (PRO-01 a PRO-03), sem skips, inclusive a junction sintética de PRO-02. Repetido com o mesmo resultado após o ajuste em `hub/runtime/session.mjs`. Próximo passo: escrever e rodar PRO-04 a PRO-06 sobre `inventario.mjs`, que ainda não tem teste.
### PRO-R06 · PRO-04 a PRO-06 · falhou em 2 de 7

`node --test hub/projetos/projetos.test.mjs` em 28/12/2026, Windows, Node 20.20.2, após implementar `hub/projetos/migracao.mjs` e a conferência de dependências de glTF em `index.mjs`. Obtidos 5/7. PRO-04 e PRO-06 esperavam só `UNKNOWN_OWNER` em um arquivo solto dentro de `generated`. O inventário acusou também `CHECK_LICENSE`, o que está certo: sem dono, a licença também é desconhecida. Correção apenas na expectativa dos dois testes novos.
### PRO-R07 · aprovado

Mesmo comando. Obtidos 7/7. Cobertura nova:

- PRO-03: glTF com dependência ausente ou fora da raiz é recusado ao importar, referenciar ou copiar. Dois projetos usam o mesmo comum e o original mantém o hash.
- PRO-04: duas leituras idênticas, papéis, pendências, exclusões, repetidos e comparação entre raízes.
- PRO-05: dois ensaios em réplicas com o mesmo plano e os mesmos hashes, queda em cada item, processo encerrado à força, retomada, segundo lote só com mudanças, volta interrompida, edição posterior preservada e volta completa aos hashes iniciais.
- PRO-06: três vias, plano vencido, mudança de origem ou destino durante a publicação, leitura instável, licença e dono desconhecidos, colisão de caixa e repetidos mantidos nos dois caminhos.

Como funciona: `createMigration({sources,target,state})` oferece `plan`, `apply`, `resume`, `revert`, `readiness` e `resolveAlias`. Origem só em leitura. O estado fica fora do destino, com plano, cópia anterior, diário e resultado por operação. Pendência de licença ou backup só passa com aceite explícito.

Limites: só dados sintéticos em arquivos pequenos. Não há comando de terminal nem tela para migrar, de propósito. O ensaio com cópia autorizada de `wallbox`, `penumbra` e `medieval-runner` pertence à tarefa 6.1. Ainda não há tradução automática dos caminhos antigos nos motores.

## PRO-07 a PRO-09 · registro nas três entradas

`node --test hub/projetos/entradas.test.mjs`, cerca de 26 s, com os geradores reais e biblioteca sintética. O registro fica em `hub/projetos/servico.mjs`, usado pelo painel (`http.mjs`), pelo terminal (`cli.mjs`, `npm run projeto`) e pelo MCP (`mcp.mjs`).

| Teste | Esperado | Obtido em 28/12/2026 |
| --- | --- | --- |
| PRO-07 | O mesmo ID traz o mesmo registro nas três. Repetir a criação não duplica. Revisão vencida falha. Prévia de ativação não grava. 2D, 3D e áudio ativam pelos inicializadores existentes. Arquivado recusa geração por painel, terminal, MCP e imagem, e os hashes dos arquivos não mudam | Passou |
| PRO-08 | Com `Assets Library` e `Assets Libary` juntas, ler funciona e toda escrita é recusada até definir `ASSET_LIBRARY_ROOT` | Passou |
| PRO-09 | Terminal e MCP ativando o 3D ao mesmo tempo deixam uma peça só e nenhuma trava | Passou |

Falhas encontradas e corrigidas nesta rodada:

- O registro na sessão de teste caía na pasta pessoal falsa, que contém o `.forja` protegido. A sessão ganhou `FORJA_REGISTRO_HOME`. A proteção não mudou.
- A limpeza rodava antes de o painel encerrar e o Windows recusava (EPERM). O teste agora encerra os processos primeiro.
- O teste esperava saída 0 de `3d status` numa peça vazia. O gerador devolve 1 nesse caso, por projeto. O teste confere a resposta.
- A trava do registro não vencia se o dono caísse. Passou a usar `proper-lockfile`, com vencimento de 10 s.

Reteste: `hub`, `quadro`, `quadro-ui`, `imagem`, `imagem-ui`, `estudio`, `isolamento`, `gerador-2d`, `ambiente`, `projetos` e `catalogo` passaram. `descarte` passou rodando direto, como manda [isolamento.md](isolamento.md). Pelo `suite.mjs` ele falha, porque a sessão interna não acha os pacotes do Python.

Sobraram em `temp/` duas sessões de execuções interrompidas, `04af4422…` e `e1154d1f…`. A limpeza segura só as aceita depois de 24 horas: `node hub/runtime/session.mjs <id> --aplicar`.
