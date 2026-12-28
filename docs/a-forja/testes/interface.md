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

## Retomada

Implementação em curso no front de `hub/estudio`. Não iniciar a instalação original nem usar o quadro pessoal. Confirmar as capacidades da réplica antes de ensaiar escritas.
