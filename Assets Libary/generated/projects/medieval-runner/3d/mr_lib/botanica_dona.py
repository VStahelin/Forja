"""A botânica de Corvalto (24/12/2026), dona da boticária, sobre o corpo2 e com as juntas dos aldeões.

Mulher adulta e cheinha, de pele morena e coque com mecha grisalha, coroa de folhas e flores, lupas de latão na testa,
xale de folhas, avental de couro com frascos e tesoura de poda, trepadeira no braço e um cesto com mudas nas costas.
O socador do pilão é um item separado (prop_botica_socador_01), preso ao punho direito no Godot.
"""
from __future__ import annotations

import math

from lib import MeshDraft
from mr_lib.aldeoes import Kit
from mr_lib.aldeoes2 import GENTE
from mr_lib.corpo2 import corpo, pano, rebites


class KitCheio(Kit):
    """Kit que alarga o que é vestido. As cotas da roupa foram desenhadas sobre um corpo magro (tronco de
    5,3 x 3,6); com `folga` ligada, elas acompanham o corpo cheio sem mudar uma a uma."""
    folga = False
    LARGO, FUNDO, BRACO = 1.27, 1.28, 1.2

    def ajusta(self, grupo, p):
        if not self.folga:
            return p
        if grupo in ('Body', 'Pelvis'):
            return (p[0] * self.LARGO, p[1], p[2] * self.FUNDO)
        if grupo[:5] in ('Shoul', 'Elbow'):
            eixo = self.ombro_x if p[0] > 0 else -self.ombro_x
            return (eixo + (p[0] - eixo) * self.BRACO, p[1], p[2] * self.BRACO)
        return p

    def box(self, mat, grupo, centro, tam, rot=(0, 0, 0)):
        if self.folga and grupo != 'Head':
            fx, fz = (self.BRACO,) * 2 if grupo[:5] in ('Shoul', 'Elbow') else (self.LARGO, self.FUNDO)
            tam = (tam[0] * (fx if tam[0] >= 0.6 else 1), tam[1], tam[2] * (fz if tam[2] >= 0.6 else 1))
        super().box(mat, grupo, self.ajusta(grupo, centro), tam, rot)


def _soma(a, b, f=1.0):
    return tuple(x + y * f for x, y in zip(a, b))


def _uni(v):
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return tuple(x / n for x in v)


def _cruz(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _ponto(a, b):
    return sum(x * y for x, y in zip(a, b))


def folha(k, mat, grupo, p, d, frente, comp, larg, esp=0.28, meio=0.42):
    """Folha ou pétala: losango fechado que sai de `p` na direção `d`, com a face virada para `frente`."""
    p = k.ajusta(grupo, p)
    d = _uni(d)
    lado = _uni(_cruz(d, frente))
    n = _cruz(lado, d)
    m = _soma(p, d, comp * meio)
    v = [p, _soma(m, lado, larg / 2), _soma(p, d, comp), _soma(m, lado, -larg / 2), _soma(m, n, esp / 2), _soma(m, n, -esp / 2)]
    k.n += 1
    draft = MeshDraft(closed=True)
    centro = tuple(sum(q[i] for q in v) / 6 for i in range(3))
    for i, q in enumerate(v):
        draft.vertex(str(i), _soma(q, centro, -1))
    for i in range(4):
        for topo in (4, 5):
            f = (i, (i + 1) % 4, topo)
            normal = _cruz(_soma(v[f[1]], v[f[0]], -1), _soma(v[f[2]], v[f[0]], -1))
            if _ponto(normal, _soma(v[f[0]], centro, -1)) > 0:      # mesma ordem de vértices de Kit.box
                f = (f[0], f[2], f[1])
            draft.face(f'f{i}{topo}', tuple(map(str, f)))
    k.b.add_mesh(f'{mat}_{k.n:03d}', grupo, draft, origin=centro, rotation=(0, 0, 0), allow_triangles=True)


def flor(k, grupo, c, eixo, r, mat, miolo='mustard', n=5, giro=0.0):
    """Flor aberta de n pétalas, virada para `eixo`."""
    e = _uni(eixo)
    a = _uni(_cruz(e, (0.13, 0.98, 0.21)))
    b = _cruz(e, a)
    for i in range(n):
        t = math.tau * i / n + giro
        d = tuple(math.cos(t) * a[j] + math.sin(t) * b[j] + 0.28 * e[j] for j in range(3))
        folha(k, mat, grupo, _soma(c, d, r * 0.12), d, e, r, r * 0.86, 0.22, 0.6)
    k.box(miolo, grupo, _soma(c, e, 0.2), (r * 0.46,) * 3, (20, 35, 0))


def haste(k, mat, grupo, a, b, t):
    """Galho reto entre dois pontos."""
    d = _soma(b, a, -1)
    L = math.sqrt(_ponto(d, d))
    rx = math.degrees(math.asin(max(-1, min(1, d[2] / L))))
    rz = -math.degrees(math.atan2(d[0], d[1]))
    k.box(mat, grupo, tuple((x + y) / 2 for x, y in zip(a, b)), (t, L, t), (rx, 0, rz))


def _frasco(k, grupo, x, y, z, mat, giro=0):
    k.box(mat, grupo, (x, y, z), (0.8, 1.15, 0.8), (0, 0, giro))
    k.box('white', grupo, (x, y + 0.75, z), (0.46, 0.5, 0.46), (0, 0, giro))
    k.box('wood', grupo, (x, y + 1.12, z), (0.56, 0.38, 0.56), (0, 0, giro))


def dona(k):
    c = dict(GENTE, hip_y=12.7, ombro_y=20.2, pescoco_y=21.4, hip_x=1.8, ombro_x=4.95, tronco_w=6.8, tronco_d=4.7, perna_w=2.7,
             braco_w=2.25, cabeca=4.3, barriga=0.5, pele='tez', roupa='moss', peito='linen', cinto='leather', gola='linen', calca='wool',
             bota='leather', manga='linen', antebraco='tez', punho='leather', mao='leather', cabelo='hairk', queixo=0.76, maos=0.95)
    pelvis, body, head = corpo(k, c)
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    f = hz + hs * 0.47
    ey, wy, sx = c['ey'], c['wy'], c['ombro_x']
    k.ombro_x, k.folga = sx, True
    # Rosto redondo: bochechas cheias e papada.
    for s in (-1, 1):
        k.box('tez', head, (s * hs * 0.27, cy - hs * 0.18, hz + hs * 0.24), (hs * 0.34, hs * 0.22, hs * 0.48), (0, s * 12, 0))
        k.box('tez', head, (s * hs * 0.2, cy - hs * 0.36, hz + hs * 0.15), (hs * 0.36, hs * 0.22, hs * 0.58), (0, s * 8, s * 10))
    k.box('tez', head, (0, cy - hs * 0.52, hz + hs * 0.12), (hs * 0.54, hs * 0.1, hs * 0.5))
    # Boca e olhos mais vivos sobre a pele morena; bochecha com terra.
    k.box('labio', head, (0, cy - hs * 0.27, f + 0.08), (hs * 0.3, hs * 0.07, hs * 0.05))
    for s in (-1, 1):
        k.box('labio', head, (s * hs * 0.17, cy - hs * 0.235, f + 0.1), (hs * 0.09, hs * 0.065, hs * 0.06), (0, 0, s * 30))
        k.box('white', head, (s * hs * 0.21, cy + hs * 0.05, f - 0.03), (hs * 0.2, hs * 0.14, hs * 0.05))
        k.box('iris', head, (s * hs * 0.2, cy + hs * 0.05, f + 0.09), (hs * 0.1, hs * 0.115, hs * 0.04))
    k.box('leather', head, (hs * 0.3, cy - hs * 0.12, f + 0.25), (hs * 0.13, hs * 0.045, 0.1), (0, 0, 22))
    # Saia comprida em gomos, anágua clara e barra bordada.
    pano(k, pelvis, 13.6, 1.8, 5.6, 4.1, 'moss', 7, abre=0.125, barra='mustard')
    pano(k, pelvis, 5.0, 0.9, 6.9, 5.4, 'linen', 6, abre=0.05)
    for i in range(7):
        x = (i - 3) * 1.12
        folha(k, 'folhac' if i % 2 else 'folha', pelvis, (x, 3.6, 4.2 - abs(x) * 0.05), (0.25 * (-1) ** i, 1, -0.1), (0, 0, 1), 1.5, 0.8)
    # Colete verde com cadarço sobre a blusa.
    for s in (-1, 1):
        k.box('folha', body, (s * 1.65, 17.0, 1.95), (2.1, 5.2, 0.7), (-3, 0, s * 4))
        k.box('mustard', body, (s * 0.72, 17.0, 2.28), (0.26, 5.1, 0.34), (-3, 0, s * 4))
        k.box('folha', body, (s * 2.6, 17.0, 0), (0.7, 5.2, 4.0))
        for i in range(3):
            k.box('leather', body, (0, 18.5 - 1.05 * i, (3.55, 3.8, 3.3)[i]), (1.35, 0.2, 0.2), (0, 0, s * 26))
        k.box('linen', body, (s * 0.95, 21.2, 1.9), (1.6, 0.8, 0.6), (-14, 0, s * -28))
    k.box('folha', body, (0, 17.0, -1.95), (5.0, 5.2, 0.6))
    # Busto cheio: blusa por cima, colete por baixo, em degraus que voltam para o tronco.
    for s in (-1, 1):
        k.box('linen', body, (s * 1.22, 19.55, 1.95), (2.2, 1.7, 1.5), (-34, s * 7, 0))
        k.box('linen', body, (s * 1.3, 18.6, 2.5), (2.45, 1.5, 2.2), (-8, s * 9, 0))
        k.box('folha', body, (s * 1.34, 17.6, 2.65), (2.55, 1.5, 2.4), (6, s * 9, 0))
        k.box('folha', body, (s * 1.3, 16.6, 2.2), (2.35, 1.3, 2.0), (28, s * 7, 0))
        k.box('mustard', body, (s * 1.34, 18.3, 2.68), (2.6, 0.26, 2.42), (0, s * 9, 0))
    # Entre os dois lados, o pano da blusa e do colete esticado, sem fresta.
    k.box('linen', body, (0, 18.7, 2.35), (1.1, 1.7, 2.0), (-8, 0, 0))
    k.box('folha', body, (0, 17.3, 2.45), (1.1, 2.2, 2.0))
    # Decote quadrado de aldeã, com a borda clara da blusa em volta.
    k.box('tez', body, (0, 20.1, 1.95), (2.7, 1.5, 1.3), (-34, 0, 0))
    k.box('white', body, (0, 19.42, 2.62), (3.0, 0.34, 0.7), (-34, 0, 0))
    for s in (-1, 1):
        k.box('white', body, (s * 1.42, 20.15, 2.08), (0.34, 1.75, 1.34), (-34, 0, s * 3))
    # Avental de couro com bolso, rebites, manchas e cintura amarrada.
    for x in (-1.45, 0, 1.45):
        k.box('leather', pelvis, (x, 8.6 - 0.3 * (x == 0), 3.55), (1.55, 9.0, 0.6), (-6, 0, x * 1.4))
    k.box('leather', body, (0, 15.4, 2.5), (3.7, 2.4, 0.5), (-3, 0, 0))
    k.box('dark', pelvis, (0, 9.3, 3.98), (3.9, 2.1, 0.5), (-6, 0, 0))
    k.box('leather', pelvis, (0, 10.4, 4.0), (4.1, 0.4, 0.62), (-6, 0, 0))
    k.box('folha', pelvis, (1.1, 6.4, 4.05), (1.1, 0.8, 0.3), (-6, 0, 24))
    rebites(k, pelvis, [(s * 1.8, 8.6, 4.35) for s in (-1, 1)] + [(s * 1.8, 10.35, 4.25) for s in (-1, 1)], 'brass', 0.4)
    for i, (x, m) in enumerate(((-1.2, 'folha'), (-0.6, 'folhac'), (0.1, 'folha'), (0.7, 'folhac'))):
        folha(k, m, pelvis, (x, 10.2, 3.95), (0.22 * (i - 1.5), 1, 0.12), (0, 0, 1), 2.3, 0.85)
    flor(k, pelvis, (1.35, 11.7, 4.0), (0.2, 0.3, 1), 0.75, 'lilas')
    # Cinto com três frascos, bolsa de sementes e tesoura de poda.
    k.box('leather', body, (0, 13.7, 0), (5.9, 1.1, 4.4))
    k.box('brass', body, (0, 13.7, 2.5), (1.4, 1.35, 0.4))
    for x, m, g in ((-2.35, 'fogo', 6), (-1.4, 'gem', -3), (2.3, 'veneno', -6)):
        _frasco(k, body, x, 12.5, 2.65 - abs(x) * 0.1, m, g)
    k.box('linen', pelvis, (3.45, 11.7, 0.4), (1.5, 2.1, 1.9), (0, 0, 7))
    k.box('linen', pelvis, (3.4, 13.1, 0.4), (0.9, 0.8, 1.2), (0, 0, 7))
    k.box('red', pelvis, (3.4, 12.7, 0.4), (1.05, 0.32, 1.35), (0, 0, 7))
    for d in (-1, 1):
        k.box('red', pelvis, (-3.55, 12.9, 0.5 + d * 0.42), (0.5, 2.2, 0.45), (d * 12, 0, -6))
        k.box('steel', pelvis, (-3.75, 10.9, 0.5 - d * 0.16), (0.3, 2.3, 0.5), (d * 8, 0, -6))
    k.box('brass', pelvis, (-3.7, 11.8, 0.5), (0.6, 0.55, 0.55), (0, 0, -6))
    # Xale de folhas em três camadas, com broche de flor.
    for j, (mats, n, compr) in enumerate(((('moss', 'folha'), 13, 3.6), (('folha', 'folhac'), 12, 3.1), (('folhac', 'folha'), 11, 2.5))):
        for i in range(n):
            a = math.radians(38 + (322 - 38) * i / (n - 1))
            sn, cs = math.sin(a), math.cos(a)
            p = (sn * (4.3 - 0.75 * j), 21.55 + 0.35 * j - 0.7 * abs(sn), cs * (2.3 - 0.3 * j))
            # as folhas de cima dos ombros acompanham o braço
            grupo = body if abs(sn) < 0.72 or j == 2 else 'Shoulder_' + ('L' if sn > 0 else 'R')
            if grupo != body:
                p = (sn * 5.0, 22.45 - 0.3 * j, cs * 2.3)
            folha(k, mats[i % 2], grupo, p, (sn * 0.8, -0.72, cs * 0.6), (sn * 0.8, 0.8, cs), compr, 2.0, 0.4)
    k.box('moss', body, (0, 21.2, -0.3), (5.4, 1.0, 3.7))
    flor(k, body, (1.5, 20.6, 2.6), (0.25, 0.15, 1), 1.15, 'petala', n=6)
    # Mangas bufantes arregaçadas, luvas de jardim e trepadeira no braço esquerdo.
    for side, s in (('L', 1), ('R', -1)):
        k.box('linen', 'Shoulder_' + side, (s * (sx + 0.1), 18.9, 0), (2.7, 2.7, 2.9))
        k.box('linen', 'Shoulder_' + side, (s * (sx + 0.05), ey + 0.7, 0), (2.4, 1.5, 2.6))
        k.box('white', 'Elbow_' + side, (s * sx, ey - 0.35, 0.05), (2.3, 0.9, 2.5))
        k.box('leather', 'Elbow_' + side, (s * sx, wy + 1.0, 0.05), (2.15, 1.5, 2.35))
        k.box('dark', 'Elbow_' + side, (s * sx, wy + 1.75, 0.05), (2.35, 0.35, 2.55))
    for i in range(6):
        a = i * 1.25
        p = (sx + math.sin(a) * 1.0, ey - 0.9 - 0.27 * i, 0.05 + math.cos(a) * 1.1)
        q = (sx + math.sin(a + 1.25) * 1.0, ey - 0.9 - 0.27 * (i + 1), 0.05 + math.cos(a + 1.25) * 1.1)
        haste(k, 'folha', 'Elbow_L', p, q, 0.3)
        folha(k, 'folhac', 'Elbow_L', p, (math.sin(a), 0.7, math.cos(a)), (0, 1, 0.3), 1.0, 0.6)
    flor(k, 'Elbow_L', (sx + 0.5, ey - 1.3, 1.45), (0.3, 0.2, 1), 0.6, 'white')
    # Cabelo escuro repartido, mecha grisalha, fios soltos e coque alto com lápis.
    k.box('hairk', head, (0, cy + hs * 0.46, hz - 0.1), (hs * 1.05, hs * 0.24, hs * 1.04))
    k.box('hairk', head, (0, cy + hs * 0.57, hz - 0.35), (hs * 0.82, hs * 0.16, hs * 0.8), (0, 8, 0))
    k.box('hairk', head, (0, cy + hs * 0.06, hz - hs * 0.45), (hs * 1.03, hs * 0.86, hs * 0.28))
    for s in (-1, 1):
        k.box('hairk', head, (s * hs * 0.5, cy + hs * 0.12, hz - hs * 0.12), (hs * 0.14, hs * 0.7, hs * 0.66))
        k.box('hairk', head, (s * hs * 0.5, cy - hs * 0.16, hz + hs * 0.27), (hs * 0.1, hs * 0.72, hs * 0.13), (0, 0, s * 4))
        for i, (x, h) in enumerate(((0.13, 0.16), (0.3, 0.22), (0.43, 0.3))):
            m = 'hairg' if s > 0 and i == 1 else 'hairk'
            k.box(m, head, (s * hs * x, cy + hs * (0.4 - 0.035 * i), hz + hs * 0.49), (hs * 0.19, hs * h, hs * 0.13), (-6, 0, s * -(14 + 8 * i)))
        k.box('brass', head, (s * hs * 0.55, cy - hs * 0.2, hz), (0.3, 0.5, 0.3))
        folha(k, 'folhac', head, (s * hs * 0.55, cy - hs * 0.24, hz), (s * 0.15, -1, 0), (s, 0, 0.6), 1.3, 0.6)
    k.box('hairg', head, (hs * 0.29, cy + hs * 0.6, hz - 0.1), (hs * 0.16, hs * 0.14, hs * 0.92), (0, 6, 0))
    for y, t, h in ((0.7, 0.36, 0.14), (0.83, 0.52, 0.2), (0.98, 0.46, 0.16), (1.08, 0.28, 0.1)):
        for g in (0, 45, 90, 135):
            k.box('hairk', head, (0, cy + hs * y, hz - hs * (0.3 + 0.1 * (y - 0.7))), (hs * t, hs * (h + 0.012 * (g // 45)), hs * t * 0.44), (0, g, 0))
    k.box('hairg', head, (hs * 0.12, cy + hs * 0.86, hz - hs * 0.06), (hs * 0.12, hs * 0.36, hs * 0.1), (-8, 0, 28))
    haste(k, 'wood', head, (-hs * 0.62, cy + hs * 0.72, hz - hs * 0.2), (hs * 0.6, cy + hs * 1.1, hz - hs * 0.5), 0.34)
    k.box('mustard', head, (hs * 0.63, cy + hs * 1.11, hz - hs * 0.505), (0.5, 0.5, 0.5), (0, 0, -18))
    # Lupas de latão na testa.
    k.box('leather', head, (0, cy + hs * 0.44, hz), (hs * 1.1, hs * 0.1, hs * 1.1))
    for s in (-1, 1):
        o = (s * hs * 0.2, cy + hs * 0.47, hz + hs * 0.6)
        for g in (0, 45, 90, 135):
            k.box('brass', head, o, (hs * 0.33, hs * 0.137, hs * 0.13), (-14, 0, g))
            k.box('lente', head, _soma(o, (0, 0.1, 0.32)), (hs * 0.22, hs * 0.091, 0.2), (-14, 0, g))
        k.box('gem', head, _soma(o, (-0.16, 0.26, 0.42)), (0.3, 0.16, 0.14), (-14, 0, 35))
    k.box('brass', head, (0, cy + hs * 0.47, hz + hs * 0.62), (hs * 0.14, hs * 0.07, hs * 0.08))
    # Coroa de folhas e flores, aberta na testa por causa das lupas.
    for i in range(15):
        a = math.radians(52 + (308 - 52) * i / 14)
        p = (math.sin(a) * hs * 0.56, cy + hs * 0.55, hz - 0.1 + math.cos(a) * hs * 0.56)
        folha(k, ('folha', 'folhac', 'moss')[i % 3], head, p, (math.sin(a) + 0.5 * (-1) ** i * math.cos(a), 0.75 + 0.3 * (i % 2), math.cos(a) - 0.5 * (-1) ** i * math.sin(a)),
              (math.sin(a), 0.4, math.cos(a)), 1.75, 0.95)
    for a, r, m, n in ((56, 1.0, 'white', 7), (86, 0.8, 'lilas', 5), (120, 1.0, 'petala', 6), (180, 1.0, 'white', 7), (240, 0.85, 'lilas', 5), (276, 0.9, 'white', 6), (304, 1.05, 'petala', 6)):
        a = math.radians(a)
        d = (math.sin(a), 0.35, math.cos(a))
        flor(k, head, (math.sin(a) * hs * 0.63, cy + hs * 0.62, hz - 0.1 + math.cos(a) * hs * 0.63), d, r, m, n=n, giro=a)
    # Cesto de vime nas costas, com alças, terra e mudas que aparecem por cima dos ombros.
    for j in range(5):
        w = 4.3 + 0.24 * j
        k.box('palha' if j % 2 else 'palhae', body, (0, 14.3 + 1.05 * j, -4.0), (w, 1.02, 3.1 + 0.16 * j))
    for i in range(6):
        k.box('palhae', body, ((i - 2.5) * 0.86, 16.4, -5.72), (0.34, 5.3, 0.26), (-4, 0, (i - 2.5) * 1.3))
    k.box('leather', body, (0, 19.5, -4.0), (5.7, 0.55, 4.1))
    k.box('barro', body, (0, 19.75, -4.0), (4.9, 0.4, 3.4))
    for s in (-1, 1):
        k.box('leather', body, (s * 2.02, 20.2, 2.55), (0.75, 2.3, 0.35), (-34, 0, s * 5))
        k.box('leather', body, (s * 2.02, 19.45, 3.2), (0.75, 1.5, 0.35), (-52, 0, s * 4))
        k.box('leather', body, (s * 2.0, 18.2, 3.72), (0.75, 2.3, 0.35), (-4, s * 9, s * 3))
        k.box('leather', body, (s * 1.85, 16.5, 3.2), (0.75, 2.2, 0.35), (30, 0, s * 4))
        k.box('leather', body, (s * 1.95, 21.45, -0.4), (0.75, 0.5, 5.0))
    # Dedaleira à esquerda, samambaia no meio e lavanda à direita.
    haste(k, 'folha', body, (2.2, 19.6, -4.0), (3.5, 27.4, -4.3), 0.34)
    for i in range(8):
        u = i / 7
        p = (2.75 + 0.75 * u, 22.6 + 4.6 * u, -4.1 - 0.2 * u)
        a = i * 2.4
        t = 1.0 - 0.5 * u
        d = (math.sin(a), -0.75, math.cos(a) + 0.3)
        folha(k, 'petala', body, p, d, (0, 1, 0.2), 1.7 * t, 1.05 * t, 0.95 * t, 0.7)
    for i in range(5):
        a = i * 1.26
        folha(k, 'folha', body, (2.2, 19.9, -4.0), (math.sin(a), 0.7, math.cos(a)), (0, 1, 0), 2.6, 1.2)
    for i in range(7):
        a = i * math.tau / 7
        base = (-0.1, 19.8, -4.3)
        meio = _soma(base, (math.sin(a) * 1.3, 2.4, math.cos(a) * 0.9 - 0.3))
        ponta = _soma(meio, (math.sin(a) * 1.5, 0.5, math.cos(a) * 1.0 - 0.2))
        haste(k, 'folha', body, base, meio, 0.24); haste(k, 'folha', body, meio, ponta, 0.2)
        for u in (0.0, 0.35, 0.7, 1.0):
            p = _soma(meio, _soma(ponta, meio, -1), u)
            for s in (-1, 1):
                folha(k, 'folhac', body, p, (s * math.cos(a) + 0.4 * math.sin(a), 0.1, -s * math.sin(a) + 0.4 * math.cos(a)), (0, 1, 0), 1.25 - 0.4 * u, 0.5, 0.2)
    for i in range(6):
        x = -2.3 + 0.42 * (i % 3) - 0.1
        top = (x - 0.9 + 0.35 * i, 25.2 + 0.7 * (i % 2) - 0.12 * i, -4.6 + 0.35 * (i % 3))
        base = (x, 19.7, -4.4 + 0.4 * (i // 3))
        haste(k, 'folha', body, base, top, 0.2)
        d = _uni(_soma(top, base, -1))
        for j in range(4):
            k.box('lilas', body, _soma(top, d, -0.55 * j), (0.62 - 0.05 * (3 - j) - 0.1 * (j == 0),) * 3, (0, 45 * (j % 2), 0))


def build(asset: str):
    k = KitCheio(asset)
    dona(k)
    return k.b
