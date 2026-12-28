import { once } from 'node:events';
import { executar } from './projetos/servico.mjs';
import { launch, projects, projectPath } from './workspace.mjs';

const [engine, operation, ...rest] = process.argv.slice(2);
if (!['2d', '3d', 'audio'].includes(engine) || !operation || (operation === '--help' && engine !== 'audio')) {
  console.log('2D: npm run forge -- 2d <new-project|new-asset|new-sandbox|list|check|export|inspect|capture> ...');
  console.log('3D: npm run forge -- 3d <init|model|uv|texture|animation|export|status|view|...> <projeto> [opções]');
  console.log('3D avançado: npm run forge -- 3d raw <argumentos do CLI, incluindo caminhos absolutos>');
  console.log('Áudio: npm run forge -- audio <novo|tocar|lista|instrumentos|conferir|editar|falar|registrar|bench|testar> ...');
} else {
  try {
    let args = [operation, ...rest];
    if (engine === '3d') {
      const [id, ...flags] = rest;
      if (operation === 'raw') args = rest;
      else if (!id && operation === 'view') args = ['view', '--all', '--projects-root', projects];
      else if (!id && operation === 'doctor') args = ['doctor'];
      else {
        const target = projectPath(id || '', '3d');
        if (operation === 'init') args = ['project', 'init', target, '--project-id', id, ...flags];
        else if (operation === 'new-asset') args = ['asset', 'init', target, '--animation', ...flags];
        else args = [operation, target, ...flags];
      }
    }
    process.exitCode = await executar(engine, args, async () => {
      const [code] = await once(launch(engine, args, { stdio: 'inherit' }), 'exit');
      return code ?? 1;
    });
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
