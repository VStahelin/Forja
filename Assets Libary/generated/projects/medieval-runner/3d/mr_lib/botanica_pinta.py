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
    if mat == 'brasa':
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
            if m['st'] and mat.startswith(('haste', 'mio', 'sem', 'bra', 'raio', 'barro', 'corda', 'lav', 'dedal', 'noite', 'gema', 'botao', 'terra')) and np.ptp(st[:, 1]) > .5:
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
