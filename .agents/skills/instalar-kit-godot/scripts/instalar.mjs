#!/usr/bin/env node
// Copia o kit Godot (kits/godot) para um projeto. Só cria o que não existe, nunca sobrescreve.
import { cpSync, constants, copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, renameSync, rmSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { acharGodot, acharProjeto, versaoDoGodot, versaoDoProjeto } from '../../../../kits/godot/qa/godot.mjs';
import { gameRoot } from '../../../../hub/kanban.mjs';

const kit = resolve(dirname(fileURLToPath(import.meta.url)), '../../../../kits/godot');
const todas = readdirSync(join(kit, 'skills'));
const uso = `Uso: npm run kit-godot -- <pasta do projeto> [--skills a,b] [--simular]
  --skills a,b   só estas skills. Existem: ${todas.join(', ')}
  --simular      mostra o que faria, sem copiar nada`;
const sair = (m, c = 2) => { console.error(m); process.exit(c); };

const args = process.argv.slice(2), livres = [];
let skills = todas, simular = false;
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--simular') simular = true;
  else if (args[i] === '--skills') skills = (args[++i] ?? '').split(',').filter(Boolean);
  else if (args[i].startsWith('--')) sair(`Opção inválida: ${args[i]}\n${uso}`);
  else livres.push(args[i]);
}
if (livres.length !== 1 || !skills.length) sair(uso);
const estranha = skills.find((s) => !todas.includes(s));
if (estranha) sair(`Skill desconhecida: ${estranha}\n${uso}`);

const raiz = resolve(livres[0]);
let projeto;
try {
  await gameRoot(raiz); // recusa a própria Forja, a original e, em teste, qualquer pasta fora da sessão
  projeto = acharProjeto(raiz);
  const quer = versaoDoProjeto(projeto), exe = acharGodot(quer), tem = versaoDoGodot(exe);
  console.log(`Projeto: ${projeto}\nGodot:   ${tem ?? 'não respondeu'} (projeto pede ${quer ?? 'não informado'})`);
  if (!tem?.startsWith('4.')) sair('O kit precisa do Godot 4.');
  if (quer && quer !== tem) sair(`Versões diferentes. Defina GODOT_PATH com o Godot ${quer} e rode de novo. Nada foi copiado.`);
} catch (e) { sair(e.message); }

const linha = (estado, nome) => console.log(`${estado.padEnd(9)} ${nome}`);
const criar = simular ? 'criaria' : 'criado';
for (const s of skills) {
  const destino = join(raiz, '.claude/skills', s);
  if (existsSync(destino)) { linha('mantido', `.claude/skills/${s}`); continue; }
  if (!simular) {
    // Copia ao lado e troca: uma queda no meio não deixa skill pela metade com cara de pronta.
    const provisorio = join(raiz, '.claude/skills', `.${s}.tmp`);
    rmSync(provisorio, { recursive: true, force: true });
    cpSync(join(kit, 'skills', s), provisorio, { recursive: true });
    renameSync(provisorio, destino);
  }
  linha(criar, `.claude/skills/${s}`);
}
let diferente = false;
const arquivos = [...readdirSync(join(kit, 'qa')).map((f) => [join(kit, 'qa', f), `tools/qa/${f}`]), [join(kit, 'mcp.json'), '.mcp.json']];
for (const [de, para] of arquivos) {
  const destino = join(raiz, para);
  if (existsSync(destino)) {
    const igual = readFileSync(de, 'utf8') === readFileSync(destino, 'utf8');
    linha('mantido', para + (igual ? '' : ' (diferente do kit)'));
    if (!igual && para === '.mcp.json') console.log(`          Junte à mão, se quiser o servidor godot:\n${readFileSync(de, 'utf8')}`);
    else if (!igual) diferente = true;
    continue;
  }
  if (!simular) { mkdirSync(dirname(destino), { recursive: true }); copyFileSync(de, destino, constants.COPYFILE_EXCL); }
  linha(criar, para);
}
if (simular) process.exit(0);
if (diferente) console.log('Atenção: tools/qa já tinha arquivos próprios. Confira se funcionam junto com os novos.');
if (skills.includes('limboai') && !existsSync(join(projeto, 'addons/limboai'))) console.log('Aviso: a skill limboai só serve depois de instalar o addon LimboAI no projeto.');
console.log('\nVerificador:');
process.exit(spawnSync(process.execPath, [join(raiz, 'tools/qa/verificar.mjs')], { stdio: 'inherit' }).status ?? 1);
