"""Pintura do lote 01: pixel art de 32 px/m (2 px por unidade), paleta do perfil medieval-runner.

O prefixo do nome do cubo (`metal_helmet` -> `metal`) escolhe a rampa. Cada texel varia um
pouco de tom (o "não exatamente quadrado" da referência), as bordas de cada face dos
personagens ganham junta escura de 1 texel, e as peças de pedra recebem o desenho de
blocos/pedras calculado na posição do modelo (contínuo entre as peças de 2 m).
"""
from __future__ import annotations

import zlib

import numpy as np

U = 16.0  # unidades por metro


def _rgb(hexes):
    return np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in hexes], float)


RAMP = {k: _rgb(v) for k, v in {
    'metal': ['#191b1a', '#2c2f2f', '#474b4b', '#6c706d', '#9a9b94'],
    'leather': ['#362a1f', '#45382c', '#59412b', '#6b5037', '#9c764a'],
    'cloth': ['#1c1713', '#2a231c', '#3a3027', '#4e4236'],
    'wood': ['#2a1c12', '#3f2a1a', '#59402a', '#7a5a3a'],
    'skin': ['#4a3326', '#6b4a35', '#8c6448'],
    'gskin': ['#1a2214', '#2a361f', '#3d4c2b', '#57683b'],
    'oskin': ['#1a2214', '#2a361f', '#3d4c2b', '#57683b'],
    'bone': ['#2a2620', '#4f483c', '#7a705e', '#a69a80', '#c9bd9f'],
    'horn': ['#4f483c', '#7a705e', '#a69a80', '#c9bd9f'],
    'rust': ['#2a140c', '#4a2412', '#73391b', '#9c5426'],
    'stone': ['#121312', '#191b1b', '#222323', '#2e302e', '#3e403c'],
    'warm': ['#1e1b17', '#2c261e', '#352f28', '#453a2f', '#685645', '#886e54'],
    'eye': ['#ff2a1a', '#ff8a6a'],
}.items()}
RAMP['plank'] = RAMP['wood']
RAMP['cape'] = RAMP['cloth']
RAMP['cobble'] = RAMP['curb'] = RAMP['slab'] = RAMP['wall'] = RAMP['warm']

# Tom de base (índice fracionário na rampa).
BASE = {'metal': 2.3, 'leather': 2.0, 'cloth': 1.6, 'cape': 1.5, 'wood': 1.8, 'plank': 1.6, 'skin': 1.3,
        'gskin': 1.8, 'oskin': 1.5, 'bone': 2.6, 'horn': 2.2, 'rust': 1.8, 'stone': 2.2,
        'cobble': 2.4, 'curb': 2.6, 'slab': 2.9, 'wall': 2.0, 'eye': 0.0}
EDGED = {'metal', 'leather', 'cloth', 'wood', 'plank', 'skin', 'gskin', 'oskin', 'bone', 'horn', 'rust', 'stone'}
BAYER2 = np.array([[0, 2], [3, 1]]) / 4.0 + 0.125


def hash01(*parts, seed=0):
    """Ruído determinístico 0..1 por inteiro (vetorizado)."""
    h = np.full(np.broadcast(*parts).shape, (seed * 2654435761 + 97) & 0xFFFFFFFF, dtype=np.uint64)
    for i, p in enumerate(parts):
        p = np.asarray(p).astype(np.int64).astype(np.uint64)
        h = (h ^ (p * np.uint64(0x9E3779B1 + i * 7919))) * np.uint64(0x85EBCA77)
        h = h & np.uint64(0xFFFFFFFF)
        h ^= h >> np.uint64(13)
    return (h % np.uint64(65536)).astype(float) / 65535.0


def pick(ramp, fidx, px, py):
    fidx = np.clip(fidx, 0, len(ramp) - 1)
    i = np.floor(fidx).astype(int)
    f = fidx - i
    # Pontilhado aleatório (não xadrez) na faixa de transição: dá o grão irregular da referência.
    up = np.where(f > 0.75, True, np.where(f < 0.25, False, hash01(px, py, seed=777) < f))
    return ramp[np.minimum(i + up.astype(int), len(ramp) - 1)]


def _joint(coord, size, texel=1 / 32):
    """True perto da junta de uma grade de passo `size` (em metros); devolve também o índice da célula."""
    cell = np.floor(coord / size)
    frac = coord - cell * size
    return (frac < texel) | (frac > size - texel * 0.01), cell.astype(int)


def stone_pattern(mat, p, nrm, seed):
    """(tom extra, junta) para pedras: p em metros (N,3)."""
    x, y, z = p.T
    up = np.abs(nrm[:, 1]) > 0.5
    side_x = np.abs(nrm[:, 2]) >= np.abs(nrm[:, 0])
    # Coordenadas da face: topo usa (x, z), parede usa (x ou z, y).
    u = np.where(up, x, np.where(side_x, x, z))
    v = np.where(up, z, y)
    if mat == 'cobble':
        rows, row = _joint(v + 8, 0.40)
        # Comprimentos fixos por fileira (iguais nas 3 variações: as peças encaixam sem costura).
        lengths = np.array([0.50, 0.40, 0.60, 0.50])
        shift = (row % 4) * 0.23
        uu = (u + 8 + shift) % 2.0
        edges = np.cumsum(np.concatenate([[0], np.tile(lengths, 2)]))
        idx = np.searchsorted(edges, uu, side='right') - 1
        start = edges[idx]
        cols = (uu - start) < 1 / 32
        stone = idx + row * 13
        tone = (hash01(stone, seed=seed) - 0.5) * 1.4
        # Pedra mais funda no meio da rua (gasta), juntas com lama.
        crack = hash01(stone, seed=seed + 5) > 0.88
        return tone, rows | cols, stone, crack
    if mat == 'slab':
        rows, row = _joint(v + 8, 1.0)
        cols, col = _joint(u + 8 + (row % 2) * 0.5, 1.0)
        stone = col * 31 + row
        return (hash01(stone, seed=seed) - 0.5) * 1.0, rows | cols, stone, hash01(stone, seed=seed + 3) > 0.8
    # Blocos de parede e meio-fio: 0,5 × 0,25 m em fiadas desencontradas (topo: 0,5 × 0,5).
    height = np.where(up, 0.5, 0.25)
    rows, row = _joint(v + 8, 0.25) if mat != 'curb' else (np.zeros(len(u), bool), np.zeros(len(u), int))
    if np.any(up):
        r2, row2 = _joint(v + 8, 0.5)
        rows = np.where(up, r2, rows)
        row = np.where(up, row2, row)
    cols, col = _joint(u + 8 + (row % 2) * 0.25, 0.5)
    stone = col * 37 + row * 11
    return (hash01(stone, seed=seed) - 0.5) * 1.2, rows | cols, stone, hash01(stone, seed=seed + 7) > 0.85


def paint_model(painter, asset: str):
    seed = zlib.crc32(asset.encode()) & 0xFFFF

    def sample(rows, name):
        n = len(rows.x)
        px = np.asarray(rows.x, int).reshape(n)
        py = np.asarray(rows.y, int).reshape(n)
        p = np.asarray(rows.model_position, float).reshape(n, 3) / U
        nrm = np.asarray(rows.model_normal, float).reshape(n, 3)
        if name.startswith('Eye'):
            mat = 'eye'
        else:
            mat = name.split('_')[0]
            if mat == 'stone' and not asset.startswith('char'):
                mat = 'wall'  # pedra do cenário: rampa quente, pega a luz da tocha
        ramp = RAMP.get(mat, RAMP['stone'])
        alpha = np.full(n, 255.0)
        if mat == 'eye':
            col = np.repeat(ramp[:1], n, 0)
            return np.column_stack([col, alpha])
        tone = np.full(n, BASE.get(mat, 2.0))
        # Luz pintada leve: topo mais claro, baixo mais escuro (a luz de verdade vem do Godot).
        tone += np.where(nrm[:, 1] > 0.5, 0.45, 0) - np.where(nrm[:, 1] < -0.5, 0.6, 0)
        tone += (hash01(px, py, seed=seed) - 0.5) * (0.45 if mat == 'metal' else 0.7)  # variação por texel
        tone += (hash01(np.floor(p[:, 0] * 4), np.floor(p[:, 1] * 4), np.floor(p[:, 2] * 4), seed=seed + 1) - 0.5) * 0.5
        if mat in EDGED:
            edge = (px == px.min()) | (px == px.max()) | (py == py.min()) | (py == py.max())
            if n > 6:
                tone = np.where(edge, tone - 0.9, tone)
        if mat in ('cobble', 'slab', 'curb', 'wall') or False:
            extra, joint, stone, crack = stone_pattern(mat, p, nrm, seed)
            tone = tone + extra
            # Pedra: borda de cima de cada pedra um tom mais clara, junta escura.
            tone = np.where(joint, 0.15 + hash01(px, py, seed=seed + 9) * 0.5, tone)
            cr = crack & (hash01(px // 1, py // 2, seed=seed + 11) > 0.75)
            tone = np.where(cr & ~joint, tone - 1.2, tone)
            if mat == 'cobble':
                # Lama/poeira nas juntas e um pouco de musgo escuro em pedras sorteadas.
                tone = np.where(joint & (hash01(px, py, seed=seed + 13) > 0.6), 1.0, tone)
        if mat in ('wood', 'plank'):
            # Veio: listras ao longo do eixo mais comprido (aproximação por coluna de texel).
            tone += (hash01(px, seed=seed + 21) - 0.5) * 0.7
            if mat == 'plank':
                tone = np.where((px % 6) == 0, tone - 1.0, tone)
        if mat == 'bone' and 'ribs' in name:
            tone = np.where((py % 3) == 0, tone - 1.4, tone)
            tone = np.where((np.abs(nrm[:, 2]) > 0.5) & (np.abs(p[:, 0]) < 1 / 32), tone - 1.4, tone)
        if mat == 'bone' and 'skull' in name:
            front = nrm[:, 2] > 0.5
            socket = front & (np.abs(np.abs(p[:, 0]) - 1 / 16 * 1.0) < 0.06) & (np.abs(p[:, 1] - 25.5 / 16) < 0.07)
            nose = front & (np.abs(p[:, 0]) < 0.04) & (np.abs(p[:, 1] - 24.4 / 16) < 0.04)
            tone = np.where(socket | nose, 0.0, tone)
        if mat == 'metal' and name == 'metal_helmet':
            front = nrm[:, 2] > 0.5
            slit = front & (np.abs(p[:, 1] - 24.6 / 16) < 0.035) & (np.abs(p[:, 0]) > 0.04)
            tone = np.where(slit, 0.0, tone)
            # Rebites na faixa de baixo.
            rivet = (np.abs(nrm[:, 1]) < 0.5) & (np.abs(p[:, 1] - 21.6 / 16) < 0.02) & ((px % 3) == 0)
            tone = np.where(rivet, tone + 1.2, tone)
        if mat == 'rust':
            # Ferrugem com manchas de metal ainda cinza.
            steel = hash01(np.floor(p[:, 0] * 8), np.floor(p[:, 1] * 8), np.floor(p[:, 2] * 8), seed=seed + 31) > 0.7
            col = np.where(steel[:, None], pick(RAMP['metal'], tone, px, py), pick(ramp, tone, px, py))
            return np.column_stack([col, alpha])
        if mat == 'cape':
            # Ponta rasgada: recorte irregular de 1 a 4 texels na barra de baixo.
            low = p[:, 1] - p[:, 1].min()
            jag = (1 + np.floor(hash01(px // 1, seed=seed + 41) * 4)) / 32
            alpha = np.where(low < jag, 0.0, 255.0)
            holes = hash01(px // 2, py // 2, seed=seed + 43) > 0.96
            alpha = np.where(holes & (low < 0.5), 0.0, alpha)
            tone = tone - np.clip(0.4 - low, 0, 0.4) * 2  # barra suja
            tone += (hash01(px, seed=seed + 45) - 0.5) * 0.6       # dobras verticais
        if mat in ('gskin', 'oskin', 'skin') and 'head' in name:
            front = nrm[:, 2] > 0.5
            mouth_y = {'gskin': 10.8, 'oskin': 23.6}.get(mat, -9)
            mouth = front & (np.abs(p[:, 1] - mouth_y / 16) < 0.02) & (np.abs(p[:, 0]) < 0.1)
            tone = np.where(mouth, 0.0, tone)
        col = pick(ramp, tone, px, py)
        return np.column_stack([col, alpha])

    for element in painter.all_elements():
        element.paint_surface_arrays(lambda rows, _n=element.name: sample(rows, _n))
