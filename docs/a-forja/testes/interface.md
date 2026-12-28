# UI · validação da interface

[Índice](README.md) · [Retomada geral](../retomada.md)

| Caso | Procedimento | Esperado |
| --- | --- | --- |
| UI-01 | `node hub/estudio/estudio.test.mjs` | Piloto em leitura, sem acesso externo ou gravação, sete áreas e HTML offline. |
| UI-02 | `node hub/estudio/replica.test.mjs` | Navegador com respostas de réplica sintética em memória. Criar projeto, configurar, importar, abrir prévias e verificar payloads por dono. |
| UI-03 | Mesmo comando de UI-02 | Operações de motores, áudio e imagem simulada com falhas e troca de escopo. Nenhuma chamada a provedor. |
| UI-04 | Mesmo comando de UI-02 | Hierarquia, conflito e persistência no quadro exclusivamente da réplica. |
| UI-05 | Mesmo comando de UI-02 | Navegação por teclado e leitura sem transbordamento nas larguras de desktop, notebook e celular. |

## Execuções

Registro aberto antes do primeiro teste. As entradas a seguir preservam falhas e correções na ordem.

### UI-01 · execução 1 no clone · falhou

`node hub/runtime/suite.mjs estudio` em 28/12/2026, Windows, Node 20.20.2. Esperado o piloto abrir em leitura. Obtido ENOENT em `hub/estudio/server.mjs`, linha 11, ao resolver `Assets Libary`, que está fora da pasta por sparse-checkout. O servidor fixa essa pasta e ignora `ASSET_LIBRARY_ROOT`, e o teste espera os projetos reais `medieval-runner` e `penumbra`. Nada foi contornado. Próximo passo: na integração do front (5.2 e 5.3), aceitar a raiz da sessão e criar uma amostra sintética com os mesmos casos. UI-02 a UI-05 dependem de `hub/estudio/replica.test.mjs`, que não existe.

### UI-01 · execução 2 · passou

`node hub/runtime/suite.mjs estudio` em 28/12/2026. O servidor do estúdio passou a respeitar `ASSET_LIBRARY_ROOT`, e `hub/estudio/acervo.mjs` gera 65 arquivos sintéticos com os casos que o teste usa: os projetos `medieval-runner` e `penumbra`, mais de uma página na Biblioteca, imagem de IA, áudio, modelo com o clipe `Idle` e itens comuns. Nenhuma verificação saiu. Entrou uma: a listagem tem exatamente os arquivos gerados. Obtido: sete áreas, seis larguras e modo offline em 4 s. UI-02 a UI-05 continuam sem teste.

## Retomada

Implementação em curso no front de `hub/estudio`. Não iniciar a instalação original nem usar o quadro pessoal. Confirmar as capacidades da réplica antes de ensaiar escritas.
