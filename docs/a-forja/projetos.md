# Projetos, arquivos e reversão | Proposta

[Arquitetura](README.md) · [Contrato de leitura](catalogo.md)

## Um identificador em todo o produto

Conservar o ID de pasta de [workspace.mjs](../../hub/workspace.mjs) como `projectId` imutável e único na biblioteca. Aplicar `^[a-z0-9][a-z0-9_-]{0,79}$` e recusar nomes reservados do sistema, colisões por caixa ou normalização e aliases ambíguos. Nome visível é editável. Vincular uma pasta de jogo não muda o ID. A sessão abre uma biblioteca de cada vez, com `libraryId` persistido. Se duas cópias declararem o mesmo ID, bloquear uso simultâneo até decidir qual é réplica e qual é independente.

```text
<raiz escolhida>/                         hoje Assets Libary/
  .forja/library.json                     schema e libraryId
  Textures/ Models/ Sounds/ FX/ …          comuns, inclusive categorias descobertas
  .forja/common/                          identidades de pacotes e licenças
  generated/projects/<projectId>/
    projeto.json                          registro da Forja
    catalogo/                             fichas por assetId, inclusive vínculos
    perfil/                               perfil.md e regras.json
    imports/<categoria>/<pacote>/         material privado e licença
    2d/source/   2d/assets/ia/            receitas, PNG e metadados de IA
    3d/project.json   3d/scripts/   3d/assets/
    audio/source/   audio/assets/
<Forja>/.dados/                            próprio desta instalação, fora do Git
  kanban/                                 quadros e vínculos atuais
  google-ai-studio.env                    segredo fora da biblioteca
  catalogos/<libraryId>/                  índice reconstruível e estado de sincronização
  operacoes/<libraryId>/                  diário durável de migração e comandos
```

```json
{"schema":1,"projectId":"penumbra","name":"Penumbra","revision":7,"state":"active","engines":["3d"],"aliases":[]}
```

`projeto.json` governa identidade e intenção. `3d/project.json` continua governando o modelo. Comparar os IDs e conferir marcadores reais antes de declarar motor pronto. Divergência bloqueia escrita no motor e apresenta reparo. Diretório sem registro aparece como legado. Quadro sem pasta aparece como “Só planejamento”, sem criar diretório durante leitura. Como o Kanban atual usa apenas ID, registrar externamente a associação única entre quadro e biblioteca, impedir adoção automática por outra biblioteca homônima. Nunca importar dados privados do quadro para o catálogo.

| Ação futura | Pré-condição e efeito |
| --- | --- |
| Listar, abrir ou criar | `GET /api/v1/projects` paginado mostra nome, ID, estado e capacidades. `POST` recebe ID, nome e operationId. Reservar ID sob trava, criar registro mínimo sem ativar motores. Repetição idêntica devolve mesmo resultado. |
| Editar, ativar ou arquivar | `PATCH /api/v1/projects/{id}` exige revisão. Alterar nome não move arquivos. Ativar motor com inicializador existente após prévia de colisões. Arquivar retira dos seletores padrão, preserva leituras e impede jobs novos. Restaurar revalida vínculos. Sem exclusão implícita. |
| Vincular jogo | Validar destino local e mostrar localização na máquina. Reutilizar vínculo externo do quadro quando compatível e autorizado. Nunca sincronizar automaticamente para a engine. |
| Importar | Mostrar projeto ou Comum antes do envio, listar conflitos e preservar estrutura do pacote. Comum requer ação explícita de gestão. Material privado entra em imports. Bloquear sobrescrita e caminhos externos. |
| Reutilizar | Referência ao ID comum e versão com licença. Para editar, copiar explicitamente ao projeto com novo ID e origem. Antes de mover um comum, listar consumidores, validar dependências e impedir referências quebradas. |

Cada comando leva biblioteca, projeto ou destino comum explícito, revisão do recurso e ID de operação. Revalidar escopo no servidor e no momento de publicar. A revisão do quadro continua independente. CLI recebe projeto pelo argumento existente. MCP nunca infere do navegador. Em listas mistas, rotular cada dono e abrir outro projeto só por ação explícita. Fontes, previews, saídas e exportações são papéis de uma peça, não projetos novos.

## Migração incremental ensaiada primeiro em cópia

1. **Descobrir em leitura.** Registrar raiz efetiva e motivo (`ASSET_LIBRARY_ROOT`, depois `Assets Library`, depois `Assets Libary`). Se ambas existirem, exigir escolha antes de gravar. Comparar original, worktree, `forja-2d/projects` e `forja-3d/projects`. Exportar plano local com origem, destino relativo, tamanho, SHA-256, dono, dependências, estado Git e conflito. Não tomar Git como backup de ignorados. Ignorar links e reportar. Não executar `adopt` em lote.
2. **Ensaiar.** Guardar instantâneo recuperável fora de temp, testar restauração em cópia. Agrupar idênticos só no relatório. Mesmo caminho com hash distinto, referências absolutas, arquivo sem dono, IDs divergentes e licença incerta ficam pendentes. Nenhuma resolução por data. Provar que simular duas vezes não escreve nos dados e produz o mesmo plano.
3. **Registrar no lugar.** Pilotar em réplica de `wallbox`, depois `penumbra` e `medieval-runner`. Sob trava, checar hashes de entrada novamente, escrever metadados aditivos, atualizar diário por item e comparar leitura antiga e nova. Compatibilidade lê registro primeiro, depois layout legado quando ausente. Escrita em um destino apenas. Não renomear `Libary` nem mover quadros.
4. **Centralizar exceções.** Para material externo aprovado, copiar para estágio no volume alvo, verificar hashes, vínculos de scripts, URIs de glTF, ficha de áudio e licença. Publicar por rename sem substituir. Preservar original. Retomar por operação e hash após interrupção. Impedir edição concorrente durante a troca. Adaptadores traduzem caminhos antigos por tabela de aliases relativa e acíclica.
5. **Virar por capacidade.** Habilitar leitura nova por biblioteca e motor, comparar contagem por papel, abertura por ID, download byte a byte e saídas de fixtures pelos comandos antigos. Exigir zero diferença sem explicação e ensaio de volta. Levar extras do disco e instalações parciais em conta.
6. **Voltar.** Suspender novas escritas, preservar mudanças posteriores em instantâneo separado, desativar leitura nova e reativar mapeamento anterior. Reverter apenas itens do diário cujo hash ainda seja o publicado. Se mudou, conciliar manualmente antes de prosseguir. Reconstruir índice e repetir verificações de abertura, contagem e integridade. Manter cópias e relatório. Remoção de legados fica fora desta entrega.
