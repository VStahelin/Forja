# INT · integração

INT-01 deve iniciar shell, listar projetos e consultar sem iniciar motores. INT-02 deve testar operações em réplica e recusar saídas indevidas. INT-03 deve validar o percurso pelo navegador e os links da entrega. Comandos e histórico abaixo.

## Histórico

INT · Execução 1 falhou em 28/12/2026. `node hub/runtime/suite.mjs integracao`, Windows, Node 20.20.2. Esperado executar INT-01 a INT-03. Obtido `Could not find hub/runtime/integration.test.mjs`: o arquivo é citado em `suite.mjs`, mas não foi escrito. Nada foi contornado. Próximo passo: escrever INT-01 quando o registro de projetos e o catálogo estiverem ligados ao servidor.
