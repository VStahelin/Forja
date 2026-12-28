# Backlog de manutenção de A Forja

**Marco de implementação** · [Piloto navegável das sete áreas](estudio.md) disponível em paralelo ao painel existente. Foram antecipadas partes de 4.1 e 5.1–5.7 para experimentar a interface com dados reais em leitura. Houve teste de integração do piloto, sem declarar concluídos os aceites de migração, escrita e paridade. Próxima revisão deve confrontar os limites por área com os critérios abaixo.

[Guias de execução](agentes.md) · [Mapa](README.md)

A [situação verificada](#situação-verificada-em-28122026) diz o que já foi concluído. As demais tarefas estão pendentes. Cada linha é uma tarefa do épico indicado. As ações a e b são subtarefas executáveis em sequência, identificadas pelo número da linha mais a letra. As dependências exigem o aceite da tarefa inteira. Registrar aqui evidência, revisão e estado ao executar. P0 protege dados e continuidade, P1 entrega a nova experiência, P2 habilita troca controlada. Não há prazo presumido.

## E0 · P0 · Conhecer a instalação

| ID e tarefa | Depende de | Subtarefas | Aceite |
| --- | --- | --- | --- |
| 0.1 Origem | — | a Mapear processos, portas e variáveis sem segredos. b Confrontar navegador, API e raiz física. | Cada contador tem escopo, filtros e instante. Divergências e leituras indisponíveis estão explícitas. |
| 0.2 Inventário | 0.1 | a Comparar caminhos e hashes de todas as raízes. b Separar quebras de linha, cópias, auxiliares, arquivos instáveis e divergências reais. | Relatório reproduzível explica o saldo e preserva Penumbra 2D, dependências e mudanças locais. |
| 0.3 Baseline | 0.2 | a Registrar contratos de entrada e saída por superfície. b Selecionar amostras representativas, incluindo ausentes da galeria. | Matriz com todas as abas, CLI e MCP, contagem por dono e critérios de equivalência aprovados para ensaio. |

## E1 · P0 · Separar desenvolvimento de produção

| ID e tarefa | Depende de | Subtarefas | Aceite |
| --- | --- | --- | --- |
| 1.1 Ambiente | 0.2 | a Preparar pasta irmã com código selecionado e dependências próprias. b Isolar home, MCP, dados sintéticos, portas e rede. | Duas instâncias coexistem sem raiz gravável compartilhada nem alteração da configuração ativa. |
| 1.2 Temporários | 1.1 | a Criar inicializador e regra Git da raiz. b Migrar suites Node, browser e Python e propagar ambiente a filhos. | Duas execuções paralelas produzem saídas apenas em temp, sem chave ou instrumento real. |
| 1.3 Coleta | 1.2 | a Implementar simulação, lease e validação física. b Testar interrupção, link, marcador falso, descarte e reabertura. | Toda a [prova de descarte](isolamento.md) passa. Resíduos antigos permanecem inventariados e intocados. |

## E2 · P0 · Identidade e gestão

| ID e tarefa | Depende de | Subtarefas | Aceite |
| --- | --- | --- | --- |
| 2.1 Registro | 0.3, 1.3 | a Definir schemas, revisões e resolução de raiz. b Ler layout legado e reconhecer quadro sem pasta. | Mesmo projeto resolve para mesmo ID nos transportes. Raiz dupla e homônimos bloqueiam escrita ambígua. |
| 2.2 Ciclo de projeto | 2.1 | a Criar, editar, vincular e ativar por motor. b Arquivar e restaurar com trava e revisão. | Repetir comando não duplica. Revisão vencida falha. Arquivar preserva dados e impede novas gerações. |
| 2.3 Arquivos | 2.2 | a Introduzir dono, ficha e papéis. b Implementar importação privada, referência comum e cópia explícita. | Dois projetos usam o mesmo comum sem editar o original. Dependência quebrada, colisão e saída da raiz são recusadas. |
| 2.4 Migração lógica | 2.3 | a Simular plano em réplica e registrar aliases. b Ensaiar interrupção, retomada e reversão. | Dois ensaios equivalentes, zero sobrescrita silenciosa, retorno com hashes originais e edições posteriores preservadas. |

## E3 · P1 · Catálogo para pessoas e agentes

| ID e tarefa | Depende de | Subtarefas | Aceite |
| --- | --- | --- | --- |
| 3.1 Índice | 2.3 | a Validar driver e modelo de dados. b Construir leitores dos três motores, imagens e comuns. | Mesma peça reúne variantes e arquivos sem perder auxiliares. IDs sobrevivem à reconstrução. |
| 3.2 Atualização | 3.1 | a Publicar eventos e reconciliar mudanças externas. b Recuperar perda de eventos e indisponibilidade. | Reinício durante lote mantém revisão válida. Raiz offline não apaga itens e status acusa atraso. |
| 3.3 MCP | 3.2 | a Registrar descoberta, lista, busca e detalhe. b Validar cursores, limites, escopo e erros via stdio. | [Exemplos e metas](catalogo.md) testados com 20 mil arquivos, zero varredura em consulta, sem painel. |
| 3.4 HTTP | 3.2 | a Expor os mesmos casos de uso paginados. b Comparar com leitura legada e documentar diferenças de agrupamento. | Paginação estável, origem e auxiliares reproduzíveis. API antiga funciona durante transição. |

## E4 · P1 · Desacoplar execução e integrações

| ID e tarefa | Depende de | Subtarefas | Aceite |
| --- | --- | --- | --- |
| 4.1 Supervisão | 2.2 | a Subir hub independente e motores sob demanda. b Implementar handshake, saúde, encerramento e limites. | Biblioteca abre sem Python ou Vite. Encerrar hub não deixa filhos nem encerra outra instância. |
| 4.2 Motores | 4.1, 3.2 | a Unificar jobs 2D/3D/áudio e CLI com destino fixo. b Coordenar travas, publicação e reindexação. | Exportações de fixtures mantêm formato e local. CLI e painel concorrentes não sobrescrevem trabalho. |
| 4.3 Imagens | 4.2 | a Compartilhar estimativa e confirmação por operação. b Simular duplicidade, timeout após envio e referência inválida. | No máximo uma requisição simulada por operação. Nenhum reenvio incerto, segredo em log ou cobrança real. |
| 4.4 Conectores | 4.1, 2.3 | a Adaptar quadros externos preservando revisão, vínculo e backup. b Conferir kit, Blender, áudio importado e ferramentas GLB em fixtures. | Nenhuma integração inicia sem ação definida. Jogo fictício recuperável, proveniência e licença preservadas. |

## E5 · P1 · Reconstruir o front inteiro

| ID e tarefa | Depende de | Subtarefas | Aceite |
| --- | --- | --- | --- |
| 5.1 Identidade | 4.1 | a Entregar tokens, componentes e marca independente do acervo. b Atualizar textos visíveis e nomes acessíveis. | A Forja aparece sem forge-assets. Nomes técnicos e parsers legados continuam válidos. |
| 5.2 Navegação | 5.1, 2.2 | a Implementar gestão, seletor global e rotas. b Tratar rascunhos, recarga e jobs em segundo plano. | Testes A/B, duas janelas e links antigos mantêm contexto e destino corretos. |
| 5.3 Biblioteca | 5.2, 3.4 | a Migrar filtros, grade, lista e inspetor. b Validar importação, mover, download e prévias especiais. | Amostras de E0 localizáveis por filtros equivalentes, incluindo auxiliares e referências. |
| 5.4 Bancadas | 5.2, 4.2 | a Integrar contexto e tema nos frames. b Testar check, exportação, rig, clipes e perda de motor. | Sem seletor divergente. Frame não confirmado não grava. Falha local não derruba outras abas. Concluída de novo em 28/12 com a tela nativa: [PAR-08](testes/paridade-front.md#par-08-rodada-única). Entrega anterior: UI-03 em [interface](testes/interface.md). |
| 5.5 Music e Imagens | 5.2, 4.3 | a Migrar player, camadas e andamento. b Migrar galeria, referências e confirmação paga simulada. | Troca de projeto interrompe reprodução e invalida estimativa antiga. Resultado tardio mantém dono. Concluída de novo em 28/12 com a tela nativa: [PAR-08](testes/paridade-front.md#par-08-rodada-única). Entrega anterior: UI-04 em [interface](testes/interface.md). |
| 5.6 Kanban | 5.2, 4.4 | a Migrar hierarquia, filtros, editor e backups de teste. b Exercitar conflito e fluxo por teclado. | Rascunho recuperável, revisão respeitada e restauração apenas explícita no ambiente fictício. Concluída de novo em 28/12 com a tela nativa: [PAR-08](testes/paridade-front.md#par-08-rodada-única). Entrega anterior: UI-05 em [interface](testes/interface.md). |
| 5.7 Paridade | 5.3, 5.4, 5.5, 5.6 | a Executar [matriz visual](interface.md) em três larguras. b Corrigir foco, contraste, estados e regressões. | Capturas e testes cobrem todas as áreas, zoom e falhas. Zero fluxo essencial bloqueado. Concluída de novo em 28/12 com a tela nativa: [PAR-08](testes/paridade-front.md#par-08-rodada-única). Entrega anterior: UI-10 em [interface](testes/interface.md). |

## E6 · P2 · Transição com retorno verificável

| ID e tarefa | Depende de | Subtarefas | Aceite |
| --- | --- | --- | --- |
| 6.1 Réplica | 2.4, 3.3, 5.7 | a Selecionar dados autorizados e verificar cópia por hash. b Conciliar deltas concorrentes por três vias. | Nenhuma lacuna sem explicação. Destino protegido, original operacional e divergências resolvidas antes de avançar. |
| 6.2 Ensaio | 6.1 | a Conferir painel, CLI e MCP lado a lado. b Cronometrar último delta e volta incluindo escrita tardia. | Evidência de retorno sem perda, limite de pausa acordado e critérios de aborto registrados. |
| 6.3 Troca futura | 6.2 | a Em janela autorizada drenar escritas, conferir delta e alternar configurações. b Validar ou executar [retorno](conciliacao.md). | Uma única instalação oficial gravável, agentes apontando à raiz confirmada, histórico íntegro e original preservado. |

## Situação verificada em 28/12/2026

Só conta como concluída a tarefa com todo o aceite cumprido e as dependências aceitas.

| Tarefa | Situação | Evidência e o que falta |
| --- | --- | --- |
| 0.1 Origem | **Concluída** | [LEV-01](testes/levantamento.md). Contadores com escopo, filtro e instante, e leituras indisponíveis declaradas. |
| 0.2 Inventário | **Concluída** | [LEV-02 e LEV-03](testes/levantamento.md). Duas passagens idênticas, saldo de 656 explicado, Penumbra 2D, dependências e mudanças locais registradas. |
| 0.3 Baseline | **Concluída** | [Matriz, contagem por dono e critérios](equivalencia.md), com [109 amostras](testes/amostras.json). Critérios aprovados pelo Vitor em 28/12/2026. |
| 1.1 Ambiente | **Concluída** | [AMB-01 a 04](testes/isolamento.md). Dados em `.dados/`, portas próprias e recusa da original, com as duas abertas ao mesmo tempo. |
| 1.2 Temporários | **Concluída** | [REDE, ISO-03, UI-01 e geradores](testes/isolamento.md). Limite registrado: programas nativos só recebem proxy morto, sem bloqueio de socket. |
| 1.3 Coleta | **Concluída** | [ISO-03](testes/isolamento.md) passa inteira. Resíduos antigos seguem intocados. |
| 2.1 Registro | **Concluída** | [PRO-01, PRO-02, PRO-07 e PRO-08](testes/projetos.md): mesmo ID no painel, no terminal e no MCP, com raiz dupla e homônimos bloqueados. |
| 2.2 Ciclo de projeto | **Concluída** | [PRO-01, PRO-07 e PRO-09](testes/projetos.md): repetição sem duplicar, revisão vencida recusada e arquivado sem novas gerações. |
| 2.3 Arquivos | **Concluída** | [PRO-03 e PRO-04](testes/projetos.md) passam, com dependência quebrada, colisão e saída da raiz recusadas. |
| 2.4 Migração lógica | **Concluída**, em réplica sintética | [PRO-05 e PRO-06](testes/projetos.md) passam. Nenhum dado real foi migrado. |
| 3.1 Índice | **Concluída** | [CAT-01](testes/catalogo.md). Variantes, fontes e auxiliares reunidos por peça, IDs iguais após reconstruir. |
| 3.2 Atualização | **Concluída** | [CAT-03](testes/catalogo.md). Queda em qualquer ponto mantém revisão válida, acervo fora do ar não apaga itens. |
| 3.3 MCP | **Concluída** | [CAT-02, 04, 05 e 06](testes/catalogo.md). 20 mil arquivos, p95 abaixo de 10 ms, nenhuma leitura do acervo nas consultas. |
| 3.4 HTTP | **Concluída** | [CAT-07](testes/catalogo.md): paginação estável, arquivos, donos e auxiliares conferidos com a leitura antiga, que segue ativa. |
| 4.1 Supervisão | **Concluída** | [MOT-01 a 04](testes/motores.md): abre sem Python ou Vite, e fechar ou derrubar o painel não deixa filhos nem afeta outro. |
| 4.2 Motores | **Concluída** | [EXE-01 a 04](testes/motores.md): mesmos formatos e lugares, e uso simultâneo sem sobrescrever. |
| 4.3 Imagens | **Concluída** | [IMG-01 a 03](testes/motores.md): um envio por operação, sem reenvio incerto e sem cobrança real. |
| 4.4 Conectores | **Concluída** | [CON-01 a 05](testes/motores.md), com dublês no lugar do Godot e do Blender. Falta abrir os programas reais. |
| 5.1 Identidade | **Concluída** | [UI-06](testes/interface.md): marca e textos próprios. Nomes técnicos e endereços antigos seguem válidos. |
| 5.2 Navegação | **Concluída** | [UI-07](testes/interface.md): duas janelas, links antigos, rascunho e comando mantêm o projeto certo. |
| 5.3 a 5.7 | **Concluídas de novo** | O Vitor recusou a tela antiga embutida em 28/12 e pediu cada função nativa. A [tabela de paridade](paridade-front.md) fechou sem linha A fazer, e o front antigo saiu. Prova em [PAR-08](testes/paridade-front.md#par-08-rodada-única). |
| 5.3 Biblioteca | **Concluída** | [UI-02](testes/interface.md): amostras do E0 achadas pelos filtros, importar, mover, baixar e prévias. |
| 5.4 a 5.6 | **Concluídas** | [UI-03, UI-04 e UI-05](testes/interface.md). |
| 5.7 Paridade | **Concluída** | [UI-10](testes/interface.md): todas as áreas e painéis em 1280, 768 e 360, zoom de 200%, foco e falhas. O front novo é a única tela, conferida em [PAR-08](testes/paridade-front.md#par-08-rodada-única). |
| 6.1 e 6.2 | **Concluídas** | [TRO-01 e TRO-02](testes/troca.md): 22.564 arquivos conferidos por hash, sem perda. |
| 6.3 Troca | Feita na pasta original | [TRO-02](testes/troca.md). Faltam as janelas antigas do Kanban fecharem e a pasta mudar de nome. |

Os épicos E0 a E5 estão fechados. Nenhum dado real foi migrado.
