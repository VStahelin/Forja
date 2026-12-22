// Acha o projeto e o executável do Godot 4. Ordem: variável GODOT_PATH, instalação do winget, PATH.
import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { join, delimiter } from 'node:path';

const nomes = (dir) => { try { return readdirSync(dir); } catch { return []; } };
const peso = (v) => v.split('.').map(Number).reduce((s, n) => s * 1000 + n, 0);

// O projeto pode estar na raiz do repositório ou na subpasta godot/.
export function acharProjeto(raiz) {
  for (const p of [join(raiz, 'godot'), raiz]) if (existsSync(join(p, 'project.godot'))) return p;
  throw new Error(`Não achei project.godot em ${raiz} nem em ${join(raiz, 'godot')}`);
}

// "4.7", lido de config/features. Devolve null se o arquivo não disser.
export function versaoDoProjeto(projeto) {
  const f = /^config\/features=.*$/m.exec(readFileSync(join(projeto, 'project.godot'), 'utf8'))?.[0];
  return /"(\d+\.\d+)"/.exec(f ?? '')?.[1] ?? null;
}

// "4.7", perguntado ao executável.
export function versaoDoGodot(exe) {
  const r = spawnSync(exe, ['--version'], { encoding: 'utf8', timeout: 20000 });
  return /^(\d+\.\d+)/m.exec(r.stdout ?? '')?.[1] ?? null;
}

// Com `versao`, prefere essa. Sem ela, ou se não houver, usa a mais nova que achar.
export function acharGodot(versao = null) {
  const fixo = process.env.GODOT_PATH;
  if (fixo) { if (existsSync(fixo) && statSync(fixo).isFile()) return fixo; throw new Error(`GODOT_PATH aponta para um arquivo que não existe: ${fixo}`); }
  const pacotes = process.env.LOCALAPPDATA && join(process.env.LOCALAPPDATA, 'Microsoft/WinGet/Packages');
  const achados = [];
  if (pacotes) for (const p of nomes(pacotes).filter((n) => n.startsWith('GodotEngine.GodotEngine')))
    for (const dir of [join(pacotes, p), ...nomes(join(pacotes, p)).map((n) => join(pacotes, p, n))])
      for (const n of nomes(dir)) {
        const v = /^Godot_v(4(?:\.\d+)+)-.*win64(_console)?\.exe$/i.exec(n);
        if (v) achados.push({ exe: join(dir, n), v: v[1], console: Boolean(v[2]) });
      }
  // A versão _console mostra o log no terminal.
  const certa = (a) => Number(Boolean(versao) && (a.v === versao || a.v.startsWith(versao + '.')));
  achados.sort((a, b) => certa(b) - certa(a) || peso(b.v.split('.').concat('0', '0').slice(0, 3).join('.')) - peso(a.v.split('.').concat('0', '0').slice(0, 3).join('.')) || b.console - a.console);
  if (achados.length) return achados[0].exe;
  const exe = process.platform === 'win32' ? ['godot.exe', 'godot_console.exe'] : ['godot', 'godot4'];
  for (const d of (process.env.PATH ?? '').split(delimiter)) for (const n of exe) if (d && existsSync(join(d, n))) return join(d, n);
  throw new Error('Não achei o Godot 4. Defina GODOT_PATH com o caminho completo do executável.');
}
