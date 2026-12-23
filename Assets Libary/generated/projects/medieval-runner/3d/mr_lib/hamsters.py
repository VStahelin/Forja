"""Hamsters da Vila do Portão (22/12/2026): dois fofinhos e dois de armadura.

Referências: fotos de hamster sírio (de pé com as patas no peito, comendo semente, andando de lado).
O que faz ler como hamster: corpo de pera, cabeça larga sem pescoço, bochechas claras cheias, olhos pretos
grandes e afastados, orelhas redondas, patinhas rosadas e barriga clara.

Mesmo método dos outros personagens: peças rígidas em grupos com pivô, 16 unidades por metro, frente em +Z,
nome do bloco começando pelo material. A peça `fofo` é uma caixa com chanfro seco, para o corpo ficar
gordinho sem virar esfera de facetas. As cotas abaixo são de um hamster de 16 unidades, reduzido por ESCALA.

Itens de mão (semente, espada, machado, escudo) são modelos separados, presos ao Wrist_L/R no Godot.
"""
from __future__ import annotations

from itertools import product
from math import asin, atan2, degrees, sqrt

from lib import MeshDraft
from mr_lib.aldeoes import Kit, PALETA

ESCALA = 0.56

# Cores de pelo próprias dos hamsters; pinta2 lê o mesmo dicionário.
PALETA.update(hdour='b5743a', hdourc='cf9a5c', hescuro='6b4428', hdoure='8c5a30', hcreme='d2b88c', hbranco='ddd0b8', hrosa='c08474',
              hrosae='9c6054', hcinza='7d7266')


class KitFofo(Kit):
    def __init__(self, asset, e=ESCALA):
        super().__init__(asset)
        self.e = e

    def _s(self, v):
        return tuple(x * self.e for x in v)

    def joint(self, name, parent, pivot, rot=(0, 0, 0)):
        return super().joint(name, parent, self._s(pivot), rot)

    def box(self, mat, group, center, size, rot=(0, 0, 0)):
        super().box(mat, group, self._s(center), self._s(size), rot)

    def fofo(self, mat, group, center, size, ch, rot=(0, 0, 0)):
        """Caixa com as doze arestas chanfradas."""
        self.n += 1
        eps = 0.01 + 0.003 * ((self.n * 7919) % 17)
        h = [d * self.e / 2 + eps / 2 for d in size]
        c = min(ch * self.e, min(h) * 0.85)
        d = MeshDraft(closed=True)
        pos = {}
        for s in product((-1, 1), repeat=3):
            for a in range(3):
                n = ''.join('p' if x > 0 else 'm' for x in s) + str(a)
                pos[n] = tuple(s[i] * (h[i] if i == a else h[i] - c) for i in range(3))
                d.vertex(n, pos[n])
        nome = lambda s, a: ''.join('p' if x > 0 else 'm' for x in s) + str(a)
        faces = []
        for a in range(3):                                   # 6 faces grandes
            u, v = [i for i in range(3) if i != a]
            for sa in (-1, 1):
                f = []
                for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    s = [0, 0, 0]; s[a], s[u], s[v] = sa, su, sv
                    f.append(nome(s, a))
                faces.append(f)
        for a in range(3):                                   # 12 chanfros ao longo do eixo a
            u, v = [i for i in range(3) if i != a]
            for su, sv in product((-1, 1), repeat=2):
                s0 = [0, 0, 0]; s0[a], s0[u], s0[v] = -1, su, sv
                s1 = list(s0); s1[a] = 1
                faces.append([nome(s0, u), nome(s1, u), nome(s1, v), nome(s0, v)])
        for s in product((-1, 1), repeat=3):                 # 8 cantos
            faces.append([nome(s, 0), nome(s, 1), nome(s, 2)])
        for i, f in enumerate(faces):
            p, q, r = (pos[x] for x in f[:3])
            a = [q[j] - p[j] for j in range(3)]; b = [r[j] - p[j] for j in range(3)]
            nor = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
            # Mesma ordem de vértices de Kit.box.
            if sum(nor[j] * sum(pos[x][j] for x in f) for j in range(3)) > 0:
                f = f[::-1]
            d.face('f%02d' % i, tuple(f))
        self.b.add_mesh(f'{mat}_{self.n:03d}', group, d, origin=self._s(center), rotation=rot, allow_triangles=True)


def cabeca(k, pai, o, pelo, claro='hbranco', t=1.0, orelha=(3.0, 3.1), risca=True, topo=None, brilho=True):
    """Cabeça completa em torno de `o`. Juntas: Head, Ear_L e Ear_R."""
    ox, oy, oz = o
    P = lambda x, y, z: (ox + x * t, oy + y * t, oz + z * t)
    S = lambda *v: tuple(x * t for x in v)
    head = k.joint('Head', pai, P(0, -2.6, -1.6))
    k.fofo(pelo, head, P(0, 0.2, 0), S(8.4, 6.8, 7.0), 2.0 * t)
    k.fofo(topo or pelo, head, P(0, 1.9, -0.5), S(6.8, 4.2, 5.8), 1.6 * t)
    for s in (-1, 1):
        # Bochecha cheia, a marca do bicho.
        k.fofo(claro, head, P(s * 2.75, -1.35, 1.35), S(4.3, 4.0, 5.2), 1.35 * t)
        k.fofo(claro, head, P(s * 0.95, -0.95, 3.75), S(2.0, 1.9, 1.9), 0.6 * t)
        # Olho grande e afastado, com um brilho só.
        k.fofo('eye', head, P(s * 2.35, 1.2, 3.05), S(1.75, 2.0, 1.5), 0.5 * t)
        k.box('pena', head, P(s * 2.35 - 0.38, 1.72, 3.8), S(0.55, 0.6, 0.22))
        if brilho:
            k.box(claro, head, P(s * 2.3, 2.62, 2.95), S(1.0, 0.4, 0.8), (0, 0, s * 6))
        ear = k.joint('Ear_' + ('L' if s > 0 else 'R'), head, P(s * (orelha[0] - 0.3), orelha[1] - 0.2, -0.6))
        k.fofo(topo or pelo, ear, P(s * (orelha[0] + 0.25), orelha[1] + 1.15, -0.6), S(3.0, 3.1, 1.0), 1.05 * t, (0, s * 16, s * -16))
        k.fofo('hrosa', ear, P(s * (orelha[0] + 0.32), orelha[1] + 1.1, -0.18), S(1.7, 1.8, 0.6), 0.5 * t, (0, s * 16, s * -16))
        for j in (0, 1):
            k.box('pena', head, P(s * 4.5, -0.9 - 0.7 * j, 3.5), S(2.8, 0.13, 0.13), (0, s * 18, s * (8 - 16 * j)))
    if risca:
        k.fofo(claro, head, P(0, 1.4, 2.75), S(1.5, 3.6, 1.9), 0.4 * t)
    k.fofo('hrosa', head, P(0, 0.25, 4.6), S(1.25, 0.85, 0.8), 0.25 * t)
    k.box('hrosae', head, P(0, -0.7, 4.62), S(0.2, 1.0, 0.3))
    k.box('hrosae', head, P(0, -1.75, 4.3), S(1.3, 0.5, 0.5))
    k.box('pena', head, P(0, -1.95, 4.5), S(0.85, 0.75, 0.35))
    return head


def braco(k, lado, ombro, mao, mat, grosso=2.0, luva=None):
    """Bracinho curto do ombro até a mão, com quatro dedinhos. Juntas: Shoulder e Wrist."""
    s = 1 if lado == 'L' else -1
    ombro, mao = (s * ombro[0],) + tuple(ombro[1:]), (s * mao[0],) + tuple(mao[1:])
    sh = k.joint('Shoulder_' + lado, 'Body', ombro)
    d = [mao[i] - ombro[i] for i in range(3)]
    L = sqrt(sum(x * x for x in d))
    u = [-x / L for x in d]
    giro = (degrees(asin(u[2])), 0, degrees(atan2(-u[0], u[1])))
    k.fofo(mat, sh, [ombro[i] + d[i] * 0.42 for i in range(3)], (grosso, L * 0.95, grosso * 1.1), 0.55, giro)
    wr = k.joint('Wrist_' + lado, sh, mao)
    k.fofo(luva or 'hrosa', wr, mao, (1.5, 1.4, 1.6), 0.35)
    for j in (-1, 0, 1):
        k.box(luva or 'hrosa', wr, (mao[0] + j * 0.48, mao[1] - 0.25, mao[2] + 0.85), (0.36, 0.7, 0.5))
    return sh, wr


def em_pe(k, pelo, claro='hbranco', mao=(1.35, 7.3, 5.6), ombro=(3.0, 9.0, 2.4), costas=None, **cab):
    """Hamster sentado nas patas de trás."""
    pelvis = k.joint('Pelvis', 'root', (0, 1.0, 0))
    body = k.joint('Body', pelvis, (0, 2.2, -0.5))
    k.fofo(pelo, body, (0, 4.3, -0.3), (9.8, 7.8, 8.8), 2.4)
    k.fofo(pelo, body, (0, 8.0, 0.1), (8.2, 5.4, 7.2), 2.0)
    k.fofo(claro, body, (0, 4.5, 0.75), (7.6, 7.0, 7.9), 2.1)
    k.fofo(claro, body, (0, 8.2, 0.75), (6.2, 4.8, 6.8), 1.7)
    if costas:
        k.fofo(costas, body, (0, 4.6, -2.65), (3.0, 6.6, 4.6), 0.9)
        k.fofo(costas, body, (0, 8.1, -1.6), (2.8, 5.2, 4.2), 0.8)
    k.fofo('hrosa', body, (0, 1.7, -4.9), (1.2, 1.1, 1.5), 0.35, (-14, 0, 0))
    for lado, s in (('L', 1), ('R', -1)):
        k.fofo(pelo, pelvis, (s * 3.7, 2.7, 0.9), (3.6, 4.6, 5.6), 1.3, (0, s * 10, 0))
        an = k.joint('Ankle_' + lado, pelvis, (s * 2.7, 0.6, 2.4))
        k.fofo('hrosa', an, (s * 2.8, 0.52, 4.0), (2.1, 1.0, 3.4), 0.35, (0, s * 10, 0))
        for j in (-1, 0, 1):
            k.box('hrosa', an, (s * 3.1 + j * 0.66, 0.4, 5.75), (0.5, 0.66, 0.9), (0, s * 10, 0))
        braco(k, lado, ombro, mao, cab.get('manga', pelo), luva=cab.get('luva'))
    cab.pop('manga', None); cab.pop('luva', None)
    cabeca(k, body, (0, 12.6, 0.9), pelo, claro, **cab)


def dourado(k):
    em_pe(k, 'hdour', costas='hdoure')


def malhado(k):
    """De quatro patas: cabeça e traseiro castanhos, faixa clara no meio, como o sírio bandado."""
    body = k.joint('Body', 'root', (0, 5.2, -0.4))
    k.fofo('hbranco', body, (0, 5.7, -0.2), (8.2, 6.8, 9.6), 2.2)
    k.fofo('hescuro', body, (0, 6.0, -3.4), (8.9, 7.6, 7.0), 2.4)
    k.fofo('hescuro', body, (0, 6.5, 3.3), (7.7, 5.6, 4.0), 1.7)
    k.fofo('hcreme', body, (0, 4.1, -0.4), (7.4, 4.2, 11.0), 1.5)
    tail = k.joint('Tail', body, (0, 5.0, -6.6))
    k.fofo('hrosa', tail, (0, 4.9, -7.2), (1.2, 1.1, 1.6), 0.35, (-20, 0, 0))
    for nome, s, z in (('FL', 1, 2.7), ('FR', -1, 2.7), ('BL', 1, -3.6), ('BR', -1, -3.6)):
        tras = z < 0
        x = s * (3.3 if tras else 2.5)
        leg = k.joint('Leg_' + nome, body, (x, 3.4, z))
        k.fofo('hescuro' if tras else 'hbranco', leg, (x, 2.7, z), (3.0, 4.2, 4.2) if tras else (2.2, 3.8, 2.4), 0.8)
        k.fofo('hrosa', leg, (x, 0.5, z + 0.8), (1.7, 0.95, 3.0 if tras else 2.3), 0.3)
        for j in (-1, 0, 1):
            k.box('hrosa', leg, (x + j * 0.54, 0.38, z + (2.5 if tras else 2.15)), (0.4, 0.6, 0.7))
    cabeca(k, body, (0, 8.4, 6.5), 'hescuro', t=0.92)


def dourado_quatro(k):
    """O dourado nas quatro patas, para andar. O Godot troca pelo modelo em pé quando ele para."""
    body = k.joint('Body', 'root', (0, 4.8, -0.4))
    k.fofo('hdour', body, (0, 5.4, -3.0), (9.4, 8.0, 8.0), 2.5)
    k.fofo('hdour', body, (0, 5.5, 1.6), (8.0, 6.6, 7.4), 2.1)
    k.fofo('hdoure', body, (0, 6.6, -2.6), (3.0, 6.2, 7.6), 0.9)
    k.fofo('hdoure', body, (0, 6.4, 1.6), (2.8, 5.2, 6.4), 0.8)
    k.fofo('hbranco', body, (0, 3.9, -0.6), (7.6, 4.4, 11.0), 1.6)
    tail = k.joint('Tail', body, (0, 4.6, -6.6))
    k.fofo('hrosa', tail, (0, 4.5, -7.3), (1.2, 1.1, 1.6), 0.35, (-20, 0, 0))
    for nome, s, z in (('FL', 1, 2.9), ('FR', -1, 2.9), ('BL', 1, -3.8), ('BR', -1, -3.8)):
        tras = z < 0
        x = s * (3.4 if tras else 2.5)
        leg = k.joint('Leg_' + nome, body, (x, 3.4, z))
        k.fofo('hdour', leg, (x, 2.7, z), (3.2, 4.4, 4.6) if tras else (2.2, 3.6, 2.4), 0.9)
        k.fofo('hrosa', leg, (x, 0.5, z + 0.8), (1.8, 0.95, 3.0 if tras else 2.2), 0.3)
        for j in (-1, 0, 1):
            k.box('hrosa', leg, (x + j * 0.56, 0.38, z + (2.5 if tras else 2.1)), (0.42, 0.6, 0.7))
    cabeca(k, body, (0, 8.0, 6.6), 'hdour')


MAO_ARMADA = dict(mao=(5.0, 6.6, 4.0), ombro=(3.9, 8.9, 1.2))


def _pluma(k, head, mat, y, z):
    for i in range(6):
        k.fofo(mat, head, (0, y + (1.3, 1.9, 2.0, 1.5, 0.5, -1.0)[i], z + 1.6 - 1.25 * i), (1.1 - 0.06 * i, 2.7, 1.6), 0.35, (-12 - 15 * i, 0, 0))


def cavaleiro(k):
    """Peitoral de aço, tabardo vermelho e elmo com a viseira levantada; as bochechas não cabem no elmo."""
    em_pe(k, 'hdourc', claro='hbranco', orelha=(4.1, 3.2), brilho=False, manga='plate', luva='leather', **MAO_ARMADA)
    body, head = 'Body', 'Head'
    k.fofo('plate', body, (0, 7.4, 0.35), (9.3, 5.4, 8.6), 2.0)
    k.fofo('steel', body, (0, 5.2, 0.3), (10.4, 1.3, 9.5), 1.9)
    k.fofo('leather', body, (0, 4.0, 0.2), (10.5, 1.2, 9.5), 2.0)
    k.fofo('brass', body, (0, 4.0, 5.0), (1.9, 1.6, 0.6), 0.3)
    k.fofo('steel', body, (0, 9.9, 0.7), (7.8, 1.1, 7.8), 1.6)
    # Tabardo, com a semente de girassol de brasão.
    k.fofo('red', body, (0, 7.2, 4.6), (3.4, 4.6, 0.7), 0.2, (-3, 0, 0))
    k.fofo('red', body, (0, 2.3, 4.95), (3.2, 3.0, 0.6), 0.2, (4, 0, 0))
    k.fofo('ouro', body, (0, 7.3, 5.05), (1.3, 2.2, 0.4), 0.18, (-3, 0, 0))
    for s in (-1, 1):
        for j in range(3):
            k.box('brass', body, (s * 3.0, 8.9 - 1.5 * j, 4.45), (0.5, 0.5, 0.4))
        sh = 'Shoulder_' + ('L' if s > 0 else 'R')
        k.fofo('plate', sh, (s * 4.7, 9.1, 1.0), (3.2, 2.6, 4.2), 0.8, (0, 0, s * -20))
        k.fofo('steel', sh, (s * 5.2, 7.9, 1.2), (2.8, 1.5, 3.7), 0.5, (0, 0, s * -28))
        k.fofo('steel', 'Pelvis', (s * 3.9, 3.0, 2.2), (3.0, 3.2, 4.4), 0.8, (-8, s * 12, s * 8))
    # Elmo: calota, nuca, faces e aba de latão, com as orelhas para fora.
    k.fofo('plate', head, (0, 16.1, 0.2), (8.4, 3.6, 7.6), 1.6)
    k.fofo('plate', head, (0, 12.9, -2.1), (9.0, 5.6, 4.0), 1.5)
    k.fofo('brass', head, (0, 16.0, 3.4), (7.4, 0.9, 1.7), 0.3)
    k.fofo('steel', head, (0, 17.6, 0.1), (1.1, 1.1, 7.2), 0.3)
    for s in (-1, 1):
        k.fofo('plate', head, (s * 4.2, 12.9, 0.0), (1.1, 4.6, 3.4), 0.35)
        k.fofo('brass', head, (s * 4.75, 14.4, 1.6), (0.7, 1.3, 1.3), 0.3)
    # Viseira erguida em grade.
    for i in range(5):
        k.box('steel', head, ((i - 2) * 1.35, 17.7, 3.9), (0.6, 2.6, 0.6), (-24, 0, 0))
    for y, z in ((16.6, 4.35), (18.8, 3.4)):
        k.box('steel', head, (0, y, z), (6.7, 0.7, 0.8), (-24, 0, 0))
    _pluma(k, head, 'red', 18.2, -0.6)


def guerreiro(k):
    """Miniatura do guerreiro do jogo: elmo de chifres, gola de pele, ombreiras e capa vermelha."""
    em_pe(k, 'hcinza', claro='hbranco', orelha=(4.0, 2.4), brilho=False, risca=False, **MAO_ARMADA)
    body, head = 'Body', 'Head'
    k.fofo('leather', body, (0, 7.0, 0.3), (9.3, 5.2, 8.5), 2.0)
    k.fofo('dark', body, (0, 4.3, 0.2), (10.5, 1.5, 9.5), 2.0)
    k.fofo('brass', body, (0, 4.3, 5.0), (2.2, 2.0, 0.6), 0.5)
    for s in (-1, 1):
        k.box('dark', body, (0, 7.0, 4.62), (0.9, 6.0, 0.4), (-2, 0, s * 38))
        sh = 'Shoulder_' + ('L' if s > 0 else 'R')
        k.fofo('plate', sh, (s * 4.8, 9.2, 0.9), (3.3, 2.4, 4.4), 0.8, (0, 0, s * -20))
        k.fofo('iron', sh, (s * 5.4, 8.0, 1.0), (2.8, 1.6, 3.8), 0.5, (0, 0, s * -30))
        k.fofo('osso', sh, (s * 5.3, 10.7, 0.9), (0.8, 1.7, 0.8), 0.25, (0, 0, s * -24))
        k.fofo('iron', sh, (s * 4.75, 7.2, 3.3), (2.4, 1.5, 2.4), 0.5, (40, 0, 0))
    k.fofo('steel', body, (0, 7.0, 4.75), (2.1, 2.1, 0.6), 0.5, (0, 0, 45))
    # Gola de pele em tufos.
    for i in range(9):
        a = i / 8 * 2 - 1
        k.fofo('cerda' if i % 2 else 'pelo', body, (a * 4.3, 10.0 - 0.5 * (1 - a * a), -2.6 + 2.6 * a * a), (1.7, 2.4, 2.0), 0.45, (14, a * -40, a * -22))
    # Capa em três panos, com a barra mais escura.
    cape = k.joint('Cape', body, (0, 9.6, -3.9))
    for i, x in enumerate((-2.7, 0, 2.7)):
        k.fofo('red', cape, (x, 5.6 - 0.35 * (i == 1), -5.1 - 0.25 * (i == 1)), (2.9, 8.8, 0.7), 0.2, (6, 0, x * 1.6))
        k.fofo('burnt', cape, (x * 1.06, 1.5 - 0.35 * (i == 1), -5.6 - 0.25 * (i == 1)), (2.95, 1.0, 0.75), 0.2, (6, 0, x * 1.6))
    # Elmo de ferro com chifres em três gomos.
    k.fofo('plate', head, (0, 16.1, 0.2), (8.7, 3.8, 7.8), 1.7)
    k.fofo('plate', head, (0, 13.2, -2.1), (9.1, 4.8, 4.0), 1.5)
    k.fofo('iron', head, (0, 15.5, 0.3), (9.1, 1.2, 8.3), 1.5)
    k.fofo('iron', head, (0, 17.1, 0.3), (1.4, 2.6, 8.0), 0.5)
    k.fofo('iron', head, (0, 14.7, 4.3), (1.0, 1.9, 0.7), 0.25)
    for s in (-1, 1):
        for x in (1.4, 3.0):
            k.box('brass', head, (s * x, 15.5, 4.5), (0.55, 0.55, 0.35))
        for (x, y, w, h, g) in ((5.0, 16.7, 1.9, 2.2, -62), (6.4, 18.1, 1.5, 2.6, -28), (6.9, 20.1, 0.95, 2.4, 2)):
            k.fofo('osso', head, (s * x, y, 0.3), (w, h, w), w * 0.25, (0, 0, s * g))
        k.fofo('iron', head, (s * 4.4, 16.2, 0.3), (1.0, 2.3, 2.3), 0.3, (0, 0, s * -28))


# ---- itens de mão: a pegada fica na origem, cabo em +Y, frente em +Z -----------------------------

def semente(k):
    k.fofo('dark', 'root', (0, 0.1, 0), (1.9, 2.9, 1.1), 0.5)
    k.fofo('dark', 'root', (0, 1.7, 0), (1.0, 1.0, 0.75), 0.3)
    for x in (-0.55, 0.0, 0.55):
        k.box('linen', 'root', (x, 0.1, 0), (0.24, 2.3 - 0.5 * abs(x), 1.24))


def espada(k):
    k.fofo('leather', 'root', (0, 0, 0), (0.8, 2.2, 0.8), 0.2)
    k.fofo('brass', 'root', (0, -1.4, 0), (1.2, 1.0, 1.2), 0.35)
    k.fofo('brass', 'root', (0, 1.4, 0), (1.0, 0.8, 3.7), 0.25)
    k.fofo('plate', 'root', (0, 5.0, 0), (0.6, 6.8, 1.5), 0.25)
    k.fofo('steel', 'root', (0, 4.7, 0), (0.8, 5.6, 0.5), 0.15)
    k.fofo('plate', 'root', (0, 8.5, 0), (0.52, 1.3, 1.3), 0.2, (45, 0, 0))


def machado(k):
    k.fofo('wood', 'root', (0, 1.6, 0), (0.8, 9.0, 0.8), 0.2)
    k.fofo('leather', 'root', (0, 0, 0), (1.0, 2.0, 1.0), 0.25)
    k.fofo('iron', 'root', (0, 5.2, 0.1), (1.3, 1.9, 1.6), 0.3)
    k.fofo('plate', 'root', (0, 5.2, 1.6), (0.8, 2.2, 1.9), 0.2)
    k.fofo('plate', 'root', (0, 5.2, 2.9), (0.6, 4.2, 1.3), 0.25)
    k.fofo('iron', 'root', (0, 5.2, -1.2), (0.7, 1.0, 1.4), 0.2)


def _disco(k, mat, z, r, esp, n=8):
    # Tábuas verticais de alturas diferentes: silhueta octogonal sem virar cilindro.
    larg = 2 * r / 5
    for i in range(5):
        x = (i - 2) * larg
        h = 2 * r * (1.0 if abs(i - 2) < 2 else 0.58)
        k.fofo(mat[i % len(mat)], 'root', (x, 0, z), (larg * 0.98, h, esp), 0.2)


def escudo_aco(k):
    """Escudo de cavaleiro: vermelho e claro, com aro de aço e umbo de latão."""
    _disco(k, ('red', 'red', 'linen', 'red', 'red'), 1.5, 3.3, 0.8)
    for s in (-1, 1):
        k.fofo('steel', 'root', (0, s * 3.25, 1.5), (4.4, 0.7, 1.2), 0.2)
        k.fofo('steel', 'root', (s * 3.25, 0, 1.5), (0.7, 4.4, 1.2), 0.2)
        for t in (-1, 1):
            k.fofo('steel', 'root', (s * 2.7, t * 2.7, 1.5), (0.7, 2.1, 1.2), 0.2, (0, 0, s * t * 45))
    k.fofo('brass', 'root', (0, 0, 2.1), (1.9, 1.9, 1.0), 0.5)
    k.box('leather', 'root', (0, 0, 0.75), (0.7, 3.4, 0.5))


def escudo_madeira(k):
    """Broquel de tábuas do guerreiro."""
    _disco(k, ('wood', 'carvc', 'wood'), 1.5, 3.2, 0.8)
    k.fofo('iron', 'root', (0, 1.7, 1.75), (5.6, 0.6, 0.9), 0.15)
    k.fofo('iron', 'root', (0, -1.7, 1.75), (5.6, 0.6, 0.9), 0.15)
    k.fofo('plate', 'root', (0, 0, 2.2), (2.2, 2.2, 1.2), 0.6)
    k.box('leather', 'root', (0, 0, 0.75), (0.7, 3.4, 0.5))


VARIANTES = dict(char_hamster_dourado_01=dourado, char_hamster_dourado_quatro_01=dourado_quatro, char_hamster_malhado_01=malhado, char_hamster_cavaleiro_01=cavaleiro,
                 char_hamster_guerreiro_01=guerreiro, prop_hamster_semente_01=semente, prop_hamster_espada_01=espada,
                 prop_hamster_machado_01=machado, prop_hamster_escudo_aco_01=escudo_aco,
                 prop_hamster_escudo_madeira_01=escudo_madeira)


def build(asset: str):
    k = KitFofo(asset)
    VARIANTES[asset](k)
    return k.b
