"""Decupagem da referência "Cidade 1" em camadas de pixel art (512 x 288).

Lê a referência, reduz à grade nativa (1 px de arte = 5,3125 px da imagem), separa
cada componente por polígono com posse exclusiva (cada pixel pertence a uma camada),
quantiza cada camada numa paleta própria (k-means em Lab) e escreve:
  source/vilahub/_dados_<id>.ts   matriz de caracteres + paleta (lidas pelas receitas)
  source/vilahub/UI_Vila_<Nome>.ts       receita da camada
  source/vilahub/UI_Vila_<Nome>_Brilho.ts receita do contorno de destaque (locais clicáveis)

Uso (na pasta 2d do projeto):  python tools/decupar_cidade1.py "<caminho da referência>" [--prova <pasta>]
"""
import sys, os, json
import numpy as np, cv2
from PIL import Image, ImageDraw

W, H = 512, 288
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'source', 'vilahub')
# 62 caracteres legíveis + letras latinas acentuadas: até 254 cores por camada, 1 caractere por pixel.
CHARS = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ' + ''.join(chr(c) for c in range(0xC0, 0x180) if chr(c) not in '×÷')

# Ordem de posse: a primeira camada da lista fica com o pixel em caso de sobreposição.
# (id, nome do arquivo, cores, clicável, polígono em px nativos)
CAMADAS = [
    ('quadro', 'Quadro', 16, True, [(214, 196), (298, 196), (298, 271), (214, 271)]),
    ('casa', 'Casa', 24, True, [(0, 74), (16, 74), (16, 61), (36, 61), (36, 74), (80, 69), (86, 74), (119, 136),
                               (109, 141), (109, 186), (105, 192), (105, 207), (121, 208), (121, 234), (84, 240),
                               (84, 268), (58, 281), (34, 281), (32, 264), (0, 264)]),
    ('taverna', 'Taverna', 24, True, [(381, 150), (387, 133), (425, 71), (470, 79), (483, 63), (501, 61), (512, 68),
                                     (512, 288), (440, 288), (404, 263), (368, 257), (373, 230), (380, 200)]),
    ('ferreiro', 'Ferreiro', 24, True, [(102, 108), (137, 98), (137, 84), (159, 84), (159, 103), (193, 129),
                                       (191, 150), (212, 158), (212, 186), (197, 204), (150, 207), (130, 197),
                                       (104, 197)]),
    ('salao', 'Salao', 20, True, [(311, 84), (340, 77), (352, 85), (366, 81), (384, 91), (393, 104), (397, 170),
                                 (381, 179), (347, 187), (330, 193), (299, 191), (296, 171), (311, 160)]),
    ('portao', 'Portao', 24, True, [(184, 26), (232, 26), (232, 54), (280, 54), (280, 26), (322, 26), (322, 84),
                                   (300, 96), (296, 152), (276, 153), (236, 153), (214, 151), (214, 92), (184, 90)]),
    ('rua', 'Rua', 24, False, [(52, 288), (150, 214), (236, 151), (298, 151), (332, 190), (382, 252), (432, 288)]),
    ('fundo', 'Fundo', 32, False, None),  # o resto: céu, muralha, casas ao fundo, lanternas, chão
]


def mascara(poly):
    img = Image.new('L', (W, H), 0)
    ImageDraw.Draw(img).polygon(poly, fill=255)
    return np.asarray(img) > 0


def quantiza(lab_px, k, teto):
    """k-means em Lab e depois reforço das cores raras: os pixels que ficaram longe da paleta
    (brasa, lanternas, metal, ameias claras) ganham entradas próprias até o teto da camada."""
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 60, 0.2)
    px = lab_px.astype(np.float32)
    _, rot, cen = cv2.kmeans(px, min(k, len(px)), None, crit, 6, cv2.KMEANS_PP_CENTERS)
    for _ in range(16):
        d = np.linalg.norm(px - cen[rot.ravel()], axis=1)
        longe = px[d > 3.0]
        if len(cen) >= teto or len(longe) < 4:
            break
        extra = min(16, teto - len(cen), len(longe))
        _, _, novos = cv2.kmeans(longe, extra, None, crit, 4, cv2.KMEANS_PP_CENTERS)
        cen = np.vstack([cen, novos])
        rot = np.concatenate([((px[i:i + 4096, None, :] - cen[None, :, :]) ** 2).sum(axis=2).argmin(axis=1)
                              for i in range(0, len(px), 4096)])
    rot = np.asarray(rot).ravel()
    return rot, cen


def main():
    ref = sys.argv[1]
    prova = sys.argv[sys.argv.index('--prova') + 1] if '--prova' in sys.argv else None
    rgb = np.asarray(Image.open(ref).convert('RGB').resize((W, H), Image.BOX))
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)
    livre = np.ones((H, W), bool)
    montagem = np.zeros((H, W, 3), np.uint8)
    resumo = []
    for cid, nome, k, clic, poly in CAMADAS:
        m = (mascara(poly) if poly else np.ones((H, W), bool)) & livre
        livre &= ~m
        idx = np.flatnonzero(m.ravel())
        rot, cen = quantiza(lab[idx], 4 * k, len(CHARS))
        cen_rgb = cv2.cvtColor(np.clip(cen, 0, 255).astype(np.uint8).reshape(-1, 1, 3), cv2.COLOR_LAB2RGB).reshape(-1, 3)
        # ordena a paleta da sombra para o brilho
        ordem = np.argsort(cen[:, 0]); remap = np.empty_like(ordem); remap[ordem] = np.arange(len(ordem))
        cen_rgb = cen_rgb[ordem]; rot = remap[rot]
        grade = np.full(H * W, -1, np.int32); grade[idx] = rot; grade = grade.reshape(H, W)
        montagem.reshape(-1, 3)[idx] = cen_rgb[rot]
        ys, xs = np.nonzero(m)
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        linhas = [''.join('.' if v < 0 else CHARS[v] for v in grade[y, x0:x1 + 1]) for y in range(y0, y1 + 1)]
        paleta = {CHARS[i]: '#%02x%02x%02x' % tuple(c) for i, c in enumerate(cen_rgb)}
        with open(os.path.join(SRC, '_dados_' + cid + '.ts'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('// Gerado por tools/decupar_cidade1.py a partir da referência "Cidade 1". Edite a matriz ou a paleta à mão\n')
            f.write('// para retocar a camada; rodar o script de novo sobrescreve este arquivo.\n')
            f.write("import type { Camada } from './_vila';\n")
            f.write('export const %s: Camada = {\n' % cid.upper())
            f.write('  id: %s, x: %d, y: %d,\n' % (json.dumps(cid), x0, y0))
            f.write('  paleta: %s,\n' % json.dumps(paleta))
            f.write('  matriz: [\n%s\n  ],\n};\n' % '\n'.join('    %s,' % json.dumps(l) for l in linhas))
        with open(os.path.join(SRC, 'UI_Vila_%s.ts' % nome), 'w', encoding='utf-8', newline='\n') as f:
            f.write("import { camada } from './_vila';\nimport { %s } from './_dados_%s';\nexport default camada(%s);\n" % (cid.upper(), cid, cid.upper()))
        if clic:
            with open(os.path.join(SRC, 'UI_Vila_%s_Brilho.ts' % nome), 'w', encoding='utf-8', newline='\n') as f:
                f.write("import { brilho } from './_vila';\nimport { %s } from './_dados_%s';\nexport default brilho(%s);\n" % (cid.upper(), cid, cid.upper()))
        resumo.append({'id': cid, 'cores': int(len(cen_rgb)), 'caixa': [int(x0), int(y0), int(x1 - x0 + 1), int(y1 - y0 + 1)], 'pixels': int(m.sum())})
    diff = np.abs(montagem.astype(int) - rgb.astype(int))
    print(json.dumps({'camadas': resumo, 'erro_medio_rgb': round(float(diff.mean()), 2), 'p95': float(np.percentile(diff.max(axis=2), 95))}, ensure_ascii=False))
    if prova:
        os.makedirs(prova, exist_ok=True)
        Image.fromarray(rgb).save(os.path.join(prova, 'nativa.png'))
        Image.fromarray(montagem).save(os.path.join(prova, 'quantizada.png'))


if __name__ == '__main__':
    main()
