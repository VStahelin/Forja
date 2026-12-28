# ISO · isolamento

ISO-01 deve comprovar raízes por execução, recusa de alvo externo e preservação de execução ativa. ISO-02 deve executar suítes herdadas com fixtures isoladas e registrar limites de ambiente. Comandos e histórico abaixo.

ISO-00 · Preparação. `npm ci --offline --ignore-scripts --no-audit --no-fund` na raiz e `npm ci --prefix forja-2d --offline --ignore-scripts --no-audit --no-fund`. Esperado instalar SDK, validador e Playwright do lockfile no worktree sem usar rede ou modificar instalações vizinhas.

ISO-00 execução 1 falhou. ENOTCACHED em zod-to-json-schema e vite no cache efêmero do sandbox, avisos de limpeza EPERM. Reteste dos dois comandos com `--cache C:/Users/Dicks/AppData/Local/npm-cache` para ler pacotes já instalados localmente.

ISO-00 execução 2 passou. 278 pacotes na raiz e 24 no 2D com lockfiles, sem lifecycle scripts. Aviso de depreciação do glob 10.5.0. Próximo passo testar os módulos instalados.

ISO-01 e ISO-02 · Execução 1. `node hub/runtime/suite.mjs isolamento imagem audio hub`. Esperado recusar alvo inválido, proteger segundo processo, descartar órfão, aprovar imagens sem crédito, áudio com amostra técnica e pipeline legado completo.

ISO-01 · Execução 2. `node --test hub/runtime/session.test.mjs` em 28/12/2026, no clone novo, Node 22.24.0 em Linux. Obtido 1/1. O resultado da execução 1 não foi registrado pelo agente anterior. ISO-02 continua sem resultado. Próximo passo: repetir ISO-01 e ISO-02 no Windows, com `node hub/runtime/suite.mjs isolamento imagem audio hub`.
