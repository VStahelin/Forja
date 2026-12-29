"""Hamsters v2 (28/12/2026): base melhorada e variações de pelagem, corpo e ofício. Os originais seguem em hamsters.py.

O que mudou na forma: volumes em degraus (`monte`, três caixas cruzadas com quina seca) no lugar dos chanfros largos,
cabeça maior e mais quadrada, olhos baixos e limpos, focinho próprio, bochechas em bloco, orelha em degraus com miolo,
tufos de pelo, dedos e punhos. O desenho do pelo (risca, máscara, pontas, manchas) é pintado em hamsters2_pinta.py.

Mesmo esqueleto dos atuais, mais as pálpebras Lid_L/R na cabeça: root > Pelvis > Body > Head > Ear_L/R, Shoulder_* > Wrist_*, Ankle_*; de quatro:
root > Body > Head, Tail, Leg_FL/FR/BL/BR. Cotas de um hamster de 16 unidades, reduzidas por ESCALA. Frente em +Z.

Materiais do pelo: pc corpo, pk cabeça, po orelha, pp pata, cl parte clara. A pelagem de cada um está em PELAGEM.
Itens de mão são modelos separados, com a pegada na origem.
"""
from __future__ import annotations

from itertools import permutations
from math import asin, atan2, cos, degrees, pi, sin, sqrt

from mr_lib.aldeoes import PALETA
from mr_lib.hamsters import ESCALA, KitFofo

PALETA.update(hcaram='c4894f', hcarame='a0683a', hcaramc='cc9355', hneve='cdc5b6', hnevee='a9a194', hnevec='dbd4c6',
              hpreto='383436', hpretoe='262326', hpretoc='4e494a', hsiam='d6c3a0', hsiame='4a3428', hsiamc='e4d6ba',
              hcinzae='524d4b', hcinzac='989087', hchoc='6b4428', hchoce='482d1c', hchocc='8a5c38', hdourm='bd7e42',
              hcremee='b0905f', hcremec='d9c49c', hleite='d8cbb1', hrosac='d39a88', vinho='571f1b')

# base, escuro (dorso e risca), médio (flancos), claro (barriga e bochechas), desenho
PELAGEM = dict(
    dourado=('hdour', 'hdoure', 'hdourm', 'hleite', 'risca'),
    branco=('hneve', 'hnevee', 'hnevec', 'hnevec', 'liso'),
    preto=('hpreto', 'hpretoe', 'hpretoc', 'hleite', 'faixa'),
    siames=('hsiam', 'hsiame', 'hsiamc', 'hsiamc', 'pontas'),
    caramelo=('hcaram', 'hcarame', 'hcaramc', 'hleite', 'risca'),
    cinza=('hcinza', 'hcinzae', 'hcinzac', 'hleite', 'risca'),
    choco=('hchoc', 'hchoce', 'hchocc', 'hleite', 'risca'),
    fuligem=('hcinza', 'hcinzae', 'hcinzac', 'hleite', 'fuligem'),
    creme=('hcreme', 'hcremee', 'hcremec', 'hleite', 'liso'),
    malhado=('hchoc', 'hchoce', 'hchocc', 'hleite', 'manchas'),
    bandado=('hchoc', 'hchoce', 'hchocc', 'hleite', 'faixa'),
)


class Kit2(KitFofo):
    pelagem = 'dourado'
    cab = (0, 12.9, 0.9)
    t = 1.0

    def _folga(self, s):
        # São mais de cem blocos encaixados: uma folga própria por bloco evita faces no mesmo plano.
        f = 0.0011 * (self.n * 37 % 101)
        return tuple(x + f for x in s)

    def box(self, mat, g, c, s, rot=(0, 0, 0)):
        super().box(mat, g, c, self._folga(s), rot)

    def fofo(self, mat, g, c, s, ch, rot=(0, 0, 0)):
        super().fofo(mat, g, c, self._folga(s), ch, rot)

    def bl(self, mat, g, c, s, rot=(0, 0, 0), ch=0.26):
        """Bloco de quina seca."""
        self.fofo(mat, g, c, s, min(ch, min(s) * 0.3), rot)

    def monte(self, mat, g, c, s, p):
        """Volume em degraus: três blocos cruzados. Fica cheio sem perder a cara de bloco."""
        w, h, d = s
        self.bl(mat, g, c, (w, h - 2 * p, d - 2 * p))
        self.bl(mat, g, c, (w - 2 * p, h, d - 2 * p))
        self.bl(mat, g, c, (w - 2 * p, h - 2 * p, d))

    def fofura(self, mat, g, c, s, a, b):
        """Volume redondo em degraus menores: seis blocos, recuos 0, a e b em cada eixo."""
        for i in permutations((0, a, b)):
            self.box(mat, g, c, tuple(s[j] - 2 * i[j] for j in range(3)))

    def cinta(self, mat, g, c, s, p):
        """Faixa em volta de um `monte`: dois blocos cruzados no plano."""
        w, h, d = s
        self.bl(mat, g, c, (w, h, d - 2 * p), ch=0.16)
        self.bl(mat, g, c, (w - 2 * p, h * 0.98, d), ch=0.16)


def cabeca(k, pai, o, t=1.0, orelha=(3.9, 3.9), tufo=True, bochecha=1.0):
    ox, oy, oz = o
    k.cab, k.t = o, t
    P = lambda x, y, z: (ox + x * t, oy + y * t, oz + z * t)
    S = lambda *v: tuple(x * t for x in v)
    head = k.joint('Head', pai, P(0, -2.6, -1.6))
    k.fofura('pk', head, P(0, 0.35, -0.1), S(9.8, 7.9, 8.0), 0.75 * t, 1.9 * t)
    b = bochecha
    for s in (-1, 1):
        # Bochechas cheias, caindo para fora do rosto, com tufos no canto.
        k.fofura('cl', head, P(s * (3.35 + 0.6 * (b - 1)), -2.15, 1.5), S(4.5 * b, 3.5 * b, 5.3), 0.45 * t, 1.05 * t)
        k.bl('cl', head, P(s * 5.45 * (0.5 + b / 2), -2.7, 0.8), S(0.8, 1.2, 1.4), (0, 0, s * 20), 0.16)
        k.bl('cl', head, P(s * 5.1 * (0.5 + b / 2), -1.8, -0.6), S(0.8, 1.3, 1.3), (0, 0, s * 14), 0.16)
        # Olho grande em degraus, baixo e afastado, com dois brilhos.
        k.bl('eye', head, P(s * 2.7, 0.85, 3.7), S(2.25, 1.75, 1.0), (0, s * 6, 0), 0.12)
        k.bl('eye', head, P(s * 2.7, 0.85, 3.72), S(1.65, 2.5, 1.0), (0, s * 6, 0), 0.12)
        k.box('pena', head, P(s * 2.7 - 0.38, 1.4, 4.28), S(0.75, 0.75, 0.3))
        k.box('hrosac', head, P(s * 2.7 + 0.45, 0.2, 4.28), S(0.38, 0.38, 0.3))
        k.bl('cl', head, P(s * 2.45, 2.85, 3.75), S(1.2, 0.55, 0.6), (0, 0, s * -8), 0.12)
        # Orelha em degraus, miolo rosado e tufo claro na base.
        gx, gy = orelha
        ear = k.joint('Ear_' + ('L' if s > 0 else 'R'), head, P(s * (gx - 0.3), gy - 0.6, -0.6))
        g = (0, s * 14, s * -14)
        c, si = cos(14 * pi / 180), sin(14 * pi / 180)
        E = lambda x, y, z: P(s * (gx + x * c + y * si), gy + 0.7 - x * si + y * c, z - 0.6)
        k.bl('po', ear, E(0, 0, 0), S(3.6, 2.3, 1.05), g)
        k.bl('po', ear, E(0, 0.05, 0), S(2.4, 3.5, 1.0), g)
        k.bl('hrosa', ear, E(0, -0.25, 0.42), S(2.3, 1.5, 0.5), g, 0.12)
        k.bl('hrosa', ear, E(0, -0.1, 0.42), S(1.7, 2.2, 0.5), g, 0.12)
        k.box('hrosae', ear, E(0, -0.75, 0.56), S(1.0, 1.0, 0.4), g)
        for j in (0, 1, 2):
            k.box('pena', head, P(s * 5.7, -1.0 - 0.75 * j, 3.6), S(2.3 - 0.3 * abs(j - 1), 0.14, 0.14), (0, s * 20, s * (12 - 12 * j)))
    # Focinho: risca clara que afina para cima, duas almofadas, nariz, boca e dentinhos.
    k.bl('cl', head, P(0, 0.4, 3.85), S(1.9, 1.9, 0.9), ch=0.14)
    k.bl('cl', head, P(0, 1.75, 3.75), S(1.2, 2.2, 0.7), ch=0.14)
    for s in (-1, 1):
        k.bl('cl', head, P(s * 1.0, -1.35, 4.2), S(2.1, 1.7, 2.3), ch=0.24)
        k.bl('cl', head, P(s * 0.95, -1.35, 4.35), S(1.5, 2.1, 2.1), ch=0.2)
        k.box('pena', head, P(s * 0.27, -2.5, 4.95), S(0.48, 1.05, 0.4))
        for a, b2 in ((1.1, -1.0), (1.45, -1.6)):
            k.box('hrosae', head, P(s * a, b2, 5.38), S(0.2, 0.2, 0.2))
    k.bl('cl', head, P(0, -2.75, 3.3), S(3.0, 1.5, 2.6), ch=0.2)
    k.bl('hrosa', head, P(0, -0.35, 5.2), S(1.5, 0.75, 0.9), ch=0.16)
    k.bl('hrosa', head, P(0, -0.7, 5.15), S(0.9, 0.7, 0.8), ch=0.14)
    k.box('hrosae', head, P(0, -1.4, 5.0), S(0.26, 1.3, 0.7))
    k.box('hrosae', head, P(0, -2.05, 4.75), S(1.3, 0.5, 0.6))
    if tufo:
        k.bl('pk', head, P(-0.5, 4.2, 1.2), S(1.1, 1.3, 1.4), (-22, 0, 14))
        k.bl('pk', head, P(0.65, 4.1, 0.6), S(1.0, 1.0, 1.4), (-14, 0, -16))
        k.bl('pk', head, P(0, 4.0, -0.9), S(2.0, 0.7, 1.7), (-8, 0, 0))
    # Pálpebras: ficam escondidas dentro da cabeça e avançam em Z para fechar o olho (PISCA, em hamsters2_anima.py).
    # Numeração à parte, para não mudar o tom nem a folga dos outros blocos.
    n, k.n = k.n, 900
    cilio = 'hcinzac' if k.pelagem == 'preto' else 'eye'
    for s, l in ((1, 'L'), (-1, 'R')):
        lid = k.joint('Lid_' + l, head, P(s * 2.7, 0.85, 1.9))
        k.bl('pk', lid, P(s * 2.7, 0.88, 1.9), S(2.5, 2.7, 0.6), ch=0.12)
        k.box(cilio, lid, P(s * 2.7, 0.1, 2.16), S(1.9, 0.34, 0.3))
        for j in (-1, 1):
            k.box(cilio, lid, P(s * 2.7 + j * 0.98, 0.4, 2.16), S(0.34, 0.4, 0.3))
    k.n = n
    return head


def braco(k, lado, ombro, mao, mat='pp', luva=None, punho=None, grosso=2.3):
    s = 1 if lado == 'L' else -1
    ombro, mao = (s * ombro[0],) + tuple(ombro[1:]), (s * mao[0],) + tuple(mao[1:])
    sh = k.joint('Shoulder_' + lado, 'Body', ombro)
    d = [mao[i] - ombro[i] for i in range(3)]
    L = sqrt(sum(x * x for x in d))
    u = [-x / L for x in d]
    giro = (degrees(asin(u[2])), 0, degrees(atan2(-u[0], u[1])))
    em = lambda f: [ombro[i] + d[i] * f for i in range(3)]
    k.bl(mat, sh, em(0.16), (grosso * 1.12, L * 0.5, grosso * 1.22), giro)
    k.bl(mat, sh, em(0.55), (grosso * 0.94, L * 0.55, grosso), giro)
    k.bl(punho or mat, sh, em(0.82), (grosso * (1.06 if punho else 0.86), L * 0.2, grosso * (1.12 if punho else 0.9)), giro, 0.16)
    wr = k.joint('Wrist_' + lado, sh, mao)
    m = luva or 'hrosa'
    k.bl(m, wr, mao, (1.75, 1.45, 1.6))
    for j in (-1, 0, 1):
        k.box(m, wr, (mao[0] + j * 0.56, mao[1] - 0.25, mao[2] + 0.9), (0.44, 0.8, 0.55))
    k.box(m, wr, (mao[0] - s * 0.95, mao[1] + 0.35, mao[2] + 0.35), (0.5, 0.5, 0.8))
    return sh, wr


def em_pe(k, pel, mao=(1.5, 7.4, 5.9), ombro=(3.3, 8.9, 2.2), g=(1, 1, 1), t=1.0, manga='pp', luva=None, punho=None, pes=None, vestido=False, **cab):
    """Sentado nas patas de trás. `g` engorda ou encolhe o corpo em x, y, z. `vestido` tira os tufos que furariam a roupa."""
    k.pelagem = pel
    C = lambda x, y, z: (x * g[0], y * g[1], z * g[2])
    pelvis = k.joint('Pelvis', 'root', (0, 1.0, 0))
    body = k.joint('Body', pelvis, C(0, 2.2, -0.5))
    k.fofura('pc', body, C(0, 4.3, -0.5), C(11.2, 7.8, 9.8), 1.0, 2.3)
    k.fofura('pc', body, C(0, 8.3, 0.1), C(8.2, 6.0, 7.6), 0.8, 1.7)
    # Barriga e peito claros, em degraus, com mechas invadindo os lados.
    for w, h, z in ((7.2, 3.0, 3.68), (6.2, 4.8, 3.8), (4.6, 6.4, 3.88)):
        k.bl('cl', body, C(0, 4.0, z), C(w, h, 1.9), ch=0.2)
    k.bl('cl', body, C(0, 8.4, 3.15), C(5.6, 3.6, 1.8), ch=0.2)
    for x, y, r in ((-1.7, 9.4, 14), (0, 9.0, 0), (1.7, 9.4, -14), (-0.9, 7.9, 8), (0.9, 7.9, -8), (0, 6.9, 0)):
        k.bl('cl', body, C(x, y, 4.0), (1.5, 1.7, 0.8), (-12, 0, r), 0.18)
    # Tufos nos flancos e no dorso.
    for s in () if vestido else (-1, 1):
        for y, z, a in ((6.4, -1.6, 20), (7.8, -1.8, 16)):
            k.bl('pc', body, C(s * (4.75 if y < 7 else 4.05), y, z), (0.8, 1.6, 1.5), (0, 0, s * a))
    for y, z in () if vestido else ((9.6, -3.7), (7.6, -4.45), (5.2, -5.1)):
        k.bl('pc', body, C(0, y, z), (2.6, 1.9, 0.9), (16, 0, 0))
    k.bl('pc', body, C(0, 2.2, -5.0), (2.4, 1.7, 1.5), (-10, 0, 0))
    k.bl('po' if pel == 'siames' else 'hrosa', body, C(0, 1.7, -5.9), (1.1, 1.0, 1.6), (-14, 0, 0))
    for lado, s in (('L', 1), ('R', -1)):
        k.fofura('pc', pelvis, C(s * 4.0, 2.9, 0.9), (3.8, 4.9 * g[1], 6.0), 0.4, 1.0)
        k.bl('pc', pelvis, C(s * 3.9, 1.0, 2.6), (3.0, 1.2, 3.0))
        ax = s * 2.9 * g[0]
        an = k.joint('Ankle_' + lado, pelvis, (ax, 0.6, 2.4 * g[2]))
        m = pes or ('pp' if pel == 'siames' else 'hrosa')
        z = 4.1 * g[2]
        k.bl(m, an, (ax, 0.58, z), (2.4, 1.1, 3.6), (0, s * 10, 0))
        if not pes:
            k.bl('pp', an, (ax - s * 0.1, 1.05, z - 0.9), (2.1, 0.8, 1.9), (0, s * 10, 0))
        for j in (-1, 0, 1):
            k.box(m, an, (ax + s * 0.32 + j * 0.76, 0.46, z + 1.95 - 0.12 * abs(j)), (0.6, 0.8, 1.0), (0, s * 10, 0))
        braco(k, lado, C(*ombro), C(*mao), manga, luva, punho)
    k.b_alto = 10.35 * g[1] + 2.55 * t
    cabeca(k, body, (0, k.b_alto, 0.9 * g[2]), t, **cab)


def de_quatro(k, pel, t=0.96):
    k.pelagem = pel
    body = k.joint('Body', 'root', (0, 4.8, -0.4))
    k.fofura('pc', body, (0, 5.6, -3.0), (10.6, 8.2, 8.8), 0.75, 1.8)
    k.fofura('pc', body, (0, 5.6, 2.0), (9.0, 7.0, 7.6), 0.6, 1.4)
    k.bl('cl', body, (0, 2.95, -0.4), (6.8, 2.2, 11.4))
    k.bl('cl', body, (0, 3.6, 5.0), (5.0, 3.4, 1.8))
    for s in (-1, 1):
        for x, y, z in ((5.0, 6.4, -4.6), (5.05, 5.0, -1.4), (4.35, 6.4, 1.6)):
            k.bl('pc', body, (s * x, y, z), (0.9, 1.7, 1.9), (0, 0, s * 12))
    for y, z in ((9.4, -1.2), (9.5, -3.6), (8.6, -6.2)):
        k.bl('pc', body, (0, y, z), (2.6, 0.9, 1.9), (12, 0, 0))
    tail = k.joint('Tail', body, (0, 4.8, -6.8))
    k.bl('pc', tail, (0, 4.9, -7.1), (2.3, 1.8, 1.2))
    k.bl('hrosa', tail, (0, 4.7, -7.9), (1.1, 1.0, 1.7), (-20, 0, 0))
    for nome, s, z in (('FL', 1, 2.9), ('FR', -1, 2.9), ('BL', 1, -3.8), ('BR', -1, -3.8)):
        tras = z < 0
        x = s * (3.7 if tras else 2.8)
        leg = k.joint('Leg_' + nome, body, (x, 3.4, z))
        if tras:
            k.fofura('pc', leg, (x, 3.0, z), (3.5, 4.6, 5.2), 0.4, 0.9)
        else:
            k.bl('pp', leg, (x, 2.6, z), (2.4, 3.4, 2.6))
        k.bl('hrosa', leg, (x, 0.55, z + 0.8), (2.0, 1.05, 3.2 if tras else 2.4))
        for j in (-1, 0, 1):
            k.box('hrosa', leg, (x + j * 0.64, 0.44, z + (2.65 if tras else 2.2)), (0.5, 0.74, 0.8))
    cabeca(k, body, (0, 8.3, 6.4), t)


# ---- pelagens e corpos ---------------------------------------------------------------------------

def dourado(k):
    em_pe(k, 'dourado')


def dourado_quatro(k):
    de_quatro(k, 'dourado')


def branco(k):
    em_pe(k, 'branco')


def preto_branco(k):
    de_quatro(k, 'preto')


def siames(k):
    em_pe(k, 'siames')


def gordinho(k):
    """Caramelo de barriga clara, bem mais largo, com pneuzinho e bochecha de quem guardou comida."""
    em_pe(k, 'caramelo', g=(1.5, 1.0, 1.32), mao=(2.0, 7.2, 5.4), ombro=(2.9, 8.7, 2.0), bochecha=1.22)
    # Pança em degraus, passando da linha das bochechas, e pneus nos lados.
    for w, h, z in ((9.6, 2.6, 5.6), (8.2, 4.4, 5.75), (6.0, 5.8, 5.7), (6.6, 2.4, 6.4), (4.8, 3.6, 6.3)):
        k.box('cl', 'Body', (0, 3.7, z), (w, h, 1.6))
    for s in (-1, 1):
        k.fofura('pc', 'Body', (s * 7.5, 3.9, -0.6), (3.0, 4.6, 7.4), 0.5, 1.1)


def filhote(k):
    """Cinza, cabeça grande para o corpo. O kit já vem menor (ver ESCALAS)."""
    em_pe(k, 'cinza', g=(0.84, 0.72, 0.84), t=1.06, mao=(1.6, 7.2, 6.3), ombro=(3.6, 8.8, 2.4))


# ---- ofícios -------------------------------------------------------------------------------------

ARMADO = dict(vestido=True, mao=(5.4, 6.8, 4.2), ombro=(4.2, 9.2, 1.2))


def _avental(k, mat, borda, z=0.0):
    b = 'Body'
    k.bl(mat, b, (0, 3.9, 4.75 + z), (7.2, 5.6, 0.6), ch=0.14)
    k.bl(borda, b, (0, 1.25, 4.85 + z), (7.3, 0.7, 0.62), ch=0.14)
    k.bl(mat, b, (0, 7.9, 4.55 + z), (5.0, 3.4, 0.6), (-4, 0, 0), 0.14)
    k.bl(borda, b, (0, 9.5, 4.5 + z), (5.1, 0.55, 0.66), (-4, 0, 0), 0.14)
    k.cinta(borda, b, (0, 6.5, -0.4), (11.9, 0.9, 10.6), 1.3)
    for s in (-1, 1):
        k.bl(borda, b, (s * 2.7, 10.35, 3.6), (0.8, 2.4, 0.6), (-34, 0, 0), 0.12)
        k.bl(borda, b, (s * 1.0, 6.4, -5.4), (1.5, 1.0, 0.6), (0, 0, s * 24), 0.12)      # laço nas costas
        k.bl(borda, b, (s * 0.7, 5.1, -5.45), (0.6, 1.9, 0.4), (0, 0, s * 12), 0.1)


def _lenco(k, mat, y=9.9, z=4.9):
    k.cinta(mat, 'Body', (0, y, 0.2), (9.8, 1.5, 8.8), 1.0)
    k.bl(mat, 'Body', (0, y - 1.3, z), (1.5, 1.3, 0.9), ch=0.16)
    for s in (-1, 1):
        k.bl(mat, 'Body', (s * 1.0, y - 2.5, z), (1.2, 1.9, 0.5), (0, 0, s * 24), 0.12)


def padeiro(k):
    em_pe(k, 'caramelo', manga='linen', punho='white', tufo=False, **ARMADO)
    b, h = 'Body', 'Head'
    k.cinta('linen', b, (0, 8.6, 0.1), (9.3, 3.6, 8.1), 0.95)
    _avental(k, 'white', 'linen')
    k.bl('linen', b, (0, 3.7, 5.15), (3.6, 2.2, 0.5), ch=0.12)
    k.bl('white', b, (0, 4.75, 5.22), (3.7, 0.45, 0.5), ch=0.1)
    k.bl('wood', b, (1.0, 5.4, 5.2), (0.5, 2.3, 0.3), (0, 0, -8), 0.08)      # colher no bolso
    k.bl('wood', b, (1.15, 6.7, 5.25), (0.95, 1.1, 0.4), (0, 0, -8), 0.12)
    _lenco(k, 'red', 9.9, 5.2)
    # Touca: faixa e copa estufada em gomos.
    y = k.cab[1]
    k.cinta('linen', h, (0, y + 4.5, 0.7), (6.4, 1.8, 6.2), 0.7)
    k.monte('white', h, (0, y + 7.0, 0.5), (6.6, 3.2, 6.4), 0.8)
    for x, z, w, dy in ((-2.7, 1.8, 3.2, 0), (2.7, 1.6, 3.3, 0.2), (-2.4, -1.6, 3.4, 0.3), (2.6, -1.5, 3.1, -0.1), (0, 2.9, 3.0, 0.2), (0.3, 0, 3.6, 1.5)):
        k.bl('white', h, (x, y + 7.1 + dy, z + 0.4), (w, 2.9, w), (0, x * 5, x * -3))


def ferreiro(k):
    em_pe(k, 'fuligem', luva='leather', punho='dark', tufo=False, **ARMADO)
    b, h = 'Body', 'Head'
    _avental(k, 'leather', 'dark')
    for s in (-1, 1):
        for y in (2.0, 3.9, 5.7):
            k.box('brass', b, (s * 3.1, y, 5.1), (0.5, 0.5, 0.3))
        k.box('brass', b, (s * 2.0, 9.4, 4.9), (0.6, 0.6, 0.3))
    k.bl('dark', b, (-1.3, 3.6, 5.2), (2.6, 2.4, 0.6), ch=0.14)              # bolso com alicate
    for s in (-1, 1):
        k.bl('iron', b, (-1.3 + s * 0.45, 5.2, 5.35), (0.4, 2.2, 0.4), (0, 0, s * 12), 0.1)
    k.bl('brass', b, (0, 6.5, 5.1), (1.8, 1.5, 0.7), ch=0.2)
    k.bl('iron', b, (0, 6.5, 5.45), (0.9, 0.7, 0.5), ch=0.12)
    # Óculos de forja na testa, com tira de couro.
    y, z = k.cab[1], k.cab[2]
    k.cinta('leather', h, (0, y + 2.9, z), (10.6, 1.1, 8.5), 1.05)
    for s in (-1, 1):
        x = s * 1.75
        k.bl('brass', h, (x, y + 3.5, z + 4.35), (2.9, 1.9, 1.2), (-14, 0, 0))
        k.bl('brass', h, (x, y + 3.5, z + 4.3), (1.9, 2.8, 1.2), (-14, 0, 0))
        k.bl('lente', h, (x, y + 3.55, z + 4.95), (1.6, 1.6, 0.5), (-14, 0, 0))
        k.box('pena', h, (x - 0.35, y + 3.95, z + 5.22), (0.45, 0.45, 0.16), (-14, 0, 0))
        k.bl('iron', 'Shoulder_' + ('L' if s > 0 else 'R'), (s * 4.9, 9.7, 1.1), (2.9, 1.4, 3.4), (0, 0, s * -20))
        k.box('brass', 'Shoulder_' + ('L' if s > 0 else 'R'), (s * 5.3, 9.9, 2.95), (0.5, 0.5, 0.3))
    k.bl('brass', h, (0, y + 3.4, z + 4.6), (0.9, 0.6, 0.7), (-14, 0, 0), 0.12)
    for i, x in enumerate((-1.6, -0.5, 0.6, 1.6)):                            # topete espetado
        k.bl('pk', h, (x, y + 4.7 - 0.25 * abs(x), z - 0.4), (1.0, 1.9, 1.5), (-16, 0, -10 * x), 0.2)


def bardo(k):
    em_pe(k, 'dourado', manga='blue', punho='ouro', tufo=False, vestido=True, mao=(3.5, 6.6, 6.4), ombro=(4.2, 9.2, 1.4))
    b, h = 'Body', 'Head'
    k.monte('green', b, (0, 7.3, 0.05), (9.7, 4.6, 8.7), 1.0)
    k.bl('mustard', b, (0, 7.3, 4.35), (1.0, 4.4, 0.5), ch=0.12)
    for y in (6.0, 7.3, 8.6):
        k.box('ouro', b, (0, y, 4.68), (0.55, 0.55, 0.25))
    k.cinta('leather', b, (0, 5.2, -0.4), (11.9, 1.0, 10.6), 1.3)
    for i in range(6):                                                        # barra em bicos
        k.bl('green' if i % 2 else 'mustard', b, (-4.5 + 1.8 * i, 3.9, 4.95 if 0 < i < 5 else 4.35), (1.75, 2.0, 0.6), (4, 0, 0), 0.12)
    for i in range(7):                                                        # gola tufada
        a = i / 6 * 2 - 1
        k.bl('white' if i % 2 else 'linen', b, (a * 4.0, 10.3, 4.0 - 2.3 * a * a), (1.6, 1.0, 1.4), (12, a * 40, 0), 0.16)
    for i, x in enumerate((-3.1, 0, 3.1)):                                    # capa por fora do cinto
        k.bl('red', b, (x, 6.2, -5.75 - 0.35 * (i == 1)), (3.2, 8.4, 0.7), (9, 0, x * 1.4), 0.14)
        k.bl('ouro', b, (x * 1.04, 2.1, -6.42 - 0.35 * (i == 1)), (3.25, 0.6, 0.75), (9, 0, x * 1.4), 0.1)
    k.bl('burnt', b, (0, 10.0, -4.7), (8.6, 1.3, 1.6), ch=0.2)
    for s in (-1, 1):
        k.bl('ouro', b, (s * 3.6, 9.9, -5.4), (1.1, 1.1, 0.5), (0, 0, 45), 0.14)

    # Boina caída para um lado, com pena.
    y, z = k.cab[1], k.cab[2]
    k.cinta('mustard', h, (0.3, y + 4.1, z), (6.6, 0.9, 6.6), 0.7)
    k.monte('green', h, (0.9, y + 5.1, z - 0.1), (8.0, 1.9, 7.6), 0.8)
    k.bl('green', h, (3.2, y + 4.9, z + 0.4), (3.0, 1.7, 5.6), (0, 0, -22))
    k.bl('ouro', h, (-2.2, y + 4.7, z + 3.7), (1.3, 1.3, 0.6), (0, 0, 45), 0.16)
    for i in range(5):
        k.bl('pena' if i < 4 else 'red', h, (-2.7 - 0.75 * i, y + 5.7 + 1.1 * i - 0.12 * i * i, z + 3.0 - 0.9 * i), (1.25 - 0.1 * i, 1.6, 0.4), (-20, 0, 30 + 5 * i), 0.1)


def mago(k):
    em_pe(k, 'branco', manga='roxo', punho='ouro', tufo=False, orelha=(5.0, 1.5), **ARMADO)
    b, h = 'Body', 'Head'
    # Túnica em degraus, barra dourada e faixa.
    k.monte('roxo', b, (0, 4.1, -0.3), (12.7, 6.4, 11.4), 1.1)
    k.monte('roxo', b, (0, 8.5, 0.1), (9.5, 4.6, 8.4), 1.0)
    k.cinta('ouro', b, (0, 1.4, -0.4), (12.9, 0.7, 11.6), 1.1)
    k.cinta('purple', b, (0, 6.9, -0.3), (12.2, 1.2, 11.0), 1.2)
    k.bl('navy', b, (0, 4.0, 5.45), (3.2, 5.0, 0.6), ch=0.14)
    k.bl('navy', b, (0, 8.4, 4.3), (2.6, 3.2, 0.6), ch=0.14)
    for x, y in ((0, 5.0), (-0.8, 3.0), (0.8, 2.3)):
        k.box('ouro', b, (x, y, 5.8), (0.7, 0.7, 0.25), (0, 0, 45))
    k.bl('ouro', b, (0, 6.9, 5.3), (1.7, 1.6, 0.6), ch=0.2)
    k.bl('gem', b, (0, 6.9, 5.6), (0.9, 0.9, 0.4), (0, 0, 45), 0.12)
    for s in (-1, 1):
        k.bl('roxo', 'Shoulder_' + ('L' if s > 0 else 'R'), (s * 5.2, 7.7, 3.3), (3.2, 2.5, 3.0), (30, 0, 0))   # manga larga
        k.bl('ouro', 'Shoulder_' + ('L' if s > 0 else 'R'), (s * 5.3, 7.15, 4.3), (3.3, 2.6, 0.6), (30, 0, 0), 0.12)
    # Chapéu: aba em degraus e cone torto em cinco gomos.
    y, z = k.cab[1], k.cab[2]
    k.cinta('roxo', h, (0, y + 3.75, z - 0.2), (13.0, 0.8, 11.6), 1.6)
    k.cinta('purple', h, (0, y + 3.35, z - 0.2), (11.4, 0.5, 10.2), 1.4)
    k.cinta('ouro', h, (0, y + 4.7, z - 0.3), (8.3, 1.2, 7.8), 0.9)
    for i, (w, dy, x, dz, r) in enumerate(((7.6, 6.0, 0, -0.3, 0), (6.1, 7.9, 0.1, -0.5, -3), (4.6, 9.7, 0.4, -0.9, -8), (3.2, 11.3, 1.0, -1.5, -20), (2.0, 12.4, 2.2, -2.1, -48))):
        k.bl('roxo' if i % 2 == 0 else 'purple', h, (x, y + dy, z + dz), (w, 2.3, w * 0.95), (-3 * i, 0, r), 0.3)
    k.bl('ouro', h, (3.2, y + 12.0, z - 2.3), (1.1, 1.1, 1.1), (0, 0, 45), 0.2)
    k.bl('gem', h, (0, y + 4.7, z + 3.75), (1.3, 1.3, 0.6), (0, 0, 45), 0.2)
    for x, dy, dz in ((-1.9, 6.4, 3.35), (1.7, 7.6, 2.4), (-0.7, 8.6, 2.3)):
        k.box('ouro', h, (x, y + dy, z + dz), (0.9, 0.9, 0.3), (-6, 0, 45))
    # Sobrancelhas e barbicha de sábio.
    for s in (-1, 1):
        k.bl('pena', h, (s * 3.1, y + 2.35, z + 4.5), (2.7, 0.75, 0.9), (0, 0, s * -10), 0.16)
    for x, l in ((-0.9, 1.9), (0, 2.9), (0.9, 1.9)):
        k.bl('pena', h, (x, y - 3.2 - l / 2, z + 4.3), (0.95, l, 0.9), (-8, 0, x * 6), 0.18)


def arqueiro(k):
    em_pe(k, 'malhado', manga='moss', punho='leather', tufo=False, orelha=(4.9, 2.6), **ARMADO)
    b, h = 'Body', 'Head'
    k.monte('moss', b, (0, 7.5, 0.05), (9.6, 5.0, 8.6), 1.0)
    k.cinta('leather', b, (0, 5.2, -0.4), (11.9, 1.1, 10.6), 1.3)
    k.bl('brass', b, (0, 5.2, 5.0), (1.7, 1.6, 0.6), ch=0.2)
    for i in range(5):
        k.bl('green' if i % 2 else 'moss', b, (-4.2 + 2.1 * i, 3.8 - 0.3 * (i % 2), 4.95 if 0 < i < 4 else 4.35), (2.05, 2.2, 0.6), (4, 0, 0), 0.12)
    k.bl('leather', b, (0, 7.5, 4.75), (1.1, 7.6, 0.5), (0, 0, 46), 0.12)
    k.box('brass', b, (-0.9, 8.4, 5.05), (0.8, 0.8, 0.3), (0, 0, 46))
    k.bl('leather', b, (-3.7, 4.2, 5.0), (1.9, 2.0, 1.2))                    # bolsinha
    k.bl('dark', b, (-3.7, 4.95, 5.15), (2.0, 0.8, 1.2), ch=0.14)
    # Capuz verde: fundo, topo, lados e a ponta caída atrás.
    y, z = k.cab[1], k.cab[2]
    k.bl('green', h, (0, y + 3.6, z - 0.3), (9.0, 2.0, 7.9))
    k.bl('green', h, (0, y + 4.5, z - 0.8), (6.8, 1.3, 6.0))
    k.bl('green', h, (0, y + 0.3, z - 3.2), (10.8, 7.4, 3.0))
    k.bl('moss', h, (0, y + 3.2, z + 3.75), (8.2, 1.3, 1.1), (-10, 0, 0))
    k.bl('green', h, (0, y + 3.4, z - 4.9), (5.2, 4.0, 2.2), (-26, 0, 0))
    k.bl('green', h, (0.2, y + 2.4, z - 6.2), (3.2, 3.0, 1.9), (-50, 0, 0))
    k.bl('moss', h, (0.3, y + 0.9, z - 7.1), (1.8, 2.2, 1.4), (-20, 0, 0))
    for s in (-1, 1):
        k.bl('green', h, (s * 5.05, y - 0.6, z - 1.2), (1.2, 5.0, 3.4), (0, 0, s * 4))
        k.bl('moss', h, (s * 4.55, y + 2.4, z + 2.4), (1.4, 1.9, 2.4), (0, 0, s * 20))
    k.cinta('green', b, (0, 10.5, 0.1), (9.9, 1.6, 8.6), 1.0)
    k.bl('brass', b, (0, 10.4, 4.5), (1.2, 1.2, 0.6), (0, 0, 45), 0.18)
    # Pena vermelha no capuz.
    for i in range(3):
        k.bl('red', h, (-3.6 - 0.35 * i, y + 4.6 + 1.2 * i, z + 1.2 - 1.0 * i), (0.4, 1.7, 1.3 - 0.2 * i), (-34, 0, 14), 0.1)
    # Aljava atravessada nas costas, com as penas saindo ao lado do capuz.
    g = (6, 0, 24)
    A = lambda x, y: (-2.6 - 0.407 * y + 0.914 * x, 7.6 + 0.914 * y + 0.407 * x, -6.3)
    k.bl('leather', b, A(0, 0), (2.9, 7.4, 2.7), g)
    k.bl('dark', b, A(0, 3.6), (3.3, 1.0, 3.1), g, 0.16)
    k.bl('brass', b, A(0, -3.4), (3.2, 0.8, 3.0), g, 0.14)
    k.bl('moss', b, A(0, 0.4), (3.1, 1.2, 2.9), g, 0.12)
    for x, d, l in ((-0.9, 0.5, 0), (0.0, -0.6, 1.1), (0.9, 0.5, 0.5)):
        c, m = A(x, 5.3 + l), 'pena' if l else 'red'
        k.box('wood', b, (c[0], c[1], c[2] + d), (0.34, 3.2, 0.34), g)
        c = A(x, 6.6 + l)
        k.box(m, b, (c[0], c[1], c[2] + d), (1.1, 1.7, 0.22), g)
        k.box(m, b, (c[0], c[1], c[2] + d), (0.22, 1.7, 1.1), g)


def mercador(k):
    em_pe(k, 'creme', manga='linen', punho='ochre', tufo=False, orelha=(4.4, 3.0), g=(1.08, 1, 1.05), **ARMADO)
    b, h = 'Body', 'Head'
    # Colete aberto, cinto e bolsas.
    for s in (-1, 1):
        k.bl('burnt', b, (s * 4.0, 7.2, 0.0), (3.6, 5.2, 9.4))
        k.bl('red', b, (s * 3.1, 7.0, 4.55), (2.0, 5.2, 0.7), (0, 0, s * 5), 0.14)
        k.bl('ouro', b, (s * 2.05, 7.0, 4.7), (0.4, 5.2, 0.7), (0, 0, s * 5), 0.1)
    k.bl('red', b, (0, 7.2, -4.5), (7.2, 5.4, 0.9))
    k.cinta('leather', b, (0, 4.5, -0.45), (12.9, 1.1, 11.2), 1.3)
    k.bl('brass', b, (0, 4.5, 4.95), (1.8, 1.6, 0.6), ch=0.2)
    for x, m in ((-3.4, 'ochre'), (3.5, 'leather')):
        k.monte(m, b, (x, 3.0, 4.9), (2.6, 2.6, 2.0), 0.4)
        k.bl('dark', b, (x, 4.3, 5.0), (1.5, 0.5, 1.3), ch=0.12)
    k.box('ouro', b, (-3.4, 4.75, 5.4), (0.9, 0.8, 0.3), (0, 0, 14))
    # Mochilão: corpo, tampa, bolso, manta enrolada, panela e pergaminhos.
    z = -7.4
    k.monte('leather', b, (0, 6.6, z), (8.6, 8.4, 4.8), 0.7)
    k.bl('dark', b, (0, 10.3, z - 0.2), (8.8, 1.5, 5.2))
    k.bl('dark', b, (0, 8.9, z - 2.6), (6.6, 2.6, 0.6), ch=0.14)
    k.bl('leather', b, (0, 4.8, z - 2.8), (5.2, 3.2, 1.3))
    for s in (-1, 1):
        k.bl('ochre', b, (s * 2.3, 7.4, z - 2.75), (0.7, 5.4, 0.5), ch=0.1)
        k.box('brass', b, (s * 2.3, 7.2, z - 3.1), (1.0, 0.9, 0.3))
        k.bl('leather', b, (s * 2.9, 9.4, 3.75), (1.0, 3.8, 0.6), (-14, 0, 0), 0.12)     # alças
        k.bl('leather', b, (s * 2.9, 11.0, -0.6), (1.0, 0.7, 8.4), ch=0.12)
    k.bl('green', b, (0, 12.2, z), (10.6, 2.6, 2.6), (45, 0, 0), 0.4)
    k.bl('green', b, (0, 12.2, z), (10.4, 2.6, 2.6), (0, 0, 0), 0.4)
    for s in (-1, 1):
        k.bl('mustard', b, (s * 3.0, 12.2, z), (0.8, 2.9, 2.9), ch=0.4)
        k.box('linen', b, (s * 5.3, 12.2, z), (0.3, 1.5, 1.5), (45, 0, 0))
    k.bl('iron', b, (5.3, 7.4, z), (1.5, 3.2, 3.2), ch=0.4)
    k.bl('dark', b, (6.1, 7.4, z), (0.4, 2.3, 2.3), ch=0.12)
    k.bl('iron', b, (5.4, 10.0, z), (0.6, 2.4, 0.6), ch=0.12)
    for i, dz in enumerate((-0.8, 0.5)):
        k.bl('perg', b, (-5.2, 9.0 + 0.8 * i, z + dz * 1.4), (1.3, 7.0, 1.3), (0, 0, 8), 0.3)
        k.bl('red', b, (-5.2, 8.6 + 0.8 * i, z + dz * 1.4), (1.5, 0.6, 1.5), (0, 0, 8), 0.14)
    # Chapéu de aba com fita.
    y, z = k.cab[1], k.cab[2]
    k.cinta('ochre', h, (0, y + 3.9, z), (11.6, 0.7, 10.6), 1.5)
    k.bl('ochre', h, (0, y + 4.1, z + 4.6), (6.4, 0.6, 2.0), (-14, 0, 0), 0.14)
    k.monte('ochre', h, (0, y + 5.7, z - 0.2), (6.8, 3.6, 6.4), 0.6)
    k.cinta('red', h, (0, y + 4.75, z - 0.2), (7.1, 1.0, 6.7), 0.6)
    k.bl('ouro', h, (2.0, y + 4.8, z + 3.2), (1.3, 1.3, 0.5), ch=0.2)
    _lenco(k, 'blue', 9.9)


def vigia(k):
    em_pe(k, 'choco', manga='iron', punho='leather', luva='leather', tufo=False, orelha=(5.0, 1.6), **ARMADO)
    b, h = 'Body', 'Head'
    k.monte('iron', b, (0, 7.4, 0.05), (9.7, 5.2, 8.7), 1.0)
    for i in range(5):                                                       # barra de escamas
        k.bl('steel' if i % 2 else 'iron', b, (-4.2 + 2.1 * i, 4.0, 4.85 if 0 < i < 4 else 4.3), (2.0, 1.9, 0.7), (4, 0, 0), 0.14)
        k.bl('steel' if i % 2 else 'iron', b, (-4.2 + 2.1 * i, 4.0, -5.6 if 0 < i < 4 else -4.8), (2.0, 1.9, 0.7), (-4, 0, 0), 0.14)
    k.bl('navy', b, (0, 7.0, 4.6), (5.0, 6.0, 0.6), ch=0.14)
    k.bl('navy', b, (0, 2.7, 5.15), (4.8, 3.4, 0.6), ch=0.14)
    k.bl('ouro', b, (0, 1.15, 5.25), (4.9, 0.55, 0.62), ch=0.1)
    # Brasão: lanterninha.
    k.bl('ouro', b, (0, 7.7, 4.95), (1.8, 2.1, 0.4), ch=0.12)
    k.box('fogo', b, (0, 7.6, 5.17), (0.9, 1.1, 0.2))
    k.box('ouro', b, (0, 9.1, 4.95), (0.8, 0.6, 0.35))
    k.cinta('leather', b, (0, 5.3, -0.4), (11.9, 1.1, 10.6), 1.3)
    k.bl('brass', b, (0, 5.3, 5.05), (1.7, 1.6, 0.6), ch=0.2)
    # Chifre de alarme no cinto.
    for x, y, w, r in ((-4.2, 4.0, 1.7, 20), (-5.0, 3.0, 1.3, 50), (-5.9, 2.7, 0.9, 80)):
        k.bl('osso', b, (x, y, 3.9), (w, 1.7, w), (0, 0, r), 0.2)
    k.bl('brass', b, (-3.75, 4.8, 3.9), (1.9, 0.5, 1.9), (0, 0, 20), 0.12)
    for s in (-1, 1):
        sh = 'Shoulder_' + ('L' if s > 0 else 'R')
        k.bl('plate', sh, (s * 5.0, 9.6, 1.0), (3.5, 1.7, 4.4), (0, 0, s * -18))
        k.bl('steel', sh, (s * 5.6, 8.4, 1.1), (3.0, 1.5, 3.9), (0, 0, s * -26))
        k.box('brass', sh, (s * 5.0, 10.0, 3.25), (0.55, 0.55, 0.3))
    k.cinta('mustard', b, (0, 9.8, 0.2), (10.4, 1.7, 9.4), 1.0)
    for i in range(2):
        k.bl('mustard', b, (1.2 + 1.5 * i, 9.0 - 0.8 * i, -4.6 - 0.3 * i), (1.5, 3.8, 0.6), (8, 0, 8 + 8 * i), 0.12)
    # Elmo de aba larga (chapéu de ferro) com rebites e crista.
    y, z = k.cab[1], k.cab[2]
    k.cinta('plate', h, (0, y + 3.5, z), (12.2, 0.8, 11.0), 1.6)
    k.cinta('steel', h, (0, y + 3.1, z), (11.0, 0.5, 9.9), 1.5)
    k.monte('plate', h, (0, y + 5.0, z), (8.8, 3.2, 8.0), 0.8)
    k.bl('plate', h, (0, y + 6.7, z), (5.6, 1.2, 5.2))
    k.bl('steel', h, (0, y + 6.0, z), (1.1, 3.4, 8.4))
    k.cinta('leather', h, (0, y + 4.15, z), (9.1, 0.6, 8.3), 0.8)
    for s in (-1, 1):
        for zz in (-2.4, 0, 2.4):
            k.box('brass', h, (s * 4.6, y + 4.2, z + zz), (0.3, 0.6, 0.6))
        for x in (1.4, 3.0):
            k.box('brass', h, (s * x, y + 4.2, z + 4.25), (0.6, 0.6, 0.3))
        k.bl('leather', h, (s * 5.2, y - 0.6, z + 1.2), (0.5, 6.4, 0.9), (0, 0, s * 3), 0.1)
    k.bl('leather', h, (0, y - 3.9, z + 1.4), (9.6, 0.5, 0.9), ch=0.1)


def cavaleiro(k):
    """Cavaleiro dourado: elmo de viseira erguida com crista vermelha, couraça, tabardo com a semente de brasão."""
    em_pe(k, 'dourado', manga='iron', punho='steel', luva='leather', tufo=False, orelha=(5.7, 3.3), **ARMADO)
    b, h = 'Body', 'Head'
    # Couraça em degraus, gola e cinto.
    k.monte('plate', b, (0, 7.6, 0.05), (9.9, 5.4, 8.9), 1.0)
    k.cinta('steel', b, (0, 6.15, 0.0), (10.4, 1.2, 9.8), 1.0)
    k.cinta('steel', b, (0, 10.1, 0.2), (10.2, 1.4, 9.2), 1.0)
    k.cinta('brass', b, (0, 10.85, 0.2), (9.6, 0.5, 8.6), 1.0)
    k.cinta('leather', b, (0, 5.2, -0.4), (11.9, 1.1, 10.6), 1.3)
    # Saia de placas, na frente e atrás.
    for i in range(5):
        x, m = -4.4 + 2.2 * i, 'iron' if i % 2 else 'plate'
        for z, zc, r in ((4.9, 4.3, 4), (-5.65, -4.85, -4)):
            k.bl(m, b, (x, 3.75, z if 0 < i < 4 else zc), (2.15, 2.3, 0.7), (r, 0, 0), 0.14)
            k.bl('steel', b, (x, 2.55, (z if 0 < i < 4 else zc) * 1.02), (2.2, 0.5, 0.75), (r, 0, 0), 0.1)
    # Tabardo vermelho, barra dourada e a semente de girassol.
    k.bl('red', b, (0, 7.7, 4.75), (4.4, 5.0, 0.6), ch=0.14)
    k.bl('red', b, (0, 2.95, 5.3), (4.2, 3.7, 0.6), ch=0.14)
    k.bl('vinho', b, (0, 1.75, 5.36), (4.25, 0.5, 0.6), ch=0.1)
    k.bl('ouro', b, (0, 1.15, 5.38), (4.3, 0.6, 0.62), ch=0.1)
    k.bl('brass', b, (0, 5.2, 5.1), (1.9, 1.7, 0.7), ch=0.2)
    k.bl('dark', b, (0, 5.2, 5.4), (0.8, 0.7, 0.4), ch=0.1)
    for w, hh in ((1.7, 1.5), (1.1, 2.5)):
        k.bl('ouro', b, (0, 7.75, 5.1), (w, hh, 0.4), ch=0.12)
    k.box('dark', b, (0, 7.7, 5.32), (0.4, 1.4, 0.2))
    # Costas: pano vermelho e correias cruzadas.
    k.bl('red', b, (0, 7.7, -4.65), (4.4, 5.0, 0.6), ch=0.14)
    k.bl('red', b, (0, 2.9, -6.05), (4.2, 3.6, 0.6), ch=0.14)
    k.bl('ouro', b, (0, 1.2, -6.1), (4.3, 0.6, 0.62), ch=0.1)
    for s in (-1, 1):
        k.bl('leather', b, (0, 7.9, -4.95), (0.9, 6.6, 0.4), (0, 0, s * 42), 0.1)
        for y in (7.2, 8.4, 9.6):
            k.box('brass', b, (s * 2.9, y, 4.62), (0.5, 0.5, 0.35))
        # Ombreiras em três lâminas e cotoveleira.
        sh = 'Shoulder_' + ('L' if s > 0 else 'R')
        k.bl('plate', sh, (s * 4.9, 10.0, 1.0), (3.6, 1.6, 4.6), (0, 0, s * -16))
        k.bl('steel', sh, (s * 5.5, 8.9, 1.1), (3.2, 1.5, 4.2), (0, 0, s * -24))
        k.bl('iron', sh, (s * 5.8, 7.9, 1.6), (2.8, 1.3, 3.6), (10, 0, s * -28))
        k.bl('brass', sh, (s * 4.7, 10.85, 1.0), (2.2, 0.4, 3.4), (0, 0, s * -16), 0.1)
        for z in (-0.5, 2.5):
            k.box('brass', sh, (s * 6.55, 9.45, z), (0.35, 0.55, 0.55), (0, 0, s * -24))
        # Joelheira.
        k.bl('plate', 'Pelvis', (s * 4.6, 3.5, 3.6), (2.9, 2.6, 1.3), (-10, s * 14, 0))
        k.box('brass', 'Pelvis', (s * 4.65, 3.5, 4.35), (0.7, 0.7, 0.35), (-10, s * 14, 0))
    # Elmo: calota, faixa da testa, nuca e faces. As orelhas saem pelos lados.
    y, z = k.cab[1], k.cab[2]
    k.monte('plate', h, (0, y + 4.5, z - 0.3), (10.8, 3.4, 9.4), 0.9)
    k.monte('plate', h, (0, y + 6.2, z - 0.4), (8.2, 2.0, 7.2), 0.6)
    k.cinta('steel', h, (0, y + 3.25, z - 0.2), (11.3, 0.9, 10.0), 1.1)
    k.bl('plate', h, (0, y + 0.3, z - 3.7), (10.6, 6.2, 2.4))
    k.bl('steel', h, (0, y - 2.7, z - 4.1), (11.0, 1.0, 2.6), (8, 0, 0), 0.14)
    k.bl('steel', h, (0, y + 7.2, z - 0.4), (1.9, 0.9, 7.8), ch=0.16)
    # Nuca em três lâminas, com rebites.
    for j, (dy, dz) in enumerate(((1.3, -4.95), (-0.5, -5.1))):
        k.bl('iron' if j else 'steel', h, (0, y + dy, z + dz), (9.4 + 0.6 * j, 1.5, 0.6), (6, 0, 0), 0.14)
        for x in (-3.9, 3.9):
            k.box('brass', h, (x, y + dy, z + dz - 0.32), (0.55, 0.55, 0.3))
    for s in (-1, 1):
        k.bl('plate', h, (s * 5.35, y - 0.3, z - 1.5), (1.0, 6.2, 3.2), (0, 0, s * 2))
        k.bl('steel', h, (s * 5.6, y - 2.9, z - 1.4), (0.9, 1.0, 3.3), (0, 0, s * 2), 0.12)
        k.bl('brass', h, (s * 5.75, y + 3.5, z + 1.9), (0.8, 1.9, 1.9), ch=0.2)
        k.box('dark', h, (s * 6.15, y + 3.5, z + 1.9), (0.3, 0.7, 0.7))
        for x in (1.5, 3.7):
            k.box('brass', h, (s * x, y + 3.25, z + 4.85), (0.55, 0.55, 0.3))
        # Braço que prende a viseira.
        k.bl('steel', h, (s * 5.2, y + 4.7, z + 3.3), (0.7, 1.2, 3.4), (-34, 0, 0), 0.12)
    # Viseira erguida, com fendas escuras e quina no meio.
    g = (-28, 0, 0)
    V = lambda x, a, c: (x, y + 5.7 + 0.883 * a + 0.469 * c, z + 4.75 - 0.469 * a + 0.883 * c)
    k.bl('steel', h, V(0, 0, 0), (9.6, 2.7, 0.9), g)
    k.bl('plate', h, V(0, 1.35, 0.1), (8.4, 0.7, 1.2), g, 0.14)
    k.bl('plate', h, V(0, -1.35, 0.1), (9.8, 0.7, 1.2), g, 0.14)
    k.bl('plate', h, V(0, 0, 0.35), (1.0, 2.8, 0.9), g, 0.16)
    for s in (-1, 1):
        for x in (1.35, 2.35, 3.35):
            k.box('dark', h, V(s * x, 0, 0.42), (0.45, 1.5, 0.22), g)
    # Crista vermelha em gomos, do alto da testa até a nuca.
    for i, (dy, dz, w, a, r) in enumerate(((8.3, 2.7, 1.5, 2.2, 24), (9.0, 1.3, 1.7, 3.1, 10), (9.3, -0.3, 1.8, 3.5, -4), (9.1, -1.9, 1.8, 3.4, -20),
                                           (8.3, -3.5, 1.7, 3.3, -42), (6.9, -4.9, 1.6, 3.1, -66), (5.0, -5.8, 1.5, 3.0, -84), (2.9, -6.1, 1.3, 2.8, -96))):
        k.bl('red', h, (0, y + dy, z + dz), (w, a, 1.9), (r, 0, 0), 0.2)
        k.bl('vinho', h, (0, y + dy - 0.5 * cos(r * pi / 180), z + dz - 0.5 * sin(r * pi / 180)), (w + 0.3, a * 0.45, 1.5), (r, 0, 0), 0.14)


def malhado_2(k):
    """Sírio bandado, sempre nas quatro patas: castanho com a faixa clara no meio do corpo."""
    de_quatro(k, 'bandado')


def guerreiro_2(k):
    """Miniatura do herói: elmo de chifres, colete de couro com correias cruzadas, gola de pele, ombreiras e capa vermelha."""
    em_pe(k, 'cinza', punho='iron', tufo=False, orelha=(5.7, 2.7), **ARMADO)
    b, h = 'Body', 'Head'
    # Colete de couro, cinto largo e tiras com rebite.
    k.monte('leather', b, (0, 7.6, 0.05), (9.8, 5.0, 8.8), 1.0)
    k.cinta('couroc', b, (0, 6.0, 0.0), (10.3, 0.8, 9.6), 1.0)
    k.cinta('dark', b, (0, 4.9, -0.4), (12.0, 1.5, 10.7), 1.3)
    k.bl('brass', b, (0, 4.9, 5.1), (2.6, 2.2, 0.7), ch=0.2)
    k.bl('dark', b, (0, 4.9, 5.4), (1.4, 1.1, 0.4), ch=0.1)
    k.box('brass', b, (0.3, 4.9, 5.6), (1.2, 0.35, 0.25))
    for i in range(5):
        x, m = -4.4 + 2.2 * i, 'couroc' if i % 2 else 'leather'
        for z, zc, g in ((5.0, 4.4, 4), (-5.65, -4.85, -4)):
            zz = z if 0 < i < 4 else zc
            k.bl(m, b, (x, 3.05 - 0.25 * (i % 2), zz), (1.95, 2.9, 0.6), (g, 0, 0), 0.14)
            k.box('brass', b, (x, 2.3 - 0.25 * (i % 2), zz + (0.34 if z > 0 else -0.34)), (0.5, 0.5, 0.25), (g, 0, 0))
    k.bl('leather', b, (-4.3, 4.1, 4.75), (1.9, 2.0, 1.2), (0, -16, 0), 0.2)      # bolsa no cinto
    k.bl('dark', b, (-4.35, 4.75, 4.95), (2.0, 0.8, 1.2), (0, -16, 0), 0.14)
    k.bl('leather', b, (0, 7.6, 4.5), (6.6, 4.4, 0.7), ch=0.14)
    # Correias cruzadas no peito, com o fecho de aço no meio.
    for s in (-1, 1):
        k.bl('dark', b, (0, 7.5, 4.95 + 0.06 * s), (1.35, 8.4, 0.5), (0, 0, s * 52), 0.12)
        for d in (-2.3, 2.3):
            k.box('brass', b, (-s * d * 0.79, 7.5 + d * 0.62, 5.27), (0.55, 0.55, 0.25), (0, 0, s * 52))
        # Ombreiras de ferro com uma ponta de osso.
        sh = 'Shoulder_' + ('L' if s > 0 else 'R')
        k.bl('plate', sh, (s * 4.9, 9.9, 1.0), (3.6, 1.7, 4.6), (0, 0, s * -18))
        k.bl('steel', sh, (s * 5.5, 8.8, 1.1), (3.2, 1.4, 4.2), (0, 0, s * -26))
        k.bl('iron', sh, (s * 5.8, 7.8, 1.6), (2.8, 1.2, 3.6), (10, 0, s * -30))
        k.bl('iron', sh, (s * 5.2, 10.75, 1.0), (1.7, 0.7, 1.7), (0, 0, s * -18), 0.14)
        k.bl('osso', sh, (s * 6.9, 10.0, 1.0), (1.1, 1.2, 1.1), (0, 0, s * -48), 0.16)
        k.bl('osso', sh, (s * 7.6, 10.75, 1.0), (0.7, 1.2, 0.7), (0, 0, s * -36), 0.12)
        for z in (-0.6, 2.6):
            k.box('brass', sh, (s * 6.55, 9.3, z), (0.35, 0.55, 0.55), (0, 0, s * -26))
        # Joelheira de couro.
        k.bl('leather', 'Pelvis', (s * 4.6, 3.3, 3.6), (2.8, 2.4, 1.2), (-10, s * 14, 0))
        k.box('steel', 'Pelvis', (s * 4.65, 3.3, 4.3), (0.9, 0.9, 0.35), (-10, s * 14, 0))
    for w, hh in ((2.0, 1.3), (1.3, 2.0)):
        k.bl('steel', b, (0, 7.5, 5.35), (w, hh, 0.5), ch=0.14)
    k.bl('plate', b, (0, 7.5, 5.65), (0.9, 0.9, 0.4), ch=0.14)
    # Gola de pele em tufos, aberta na frente.
    for i in range(11):
        a = (i / 10 * 2 - 1) * 2.35
        k.bl('cerda' if i % 2 else 'pele', b, (5.5 * sin(a), 9.2 - 0.4 * (i % 2), 0.2 - 5.3 * cos(a)), (2.6, 2.6 - 0.4 * (i % 2), 1.6), (0, degrees(-a), 0), 0.3)
    # Capa em três panos, com a barra mais escura e remendo.
    cape = k.joint('Cape', b, (0, 9.6, -4.3))
    for i, x in enumerate((-3.1, 0, 3.1)):
        m = i == 1
        k.bl('red', cape, (x, 5.7 - 0.3 * m, -5.9 - 0.3 * m), (3.2, 8.4, 0.7), (9, 0, x * 1.4), 0.16)
        k.bl('vinho', cape, (x * 1.08, 1.9 - 0.3 * m, -6.55 - 0.3 * m), (3.25, 1.1, 0.8), (9, 0, x * 1.4), 0.14)
    k.bl('vinho', cape, (1.2, 6.2, -6.55), (2.0, 2.2, 0.3), (9, 0, 6), 0.08)
    k.bl('vinho', cape, (-3.3, 4.4, -6.4), (1.5, 1.7, 0.3), (9, 0, -8), 0.08)
    # Elmo: calota em degraus, crista de ferro, faixa com rebites, protetor de nariz, nuca e faces.
    y, z = k.cab[1], k.cab[2]
    k.monte('plate', h, (0, y + 4.5, z - 0.3), (10.8, 3.2, 9.4), 0.9)
    k.monte('plate', h, (0, y + 6.1, z - 0.4), (8.4, 1.9, 7.2), 0.6)
    k.cinta('iron', h, (0, y + 3.3, z - 0.1), (11.4, 1.4, 10.2), 1.1)
    k.bl('iron', h, (0, y + 6.0, z - 0.3), (1.8, 2.9, 8.0), ch=0.16)
    k.bl('iron', h, (0, y + 4.3, z + 4.3), (1.8, 2.4, 1.0), ch=0.16)
    k.bl('iron', h, (0, y + 2.2, z + 4.75), (1.3, 1.7, 0.7), ch=0.16)
    k.bl('steel', h, (0, y + 2.3, z + 5.05), (0.6, 1.4, 0.4), ch=0.1)
    k.bl('plate', h, (0, y + 0.3, z - 3.7), (10.6, 5.6, 2.4))
    k.bl('iron', h, (0, y - 2.5, z - 4.1), (11.0, 1.0, 2.6), (8, 0, 0), 0.14)
    for x in (-3.6, 0, 3.6):
        k.box('brass', h, (x, y + 3.3, z - 5.3), (0.6, 0.6, 0.35))
    for s in (-1, 1):
        k.bl('plate', h, (s * 5.35, y - 0.1, z - 1.6), (1.0, 5.6, 3.0), (0, 0, s * 2))
        k.bl('iron', h, (s * 5.6, y - 2.5, z - 1.5), (0.9, 0.9, 3.1), (0, 0, s * 2), 0.12)
        for x in (1.7, 3.7):
            k.box('brass', h, (s * x, y + 3.3, z + 5.05), (0.65, 0.65, 0.35))
        for zz in (-2.6, 2.6):
            k.box('brass', h, (s * 5.75, y + 3.3, z + zz), (0.35, 0.65, 0.65))
        # Chifres: base de ferro e cinco gomos que sobem e afinam.
        k.bl('iron', h, (s * 5.3, y + 5.0, z + 0.2), (1.5, 2.7, 2.7), (0, 0, s * -20))
        k.bl('brass', h, (s * 5.95, y + 5.2, z + 0.2), (0.6, 2.3, 2.3), (0, 0, s * -20), 0.14)
        for x, dy, w, a, g in ((6.8, 5.6, 1.95, 2.0, -66), (8.0, 6.6, 1.75, 2.1, -40), (8.7, 8.1, 1.45, 2.1, -14), (8.8, 9.6, 1.1, 1.8, 6), (8.55, 10.8, 0.7, 1.3, 16)):
            k.bl('osso', h, (s * x, y + dy, z + 0.2), (w, a, w), (0, 0, s * g), 0.2)
        k.bl('pele', h, (s * 7.4, y + 6.05, z + 0.2), (2.05, 0.4, 2.05), (0, 0, s * -54), 0.1)


# ---- itens de mão: pegada na origem, cabo em +Y, frente em +Z -------------------------------------

def rolo(k):
    k.bl('wood', 'root', (0, 0, 0), (0.9, 9.6, 0.9))
    k.bl('carvc', 'root', (0, 4.4, 0), (1.25, 0.8, 1.25))
    k.bl('carvc', 'root', (0, -4.4, 0), (1.25, 0.8, 1.25))
    k.bl('wood', 'root', (0, 0, 0), (2.4, 6.2, 1.7))
    k.bl('wood', 'root', (0, 0, 0), (1.7, 6.3, 2.4))


def pao(k):
    k.monte('hdour', 'root', (0, 0.9, 0.4), (6.0, 2.6, 3.2), 0.5)
    k.bl('hdourm', 'root', (0, 1.6, 0.4), (4.8, 1.7, 2.6))
    for x in (-1.5, 0, 1.5):
        k.bl('hleite', 'root', (x, 2.4, 0.4), (0.5, 0.5, 2.3), (0, 24, 0), 0.1)


def martelo(k):
    k.bl('wood', 'root', (0, 1.6, 0), (0.95, 9.0, 0.95))
    k.bl('leather', 'root', (0, -0.2, 0), (1.2, 2.6, 1.2))
    k.bl('brass', 'root', (0, -2.7, 0), (1.3, 0.7, 1.3))
    k.bl('iron', 'root', (0, 5.9, 0.2), (2.4, 2.5, 5.2))
    k.bl('steel', 'root', (0, 5.9, 2.9), (2.8, 2.9, 0.9))
    k.bl('steel', 'root', (0, 5.9, -2.6), (2.5, 1.3, 1.2))
    k.bl('brass', 'root', (0, 5.9, 0), (2.6, 2.7, 1.1))


def alaude(k):
    """Deitado no eixo X, boca para +Z, origem no meio do bojo."""
    for w, h, x in ((4.6, 5.0, 0), (6.0, 3.6, -0.1), (3.0, 5.6, -0.4)):
        k.bl('wood', 'root', (x, 0, 0), (w, h, 1.9), ch=0.3)
    k.bl('oak', 'root', (-0.2, 0, -0.9), (4.2, 3.8, 1.4))
    k.bl('carvc', 'root', (0.1, 0, 0.85), (4.4, 3.9, 0.35), ch=0.1)
    k.bl('dark', 'root', (0.7, 0, 1.0), (1.7, 1.7, 0.2), ch=0.05)
    k.bl('ouro', 'root', (0.7, 0, 0.97), (2.2, 2.2, 0.18), (0, 0, 45), 0.05)
    k.bl('oak', 'root', (-1.7, 0, 1.05), (0.5, 2.4, 0.4), ch=0.08)
    k.bl('oak', 'root', (5.4, 0, 0.55), (5.6, 1.2, 0.8), ch=0.14)
    for i in range(4):
        k.box('brass', 'root', (3.7 + 1.1 * i, 0, 1.0), (0.16, 1.24, 0.12))
    k.bl('oak', 'root', (8.7, 0, 0.1), (1.9, 1.6, 0.8), (0, 24, 0), 0.14)
    for i, x in enumerate((8.3, 9.1)):
        for s in (-1, 1):
            k.box('osso', 'root', (x, s * 1.1, 0.1), (0.4, 0.8, 0.4))
    for y in (-0.36, -0.12, 0.12, 0.36):
        k.box('pena', 'root', (3.2, y, 1.22), (9.8, 0.08, 0.08))


def cajado(k):
    for y, r in ((-4.6, 2), (-0.6, -3), (3.4, 2), (7.2, -3)):
        k.bl('carvc', 'root', (0.12 * r, y, 0), (0.95, 4.4, 0.95), (0, 0, r))
    k.bl('leather', 'root', (0, 0, 0), (1.25, 2.4, 1.25))
    k.bl('ouro', 'root', (0, 8.9, 0), (1.5, 0.7, 1.5))
    for s in (-1, 1):
        k.bl('carvc', 'root', (s * 1.2, 10.0, 0), (0.75, 2.5, 0.8), (0, 0, s * -34))
        k.bl('carvc', 'root', (s * 1.75, 11.9, 0), (0.7, 2.0, 0.75), (0, 0, s * 10))
    k.bl('gem', 'root', (0, 11.4, 0), (1.8, 1.8, 1.8), (0, 45, 0), 0.35)
    k.bl('gem', 'root', (0, 11.4, 0), (1.2, 2.7, 1.2), (0, 20, 0), 0.3)


def arco(k):
    """Corda para -Z."""
    k.bl('leather', 'root', (0, 0, 0.1), (1.0, 2.4, 1.1))
    for s in (-1, 1):
        for y, z, h, r in ((2.4, 0.0, 2.9, 8), (4.8, -0.8, 2.9, 28), (6.8, -2.2, 2.4, 42)):
            k.bl('wood', 'root', (0, s * y, z), (0.75, h, 0.95), (s * -r, 0, 0), 0.16)
        k.bl('brass', 'root', (0, s * 1.35, 0.1), (1.1, 0.5, 1.2), ch=0.12)
        k.bl('osso', 'root', (0, s * 7.9, -2.9), (0.7, 1.2, 0.7), (s * 20, 0, 0), 0.14)
    k.box('pena', 'root', (0, 0, -3.0), (0.14, 15.2, 0.14))


def moeda(k):
    for w, h in ((4.2, 1.9), (3.3, 3.3), (1.9, 4.2)):
        k.box('ouro', 'root', (0, 1.9, 0), (w, h, 0.7))
    for z in (-0.32, 0.32):
        k.box('mustard', 'root', (0, 1.9, z), (2.3, 2.3, 0.3))
        k.box('ouro', 'root', (0, 1.9, z * 1.4), (1.1, 1.1, 0.3), (0, 0, 45))


def lanterna(k):
    """Pendurada pela alça: a pegada é a origem e o corpo fica embaixo."""
    k.box('iron', 'root', (0, 0, 0), (2.4, 0.35, 0.35))
    for s in (-1, 1):
        k.box('iron', 'root', (s * 1.1, -0.9, 0), (0.3, 1.9, 0.3))
        for z in (-1, 1):
            k.bl('iron', 'root', (s * 1.25, -4.0, z * 1.25), (0.5, 3.2, 0.5), ch=0.1)
    k.bl('iron', 'root', (0, -1.9, 0), (2.0, 0.8, 2.0))
    k.bl('iron', 'root', (0, -2.5, 0), (3.4, 0.7, 3.4))
    k.bl('iron', 'root', (0, -5.8, 0), (3.4, 0.8, 3.4))
    k.bl('brass', 'root', (0, -6.3, 0), (2.4, 0.5, 2.4))
    k.bl('glow', 'root', (0, -4.1, 0), (2.1, 2.9, 2.1))


def lanca(k):
    k.bl('wood', 'root', (0, 2.0, 0), (0.85, 17.0, 0.85))
    k.bl('leather', 'root', (0, 0, 0), (1.1, 2.6, 1.1))
    k.bl('iron', 'root', (0, -6.6, 0), (1.1, 0.9, 1.1))
    k.bl('brass', 'root', (0, 10.0, 0), (1.3, 0.8, 1.3))
    k.bl('plate', 'root', (0, 11.6, 0), (2.0, 2.2, 0.6), ch=0.14)
    k.bl('plate', 'root', (0, 13.2, 0), (1.4, 1.6, 0.55), ch=0.14)
    k.bl('steel', 'root', (0, 14.3, 0), (0.7, 1.2, 0.5), ch=0.12)
    k.bl('red', 'root', (0.9, 9.0, 0), (1.5, 1.8, 0.3), (0, 0, -8), 0.08)


def espada_2(k):
    """Espada curta: lâmina em +Y, fio para os lados em Z."""
    k.bl('leather', 'root', (0, 0, 0), (0.95, 2.7, 1.05), ch=0.2)
    for y in (-0.8, 0.0, 0.8):
        k.box('dark', 'root', (0, y, 0), (1.08, 0.24, 1.18))
    k.bl('brass', 'root', (0, -1.75, 0), (1.35, 1.0, 1.35), ch=0.26)
    k.bl('red', 'root', (0, -1.75, 0), (1.5, 0.45, 0.6), ch=0.12)
    k.bl('brass', 'root', (0, 1.6, 0), (1.15, 0.8, 4.4), ch=0.2)
    for s in (-1, 1):
        k.bl('brass', 'root', (0, 1.85, s * 2.15), (1.25, 1.1, 0.8), ch=0.2)
    k.bl('steel', 'root', (0, 2.4, 0), (0.95, 1.0, 1.7), ch=0.14)
    k.bl('plate', 'root', (0, 5.6, 0), (0.5, 6.4, 1.9), ch=0.14)
    k.bl('steel', 'root', (0, 5.2, 0), (0.72, 5.4, 0.62), ch=0.12)
    k.bl('plate', 'root', (0, 9.2, 0), (0.48, 1.2, 1.4), ch=0.14)
    k.bl('plate', 'root', (0, 10.1, 0), (0.44, 1.0, 0.8), ch=0.12)


def machado_2(k):
    """Machado de um fio: cabo enrolado em couro, cabeça de ferro e lâmina larga em degraus para +Z."""
    k.bl('wood', 'root', (0, 2.3, 0), (0.95, 10.4, 0.95), ch=0.18)
    k.bl('leather', 'root', (0, 0, 0), (1.2, 2.9, 1.2), ch=0.18)
    for y in (-0.9, 0.0, 0.9):
        k.box('dark', 'root', (0, y, 0), (1.3, 0.26, 1.3))
    k.bl('iron', 'root', (0, -2.7, 0), (1.35, 0.9, 1.35), ch=0.2)
    k.bl('iron', 'root', (0, 6.0, 0.1), (1.6, 2.5, 1.9), ch=0.2)
    k.bl('brass', 'root', (0, 4.6, 0), (1.4, 0.5, 1.4), ch=0.12)
    k.bl('iron', 'root', (0, 7.7, 0), (1.2, 0.7, 1.2), ch=0.18)
    k.bl('iron', 'root', (0, 6.0, -1.5), (1.0, 1.3, 1.4), ch=0.18)
    for zz, a, w in ((1.5, 2.5, 1.0), (2.5, 3.5, 0.85), (3.4, 4.9, 0.7)):
        k.bl('plate', 'root', (0, 5.9, zz), (w, a, 1.2), ch=0.14)
    k.bl('steel', 'root', (0, 5.8, 4.1), (0.5, 5.9, 0.7), ch=0.12)
    for s in (-1, 1):
        k.bl('steel', 'root', (0, 5.9 + s * 2.75, 3.6), (0.52, 1.0, 0.9), (s * -28, 0, 0), 0.12)
        k.box('brass', 'root', (s * 0.82, 6.0, 0.1), (0.3, 0.8, 0.8))
        k.box('iron', 'root', (s * 0.5, 5.9, 2.2), (0.24, 0.7, 1.5))


def escudo_madeira_2(k):
    """Broquel de tábuas: cinco tábuas em degraus, duas cintas de ferro com rebites e umbo. Frente em +Z, alça na origem."""
    for i, (x, a, m) in enumerate(((-3.3, 5.2, 'wood'), (-1.68, 7.6, 'carvc'), (0, 8.4, 'wood'), (1.68, 7.8, 'carvc'), (3.3, 5.0, 'wood'))):
        k.bl(m, 'root', (x, 0.1 * (-1) ** i, 1.75), (1.6, a, 0.95), ch=0.16)
    k.bl('carv', 'root', (0, 0, 1.6), (7.6, 4.6, 0.7), ch=0.12)
    for s in (-1, 1):
        k.bl('iron', 'root', (0, s * 1.75, 2.25), (8.2, 0.85, 0.5), ch=0.12)
        k.bl('iron', 'root', (s * 4.1, 0, 1.75), (0.5, 3.6, 1.2), ch=0.14)
        for x in (-3.3, -1.68, 1.68, 3.3):
            k.box('brass', 'root', (x, s * 1.75, 2.52), (0.5, 0.5, 0.3))
        k.bl('leather', 'root', (0, s * 1.5, 0.9), (0.9, 0.9, 0.9), ch=0.14)
    for w, a in ((3.2, 2.1), (2.1, 3.2)):
        k.bl('steel', 'root', (0, 0, 2.5), (w, a, 0.7), ch=0.18)
    k.bl('plate', 'root', (0, 0, 3.0), (1.7, 1.7, 0.8), ch=0.26)
    k.box('carv', 'root', (1.0, 3.5, 2.2), (0.35, 1.3, 0.3), (0, 0, 24))           # lasca de golpe
    k.box('carv', 'root', (-1.9, -3.2, 2.2), (0.35, 1.0, 0.3), (0, 0, -30))
    k.bl('leather', 'root', (0, 0, 0.55), (0.9, 3.6, 0.45), ch=0.12)


def escudo_aco_2(k):
    """Escudo octogonal em degraus: vermelho com faixa clara em pé, aro de aço rebitado e umbo. Frente em +Z, alça na origem."""
    for w, h in ((8.6, 5.0), (7.0, 7.0), (5.0, 8.6)):
        k.bl('steel', 'root', (0, 0, 1.75), (w, h, 0.9), ch=0.2)
    for w, h in ((7.4, 4.2), (5.9, 5.9), (4.2, 7.4)):
        k.bl('oak', 'root', (0, 0, 1.45), (w, h, 0.7), ch=0.12)
        k.bl('red', 'root', (0, 0, 2.05), (w, h, 0.75), ch=0.14)
    for x, y, w, h in ((-2.2, 1.7, 1.5, 1.7), (2.1, -1.8, 1.7, 1.6)):         # remendos do couro
        k.bl('vinho', 'root', (x, y, 2.42), (w, h, 0.22), ch=0.06)
    k.bl('linen', 'root', (0, 0, 2.45), (2.0, 7.3, 0.4), ch=0.1)
    for s in (-1, 1):
        k.bl('vinho', 'root', (s * 1.2, 0, 2.42), (0.4, 7.2, 0.24), ch=0.05)
    for w, h in ((3.0, 2.0), (2.0, 3.0)):
        k.bl('brass', 'root', (0, 0, 2.8), (w, h, 0.8), ch=0.2)
    k.bl('steel', 'root', (0, 0, 3.3), (1.4, 1.4, 0.7), ch=0.26)
    for s in (-1, 1):
        k.box('brass', 'root', (s * 3.95, 0, 2.25), (0.55, 0.55, 0.35))
        k.box('brass', 'root', (0, s * 3.95, 2.25), (0.55, 0.55, 0.35))
        for t in (-1, 1):
            k.box('brass', 'root', (s * 3.05, t * 3.05, 2.25), (0.55, 0.55, 0.35))
        k.bl('leather', 'root', (0, s * 1.5, 0.9), (0.9, 0.9, 0.9), ch=0.14)
    k.bl('leather', 'root', (0, 0, 0.55), (0.9, 3.6, 0.45), ch=0.12)


VARIANTES = dict(
    char_hamster_dourado_02=dourado, char_hamster_dourado_quatro_02=dourado_quatro, char_hamster_branco_01=branco,
    char_hamster_pretobranco_01=preto_branco, char_hamster_siames_01=siames, char_hamster_gordinho_01=gordinho,
    char_hamster_filhote_01=filhote, char_hamster_padeiro_01=padeiro, char_hamster_ferreiro_01=ferreiro,
    char_hamster_bardo_01=bardo, char_hamster_mago_01=mago, char_hamster_arqueiro_01=arqueiro,
    char_hamster_mercador_01=mercador, char_hamster_vigia_01=vigia,
    prop_hamster_rolo_01=rolo, prop_hamster_pao_01=pao, prop_hamster_martelo_01=martelo, prop_hamster_alaude_01=alaude,
    prop_hamster_cajado_01=cajado, prop_hamster_arco_01=arco, prop_hamster_moeda_01=moeda,
    prop_hamster_lanterna_01=lanterna, prop_hamster_lanca_01=lanca,
    char_hamster_cavaleiro_02=cavaleiro, prop_hamster_espada_02=espada_2, prop_hamster_escudo_aco_02=escudo_aco_2,
    char_hamster_guerreiro_02=guerreiro_2, char_hamster_malhado_02=malhado_2, prop_hamster_machado_02=machado_2, prop_hamster_escudo_madeira_02=escudo_madeira_2)

ESCALAS = dict(char_hamster_filhote_01=ESCALA * 0.74)


def montar(asset):
    k = Kit2(asset, ESCALAS.get(asset, ESCALA))
    VARIANTES[asset](k)
    return k


def build(asset):
    return montar(asset).b
