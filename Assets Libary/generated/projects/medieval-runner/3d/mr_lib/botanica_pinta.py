"""Pintura das plantas (mr_lib/botanica.py). Uso: python3 botanica_pinta.py <model.bbmodel>

Cada texel recebe a posição dele na folha (s ao longo, t através) e escolhe um tom numa rampa curta de cores,
como pixel art: degradê da base à ponta, nervuras, manchas e borda. Grava a textura e, ao lado, emissao.png
com o que acende (veios da urtiga, base das pétalas e sementes da flor-do-sol).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

RAMPAS = {
    'folha':     ['18261c', '22371f', '305026', '47682c', '66853a', '8fa653'],
    'haste':     ['26301c', '374523', '4d5e2c', '687a3a', '87954c'],
    'petala':    ['7c2c12', 'ab4814', 'd4701a', 'ec9a25', 'f8c23e', 'fde57e'],
    'petalb':    ['6b2010', '963610', 'c25813', 'df7c1a', 'f0a02a', 'f9c550'],
    'miolo':     ['1d100c', '2c1810', '412416', '5a331c'],
    'semente':   ['3a2114', '5b3419', '80501f', 'a87430'],
    'urtiga':    ['1c211c', '2a3524', '3f4b2a', '5a5f30', '7a6a34', '8f6230'],
    'hasteb':    ['2a1512', '43201a', '612e20', '7f4329'],
    'brasa':     ['c23a10', 'e8641a', 'fb9a2c', 'ffd061'],
    'brasb':     ['5e1a10', '8f2c12', 'bd4a18', 'dc7224'],
    'hasteroxa': ['2f3a2a', '465637', '5f7146', '7c8c59', '98a56e'],
    'renda':     ['182a26', '213d33', '2f5541', '457050', '638c62', '8aab7a'],
    'terra':     ['20160f', '30211a', '423024', '574232'],
    'barro':     ['5a2a1c', '7a3a24', '9a4d2e', 'b5643c', 'c98055'],
    'corda':     ['5c4628', '7d6238', 'a0824e', 'bfa26a'],
    'prata':     ['2b3a35', '42564a', '5d7460', '7d9378', 'a3b395'],
    'seca':      ['3d3a20', '57512a', '756a35', '948544', 'b3a35c'],
    'lavanda':   ['3a2a60', '54407f', '725a9f', '937bbf', 'b7a2dc'],
    'dedal':     ['6a1f4e', '8e2f66', 'b44a82', 'd272a0', 'eaa6c4'],
    'noite':     ['1d2f6e', '2b4ea0', '3f7fcc', '6db7ea', 'b9ecfa'],
    'papoula':   ['2a0d10', '7c1518', 'ab2019', 'd1371f', 'ea5a2f'],
    'botao':     ['5c6a2c', '8a8a34', 'bfa53c', 'e6c552'],
    'gema':      ['9a5a14', 'c98420', 'e8ad30', 'f7d054'],
    'violeta':   ['2c1748', '46236e', '643596', '8450b8', 'a474d2'],
    'violetb':   ['4a1a3c', '6e2856', '963c74', 'b95c92', 'd486b2'],
    'violetc':   ['f0c040', '4c2a78', '8f74c4', 'b9a2de', 'd9cbee'],
    'ferrob':    ['16181b', '22262a', '30363b', '444c52', '5f6a70'],
    'cobre':     ['4a2014', '7a3a20', 'a8592f', 'cf8048', 'efb27a'],
    'latao':     ['5a3f1c', '85622b', 'b08a40', 'd8b663'],
    'madeirab':  ['2e1a10', '472a18', '633d22', '80542f', '9a6c3f'],
    'rolha':     ['6b4a2c', '8f683f', 'b08857', 'c9a574'],
    'agua':      ['24465a', '356a80', '5694a6', '8cc2cc'],
    'pocao':     ['1f6b34', '35a04a', '66d35c', 'b4f58a'],
    'vidrob':    ['5d7f86', '83a8ac', 'aecdcc', 'dcefe9'],
    'liqbrasa':  ['8c2410', 'c9441a', 'f07a2a', 'ffb84e'],
    'liqverde':  ['1d5c36', '2f8f48', '5cc15a', 'a8ea7e'],
    'liqnoite':  ['1c3580', '2d5cb8', '4f97e0', '9ad8f8'],
    'liqlavanda':['4a2480', '7340b4', 'a06ed8', 'd0aaf4'],
    'louca':     ['3a5560', '55757c', '86a3a0', 'b9cabb', 'd9dfca'],
    'linho':     ['8a5a44', 'a87458', 'c49676', 'dcb898'],
    'conserva':  ['3f4a22', '5d6b2c', '7f8a3a', 'a39a4c'],
    'papel':     ['b49a6c', 'd0b98a', 'e2d0a4', 'eee0bc'],
    'papelflor': ['b49a6c', 'd0b98a', 'e2d0a4', 'eee0bc'],
    'couro':     ['3a1c14', '56291b', '733a24', '8c4c30'],
    'cera':      ['b89a68', 'd6bd8c', 'ead9b2', 'f7eccf'],
    'chama':     ['ff9a2a', 'ffc24a', 'ffe48a', 'fff6cc'],
    'raizf':     ['1b1a1d', '34353a', '555a60', '7d5238', 'a8693f', '98a2a8'],
    'musgo':     ['1f4a52', '2f6f74', '4d9a94', '7fc7b4', 'b9ecd2'],
    'umbela':    ['7c8a72', 'a9b49a', 'd0d6c0', 'ecebdc', 'fbf8ee'],
    'lua':       ['7fd0e8', 'b2ecf6', 'dcfbff', 'ffffff'],
    'pedra':     ['3b434a', '525c62', '6d777a', '8a9290'],
    'raio':      ['56683f', '74854f', '93a068'],
    'flor':      ['8a7c9c', 'b3a8bd', 'd6cfd8', 'eeeae6', 'fbf8ee'],
}
VEIO_BRASA = np.array([[214, 74, 20], [250, 134, 34], [255, 196, 84]], float)


def rgb(h):
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def hash2(x, y, k):
    h = (x.astype(np.int64) * 374761393 ^ y.astype(np.int64) * 668265263 ^ (int(k) * 2246822519)) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffffffff) / 4294967296


def ruido(x, y, k):
    ix, iy = np.floor(x), np.floor(y)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = (hash2(ix + i, iy + j, k) for i, j in ((0, 0), (1, 0), (0, 1), (1, 1)))
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy


def pinta(mat, s, t, lado, m, dens):
    """s, t: vetores. Devolve cor (n,3) e emissão (n,3)."""
    L, W, k = m['comp'] * dens, m['larg'] * dens, m['seed']
    gs, gt = np.floor(s * L), np.floor(t * W / 2)            # grade de texels da folha
    fino = hash2(gs, gt, k) - .5
    mancha = ruido(s * L / 5, t * W / 7 + 31, k) - .5
    at = np.abs(t)
    ramp = np.array([rgb(c) for c in RAMPAS[mat]], float)
    emis = np.zeros((len(s), 3))
    v = .5 + mancha * .3 + fino * .12
    veio = None
    if mat in ('folha', 'renda', 'urtiga', 'prata', 'seca'):
        passo = {'folha': 7, 'renda': 9}.get(mat, 6)
        diag = (s * passo - at * 1.15) % 1.0                  # nervuras laterais em V
        meio = at < max(.10, 1.0 / max(W, 1))
        v = .20 + .42 * s + mancha * .34 + fino * .13 - .10 * (diag > .72)
        lateral = (diag < .20) & (at > .08) & (at < .86) & (s > .06)
        v = np.where(lateral, v + .20, v)
        v = np.where(at > .84, v - .16, v)
        v = np.where(meio, .78 + fino * .12 - .15 * (1 - s), v)
        v = np.where(lado < 0, v * .72, v)                    # avesso
        if mat == 'urtiga':
            veio = (at < .13) & (s < .80) | lateral & (at < .62) & (s < .7) & (hash2(np.floor(s * passo - at), np.sign(t) * 3, k) > .62)
            veio &= lado >= 0
            v = np.where(lateral, v + .12, v)
    elif mat in ('petala', 'petalb'):
        risca = hash2(np.floor(t * W / 2), np.zeros_like(gs), k) - .5
        v = .10 + .86 * s ** .8 + risca * .30 * (1 - s * .5) + fino * .08 + mancha * .14
        v = np.where(at < .10, v - .14, v)
        v = np.where(lado < 0, v * .74, v)
        emis = np.clip(1 - s * 2.4, 0, 1)[:, None] * np.array([150, 62, 10.]) + np.array([34, 20, 4.])
    elif mat in ('papoula', 'violeta', 'violetb', 'violetc'):       # base escura (ou guia de mel) e riscas até a borda
        risca = hash2(np.floor(t * W / 2), np.zeros_like(gs), k) - .5
        v = .02 + 1.05 * s ** .7 + risca * .16 + fino * .08
        v = np.where(lado < 0, v * .8 + .05, v)
    elif mat in ('dedal', 'noite'):                                 # s > 1 é a garganta
        v = .22 + .62 * np.minimum(s, 1) + (np.floor(t * 12) % 2 - .5) * .12 + fino * .12
        if mat == 'dedal':
            v = np.where(s > 1.02, np.where(hash2(gs, gt, k + 3) > .55, .05, .92), v)
        else:
            v = np.where(s > 1.02, .95, v)
            emis = np.array([rgb(c) for c in RAMPAS[mat]], float)[np.clip((np.clip(v, 0, .999) * 5).astype(int), 0, 4)] * (.25 + .55 * np.minimum(s, 1.3))[:, None]
    elif mat.startswith('liq') or mat == 'conserva':                # vidro: conteúdo até o nível, reflexo em pé
        nivel = {'liqverde': .60, 'liqbrasa': .62, 'conserva': .72}.get(mat, .70)
        volta = t % 1.0
        v = .18 + .50 * s / nivel + fino * .16 + mancha * .2 + .16 * (np.abs(volta - .5) < .2)
        if mat == 'conserva':
            v = .15 + hash2(gs, gt, k) * .85
    elif mat in ('ferrob', 'cobre', 'latao', 'louca', 'linho', 'cera', 'rolha', 'couro', 'vidrob'):
        v = .30 + .30 * s + mancha * .42 + fino * .16
        if mat in ('cobre', 'latao', 'louca', 'ferrob'):            # brilho pintado de um lado da volta
            v = np.where(np.abs(t % 1.0 - .30) < .07, v + .30, v)
        if mat == 'cobre':                                          # polido: manchas mais suaves
            v = v * .55 + (.42 + .22 * s) * .45
            v = np.where(hash2(gs, gt, k + 9) > .97, .10, v)
    elif mat == 'madeirab':
        v = .40 + (hash2(np.floor(t * 11), np.zeros_like(gs), k) - .5) * .5 + (hash2(np.floor(gs / 3), gt, k) - .5) * .3
    elif mat == 'pocao':
        v = .45 + mancha * .9 + fino * .3
        emis = np.array([40, 120, 50.]) * np.clip(v, .2, 1)[:, None]
    elif mat == 'agua':
        v = .45 + mancha * .8
    elif mat in ('papel', 'papelflor'):
        v = .80 + mancha * .25 + fino * .12 - .35 * (at > .93) - .25 * ((s < .03) | (s > .97))
    elif mat == 'chama':
        v = 1 - s * .75
    elif mat == 'lavanda':
        v = .30 + .30 * s + (hash2(np.floor(s * L / 1.5), np.floor(t * 5), k) - .5) * .75
    elif mat == 'barro':                                            # torneado: anéis, base suja e manchas de sal
        v = .34 + .30 * s + (hash2(gs, np.zeros_like(gt), k) - .5) * .20 + mancha * .42 + fino * .08
    elif mat == 'corda':
        v = .5 + (np.floor(s * L + t * 14) % 3 - 1) * .24 + fino * .1
    elif mat in ('haste', 'hasteb'):
        v = .42 + .20 * s + (hash2(np.floor(t * 6), np.zeros_like(gs), k) - .5) * .34 + mancha * .25 + fino * .1
    elif mat == 'hasteroxa':
        v = .40 + .25 * s + (hash2(np.floor(t * 7), np.zeros_like(gs), k) - .5) * .24 + fino * .1
    elif mat == 'flor':
        v = .30 + .62 * s + fino * .22
    elif mat == 'raizf':                                      # ferro escuro, ferrugem em manchas e quina clara
        v = .34 + mancha * 1.0 + fino * .10 + (hash2(np.floor(t * 6), np.zeros_like(gs), k) - .5) * .16
        v = np.where((v < .5) & (hash2(gs, gt, k + 9) > .965), .95, v)
    elif mat == 'musgo':                                      # felpa: mais claro em cima, com pontas soltas
        v = .12 + .66 * s + mancha * .4 + (hash2(gs, gt, k) - .5) * .42
    elif mat == 'umbela':                                     # florzinhas miúdas, com sombra verde entre elas
        v = .22 + .50 * s + mancha * .35 + (hash2(gs, gt, k) - .5) * .55
    elif mat == 'lua':
        v = .55 + mancha * .5 + fino * .3
    elif mat in ('brasa', 'brasb', 'semente', 'pedra', 'botao', 'gema'):
        v = .15 + .80 * s + fino * .25
    idx = np.clip((np.clip(v, 0, .999) * len(ramp)).astype(int), 0, len(ramp) - 1)
    cor = ramp[idx]
    if mat == 'hasteroxa':                                    # manchas da cicuta
        q = ruido(s * L / 3.2, t * 9, k + 5)
        cor = np.where((q > .60)[:, None], np.array([88, 40, 78.]) * (1 + fino[:, None] * .3), cor)
    if mat == 'renda':
        cor = np.where(((s > .86) & (hash2(gs, gt, k + 2) > .35))[:, None], np.array([116, 74, 108.]), cor)
    if veio is not None:
        c = VEIO_BRASA[np.clip((hash2(gs, gt, k + 7) * 1.1 + (1 - s) * 1.25).astype(int), 0, 2)]
        cor = np.where(veio[:, None], c, cor)
        emis = np.where(veio[:, None], c * .55, 0)
    if mat.startswith('liq') or mat == 'conserva':
        claro = np.array([rgb(c) for c in RAMPAS['vidrob']], float)[np.clip((1.2 + mancha * 2 + fino * 1.5).astype(int), 0, 3)]
        cheio = s < nivel
        borda = (s >= nivel) & (s < nivel + 1.2 / max(L, 1))        # menisco
        cor = np.where(cheio[:, None], cor, claro)
        cor = np.where(borda[:, None], ramp[-1], cor)
        reflexo = (np.abs(volta - .16) < .045) & (s > .12) & (s < .85)
        cor = np.where(reflexo[:, None], cor * .35 + np.array([238, 250, 246.]) * .65, cor)
        if mat != 'conserva':
            emis = np.where(cheio[:, None], cor * .38, 0)
    if mat == 'louca':                                              # faixa pintada e etiqueta de papel
        cor = np.where((np.abs(s - .80) < .05)[:, None], np.array([42, 78, 108.]), cor)
        cor = np.where(((np.abs(s - .45) < .17) & (np.abs(t % 1.0 - .25) < .12))[:, None], np.array([222, 204, 160.]), cor)
    if mat == 'papel':                                              # linhas de anotação
        escreve = (gs % 3 == 1) & (at < .78) & (s > .10) & (s < .90) & (hash2(np.floor(gt / 2), gs, k) > .22)
        cor = np.where(escreve[:, None], np.array([92, 66, 48.]), cor)
    if mat == 'papelflor':                                          # a flor do herbário
        dx, dy = t * .125, (s - .66) * .34
        raio, ang = np.hypot(dx, dy), np.arctan2(dy, dx)
        cor = np.where(((np.abs(t) < .09) & (s > .12) & (s < .62))[:, None], np.array([70, 104, 58.]), cor)
        cor = np.where(((np.hypot(dx - .032 * np.sign(dx), (s - .30) * .34 * 1.8) < .026) & (np.abs(t) > .05))[:, None], np.array([92, 130, 70.]), cor)
        cor = np.where((raio < .052 + .020 * np.cos(ang * 5 + 1.57))[:, None], np.array([116, 74, 162.]), cor)
        cor = np.where((raio < .018)[:, None], np.array([226, 172, 64.]), cor)
    if mat == 'chama':
        emis = cor * 1.0
    if mat == 'cera':
        emis = (np.clip(s - .55, 0, 1) * 1.1)[:, None] * np.array([190, 110, 40.])
    if mat == 'brasa':
        emis = cor * .60
    if mat == 'lua':
        emis = cor * .60
    if mat == 'brasb':
        emis = cor * .25
    return cor, emis


def main(arquivo):
    arquivo = Path(arquivo)
    sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
    from mr_lib.botanica import planta
    meta = planta(arquivo.parent.name).meta
    model = json.loads(arquivo.read_text(encoding='utf-8'))
    pack = model['unhandled_root_fields']['model_as_code']['uv_packing']
    assert len(pack.get('textures') or [0]) == 1, 'A planta tem de caber num atlas só'
    W, H = model['resolution']['width'], model['resolution']['height']
    dens = pack.get('uv_scale', 1) * 16
    cor, emi, feito = np.zeros((H, W, 3)), np.zeros((H, W, 3)), np.zeros((H, W), bool)
    for e in model['elements']:
        m, mat = meta[e['name']], e['name'].split('_')[0]
        for f in e['faces'].values():
            ks = f['vertices']
            uv = np.array([f['uv'][k] for k in ks], float)
            st = np.array([m['st'][k] for k in ks], float)
            if m['st'] and mat.startswith(('haste', 'mio', 'sem', 'bra', 'raio', 'barro', 'corda', 'lav', 'dedal', 'noite', 'gema', 'botao', 'terra', 'liq', 'conserva', 'ferrob', 'cobre', 'latao', 'louca', 'linho', 'cera', 'rolha', 'madeirab', 'pocao', 'agua', 'vidrob', 'chama', 'pedra', 'folha', 'raizf', 'musgo', 'umbela', 'lua')) and np.ptp(st[:, 1]) > .5:
                st[st[:, 1] < .5, 1] += 1                     # emenda da volta do tubo
            lo = np.maximum(0, np.floor(uv.min(0))).astype(int)
            hi = np.minimum((W, H), np.ceil(uv.max(0))).astype(int)
            gx, gy = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5)
            p = np.stack([gx.ravel(), gy.ravel()], 1)
            if not len(p):
                continue
            # Interpola em triângulos; o texel usa o triângulo onde está mais por dentro.
            melhor, val = np.full(len(p), -1e9), np.zeros((len(p), 3))
            for i in range(1, len(ks) - 1):
                A, B, C = uv[0], uv[i], uv[i + 1]
                det = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0])
                if abs(det) < 1e-6:
                    continue
                b = ((p[:, 0] - A[0]) * (C[1] - A[1]) - (p[:, 1] - A[1]) * (C[0] - A[0])) / det
                c = ((B[0] - A[0]) * (p[:, 1] - A[1]) - (B[1] - A[1]) * (p[:, 0] - A[0])) / det
                bar = np.stack([1 - b - c, b, c], 1)
                dentro = bar.min(1)
                bar = np.clip(bar, 0, 1)
                bar /= bar.sum(1, keepdims=True)
                troca = dentro > melhor
                melhor = np.where(troca, dentro, melhor)
                val = np.where(troca[:, None], bar @ st[[0, i, i + 1]], val)
            if melhor.max() < -1e8:
                val = np.repeat(st.mean(0)[None], len(p), 0)
            lado = np.full(len(p), -1.0 if st[:, 2].min() < 0 else 1.0)
            a, b = pinta(mat, np.clip(val[:, 0], 0, 1.6), val[:, 1], lado, m, dens)
            iy, ix = p[:, 1].astype(int), p[:, 0].astype(int)
            cor[iy, ix], emi[iy, ix], feito[iy, ix] = a, b, True
    for _ in range(2):          # sangra um texel para fora de cada ilha
        for d in ((0, 1), (0, -1), (1, 1), (1, -1)):
            viz = np.roll(feito, d[1], d[0]) & ~feito
            for im in (cor, emi):
                im[viz] = np.roll(im, d[1], d[0])[viz]
            feito |= viz
    alfa = np.full((H, W, 1), 255)
    tex = model['textures'][0] if model.get('textures') else {}
    nome = 'texture.png'
    model['textures'] = [{**tex, 'uuid': tex.get('uuid', '00000000-0000-4000-8000-0000b07a21ca'), 'id': '0', 'name': nome, 'relative_path': nome,
                          'width': W, 'height': H, 'uv_width': W, 'uv_height': H, 'mode': 'link', 'internal': False, 'saved': True,
                          'visible': True, 'render_mode': 'default', 'render_sides': 'auto'}]
    img = lambda a: np.concatenate([np.clip(np.round(a), 0, 255), alfa], 2).astype(np.uint8)
    Image.fromarray(img(cor), 'RGBA').save(arquivo.parent / nome)
    Image.fromarray(img(emi), 'RGBA').save(arquivo.parent / 'emissao.png')
    arquivo.write_text(json.dumps(model), encoding='utf-8')
    print('[pintura]', arquivo.parent.name, f'{W}x{H}', len(model['elements']), 'sólidos')


if __name__ == '__main__':
    main(sys.argv[1])
