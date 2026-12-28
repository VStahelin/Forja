# Temporários e isolamento de testes

[Mapa](README.md) · [Transição entre instalações](conciliacao.md)

## Evidência no original

Em `.runtime/` há cinco diretórios `hub-test-` contendo `generated/projects/smoke-test`. Sufixos Aqmhwk, NdaapL e Uta4Yw têm 20 arquivos e 47.509 bytes cada. KWowwo e YRO6DU têm 57 e 52.913 bytes cada. Total de 174 arquivos e 248.353 bytes. [Teste do hub](../../hub/test.mjs) cria esse padrão com mkdtemp, usa instrumentos do acervo real e tenta limpar em finally. A presença não comprova que os processos terminaram. Em `forja-2d/.runtime/` há `viewer-test-26496` e `viewer-test-37400`, quatro arquivos cada. Também há logs, scripts e provas em .runtime que exigem classificação individual.

[Testes de quadro](../../hub/estudio/quadro.test.mjs) e [imagens](../../hub/imagem-ui.test.mjs) criam raízes em tmpdir do sistema. [Music](../../forja-music/tests/test_audio.py) usa TemporaryDirectory. Já o [registro do viewer](../../forja-2d/tools/forge-server.ts) usa .runtime e o [exportador](../../forja-3d/Tools/asset_export.py) usa estágio junto ao destino. A [.gitignore](../../.gitignore) cobre .runtime e .bak, sem regra explícita para /temp/. O par `medieval-runner/2d/assets/ia/teste/pocao_vermelha.{png,json}` e o estágio observado `3d/assets/.export-bdk3rp5j/0.glb` não são resíduos comprovados. Preservar ambos. Imagem pode ter custo, exportação pode estar em uso.

## Regra futura

```text
<repo>/temp/<runId>/
  owner.json   lease.lock   heartbeat
  library/     home/        game/
  browser/     cache/       tmp/
  logs/        reports/     renders/
```

- Adicionar `/temp/` ao ignorado da raiz. Um inicializador comum cria diretório exclusivo por UUID, manifesto com versão, PID, início, suíte e raiz canônica. Sem diretórios de cópias da Forja dentro do repositório. Testes usam fixtures pequenas, geradas localmente ou licenciadas e imutáveis. Nenhuma dependência de dados oficiais. Excluir temp de descoberta, empacotamento, busca, monitoramento e backup.
- Antes de importar workspace ou iniciar filhos, fixar ASSET_LIBRARY_ROOT, FORGE_PROJECTS_ROOT, FORGE_INSTRUMENTOS, FORJA_KANBAN_HOME, FORJA_GOOGLE_ENV, HOME, USERPROFILE, TMP, TEMP, TMPDIR, caches Python/Numba, perfil de navegador e registros de viewer dentro da execução. Usar porta 0, chave fictícia e FORJA_GOOGLE_TESTE em loopback. Remover credenciais herdadas, bloquear saída externa e falhar se algum destino resolver fora da execução. Propagar também aos subprocessos MCP, Vite e Python. Proibir escrita externa por sandbox de teste.
- Rotear testes, previews descartáveis, logs de desenvolvimento e capturas intermediárias a esse único local. Estado necessário à retomada, locks de produção, backups, vínculos, histórico oficial e banco persistente ficam fora. Arquivo transitório necessário ao rename no mesmo volume pertence à transação de produção, com recuperação pelo diário, nunca ao limpador de testes. Separar fixtures versionadas e provas de aceite que se queira preservar antes de limpar.
- Fechar servidores, timers, browsers e filhos no sucesso, erro e cancelamento. Soltar lease por último. Falha abrupta deixa candidato órfão. Na próxima execução, simular listando dono, idade, tamanho e razão. Política inicial de órfãos com 24 h de inatividade, sem lease e sem processo correspondente ao PID e início. Idade isolada não basta.
- Limpador recebe apenas runId válido, trava a coleta, resolve raiz física e filho direto, recusa links, junctions, reparse points, caminhos relativos ascendentes, marcador inválido, dono desconhecido, raiz sobreposta e corrida de substituição. Revalidar sob trava, sem seguir links. Se não puder assegurar a identidade do alvo, interromper. Limpar apenas a própria execução finalizada ou órfão confirmado após prévia. Nunca apagar .runtime inteiro, por padrão de nome ou por estar ignorado.

## Prova de descarte

Em ambiente isolado, registrar hashes e lista de arquivos fora de temp, estado Git inclusive não rastreados, sentinelas no jogo e no home de teste e revisão do quadro fictício. Executar duas suítes simultâneas, interromper uma durante exportação e deixar outra com lease ativo. Simular coleta com link apontando para sentinela e marcador adulterado. Exigir recusa sem mudança. Liberar apenas a órfã válida, repetir coleta sem efeito. Após encerrar tudo, descartar integralmente o temp da réplica e reabrir painel, CLI e MCP com dados sintéticos persistentes de controle. Comparar hashes, revisões, contagens e aberturas. Exigir zero escrita inesperada, zero cobrança, zero processo residual e `git check-ignore -v temp/prova` positivo. Não executar esta prova sobre a instalação em uso.
