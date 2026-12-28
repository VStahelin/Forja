// node hub/catalogo/cli.mjs <sincronizar|conferir|estado>. Funciona sem o painel aberto.
import {library} from '../workspace.mjs';
import {createCatalog} from './store.mjs';
const [action]=process.argv.slice(2),catalog=createCatalog({library});
try{
  if(action==='sincronizar'||action==='conferir')console.log(JSON.stringify(await catalog.sync({verify:action==='conferir'}),null,2));
  else if(action==='estado'){const {found,...status}=await catalog.status();console.log(JSON.stringify(status,null,2));}
  else{console.log('Uso: npm run catalogo -- <sincronizar|conferir|estado>. "conferir" relê o conteúdo de todos os arquivos.');process.exitCode=1;}
}catch(e){console.error(e.message);process.exitCode=1;}
