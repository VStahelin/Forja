"""Cria as pastas de scripts e o registro no project.json das peças de uma receita de ato. Não toca em peça já registrada.
Uso: python mr_lib/novo_ato.py ato_obra '{"prop_x_01": ["SM_Prop_X_01", 512, 2, false]}'  (saída, textura, uv_scale, animada)"""
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
receita, pecas = sys.argv[1], json.loads(sys.argv[2])
base = RAIZ / 'scripts' / 'prop_carroca_forte_01'
reg = RAIZ / 'project.json'
dados = json.loads(reg.read_text(encoding='utf-8'))
for nome, (saida, lado, escala, anima) in pecas.items():
    pasta = RAIZ / 'scripts' / nome
    pasta.mkdir(exist_ok=True)
    (RAIZ / 'assets' / nome).mkdir(exist_ok=True)
    for f in base.glob('*.py'):
        if f.name == 'generate_animation.py' and not anima:
            continue
        t = f.read_text(encoding='utf-8').replace('ato_cancela', receita)
        t = re.sub(r'max_size=\d+', 'max_size=%d' % lado, t)
        t = re.sub(r'uv_scale=\d+', 'uv_scale=%d' % escala, t)
        (pasta / f.name).write_text(t, encoding='utf-8')
    (pasta / 'exports.json').write_text(json.dumps({'targets': [{'id': 'default', 'format': 'glb', 'output': 'engine/%s.glb' % saida, 'runtime_role': 'default'}]}), encoding='utf-8')
    dados['assets'].setdefault(nome, {'name': nome, 'model': 'assets/%s/model.bbmodel' % nome, 'scripts': 'scripts/' + nome,
                                      'variants': {'default': {'path': 'assets/%s/texture.png' % nome}}, 'default_variant': 'default'})
reg.write_text(json.dumps(dados, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(len(pecas), 'peças')
