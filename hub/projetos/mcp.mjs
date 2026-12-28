// Ferramentas de projeto do MCP. projeto_listar, do índice, continua sendo a busca rápida.
import {z} from 'zod';
import {abrir,alterar,ativar,criar} from './servico.mjs';
const projeto=z.string().regex(/^[a-z0-9][a-z0-9_-]{0,79}$/).describe('ID do projeto');
const revision=z.number().int().nonnegative().describe('Revisão lida em projeto_abrir. Se mudou, a escrita é recusada');
const operationId=z.string().regex(/^[\w-]{1,100}$/).optional().describe('Repetir o mesmo valor devolve o mesmo resultado');
export const comandosDeProjeto={
  projeto_abrir:{descricao:'Ler o registro de um projeto: nome, revisão, estado, motores ativos e vínculo com o jogo.',entrada:{projeto},leitura:true,
    executar:({projeto})=>abrir(projeto)},
  projeto_criar:{descricao:'Cadastrar um projeto na Forja, sem ativar motores.',entrada:{projeto,nome:z.string().trim().min(1).max(120).optional(),operationId},leitura:false,
    executar:({projeto,nome,operationId})=>criar({projectId:projeto,...(nome&&{name:nome}),...(operationId&&{operationId})})},
  projeto_alterar:{descricao:'Mudar o nome, arquivar (estado archived) ou restaurar (active). Arquivar preserva os arquivos e impede novas gerações.',
    entrada:{projeto,revision,nome:z.string().trim().min(1).max(120).optional(),estado:z.enum(['active','archived']).optional(),operationId},leitura:false,
    executar:({projeto,revision,nome,estado,operationId})=>alterar(projeto,{revision,...(nome&&{name:nome}),...(estado&&{state:estado}),...(operationId&&{operationId})})},
  projeto_ativar:{descricao:'Ativar o gerador 2d, 3d ou audio no projeto. 3D e áudio pedem o ID da primeira peça. Use simular=true para ver antes o que será criado.',
    entrada:{projeto,revision,motor:z.enum(['2d','3d','audio']),peca:z.string().regex(/^[a-z0-9][a-z0-9_-]{0,79}$/).optional(),modo:z.enum(['free','box','mixed']).optional(),simular:z.boolean().optional()},leitura:false,
    executar:({projeto,revision,motor,peca,modo,simular})=>ativar(projeto,{engine:motor,revision,...(peca&&{asset:peca}),...(modo&&{mode:modo}),...(simular!==undefined&&{simulate:simular})})},
};
