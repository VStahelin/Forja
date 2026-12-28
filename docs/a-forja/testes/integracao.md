# INT · integração

INT-01 deve iniciar shell, listar projetos e consultar sem iniciar motores. INT-02 deve testar operações em réplica e recusar saídas indevidas. INT-03 deve validar o percurso pelo navegador e os links da entrega. Comandos e histórico abaixo.

## Histórico

INT · Execução 1 falhou em 28/12/2026. `node hub/runtime/suite.mjs integracao`, Windows, Node 20.20.2. Esperado executar INT-01 a INT-03. Obtido `Could not find hub/runtime/integration.test.mjs`: o arquivo é citado em `suite.mjs`, mas não foi escrito. Nada foi contornado. Próximo passo: escrever INT-01 quando o registro de projetos e o catálogo estiverem ligados ao servidor.


INT · Execuções 2 a 4 em 28/12/2026. `node hub/runtime/suite.mjs integracao`, com `hub/runtime/integration.test.mjs` escrito.

| Teste | O que confere | Resultado |
| --- | --- | --- |
| INT-01 | Painel, terminal e MCP listam os mesmos projetos e peças. Consultar não escreve na biblioteca nem liga motor | Passou |
| INT-02 | Projeto criado no MCP, ativado no terminal, produzido no painel e visto no MCP. Saída fora da biblioteca, na original ou com ID que escapa é recusada | Passou |
| INT-03 | Navegador abre Biblioteca, Music, Imagens, Kanban, 2D e 3D sem erro. Links relativos dos guias existem, menos os do acervo, que está fora desta pasta | Passou |

- Execução 2 falhou nos três. INT-01 e INT-02 usavam campos errados do contrato, `id` e limite acima do aceito. INT-03 achou um erro do ambiente: numa sessão dentro de outra, os pacotes do Python sumiam. `hub/runtime/session.mjs` agora herda esse caminho. Isso também faz `descarte` passar por `suite.mjs`.
- Execução 3 passou, mas a checagem de motores em INT-01 procurava estados em inglês e não provava nada. Corrigida para exigir `parado`.
- Execução 4 passou.

## Fechamento do E4

Todas as suítes de `suite.mjs` passaram em 28/12/2026: `hub`, `quadro`, `quadro-ui`, `imagem`, `imagem-ui`, `audio`, `estudio`, `gerador-2d`, `gerador-3d` (84 de 84 arquivos), `projetos`, `catalogo`, `motores`, `integracao`, `descarte`, `rede` e `isolamento`. `projetos`, `catalogo` e `motores` são grupos novos, com os testes de cada parte.

Próximo passo: E5, com INT-03 repetido sobre o front novo.
