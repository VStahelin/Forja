// Liga o servidor godot-mcp-runtime (MIT), que deixa o Claude rodar o jogo, tirar prints e apertar teclas.
// A versão é fixa. Leia o código da nova antes de trocar.
import { spawn } from 'node:child_process';
import { acharGodot } from './godot.mjs';

const filho = spawn('npx', ['-y', 'godot-mcp-runtime@4.0.1'], {
  stdio: 'inherit', shell: process.platform === 'win32', env: { ...process.env, GODOT_PATH: acharGodot() },
});
filho.on('error', (e) => { console.error(e.message); process.exit(1); });
filho.on('exit', (c) => process.exit(c ?? 1));
