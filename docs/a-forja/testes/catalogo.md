# CAT · catálogo e MCP v1

[Índice de verificação](README.md) · [Contrato](../catalogo.md)

## Casos e resultados esperados

| Caso | Resultado esperado |
| --- | --- |
| CAT-01 | Persistir e reconstruir projetos, peças e papéis de arquivo com identidades estáveis e escopos distintos. |
| CAT-02 | Listar, buscar X ou Y e detalhar por ID com filtros, limites e cursor de revisão sem reabrir o acervo. |
| CAT-03 | Incorporar eventos e edições externas sem expor publicação parcial. Preservar última revisão em falha. |
| CAT-04 | Recusar entrada inválida, links e escopo cruzado. Não enviar segredos, caminhos pessoais ou prompts. |
| CAT-05 | Consultar MCP por cliente stdio sem painel, inclusive indisponibilidade, e validar compatibilidade dos contratos. |
| CAT-06 | Medir consultas quentes e bytes com 20 mil arquivos fictícios. Meta p95 até 150 ms. |

## Histórico

- Preparação. Node 20.20.2 no Windows. A primeira composição do patch do contrato falhou na interpolação do gerador de texto antes de escrever o arquivo. Refeito sem interpolação externa. Nenhum teste executado nessa tentativa.

## Retomada

Em andamento. Primeiro ler o contrato e o servidor MCP existente, depois implementar em `hub/catalogo/`. Ensaiar somente em `temp/<uuid>/`, sem alterar registro MCP do usuário ou abrir dados ativos. Atualizar este histórico a cada execução antes de avançar.
