# Qual acervo o navegador mostra?

[Mapa](README.md) · [Inventário por pasta](levantamento.md) · [Migração lógica](projetos.md)

**Plano atual:** o código entra na pasta original por pull, sem copiar o acervo. Ver [troca](troca.md). O procedimento de cópia abaixo fica como histórico.

## Fonte de referência e limite da observação

Os números desta página são da primeira observação. A medição repetível mais recente está em [LEV](testes/levantamento.md).

Usar como referência funcional a instalação `C:\Users\Dicks\projects\forja de assets`. A porta padrão 8780 não apareceu em escuta no ambiente consultado. Não foi possível atestar a sessão visual, porta alternativa, preferências do navegador ou ambiente de um servidor já aberto. Não se iniciou nem reiniciou serviço. As contagens abaixo reproduzem em memória o código original de listagem e filtros, sem simular geração nem chamar endpoints de escrita. Leituras sucessivas em 28/12/2026, sem instantâneo atômico, com outros agentes trabalhando.

1. Na instalação original, [package.json](../../package.json) resolve `npm start` em `node hub/server.mjs`. [Servidor](../../hub/server.mjs) chama [startEngines](../../hub/engines.mjs), usa `FORGE_PORT ?? 8780` em 127.0.0.1 e serve `/` de hub/ui/index.html (`hub/ui/index.html`, retirado), que carrega `/app.js`. Os links apontam aos equivalentes no repositório. O caminho do módulo [workspace](../../hub/workspace.mjs), não o nome da janela, determina a raiz padrão. Nesta leitura não havia override ASSET_LIBRARY_ROOT nem pasta Assets Library no original.
2. refresh (`hub/ui/app.js`, retirado) espera `GET /api/library` e `GET /api/workbench`. O primeiro chama [getCategories e listLibrary](../../hub/library.mjs). O segundo combina motores e IDs. A Biblioteca usa entries do primeiro. `/api/version` não verifica o conteúdo das pastas. `/media/` acessa arquivo individual e `/api/metadata` complementa a prévia.
3. Reproduzir em leitura importando apenas `hub/library.mjs` por URL absoluta de cada instalação e contando `await listLibrary()` por project. Não importar o servidor. O percurso ignora itens com ponto inicial e links no walk. Percorre comuns e apenas `generated/projects/<id>/{2d,3d,audio}/assets`. Pastas dos geradores fora dessa raiz, scripts, partituras-fonte, perfis e histórico oculto não entram por esse caminho.
4. Aplicar `primaryAsset` e `modelFormats` da versão local de app.js, sem categoria salva, origem, pacote ou busca. “Gerados” exige project. Em “Todos”, .bak e JSON gerado ficam de fora, imagens de certas categorias omitem preview/sample, áudio exige suporte e modelos usam extensões permitidas. “Mostrar arquivos auxiliares” amplia o conjunto. Modelos sem busca ainda aplica `compatibleModel` e unicidade pelo caminho preferido com `folder`. Animações e FX têm apresentação própria. A grade renderiza por lotes, contar o resultado filtrado e não os nós montados.

| Recorte | Original API | Original principais | Worktree API | Worktree principais |
| --- | ---: | ---: | ---: | ---: |
| Comuns | 10.367 | 7.762 | 10.365 | 7.760 |
| medieval-runner | 3.172 | 2.485 | 2.563 | 2.482 |
| penumbra | 176 | 144 | 144 | 144 |
| forge-assets | 6 | 5 | 5 | 5 |
| cleaners | 570 | 550 | 570 | 550 |
| dark-fantasy | 4 | 4 | 4 | 4 |
| wallbox | 5 | 5 | 5 | 5 |
| **Todos** | **14.300** | **10.955** | **13.656** | **10.950** |

Em Modelos, 1.953 candidatos viram 1.582 resultados no original e 1.951 viram 1.580 na cópia. Não somar contadores de apresentações especializadas para reconstruir “Todos”. O painel ajuda a definir paridade de uso. Arquivos que ele não mostra podem ser indispensáveis.

## Por que 656, 666, 644 e 5 são compatíveis

- **Primeira contagem física por subpasta** de 18.156 contra 17.500. Saldo de 654 em generated e 2 em Outros. O conjunto de ignorados observado explica numericamente 656 com 639 .bak, 12 .pyc, 3 .lock e 2 PNG. O histórico .forja-audio.jsonl na raiz não entra nessa contagem. Esta atribuição é uma reconciliação posterior, sem hashes congelados no primeiro instante.
- **Nova comparação por caminho relativo e SHA-256**, incluindo raiz, sem .git, node_modules nem links. Uma passagem encontrou 665 exclusivos do original e a seguinte 666 (18.166 contra 17.500), nenhum exclusivo do worktree. Além dos 656 e do histórico, a segunda encontrou oito arquivos do espantalho (GLB, BBModel, PNG, quatro .py e exports.json) e `medieval-runner/perfil/lotes/2026-12-28-hamsters.md`. O GLB aparece entre leituras. Não inferir autor, conclusão do job ou exclusão pela comparação.
- **Na listagem**, 644 de diferença são 639 .bak mais cinco principais. Os cinco correspondem aos dois PNG em `Outros/quadro-medieval-runner` (hamsters-variacoes-20261228 e portal-maldito-2026-12-26) e ao modelo, textura e GLB do espantalho. Os 22 restantes na comparação de 666 são 12 bytecodes, três travas, histórico, quatro scripts Python, JSON de exportação e documento do lote. Dos 639 backups, só 43 têm hash igual ao caminho sem .bak. Preservar os demais até avaliar recuperação.
- **Nos 17.500 caminhos compartilhados**, 16.605 coincidiram byte a byte. Dos 895 diferentes, 890 coincidiram ao substituir CRLF por LF em memória. Os cinco restantes estão em medieval-runner, em `3d/mr_lib/{corvalto_pinta.mjs,hamsters2.py,hamsters2_anima.py}`, `3d/project.json` e `perfil/estados.md`. Exigem comparação semântica e base comum. Não regravar arquivos para normalizar.
- Na passagem de 18.165 arquivos, 13.964 hashes distintos e 2.230 grupos repetidos envolvendo 6.431 caminhos. Na seguinte, 13.965 hashes em 18.166 arquivos. Entre os exclusivos do original, 26 tinham conteúdo também presente sob outro caminho no worktree. Em cleaners, `2d/assets/env/env_floor_stone_slab_01.png` coincide com `3d/references/env_floor_stone_slab_01.png`. São papéis distintos. Igualdade de hash não autoriza deduplicação física.

## Cópias aninhadas e paralelas

Inspeção de diretórios e hashes do original, excluídos .git e node_modules. Dois worktrees registrados no Git consultado, main e 1328 no mesmo commit. Não se encontrou outra raiz completa com o mesmo nome dentro do original. Isso não exclui cópias renomeadas ou fora das raízes inspecionadas.

| Local fora do catálogo central | Comparação |
| --- | --- |
| `.runtime/correcao-exportador-22-12/forja-original` e `forja-corrigida` | 332 arquivos em cada, 331 coincidentes, diferença em `Tools/gltf_export.py`. São árvores do gerador. Revisar a alteração antes de decidir destino. |
| `.runtime/hub-test-*` | Cinco bibliotecas de teste aninhadas. [Evidência e isolamento](isolamento.md). |
| `forja-2d/projects` | cleaners 224/224 e dark-fantasy 4/4 iguais às respectivas pastas centrais. penumbra tem 57 arquivos, 25 em assets, sem árvore 2D central equivalente. Exemplo `assets/dirt/decal_abyss_rune_01.png`. |
| `forja-3d/projects` | cleaners tem 1.132 contra 923 centrais iguais, mais 188 backups, 20 bytecodes e uma trava. dark-fantasy tem 14 contra 11 iguais, mais dois backups e uma trava. |

## Escolha operacional futura

| Opção | Benefício | Custo e condição |
| --- | --- | --- |
| **Pasta irmã externa limpa, recomendada** | Agentes continuam no original. Permite ensaiar falhas e volta antes da troca. | Exige espaço, controle de divergências e sincronização final. Manter uma única instalação gravando dados oficiais. |
| Pausa desde o inventário | Reduz concorrência e permite fotografia estável. | Interrompe todos durante levantamento, cópia e validação. Reservar para falta de espaço, impossibilidade de rastrear alterações ou bloqueios incontornáveis, com janela combinada. |

### Procedimento proposto, sem execução nesta fase

1. **Inventário em uso.** Mapear agentes, processos, jobs, portas, viewers, MCPs, scripts agendados, pastas de jogo, raízes efetivas e responsáveis. Registrar commit e alterações locais separadamente de manifesto físico com hash, tamanho, hora e referência. Ler stat antes e depois de cada hash, repetir instáveis e anotar desaparecimentos. Não presumir que mesmo HEAD ou clone cobre acervo, ignorados ou estado do usuário.
2. **Ambiente irmão**, por exemplo `C:\Users\Dicks\projects\a-forja-next`. Checar caminhos físicos sem sobreposição, sem junctions ou hardlinks para dados vivos. Selecionar código revisado, lockfiles, guias e licenças por lista permitida. Não copiar recursivamente a raiz nem incluir acervo automaticamente no checkout. Reinstalar dependências separadamente. Dados de ensaio em raiz externa exclusiva com identidade de réplica, nunca em subpasta do acervo ativo. Rejeitar descoberta recursiva de outro workspace, manifesto de teste ou temp.
3. **Isolar** perfil de navegador, home, variáveis, instrumentos, caches e logs como no [guia de isolamento](isolamento.md). Hub em porta livre distinta, Vite e 3D dinâmicos verificados pelo PID. MCP experimental com nome e caminho absoluto próprios em configuração separada, somente leitura no piloto. Nunca sobrescrever registro ativo. Bloquear escrita nos jogos, rede paga e uso de chave real. Quadros sintéticos. Manter esta configuração fora do perfil em produção.
4. **Copiar seletivamente após autorização futura.** Começar por fixtures, depois lotes com fontes, saídas, perfis, metadados, referências e licenças relacionados. Verificar hashes e manter backups históricos em armazenamento protegido fora da descoberta. Não transportar locks, caches ou estágios ativos como produtos. Registrar diferenças intencionais, inclusive auxiliares omitidos. Manter dados de destino em leitura para usuários até a troca.
5. **Sincronizar por três vias** com base B do último lote, original O e destino D. Se D=B e O mudou, transferir a versão estável e verificar. Se O=D, marcar convergência. Se apenas D mudou, preservar e revisar. Se ambos mudaram de modo distinto, conservar as versões e bloquear o item e seus dependentes. Exclusão ou renomeio vira pendência explícita. Nunca espelhar com remoção. Repetir deltas e validar o conjunto consistente de manifesto, script e produto. Atualizações de código seguem revisão Git separada.
6. **Conferir nos navegadores** quando disponíveis, mesma revisão e filtros limpos. Comparar saúde, raízes, entradas por dono, Todos, Gerados, auxiliares, Modelos, buscas pelos cinco itens e casos invisíveis. Abrir amostras de cada aba, downloads e referências. Confrontar com relatório de hashes e explicar cada exceção. Não usar totais desta página como constantes. Sem diferença inexplicada ou conflito aberto para liberar.
7. **Janela mínima combinada.** Só após ensaio, parar admissão de escritas nos vários clientes, drenar jobs e confirmar ausência de escritores, inclusive CLI direta. Manter consultas possíveis. Fazer último delta, instantâneo verificável e teste rápido. Se exceder o prazo acordado ou aparecer novo escritor, abortar troca e reabrir original. Caso contrário mudar em conjunto launcher, raiz, atalhos e MCP dos agentes, reiniciar apenas clientes necessários, confirmar destino com leitura e liberar um único escritor oficial. Original preservado em leitura.
8. **Retorno.** Em perda de peça, raiz incorreta ou falha de fluxo essencial, suspender escritas novas, guardar diário e instantâneo do destino, conciliar delta reverso desde a troca com a mesma regra de três vias. Impedir reabertura para escrita se houver conflito não resolvido. Restaurar configurações e MCP anteriores, testar painel, arquivos e jobs simulados, então liberar original. Nunca resolver divergência de dados com reset Git.
