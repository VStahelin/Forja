"""Peças da abertura do jogo (26/12/2026). Roteiro em docs/lore/abertura.md do jogo.

Personagem, carroça e plantas: 16 unidades por metro, frente em +Z, chão em Y = 0.
Mesa do rei (mão, tinteiro, contrato, coroa) e olho do Credor: 100 unidades por metro, porque a câmera chega
a um palmo delas. No Godot entram com escala 0,16. Só os clipes ficam fora: estão na biblioteca de animação do jogo.
"""
from __future__ import annotations

from math import asin, atan2, cos, degrees, exp, pi, radians, sin, sqrt, tau
import random

from mr_lib import aldeoes, pinta2
from mr_lib.aldeoes2 import GENTE
from mr_lib.ato_cancela import aro, fatia
from mr_lib.carroca_guerra import Em, eixo, estrado, lanterna, roda, saco, varais, EIXO_F, EIXO_T, LADO, RF, RT, XR
from mr_lib.cavalo import Kit
from mr_lib.corpo2 import corpo, pano, rebites, tiras
from mr_lib.herois2 import cabelo
from mr_lib.rosto import MASCULINO, Rosto, degrau_do_rosto, sem_feicoes
from mr_lib.aldeoes2 import cavaleiro

aldeoes.PALETA.update(ameixa="4b2f45", ameixac="6a4560", prata="a9a7a0", tezv="b58a6c", labiov="85523f",
                      escama="33241f", escamac="523a2c", escamae="1f1614", ventre="7a5c3e", goela="6a1f16",
                      trigo="c79a3c", trigoc="e0bb5c", talo="96813c", copa="3f5a2e", copac="5d7a3a", copae="2c4226",
                      casco="4a3524", cascoc="65492f", seco="54483d", secoc="6f6152", tinta="1a1822", arminho="d8d0bf")
pinta2.PANO += ('ameixa', 'ameixac', 'arminho')
pinta2.METAL += ('escama', 'escamac', 'escamae')
pinta2.VEIO += ('trigo', 'trigoc', 'talo', 'casco', 'cascoc', 'seco', 'secoc', 'prata')


def vara(b, mat, p, q, w, d=None, giro=0.0, sobra=0.0):
    """Caixa comprida de p a q."""
    v = [y - x for x, y in zip(p, q)]
    n = sqrt(sum(x * x for x in v))
    v = [x / n for x in v]
    c = tuple((x + y) / 2 for x, y in zip(p, q))
    b(mat, c, (w, n + sobra, d or w), (degrees(asin(max(-1, min(1, v[2])))), 0, degrees(atan2(-v[0], v[1])) + giro))


# ---------------------------------------------------------------- soldado do comboio
def soldado(k):
    """O soldado que fala com o Guerreiro: a farda do guarda da vila (aldeoes2.cavaleiro) com o elmo aberto, para dar para ver
    o rosto. É novo e ainda sem barba. O guarda da vila continua com a grade."""
    c = dict(cy=GENTE['pescoco_y'] + 0.9 + GENTE['cabeca'] * 0.52, hs=GENTE['cabeca'], hz=0.25)
    cy, hs, hz = c['cy'], c['hs'], c['hz']
    pele = []

    class SemGrade:
        """Repassa tudo ao Kit, menos a frente do elmo. O número dos blocos trocados continua contado."""
        def joint(self, *a, **q):
            return k.joint(*a, **q)

        def box(self, mat, g, centro, tam, rot=(0, 0, 0)):
            if g == 'Head' and (mat in ('dark', 'eye') or (mat == 'iron' and tam[0] < hs * 1.2)):
                k.n += 1
            elif g == 'Head' and mat == 'skin' and len(pele) < 4:      # pescoço, crânio, meio do rosto e mandíbula
                pele.append(1)
                if len(pele) > 2:
                    centro, tam = degrau_do_rosto(MASCULINO['meio' if len(pele) == 3 else 'mandibula'], cy, hs, hz)
                k.box(mat, g, centro, tam, rot)
            elif g == 'Head' and mat == 'steel' and tam[0] > hs * 1.12:      # calota: sobe até a aba, para não tapar a testa
                k.box(mat, g, (0, cy + hs * 0.4, centro[2]), (tam[0], hs * 0.44, tam[2]), rot)
            else:
                k.box(mat, g, centro, tam, rot)
    cavaleiro(SemGrade())
    r = Rosto(k, 'Head', cy, hs, hz, olho_x=0.22)
    r.olhos('skin', 'hairb', 'hairb', w=0.20, h=0.13, sob=(0.2, 0.04))
    r.nariz('skin', 0.13, 0.105)
    r.boca_lisa('skin', 0.15)
    for s in (-1, 1):
        r.bloco('hairb', s * 0.435, 0.04, 0.10, 0.2, -0.2, 0.03)
        r.bloco('leather', s * 0.44, -0.30, 0.07, 0.42, -0.3, 0.02)      # correia do elmo


# ---------------------------------------------------------------- Eulália
def eulalia(k):
    """Guardiã do livro de Corvalto: velha de costas curvas, coque grisalho, óculos, casaco ameixa, xale e molho de chaves."""
    c = dict(GENTE, hip_y=12.0, ombro_y=19.2, pescoco_y=20.2, hip_x=1.5, ombro_x=3.7, tronco_w=5.3, tronco_d=3.8, perna_w=2.1,
             braco_w=1.75, cabeca=4.1, roupa='ameixa', peito='ameixa', cinto='leather', gola='linen', calca='wool', bota='leather',
             manga='ameixa', antebraco='ameixa', punho='linen', cabelo='prata', queixo=0.62, corcunda=0.75, barriga=0.15, pele='tezv')
    pelvis, body, head = sem_feicoes(k, corpo, c, fino=True)     # o rosto animado entra no fim
    cy, hs, hz = c['_cy'], c['cabeca'], c['_hz']
    sx, ey, wy = c['ombro_x'], c['ey'], c['wy']
    # Vestido até o chão, casaco comprido aberto na frente com debrum.
    pano(k, pelvis, 12.8, 0.9, 5.6, 4.2, 'wool', 6, abre=0.10, barra='dark')
    pano(k, pelvis, 13.0, 3.0, 6.2, 4.9, 'ameixa', 6, frente=False, abre=0.13, barra='ameixac')
    for s in (-1, 1):
        k.box('ameixa', pelvis, (s * 2.35, 8.0, 3.05), (1.9, 10.2, 0.6), (-7, s * 10, s * 3))
        k.box('ameixac', pelvis, (s * 1.42, 8.0, 3.3), (0.42, 10.3, 0.62), (-7, s * 10, s * 3))
        k.box('ameixac', body, (s * 0.95, 16.0, 2.85), (0.5, 6.8, 0.4), (-8, 0, s * -4))
        for i in range(3):
            k.box('brass', body, (s * 1.7, 18.0 - 1.9 * i, 2.75 - 0.1 * i), (0.5, 0.5, 0.3), (0, 0, 45))
        k.box('ameixac', 'Elbow_' + ('L' if s > 0 else 'R'), (s * sx, wy + 0.75, 0.05), (2.15, 0.9, 2.3))
        k.box('linen', 'Elbow_' + ('L' if s > 0 else 'R'), (s * sx, wy + 0.2, 0.05), (1.75, 0.5, 1.95))
    k.box('linen', body, (0, 17.6, 2.55), (1.7, 3.4, 0.4), (-10, 0, 0))
    # Xale de lã em duas voltas sobre os ombros, com franja, fechado no broche.
    for volta, (rx, rz, y, h, n) in enumerate(((3.1, 2.3, 20.0, 2.3, 14), (4.9, 3.1, 18.2, 3.6, 20))):
        for i in range(n):
            a = tau * (i + .5) / n
            sa, ca = sin(a), cos(a)
            desce = 1.5 * max(0.0, -ca) + (0.9 if ca > .75 else 0)
            cor = ('ochre', 'mustard', 'ochre', 'wool')[(i + volta) % 4]
            g = (-(26 + 16 * (1 - volta)) * ca, 0, (20 + 16 * (1 - volta)) * sa)
            larg = tau * (rx + rz) / 2 / n * 1.24
            k.box(cor, body, (rx * sa, y - desce, 0.25 + rz * ca), (larg if abs(ca) > .5 else 0.6 + larg * abs(ca), h, larg if abs(ca) <= .5 else 0.6 + larg * abs(sa)), g)
            if volta:
                k.box('ochre', body, (rx * 1.05 * sa, y - desce - h * .62, 0.25 + rz * 1.07 * ca), (0.4, 1.0, 0.4), g)
    k.box('brass', body, (0.1, 18.4, 3.75), (1.3, 1.3, 0.5), (0, 0, 45))
    k.box('gem', body, (0.1, 18.4, 4.05), (0.6, 0.6, 0.3), (0, 0, 45))
    # Molho de chaves e bolsa de penas na cintura.
    aro(lambda m, p, t, r=(0, 0, 0): k.box(m, pelvis, p, t, r), 'iron', (3.3, 11.2, 1.6), 0.9, 0.25, 0.25, 8, 'x')
    for i in range(3):
        k.box('brass' if i % 2 else 'iron', pelvis, (3.4, 9.3 - 0.35 * i, 1.0 + 0.6 * i), (0.3, 2.2, 0.32), (-12 + 12 * i, 0, 6))
        k.box('brass' if i % 2 else 'iron', pelvis, (3.45, 8.4 - 0.35 * i, 1.35 + 0.6 * i), (0.28, 0.6, 0.7), (-12 + 12 * i, 0, 6))
    k.box('leather', pelvis, (-3.2, 10.2, 1.2), (1.4, 2.6, 2.0), (0, 0, -6))
    k.box('dark', pelvis, (-3.35, 11.2, 1.2), (1.5, 0.8, 2.15), (0, 0, -6))
    for i in range(2):
        k.box('pena', pelvis, (-3.1, 12.3 + 0.4 * i, 0.8 + 0.7 * i), (0.22, 2.4, 0.6), (-10 + 22 * i, 0, -8))
    # Coque, mechas soltas, óculos de aro de latão, rugas e brincos.
    cabelo(k, head, c, 'prata', franja=False, nuca=0.55)
    for i, (x, r) in enumerate(((-0.3, 20), (-0.08, 8), (0.16, -10), (0.36, -22))):
        k.box('prata', head, (hs * x, cy + hs * 0.44, hz + hs * 0.43), (hs * 0.24, hs * 0.13, hs * 0.2), (-24, 0, r))
    for g in (0, 45):
        k.box('prata', head, (0, cy + hs * 0.62, hz - hs * 0.52), (hs * 0.56, hs * 0.46, hs * 0.56), (24, g, 0))
    k.box('leather', head, (0, cy + hs * 0.44, hz - hs * 0.42), (hs * 0.5, hs * 0.1, hs * 0.5), (24, 0, 0))
    vara(lambda m, p, t, r=(0, 0, 0): k.box(m, head, p, t, r), 'pena', (-1.7, cy + 2.2, hz - 2.4), (1.6, cy + 3.4, hz - 2.0), 0.2, 0.55)
    f = hz + hs * 0.53
    for s in (-1, 1):
        for d, t in (((0, 0.52), (1.25, 0.17)), ((0, -0.52), (1.25, 0.17)), ((0.56, 0), (0.17, 1.0)), ((-0.56, 0), (0.17, 1.0))):
            k.box('brass', head, (s * hs * 0.215 + d[0], cy + hs * 0.02 + d[1], f + 0.12), (t[0], t[1], 0.18))
        k.box('brass', head, (s * hs * 0.47, cy + hs * 0.05, hz + hs * 0.25), (0.16, 0.18, hs * 0.55), (0, s * 4, 0))
        k.box('skinb', head, (s * hs * 0.3, cy - hs * 0.23, hz + hs * 0.44), (0.18, 0.9, 0.2), (0, 0, s * 24))
        k.box('brass', head, (s * hs * 0.55, cy - hs * 0.2, hz), (0.3, 0.7, 0.3))
        k.box('prata', head, (s * hs * 0.5, cy - hs * 0.1, hz + hs * 0.28), (0.3, 1.7, 0.4), (0, 0, s * 8))
    k.box('brass', head, (0, cy + hs * 0.03, f + 0.14), (0.42, 0.17, 0.18))
    # Rosto: olhos por trás dos óculos, sobrancelha grisalha por cima do aro, boca fina.
    r = Rosto(k, head, cy, hs, hz, olho_x=0.215, olho_y=0.018, sob_y=0.205)
    r.olhos('tezv', 'prata', 'iris', w=0.19, h=0.115, sob=(0.23, 0.042))
    r.nariz('tezv', 0.13, 0.135, comprido=0.05)
    r.boca_fina('tezv', 'labiov', 0.12)


def livro(k):
    """Livro de registro de Corvalto. Juntas Capa_E e Capa_D na lombada; em repouso está aberto para +Y, com a lombada em -Y.
    Fecha girando Capa_E em Z 83 e Capa_D em Z -83: as páginas se encontram e o couro fica por fora."""
    b0 = Em(k, k.joint('Lombada', 'root', (0, 0, 0)))
    b0('leather', (0, -0.15, 0), (1.5, 0.45, 7.6))
    for z in (-2.7, 0, 2.7):
        b0('brass', (0, -0.3, z), (1.7, 0.4, 0.5))
    for nome, s in (('Capa_E', 1), ('Capa_D', -1)):
        b = Em(k, k.joint(nome, 'Lombada', (s * 0.65, 0, 0)))
        b('leather', (s * 3.3, 0.0, 0), (5.4, 0.42, 7.8), (0, 0, s * 4))
        b('perg', (s * 3.1, 0.55, 0), (4.9, 0.8, 7.0), (0, 0, s * 5))
        b('pergs', (s * 3.0, 1.0, 0.05), (4.7, 0.22, 6.8), (0, 0, s * 7))
        for i in range(7):
            w = 3.7 - 0.7 * ((i * 5) % 3)
            b('tinta', (s * 3.0 - (3.7 - w) * 0.4, 1.17 + 0.1 * (s * 3.0 - (3.7 - w) * 0.4) * s * 0.2, -2.6 + 0.85 * i), (w, 0.07, 0.2), (0, 0, s * 7))
        for zz in (-3.4, 3.4):
            b('brass', (s * 5.5, -0.08 + 0.35, zz), (1.1, 0.62, 1.1), (0, 0, s * 4))
        b('brass', (s * 3.2, -0.2, 0), (1.6, 0.35, 1.6), (0, 45, 0))
    b0('red', (0.2, 0.75, 4.6), (0.45, 0.14, 2.6), (14, 6, 0))


# ---------------------------------------------------------------- mesa do rei, 100 unidades por metro
def mao_rei(k):
    """Mão direita do rei escrevendo. Origem na ponta da pena; o braço vem de +Z.

    Pegada de três dedos: a haste passa entre a polpa do polegar (à esquerda) e a do indicador (à direita e à frente),
    apoia na lateral do médio e sai por trás, na base entre polegar e indicador. O giro da pena é na pinça.
    """
    pele = 'skin'
    O = (2.0, 0.6, 2.8)                                     # recuo do pulso e da manga em relação à pinça
    s_ = lambda *v: tuple(a + b for a, b in zip(v, O))
    braco = k.joint('Braco', 'root', s_(13.0, 5.5, 34.0))
    mao = k.joint('Mao', braco, s_(6.4, 4.6, 14.0))
    B, M = Em(k, braco), Em(k, mao)
    vara(B, pele, s_(6.1, 4.5, 12.6), s_(8.2, 4.9, 19.5), 5.0, 4.4)
    for i in range(5):
        a, t = 17.0 + 4.2 * i, 7.6 + 0.9 * i
        x = 7.0 + 0.32 * (a - 13)
        for g in (0, 45):
            B('red' if i % 2 else 'carne', s_(x, 5.2 + 0.06 * i, a), (t, t * 0.8, 4.6), (4 - 2 * (i % 2), 17, g))
        if i % 2 == 0:
            for s in (-1, 0, 1):
                B('ouro', s_(x + s * t * 0.27, 5.3 + t * 0.44, a), (0.55, 0.4, 3.4), (4, 17, s * -14))
    for i in range(10):
        a = tau * i / 10
        B('arminho', s_(7.2 + 4.5 * cos(a), 5.0 + 3.7 * sin(a), 15.4 + 0.3 * (i % 2)), (2.9, 2.6, 3.4), (0, 17, degrees(a)))
        if i % 3 == 0:
            B('dark', s_(7.2 + 5.6 * cos(a), 5.0 + 4.8 * sin(a), 15.0), (0.7, 0.7, 1.3), (0, 17, degrees(a)))
    # palma de lado, encostada no papel pelo mindinho: as costas da mão descem para a direita
    M(pele, (6.9, 5.4, 13.0), (6.6, 3.9, 7.4), (4, 14, -44))
    M(pele, (7.4, 5.9, 11.0), (6.2, 2.6, 5.2), (10, 14, -46))
    M(pele, (8.3, 2.7, 12.8), (3.0, 3.0, 6.6), (2, 14, -20))
    M(pele, (4.0, 5.0, 12.4), (3.0, 3.6, 5.4), (0, 24, -14))
    nos = ((5.5, 8.3, 9.0), (6.8, 7.2, 9.3), (8.0, 5.8, 9.8), (8.9, 4.2, 10.4))
    for i, (x, y, z) in enumerate(nos):
        M(pele, (x, y, z), (1.85, 1.7, 2.0), (16, 14, -46))
        M('skinb', (x + 0.75, y + 0.55, z + 1.9), (0.35, 0.3, 3.2), (6, 14, -46))
    # dedos: (nome, nó, meio, ponta, grossura)
    for nome, p, q, r, w in (('Indicador', nos[0], (3.75, 8.5, 4.0), (2.35, 5.0, 2.15), 1.7),
                             ('Medio', nos[1], (5.2, 6.2, 3.7), (2.45, 2.75, 2.75), 1.75),
                             ('Anelar', nos[2], (6.9, 3.6, 4.9), (4.5, 1.05, 5.5), 1.65),
                             ('Minimo', nos[3], (8.2, 2.1, 6.4), (6.3, 0.85, 7.6), 1.45)):
        j1 = k.joint(nome + '_1', mao, p)
        j2 = k.joint(nome + '_2', j1, q)
        e1, e2 = Em(k, j1), Em(k, j2)
        vara(e1, pele, p, q, w * 1.05, w, sobra=w * 0.5)
        e2(pele, q, (w * 1.1, w * 1.05, w * 1.05), (18, 14, -30))
        vara(e2, pele, q, r, w * 0.94, w * 0.9, sobra=w * 0.55)
        if nome in ('Indicador', 'Medio'):                  # unha no lado de fora da ponta
            m = tuple(a + (b - a) * 0.93 for a, b in zip(q, r))
            e2('skinb', (m[0] + 0.42, m[1] + 0.2, m[2] - w * 0.4), (w * 0.55, 1.0, 0.3), (-28, -28, 0))
        if nome == 'Indicador':
            c = tuple(a + (b - a) * 0.42 for a, b in zip(p, q))
            for g in (0, 45):
                e1('ouro', c, (w * 1.36, w * 1.36, 1.0), (-2, 20, g))
            e1('ouro', (c[0] + 0.1, c[1] + 1.3, c[2]), (1.9, 0.7, 1.7), (0, 20, 0))
            e1('rubi', (c[0] + 0.1, c[1] + 1.75, c[2]), (1.2, 0.7, 1.1), (0, 65, 0))
        if nome == 'Anelar':
            c = tuple(a + (b - a) * 0.4 for a, b in zip(p, q))
            e1('brass', c, (w * 1.3, w * 1.3, 0.7), (20, 14, 10))
    # polegar: vem de trás, pela esquerda, e a polpa encosta na haste do lado contrário ao indicador
    p, q, r = (3.4, 5.4, 11.4), (0.55, 6.5, 7.4), (0.42, 5.1, 3.7)
    j1 = k.joint('Polegar_1', mao, p)
    j2 = k.joint('Polegar_2', j1, q)
    vara(Em(k, j1), pele, p, q, 2.2, 2.2, sobra=0.9)
    Em(k, j2)(pele, q, (2.0, 2.0, 2.0), (10, 20, 0))
    vara(Em(k, j2), pele, q, r, 1.65, 1.8, sobra=0.7)
    Em(k, j2)('skinb', (-0.42, 5.75, 3.95), (0.3, 1.1, 1.3), (20, 0, 0))
    # pena de ganso, a 52 graus do papel
    pena = k.joint('Pena', mao, (1.5, 4.42, 3.08))
    P = Em(k, pena)
    eixo_p = lambda t: (0.27 * t, 0.79 * t, 0.55 * t + 0.0009 * t * t)
    vara(P, 'tinta', (0, 0.02, 0), eixo_p(1.9), 0.34)
    vara(P, 'osso', eixo_p(1.6), eixo_p(13), 0.62)
    vara(P, 'osso', eixo_p(13), eixo_p(33), 0.42)
    for i in range(12):
        t = 14.5 + 1.75 * i
        larg = 2.9 * sin(pi * min(1, (i + 1.6) / 13)) ** 0.6
        x, y, z = eixo_p(t)
        for s in (-1, 1):
            P('pena', (x + s * larg * 0.42, y + 0.8, z), (larg * (1.0 if s < 0 else 0.72), 2.1, 0.24), (34, s * 10, s * 30 - 17))
    x, y, z = eixo_p(35.4)
    P('pena', (x, y, z), (0.9, 2.4, 0.24), (34, 0, -17))


def tinteiro(k):
    b = Em(k, k.joint('Tinteiro', 'root', (0, 0, 0)))
    for y, r, h, m in ((0.5, 4.6, 1.0, 'brass'), (2.2, 3.9, 2.8, 'iron'), (4.4, 4.1, 1.8, 'iron'), (5.8, 3.0, 1.4, 'iron'), (6.9, 2.5, 1.0, 'brass')):
        aro(b, m, (0, y, 0), r, h, 1.5, 10)
    for g in (0, 45, 90, 135):
        b('tinta', (0, 6.3, 0), fatia((4.4, 0.8, 4.4), 1), (0, g, 0))
        b('brass', (0, 0.35, 0), fatia((8.4, 0.7, 8.4), 1), (0, g, 0))
    for i in range(4):
        a = tau * i / 4 + 0.4
        b('ouro', (4.4 * sin(a), 3.2, 4.4 * cos(a)), (1.3, 1.9, 0.6), (0, degrees(a), 0))
        b('brass', (4.2 * sin(a), 0.4, 4.2 * cos(a)), (1.6, 1.2, 1.8), (0, degrees(a), 0))
    b('tinta', (1.7, 6.0, 2.6), (0.7, 2.6, 0.4), (-8, 30, 0))


def contrato(k):
    """Pergaminho de 40 x 56 cm, com as pontas levantadas. O espaço da assinatura fica livre em z = 14."""
    b = Em(k, k.joint('Contrato', 'root', (0, 0, 0)))
    r = random.Random(3)
    b('perg', (0, 0.22, 0), (39.0, 0.3, 54.0))
    for s in (-1, 1):
        for i in range(9):
            b('perg' if i % 3 else 'pergs', (s * (19.3 + r.uniform(-.5, .6)), 0.32 + 0.1 * (i % 2), -24 + 6 * i), (2.0, 0.3, 6.3), (0, r.uniform(-5, 5), s * r.uniform(6, 13)))
        for i in range(7):
            b('perg' if i % 2 else 'pergs', (-18 + 6 * i, 0.45 + 0.12 * (i % 2), s * (27 + r.uniform(-.5, .5))), (6.3, 0.3, 2.6), (s * r.uniform(-16, -8), r.uniform(-4, 4), 0))
    # cabo enrolado em cima
    for g in range(0, 180, 45):
        b('pergs', (0, 2.0, -29.4), fatia((40.0, 3.6, 3.6), 0), (g, 0, 0))
    for s in (-1, 1):
        b('carv', (s * 21.4, 2.0, -29.4), (3.4, 1.8, 1.8), (45, 0, 0))
        b('ouro', (s * 23.6, 2.0, -29.4), (1.6, 2.6, 2.6), (45, 0, 0))
    # letra capitular e linhas em palavras
    b('ouro', (-14.0, 0.44, -20.5), (5.4, 0.14, 5.4))
    b('red', (-14.0, 0.52, -20.5), (4.2, 0.14, 4.2), (0, 45, 0))
    b('ouro', (-14.0, 0.6, -20.5), (1.6, 0.14, 4.4), (0, 8, 0))
    for i in range(13):
        z, x = -22.6 + 2.35 * i, (-10.0 if i < 3 else -16.4)
        fim = 16.6 - (0 if i % 4 else 6)
        while x < fim:
            w = min(r.choice((1.6, 2.4, 3.4, 4.6)), fim - x)
            if w > 0.6:
                b('tinta', (x + w / 2, 0.42, z + r.uniform(-.1, .1)), (w, 0.1, 0.62), (0, r.uniform(-1.5, 1.5), 0))
                if r.random() < .55:
                    b('tinta', (x + r.uniform(.2, w), 0.43, z - 0.5), (0.36, 0.1, 1.3), (0, 12, 0))
            x += w + 0.8
    b('tinta', (3.0, 0.42, 18.4), (22.0, 0.08, 0.2))
    # lacre com fita: marca de garra
    for s in (-1, 1):
        b('red', (-12.6 + s * 1.6, 0.6, 24.0), (2.4, 0.16, 9.0), (3, s * 12, 0))
    for g in (0, 45, 90, 135):
        b('goela', (-12.6, 0.95, 18.6), fatia((8.2, 1.1, 8.2), 1), (0, g + 7, 0))
        b('carne', (-12.6, 1.4, 18.6), fatia((6.0, 0.6, 6.0), 1), (0, g, 0))
    for d in (-1, 0, 1):
        b('goela', (-12.6 + 1.4 * d, 1.75, 18.6 + 0.3 * abs(d)), (0.6, 0.3, 3.6), (0, d * 16, 0))


def coroa(k):
    b = Em(k, k.joint('Coroa', 'root', (0, 0, 0)))
    n = 16
    for i in range(6):
        aro(b, 'carne', (0, 3.2 + 1.2 * i, 0), 8.0 - 0.95 * i, 1.7, 2.0, 12)
    aro(b, 'arminho', (0, 1.2, 0), 10.0, 2.4, 2.2, n)
    aro(b, 'ouro', (0, 3.9, 0), 9.8, 3.6, 0.9, n)
    aro(b, 'brass', (0, 5.8, 0), 10.0, 0.7, 1.1, n)
    b('carne', (0, 9.6, 0), (6.4, 1.4, 6.4), (0, 22, 0))
    b('ouro', (0, 10.8, 0), (2.2, 2.2, 2.2), (45, 0, 35))
    for i in range(8):
        a = 360 * i / 8
        sa, ca = sin(radians(a)), cos(radians(a))
        alto = 6.4 if i % 2 == 0 else 3.8
        b('ouro', (9.9 * sa, 6.0 + alto / 2, 9.9 * ca), (2.7, alto, 0.9), (0, a, 0))
        b('ouro', (10.1 * sa, 6.2 + alto, 10.1 * ca), (2.5, 2.5, 0.9), (0, a, 45))
        if i % 2 == 0:
            for s in (-1, 1):
                b('ouro', (10.0 * sa + s * 1.9 * ca, 9.6, 10.0 * ca - s * 1.9 * sa), (1.9, 1.5, 0.85), (0, a, s * 20))
            b('ouro', (5.4 * sa, 13.0, 5.4 * ca), (1.5, 0.9, 8.4), (-22 if ca == 1 else 0, a, 0)) if False else None
        b('rubi' if i % 2 else 'gem', (10.5 * sa, 3.9, 10.5 * ca), (1.7, 1.7, 0.8), (0, a, 45))
        b('osso', (10.3 * sa, 6.9 + alto + 1.2, 10.3 * ca), (1.0, 1.0, 1.0), (30, a, 45))
        a2 = radians(a + 22.5)
        b('osso', (10.4 * sin(a2), 3.9, 10.4 * cos(a2)), (0.9, 0.9, 0.7), (0, a + 22.5, 0))


# ---------------------------------------------------------------- o Credor, em partes
def _escamas(b, pontos, tam, mats=('escama', 'escamac', 'escamae'), r=None):
    """pontos: (centro, giro). Placas que se cobrem como telhas, com tamanhos desiguais."""
    r = r or random.Random(1)
    for i, (c, g) in enumerate(pontos):
        e = r.uniform(.88, 1.14)
        b(mats[(i * 7 + i // 3) % len(mats)], c, (tam[0] * e, tam[1] * e, tam[2] * r.uniform(.85, 1.2)), tuple(v + r.uniform(-5, 5) for v in g))


def olho_credor(k):
    """Lado da cabeça do Credor, com o olho voltado para +Z. O globo é uma esfera da cena: raio 40, centro em (0,0,-30).

    As pálpebras são cascas de placas numa esfera pouco maior, de mesmo centro. Palpebra_C abre girando em X negativo e
    Palpebra_B em X positivo: deslizam por cima do globo e entram por baixo das escamas da face."""
    r = random.Random(11)
    face = Em(k, k.joint('Face', 'root', (0, 0, 0)))
    # A face é um lombo curvo: avança na sobrancelha e foge para trás nas bordas, até sumir no escuro.
    def z_face(x, y):
        return 9 - 0.0034 * x * x - 0.0042 * y * y + (15 * exp(-((y - 48 + .004 * x * x) / 17)**2) * exp(-(x / 78)**2))
    for linha in range(6):
        rad = 47 + 15 * linha + 1.2 * linha * linha
        n = 18 + 3 * linha
        for i in range(n):
            a = tau * (i + .5 * (linha % 2)) / n
            x, y = rad * 1.12 * cos(a), rad * .96 * sin(a)
            fundo = -15 if linha == 0 else 0                    # a primeira volta desce para dentro da órbita
            z = z_face(x, y) + fundo + r.uniform(-1.4, 1.4)
            gx = degrees(atan2(-(z_face(x, y + 4) - z_face(x, y - 4)), 8)) * -1 + (28 * sin(a) if linha == 0 else 0)
            gy = degrees(atan2(-(z_face(x + 4, y) - z_face(x - 4, y)), 8)) + (-28 * cos(a) if linha == 0 else 0)
            _escamas(face, [((x, y, z - 5), (-gx, gy, degrees(a) - 90))], (17 + 3.4 * linha, 19 + 2.6 * linha, 6), (('escamae', 'escama', 'escamac')[(i * 7 + linha) % 3],), r)
    # sobrancelha ossuda, com espinhos virados para trás
    for i in range(11):
        t = i / 10 - .5
        x, y = 136 * t, 55 - 62 * t * t + 12 * t
        z = z_face(x, y)
        face('escama' if i % 2 else 'escamac', (x, y, z + 1), (17, 15, 24), (-14, 24 * t, -48 * t))
        for q in range(3):
            face('osso', (x + 2 + 2 * q, y + 7 + 6 * q, z + 7 - 5 * q), (7 - 2 * q, 9, 7 - 2 * q), (-38, 0, -50 * t - 8))
    for i in range(9):                                          # bolsa de baixo
        t = i / 8 - .5
        x, y = 112 * t, -50 + 42 * t * t
        face('escamac' if i % 2 else 'escama', (x, y, z_face(x, y) - 1), (18, 10, 16), (18, 24 * t, 46 * t))
    # pálpebras: gomos de esfera, do meio do olho até atrás da órbita
    C, R = (0, 0, -30), 44.0
    for nome, s in (('Palpebra_C', 1), ('Palpebra_B', -1)):
        P = Em(k, k.joint(nome, 'root', C))
        for fila in range(7):
            f = -2 + 7 + 14.5 * fila                            # elevação do meio da placa, em graus
            for i in range(11):
                l = -75 + 15 * i + (4 if fila % 2 else -4) * (0 if i in (0, 10) else 1)
                a, b = radians(f), radians(l)
                raio = R + 1.0 - .28 * fila + .5 * (i % 2)
                p = (raio * sin(b), s * raio * cos(b) * sin(a), C[2] + raio * cos(b) * cos(a))
                P(('escama', 'escamac', 'escamae')[(i * 2 + fila) % 3], p, (13.4, max(4.5, 13.6 * cos(b)), 3.4), (-s * f, 0, 0) if abs(l) < 1 else _gira_casca(s * f, l))
        for i in range(13):                                     # borda úmida, na junta
            l = -78 + 13 * i; b = radians(l)
            P('ventre', ((R + 2) * sin(b), s * 1.0, C[2] + (R + 2) * cos(b)), (11.4, 2.6, 4.2), (0, l, 0))


def _gira_casca(f, l):
    """Euler (Y, depois X, depois Z, como na Forja) da placa tangente à esfera: primeiro vira l em Y, depois sobe f em X."""
    a, b = radians(-f), radians(l)
    # M = Rx(a) * Ry(b) decomposta em Ry * Rx * Rz
    m02, m12, m22 = sin(b), -sin(a) * cos(b), cos(a) * cos(b)
    m10, m11 = sin(a) * sin(b), cos(a)
    return (degrees(asin(max(-1, min(1, -m12)))), degrees(atan2(m02, m22)), degrees(atan2(m10, m11)))


def pata_credor(k):
    """Pata dianteira pousada. Juntas: Pulso, quatro dedos em duas partes e Esporao. 3,6 m do calcanhar à garra."""
    r = random.Random(5)
    pulso = k.joint('Pulso', 'root', (0, 24, -14))
    b = Em(k, pulso)
    # canela que some para cima, em anéis de placas
    for y, x, t in ((30, 21, 20), (44, 24, 24), (60, 28, 27), (78, 31, 30), (98, 34, 33), (120, 38, 36)):
        z = -16 - (y - 30) * 0.16
        b('escama', (0, y, z), (x * .92, 24, t * .92), (-9, 0, 0))
        b('escamae', (0, y, z), (x * .7, 24, t * 1.04), (-9, 0, 0))
        n = 10
        pts = [((x * .53 * sin(tau * i / n), y + 3 * (i % 2), z + t * .53 * cos(tau * i / n)), (0, 360 * i / n, 0)) for i in range(n)]
        _escamas(b, pts, (x * .36, 23, 3.4), r=r)
    for i, (p, q, w) in enumerate((((0, 126, -34), (0, 160, -42), 42), ((0, 160, -42), (0, 190, -74), 48), ((0, 190, -74), (0, 214, -112), 54), ((0, 214, -112), (0, 236, -150), 60))):
        vara(b, 'escama', p, q, w, w * .9, sobra=10); vara(b, 'escamae', p, q, w * .72, w * 1.04, sobra=8)
        m = tuple((u + v) / 2 for u, v in zip(p, q))
        _escamas(b, [((t * w * .3, m[1] + w * .3, m[2] + w * .36), (-34, 0, 0)) for t in (-1, 0, 1)], (w * .34, 26, 4), r=r)
    vara(b, 'osso', (0, 166, -66), (0, 172, -94), 9, 9)               # espinho do cotovelo
    b('escama', (0, 17, -6), (30, 17, 28), (10, 0, 0))
    b('escamac', (0, 24, -8), (23, 9, 24), (16, 0, 0))
    b('ventre', (0, 6.5, -4), (28, 8, 28))
    pts = [((-12 + 8 * i, 25.5 - 1.2 * abs(i - 1.5) - 3.4 * j, -8 + 8 * j), (26, 0, (i - 1.5) * -10)) for j in range(3) for i in range(4)]
    _escamas(b, pts, (9.6, 3.0, 11), r=r)
    for nome, x, g, L in (('Dedo_1', -13, -26, 17), ('Dedo_2', -4.5, -8, 21), ('Dedo_3', 4.5, 9, 21), ('Dedo_4', 13, 27, 17)):
        dx, dz = sin(radians(g)), cos(radians(g))
        base = (x, 13, 6)
        meio = (x + dx * L, 12, 6 + dz * L)
        j1 = k.joint(nome + '_1', pulso, base)
        j2 = k.joint(nome + '_2', j1, meio)
        A, C = Em(k, j1), Em(k, j2)
        em = lambda o, f, y: (o[0] + dx * f, y, o[2] + dz * f)
        A('escama', em(base, L * .5, 11.5), (10.4, 11, L * 1.12), (4, g, 0))
        A('ventre', em(base, L * .5, 4.8), (9.2, 5, L), (0, g, 0))
        C('escama', em(meio, 4.5, 11.0), (10.8, 11.6, 11), (12, g, 0))
        C('escamac', em(meio, 10.5, 8.2), (9.0, 8.8, 9), (24, g, 0))
        C('ventre', em(meio, 6, 3.6), (8.8, 4.4, 13), (0, g, 0))
        for i in range(3):
            A('escamac' if i % 2 else 'escamae', em(base, 3 + i * L * .33, 17.4 - .3 * i), (8.6, 2.8, 8.2), (14, g, 0))
        C('escamac', em(meio, 4.5, 17.4), (8.2, 2.8, 8.4), (22, g, 0))
        C('osso', em(meio, 3.5, 20.0), (2.8, 5.6, 2.8), (-34, g, 0))
        # garra em quatro trechos que caem até a pedra
        for i, (f, y, t, gx) in enumerate(((16, 8.4, 6.0, 20), (21, 6.6, 4.8, 34), (25.2, 4.0, 3.5, 50), (28.0, 1.6, 2.1, 62))):
            C('dark' if i > 1 else 'burnt', em(meio, f, y), (t, t * 1.1, 6.4), (gx, g, 0))
    e = Em(k, k.joint('Esporao', pulso, (0, 14, -20)))
    e('escama', (0, 11, -26), (10, 10, 14), (-18, 0, 0))
    e('burnt', (0, 7.4, -35), (5.2, 5.4, 9), (-34, 0, 0))
    e('dark', (0, 3.0, -40), (3.2, 3.4, 7), (-56, 0, 0))


def focinho_credor(k):
    """Ponta do focinho, frente em +Z, 4 m do nariz ao corte. Junta Mandibula abre girando em X positivo."""
    r = random.Random(8)
    cima = k.joint('Focinho', 'root', (0, 10, -60))
    b = Em(k, cima)
    for z, x, y, h in ((-56, 46, 24, 30), (-38, 42, 22, 27), (-20, 37, 20, 24), (-4, 32, 18, 21), (9, 26, 16.5, 17)):
        b('escama', (0, y, z), (x, h, 20), (3, 0, 0))
        b('escamae', (0, y + 1.6, z), (x * .74, h * 1.1, 20), (3, 0, 0))
        n = 6
        pts = [(((i - 2.5) / 2.5 * x * .42, y + h * (.56 - .1 * abs(i - 2.5) ** 1.5 * .5), z + 2 * (i % 2)), (12, 0, -(i - 2.5) * 13)) for i in range(n)]
        _escamas(b, pts, (x * .22, 3.6, 16), r=r)
        for s in (-1, 1):
            _escamas(b, [((s * x * .51, y + d, z + 3 * j), (0, s * 5, s * -6)) for j, d in enumerate((-h * .24, h * .16))], (3.4, h * .42, 17), r=r)
    b('escamac', (0, 18, 18), (19, 13, 8), (-16, 0, 0))
    # crista de espinhos
    for i in range(5):
        b('osso', (0, 41 - 3.4 * i, -54 + 14 * i), (5.2 - .5 * i, 13 - 1.8 * i, 5.4 - .5 * i), (-26, 0, 0))
        for s in (-1, 1):
            b('osso', (s * (13 - 1.6 * i), 37 - 3.4 * i, -50 + 14 * i), (3.4, 8 - i, 3.4), (-26, 0, s * -22))
    for s in (-1, 1):
        # narina: aba saltada, buraco e brasa no fundo
        b('escamac', (s * 8.2, 23.5, 14.5), (10.0, 7.4, 13.0), (-12, s * 22, s * -14))
        b('escamae', (s * 9.6, 27.2, 13.0), (8.4, 3.4, 12.0), (-16, s * 22, s * -20))
        b('goela', (s * 9.4, 22.6, 20.6), (5.0, 3.6, 2.4), (-12, s * 22, s * -14))
        b('piche', (s * 9.5, 22.4, 21.3), (3.4, 2.0, 1.6), (-12, s * 22, s * -14))
        # dentes de cima, desiguais
        for i in range(8):
            z = 13 - 10.5 * i
            x = 10.5 + 1.25 * i + (1.6 if i > 1 else 0)
            L = (9.5, 14, 8, 12, 7.5, 10.5, 8, 9)[i]
            b('osso', (s * x, 9.4 - L * .32, z), (3.6, L * .7, 3.8), (0, 0, s * 5))
            b('osso', (s * (x - .3), 9.4 - L * .78, z + .3), (2.1, L * .5, 2.3), (4, 0, s * 8))
            b('goela', (s * x, 9.8, z), (5.0, 3.6, 7.6))
    for x in (-5, 0, 5):
        b('osso', (x, 6.4, 19.5), (2.8, 6.4, 2.8), (6, 0, 0))
    q = Em(k, k.joint('Mandibula', cima, (0, 6, -58)))
    for z, x, h in ((-52, 40, 13), (-34, 35, 12), (-16, 29, 11), (0, 22, 9.5)):
        q('escama', (0, 0, z), (x, h, 20), (-3, 0, 0))
        q('ventre', (0, -h * .42, z), (x * .8, h * .42, 20), (-3, 0, 0))
        for s in (-1, 1):
            _escamas(q, [((s * x * .51, 0, z), (0, s * 7, s * 6))], (3.4, h * .86, 17), r=r)
    q('goela', (0, 6.4, -28), (24, 2.4, 64))
    q('carne', (0, 8.0, -24), (11, 2.8, 54), (2, 0, 0))
    for s in (-1, 1):
        for i in range(6):
            q('osso', (s * (8.4 + 1.5 * i), 8.0, 4 - 11 * i), (3.0, (9, 12, 7, 9, 7, 8)[i], 3.2), (0, 0, s * -6))
    q('escamac', (0, -1, 11), (13, 8, 6), (14, 0, 0))
    for i in range(3):
        q('osso', (0, -8 - i, -8 - 16 * i), (3.4, 7, 3.4), (24, 0, 0))

    # ---- crânio, olhos, chifres e pescoço
    for z, x, y, h in ((-74, 54, 26, 36), (-92, 62, 29, 42), (-112, 58, 30, 42), (-131, 47, 30, 36)):
        b('escama', (0, y, z), (x, h, 21), (0, 0, 0))
        pts = [(((i - 2) / 2 * x * .4, y + h * (.55 - .05 * abs(i - 2)), z + 2 * (i % 2)), (10, 0, -(i - 2) * 11)) for i in range(5)]
        _escamas(b, pts, (x * .25, 3.8, 18), r=r)
        for s in (-1, 1):
            _escamas(b, [((s * x * .52, y - h * .2, z), (0, 0, s * -8))], (3.6, h * .5, 18), r=r)
    for s in (-1, 1):
        q('escamac', (s * 21, 3, -66), (11, 20, 22), (-8, 0, s * -10))       # músculo da mandíbula
        q('escama', (s * 22, 9, -82), (12, 20, 18), (-16, 0, s * -8))
        # olho virado para fora e para a frente, dentro de um anel de placas
        g = 58 * s
        em = lambda u, v, w, s=s, g=g: (s * 29 + u * cos(radians(g)) + w * sin(radians(g)), 35 + v, -80 - u * sin(radians(g)) + w * cos(radians(g)))
        b('piche', em(0, 0, 1), (17, 13, 5), (0, g, 0))
        for t, m, w in ((11.5, 'ouro', 3.4), (8.6, 'brass', 4.4)):
            b(m, em(0, 0, w), (t, t * .8, 1.6), (0, g, 0)); b(m, em(0, 0, w), (t * .7, t, 1.6), (0, g, 0))
        b('piche', em(0, 0, 5.4), (1.7, 9.6, 1.0), (0, g, 0))
        for i in range(10):
            a = tau * i / 10
            b(('escamac', 'escama', 'escamae')[i % 3], em(10.5 * cos(a), 8.6 * sin(a), 3.4), (7.4, 5.4, 7), (0, g, degrees(a) + 90))
        pal = Em(k, k.joint('Palpebra_' + ('E' if s > 0 else 'D'), cima, em(0, 0, -2)))
        for i in range(3):                                                    # aberta, recolhida para cima do globo
            pal('escamac' if i % 2 else 'escama', em(0, 7.2 + 1.2 * i, 7.0 - 3.0 * i), (15 - i, 3.4, 4.2), (-24 - 24 * i, g, 0))
        for i in range(4):                                                    # sobrancelha pesada
            b('escamac' if i % 2 else 'escama', em(-9 + 6.4 * i, 11.6 + 1.0 * i, 6 - i), (8.6, 6.4, 13), (-10, g, 9 * s))
            b('osso', em(-9 + 6.4 * i, 16.4 + 1.2 * i, 4 - i), (3.2, 7 + i, 3.2), (-30, g, 0))
        # chifre comprido, em trechos que afinam e viram para cima
        pts = [(s * 17, 47, -116), (s * 23, 60, -138), (s * 28, 69, -164), (s * 30, 80, -190), (s * 29, 96, -212), (s * 26, 114, -226)]
        for i in range(5):
            vara(b, 'osso' if i > 1 else 'burnt', pts[i], pts[i + 1], 11 - 1.9 * i, 11 - 1.9 * i, sobra=3)
        vara(b, 'osso', (s * 28, 26, -118), (s * 42, 24, -146), 6.4, 6.4, sobra=2)
        vara(b, 'osso', (s * 42, 24, -146), (s * 47, 27, -166), 4, 4, sobra=1)
    pai, p0 = cima, (0, 28, -134)
    for i in range(9):
        e = radians(6 + 5.2 * i)
        L = 36
        j = k.joint(f'Pescoco_{i + 1}', pai, p0)
        n = Em(k, j)
        p1 = (0, p0[1] + L * sin(e), p0[2] - L * cos(e))
        m = tuple((u + v) / 2 for u, v in zip(p0, p1))
        w = 41 + 2.6 * i
        up = lambda f, lado=0.0: (lado, m[1] + f * cos(e), m[2] + f * sin(e))
        gx = degrees(e)
        n('escama', m, (w, w * .92, L * 1.16), (gx, 0, 0))
        n('escamae', m, (w * 1.08, w * .6, L * 1.1), (gx, 0, 0))
        n('ventre', up(-w * .44), (w * .66, w * .2, L * 1.12), (gx, 0, 0))
        for t in (-1, 0, 1):
            _escamas(n, [(up(w * .47 - abs(t) * 2, t * w * .3), (gx + 9, 0, -14 * t))], (w * .36, 4, L * .98), r=r)
        n('osso', up(w * .62), (4.6, 15 - .5 * i, 6), (gx - 28, 0, 0))
        pai, p0 = j, p1


def corpo_credor(k):
    """Corpo e asas do Credor, só para silhueta: escuro, sem detalhe. Peito em +Z. Vai grande na cena (cerca de 0,2 m por unidade)."""
    b = Em(k, k.joint('Corpo', 'root', (0, 30, 0)))
    for z, y, w, h in ((18, 34, 22, 26), (6, 36, 28, 30), (-8, 35, 29, 30), (-22, 31, 25, 25), (-36, 26, 18, 18), (-50, 20, 12, 12), (-64, 14, 8, 8)):
        b('escamae', (0, y, z), (w, h * .7, 16)); b('escamae', (0, y, z), (w * .7, h, 16))
        b('piche', (0, y + h * .56, z), (2.2, 6, 5), (-24, 0, 0))
    for s in (-1, 1):
        vara(b, 'escamae', (s * 12, 34, -26), (s * 17, 16, -20), 10, 12, sobra=3)
        vara(b, 'escamae', (s * 17, 16, -20), (s * 17, 1, -28), 7, 8, sobra=2)
        a = Em(k, k.joint('Asa_' + ('E' if s > 0 else 'D'), 'Corpo', (s * 12, 44, 4)))
        o, c, m = (s * 12, 44, 4), (s * 30, 66, -4), (s * 44, 92, 2)
        vara(a, 'escamae', o, c, 6, 6, sobra=2); vara(a, 'escamae', c, m, 4.4, 4.4, sobra=2)
        dedos = [(s * 92, 104, -10), (s * 90, 76, -14), (s * 78, 50, -16), (s * 56, 34, -14), (s * 14, 30, -16)]
        for d in dedos[:4]:
            vara(a, 'escamae', m, d, 1.8, 1.8)
        for d, e in zip(dedos, dedos[1:]):                  # membrana: ripas largas, cada vez mais curtas
            for t in range(1, 7):
                u = t / 6.5
                p = tuple(x + (y - x) * u for x, y in zip(m, d)); q = tuple(x + (y - x) * u for x, y in zip(m, e))
                vara(a, 'piche', p, q, 11.0, .8, sobra=2)
        vara(a, 'piche', o, (s * 34, 48, -10), 16, .8); vara(a, 'piche', c, (s * 16, 34, -12), 24, .8)


# ---------------------------------------------------------------- carroça de trigo
def espigas(b, c, n, alto, raio, r, mats=('trigo', 'trigoc')):
    """Feixe de espigas em volta de c, abrindo para fora."""
    for i in range(n):
        a, q = i * 2.4, raio * sqrt((i + .5) / n)
        h = alto * r.uniform(.82, 1.12)
        abre = q / raio * .3
        p = (c[0] + q * .55 * cos(a), c[1], c[2] + q * .55 * sin(a))
        t = (p[0] + abre * h * cos(a), c[1] + h, p[2] + abre * h * sin(a))
        vara(b, 'talo', p, t, .34)
        d = [(y - x) / h for x, y in zip(p, t)]
        u = tuple(x + 3.4 * y for x, y in zip(t, d))
        vara(b, mats[i % 2], t, u, 1.05, giro=20 * (i % 3), sobra=.5)
        vara(b, mats[(i + 1) % 2], tuple(x + 1.0 * y for x, y in zip(t, d)), tuple(x + 5.0 * y for x, y in zip(t, d)), .4)


def carroca_trigo(k):
    """Carroça de Corvalto carregada: caixa ripada, sacos amarrados, feixes de trigo e lanterna em cada lado.
    Mesmas juntas e encaixe da prop_carroca_guerra_01. Lanterna_L e Lanterna_R são juntas, para balançarem."""
    r = random.Random(4)
    chassi = k.joint('Chassi', 'root', (0, 11, 0))
    varal = k.joint('Varais', chassi, (0, 13, 25))
    caixa = k.joint('Caixa', 'root', (0, 13, 0))
    b = Em(k, chassi)
    eixo(b, EIXO_T, RT)
    eixo(b, EIXO_F, RF)
    b('carv', (0, 11.6, 0), (3.0, 2.4, 36.0))
    v = Em(k, varal)
    for s in (-1, 1):
        varais(v, s)
    v('carv', (0, 13.4, 28.4), (17.6, 2.2, 2.2))
    v('iron', (0, 14.0, 28.4), (3.0, 2.4, 3.0))
    c = Em(k, caixa)
    estrado(c)
    for s in (-1, 1):
        for i, y in enumerate((18.4, 22.6, 26.8)):
            c('wood' if i % 2 else 'carvc', (s * LADO, y, .5 * (-1) ** i), (1.3, 2.7, 51.4 - i), (0, 0, s * -4))
        for z in (-24.0, -12.0, 0, 12.0, 24.0):
            c('carv', (s * (LADO + 1.0), 21.8, z), (1.7, 15.4, 2.2), (0, 0, s * -4))
            c('iron', (s * (LADO + 1.5), 18.4, z), (1.5, 1.2, 2.7))
        # escudo de Corvalto pregado no taipal
        x = s * (LADO + 2.4)
        c('blue', (x, 22.6, 6.0), (1.0, 9.0, 7.6))
        c('blue', (x, 17.6, 6.0), (1.0, 5.4, 5.4), (45, 0, 0))
        c('white', (x + s * .4, 22.4, 6.0), (.7, 5.0, 3.4))
        for d in (-1, 1):
            c('white', (x + s * .4, 25.4, 6.0 + d * 1.5), (.7, 1.4, 1.1))
        # haste da lanterna, com o corpo pendurado numa junta
        hx, hz = s * (LADO + 1.0), 23.0
        c('carv', (hx, 33.0, hz), (1.8, 20.0, 1.8))
        c('carv', (hx + s * 2.4, 42.4, hz), (7.4, 1.3, 1.3), (0, 0, s * 6))
        c('iron', (hx + s * 1.6, 40.2, hz), (3.4, .8, .8), (0, 0, s * 48))
        L = Em(k, k.joint('Lanterna_' + ('L' if s > 0 else 'R'), caixa, (hx + s * 5.4, 42.4, hz)))
        lx = hx + s * 5.4
        L('iron', (lx, 41.0, hz), (.5, 2.8, .5))
        L('iron', (lx, 39.6, hz), (1.8, .8, 1.8), (0, 45, 0))
        L('iron', (lx, 38.7, hz), (3.8, .9, 3.8))
        L('glow', (lx, 36.2, hz), (2.2, 3.6, 2.2))
        for q in (-1, 1):
            for w in (-1, 1):
                L('iron', (lx + q * 1.5, 36.2, hz + w * 1.5), (.5, 4.2, .5))
        L('iron', (lx, 33.9, hz), (3.8, .9, 3.8))
    for y in (18.2, 22.4, 26.6):
        c('carvc' if y != 22.4 else 'wood', (0, y, -25.6), (27.0, 2.9, 1.4))
        c('carvc', (0, y, 25.6), (27.0, 2.9, 1.4))
    # banco do carroceiro
    c('carvc', (0, 29.6, 21.6), (25.0, 1.4, 7.4))
    c('wool', (0, 30.7, 21.6), (16.0, 1.0, 6.4), (0, 2, 0))
    # sacos em duas camadas, com corda por cima
    for i in range(3):
        for j in range(4):
            saco(c, (-8.4 + 8.4 * i + r.uniform(-.5, .5), 15.8, -19.6 + 10.2 * j + r.uniform(-.6, .6)), 1.5 + .12 * ((i + j) % 2), 'linen' if (i + j) % 3 else 'wool')
    for i in range(2):
        for j in range(3):
            saco(c, (-4.3 + 8.6 * i + r.uniform(-.6, .6), 24.4, -16.0 + 10.6 * j), 1.45, 'linen' if (i + j) % 2 else 'wool')
    for z in (-12.0, 1.0):
        vara(c, 'leather', (-14.6, 28.0, z), (-4.6, 36.0, z + 1), .8)
        vara(c, 'leather', (-4.8, 35.8, z + 1), (4.8, 36.0, z + 1), .8)
        vara(c, 'leather', (4.6, 36.0, z + 1), (14.6, 28.0, z), .8)
    for x, z in ((-9.6, -23.0), (9.8, -22.4), (0.4, -23.4)):
        c('leather', (x, 29.0, z), (5.0, 1.0, 4.2), (0, 10, 4))
        espigas(c, (x, 21.0, z), 14, 12.0, 4.2, r)
    for nome, s, y, z, q in (('BL', 1, RT, EIXO_T, RT), ('BR', -1, RT, EIXO_T, RT), ('FL', 1, RF, EIXO_F, RF), ('FR', -1, RF, EIXO_F, RF)):
        j = k.joint('Roda_' + nome, chassi, (s * XR, y + .05, z))
        roda(Em(k, j), (s * XR, y + .05, z), q, s)
    k.joint('Engate', varal, (0, 0, 45.0))


# ---------------------------------------------------------------- plantas
def trigo(k):
    """Moita de trigo de 2 m por 1,2 m, com 1,1 m de altura. O vento é do Godot."""
    r = random.Random(21)
    b = Em(k, k.joint('Trigo', 'root', (0, 0, 0)))
    for i in range(46):
        x, z = r.uniform(-15, 15), r.uniform(-8.5, 8.5)
        h, dx, dz = r.uniform(10, 14.6), r.uniform(-1.8, 1.8), r.uniform(-1.8, 1.8)
        m = (x + dx * .35, h * .55, z + dz * .35)
        t = (x + dx, h, z + dz)
        vara(b, 'talo', (x, -.4, z), m, .42)
        vara(b, 'talo', m, t, .36)
        u = (t[0] + dx * .5, h + 3.3, t[2] + dz * .5)
        vara(b, 'trigo' if i % 3 else 'trigoc', t, u, 1.15, giro=r.uniform(0, 40), sobra=.4)
        vara(b, 'trigoc', (t[0], h + 2, t[2]), (u[0] + dx * .3, h + 6, u[2] + dz * .3), .34)
        if i % 2:
            a = r.uniform(0, tau)
            vara(b, 'talo', (m[0], m[1] - 2, m[2]), (m[0] + 2.6 * cos(a), m[1] + 1.6, m[2] + 2.6 * sin(a)), .7, .2)


def _galhos(b, r, p, d, comp, w, nivel, mats, folha=None):
    """Galho que se divide; devolve as pontas."""
    q = tuple(a + comp * c for a, c in zip(p, d))
    vara(b, mats[nivel % 2], p, q, w, w * .94, sobra=w * .5)
    if nivel == 0:
        return [q]
    pontas = []
    n = 3 if nivel > 1 else 2
    giro = r.uniform(0, tau)
    for i in range(n):
        a = giro + tau * i / n + r.uniform(-.4, .4)
        abre = r.uniform(.45, .85)
        v = (d[0] * .75 + abre * cos(a), d[1] * .8 + r.uniform(.05, .35), d[2] * .75 + abre * sin(a))
        m = sqrt(sum(x * x for x in v))
        pontas += _galhos(b, r, q, tuple(x / m for x in v), comp * r.uniform(.62, .8), w * .62, nivel - 1, mats)
    return pontas


def _raizes(b, r, w, mats):
    for i in range(6):
        a = tau * i / 6 + r.uniform(-.3, .3)
        vara(b, mats[i % 2], (w * .25 * cos(a), w * .7, w * .25 * sin(a)), (w * 1.25 * cos(a), -.8, w * 1.25 * sin(a)), w * .42)


def arvore(k):
    """Árvore cheia de 7 m: copa em blocos girados, em três verdes."""
    r = random.Random(2)
    t = Em(k, k.joint('Tronco', 'root', (0, 0, 0)))
    m = ('casco', 'cascoc')
    _raizes(t, r, 9, m)
    vara(t, 'casco', (0, 0, 0), (1.5, 22, -.8), 9.4, 8.8)
    vara(t, 'cascoc', (1.4, 20, -.8), (.4, 38, 1.0), 7.8, 7.4)
    pontas = []
    for i in range(5):
        a = tau * i / 5 + .3
        pontas += _galhos(t, r, (.6, 34 + 1.4 * i, .6), (.62 * cos(a), .7, .62 * sin(a)), 17, 4.4, 1, m)
    f = Em(k, k.joint('Copa', 'root', (0, 38, 0)))
    centros = [(p, r.uniform(17, 23)) for p in pontas] + [((0, 74, 0), 32), ((8, 88, -4), 26), ((-9, 84, 5), 25), ((0, 98, 0), 19)]
    for i, (p, e) in enumerate(centros):
        f('copae', p, (e * .8, e * .6, e * .8), (0, r.uniform(0, 90), 0))
        for j in range(11):
            y = r.uniform(-.38, .5)
            a, q = j * 2.4, e * .56 * sqrt(1 - (y / .72) ** 2)
            c = (p[0] + q * cos(a), p[1] + e * y, p[2] + q * sin(a))
            tom = 'copac' if y > .24 or c[1] > 92 else 'copae' if y < -.18 else 'copa'
            t0 = e * r.uniform(.3, .48)
            f(tom, c, (t0, t0 * r.uniform(.55, .8), t0 * r.uniform(.8, 1.1)), (r.uniform(-28, 28), r.uniform(0, 90), r.uniform(-28, 28)))


def arvore_seca(k):
    """Árvore morta de 6,5 m, torta, com galhos em garra."""
    r = random.Random(14)
    t = Em(k, k.joint('Tronco', 'root', (0, 0, 0)))
    m = ('seco', 'secoc')
    _raizes(t, r, 8, m)
    pts = [(0, 0, 0), (2.6, 15, 1), (-1.4, 30, -1.5), (3.2, 44, 1.2)]
    for i, w in enumerate((8.6, 7.2, 6.0)):
        vara(t, m[i % 2], pts[i], pts[i + 1], w, w * .92, sobra=2)
    t('dark', (3.2, 21, 4.2), (2.8, 4.8, 1.6), (0, 6, 14))
    for i in range(5):
        a = tau * i / 5 + .7
        _galhos(t, r, (pts[3] if i % 2 else (.6, 36, 0)), (.75 * cos(a), .55, .75 * sin(a)), 17, 3.7, 2, m)


PECAS = dict(char_soldado_01=soldado, char_eulalia_01=eulalia, prop_abertura_livro_01=livro, prop_abertura_mao_rei_01=mao_rei,
             prop_abertura_tinteiro_01=tinteiro, prop_abertura_contrato_01=contrato, prop_abertura_coroa_01=coroa,
             char_credor_olho_01=olho_credor, char_credor_pata_01=pata_credor, char_credor_focinho_01=focinho_credor, char_credor_corpo_01=corpo_credor,
             prop_carroca_trigo_01=carroca_trigo, prop_trigo_01=trigo, env_arvore_01=arvore, env_arvore_seca_01=arvore_seca)


def build(asset: str):
    k = Kit(asset)
    PECAS[asset](k)
    return k.b


def ciclos(editor, asset):
    """Só a Eulália e o soldado levam os clipes comuns dos aldeões; os da abertura ficam na biblioteca do jogo."""
    from mr_lib.aldeoes_anima import ciclos as comuns
    comuns(editor)
