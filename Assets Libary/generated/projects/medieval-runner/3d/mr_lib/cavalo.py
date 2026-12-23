"""Cavalo de carga da carroça dos cobradores (22/12/2026), no método dos monstros: caixas rígidas em
juntas, 16 unidades por metro, frente em +Z. 1,62 m na cernelha, 2,2 m nas orelhas.

Juntas: Body (pivô no quadril de trás, para empinar), Croup, Neck, Head, Ear_L/R, Tail, Tail_2 e, em cada
perna, Leg_, Knee_ e Hoof_ com FL, FR, BL, BR (L = +X). Os varais da carroça passam em x = ±0,47 m e
y = 1,06 m, nas alças do selote.
"""
from __future__ import annotations

from mr_lib import aldeoes
from mr_lib.aldeoes import Kit as KitBase
from mr_lib.corpo2 import rebites

aldeoes.PALETA.update(baio="7a5636", baioe="5c4030", baioc="96704a", casco="3a3027", rosado="8e5c4a")


class Kit(KitBase):
    """Kit dos aldeões com crescimento único por caixa em ciclo de 101 (o original repete a cada 17)."""

    def box(self, mat, group, center, size, rot=(0, 0, 0)):
        antes = 0.01 + 0.003 * (((self.n + 1) * 7919) % 17)
        novo = 0.01 + 0.0006 * (((self.n + 1) * 7919) % 101)
        super().box(mat, group, center, tuple(d + novo - antes for d in size), rot)


def cavalo(k):
    body = k.joint('Body', 'root', (0, 18.5, -8.0))
    croup = k.joint('Croup', body, (0, 21.0, -3.0))
    neck = k.joint('Neck', body, (0, 22.5, 8.5))
    head = k.joint('Head', neck, (0, 32.2, 14.6))
    tail = k.joint('Tail', croup, (0, 25.2, -11.6))
    tail2 = k.joint('Tail_2', tail, (0, 20.4, -14.4))
    m = 'baio'
    # ---- tronco: peito fundo, costelas redondas, dorso selado e garupa dupla de cavalo de tração
    k.box(m, body, (0, 20.6, 6.6), (9.6, 10.6, 7.4), (-4, 0, 0))
    k.box(m, body, (0, 20.0, 10.2), (7.6, 8.0, 3.0), (-10, 0, 0))
    k.box(m, body, (0, 20.4, 0.6), (10.4, 9.6, 8.2))
    k.box(m, body, (0, 20.4, 0.6), (8.6, 11.0, 8.0))
    k.box('baioc', body, (0, 15.4, 1.6), (6.6, 1.6, 11.0), (-3, 0, 0))
    k.box(m, body, (0, 26.0, 5.6), (5.0, 2.4, 6.6), (8, 0, 0))
    for s in (-1, 1):
        k.box(m, body, (s * 4.3, 19.4, 7.0), (2.6, 8.8, 6.0), (8, 0, s * 4))
        k.box('baioc', body, (s * 1.9, 18.4, 11.4), (3.2, 5.6, 1.6), (-14, s * 14, 0))
    k.box(m, croup, (0, 20.8, -5.0), (9.8, 9.4, 5.6), (2, 0, 0))
    k.box(m, croup, (0, 21.4, -8.8), (9.6, 9.0, 5.4), (10, 0, 0))
    k.box(m, croup, (0, 20.4, -11.4), (7.8, 7.4, 2.2), (14, 0, 0))
    for s in (-1, 1):
        k.box(m, croup, (s * 2.4, 25.2, -7.8), (4.4, 2.2, 6.4), (8, 0, s * -7))
        k.box(m, croup, (s * 4.2, 19.0, -8.6), (2.8, 8.4, 6.4), (-6, 0, s * 4))
    # ---- pescoço em arco, três volumes que afinam
    k.box(m, neck, (0, 24.8, 9.6), (6.8, 8.6, 7.6), (34, 0, 0))
    k.box(m, neck, (0, 28.2, 11.8), (5.6, 7.4, 6.6), (32, 0, 0))
    k.box(m, neck, (0, 31.4, 13.6), (4.6, 5.0, 5.8), (26, 0, 0))
    # crina em mechas alternadas, caindo para a esquerda
    for i in range(8):
        t = i / 7
        y, z = 34.4 - 8.6 * t, 12.6 - 6.9 * t
        k.box('hairk', neck, (0.25, y, z), (1.5, 2.3, 2.0), (34, 0, 6 * (-1) ** i))
        k.box('hairk', neck, (2.7 + 1.1 * t, y - 2.4, z + 0.7), (0.9, 4.6 - 0.7 * (i % 3), 1.9), (26, 0, 9 + 5 * (i % 2)))
    # ---- cabeça comprida, ganachas, focinho claro, mancha branca
    k.box(m, head, (0, 33.4, 15.6), (4.6, 4.8, 4.6), (30, 0, 0))
    k.box(m, head, (0, 31.6, 18.4), (3.7, 4.0, 4.6), (36, 0, 0))
    k.box(m, head, (0, 29.5, 21.0), (3.2, 3.3, 3.6), (38, 0, 0))
    k.box('baioe', head, (0, 28.2, 22.6), (3.4, 3.0, 2.2), (34, 0, 0))
    k.box('rosado', head, (0, 27.6, 23.6), (2.6, 2.0, 0.8), (30, 0, 0))
    k.box('baioe', head, (0, 27.3, 20.6), (2.6, 1.3, 4.2), (30, 0, 0))
    k.box('white', head, (0, 34.0, 18.1), (1.6, 0.6, 4.4), (36, 0, 0))
    k.box('white', head, (0, 31.4, 21.2), (1.1, 0.6, 3.8), (38, 0, 0))
    for s in (-1, 1):
        k.box(m, head, (s * 1.9, 31.2, 15.8), (1.2, 4.0, 3.8), (30, 0, 0))
        k.box('eye', head, (s * 2.25, 33.6, 17.2), (0.5, 1.1, 1.2), (30, 0, 0))
        k.box('baioe', head, (s * 2.3, 34.5, 17.0), (0.8, 0.6, 1.9), (30, 0, s * -8))
        k.box('eye', head, (s * 1.35, 28.7, 23.7), (0.7, 0.7, 0.4), (34, 0, 0))
        ear = k.joint('Ear_' + ('L' if s > 0 else 'R'), head, (s * 1.5, 35.6, 14.6))
        k.box(m, ear, (s * 1.6, 37.0, 14.7), (1.2, 3.2, 0.9), (6, 0, s * -9))
        k.box('baioe', ear, (s * 1.6, 36.8, 15.15), (0.6, 2.2, 0.3), (6, 0, s * -9))
    for i, x in enumerate((-0.8, 0.1, 0.9)):
        k.box('hairk', head, (x, 35.4 - 0.4 * (i % 2), 17.0), (0.9, 0.8, 3.4), (44, x * 9, 0))
    # ---- arreio: cabeçada com antolhos, coalheira vermelha com hastes de ferro, selote, retranca e tirantes
    k.box('dark', head, (0, 30.4, 19.8), (3.8, 4.0, 0.8), (37, 0, 0))
    k.box('dark', head, (0, 33.7, 15.3), (5.0, 5.2, 0.8), (18, 0, 0))
    k.box('brass', head, (0, 35.1, 17.4), (1.3, 1.3, 0.5), (-52, 0, 45))
    for s in (-1, 1):
        k.box('dark', head, (s * 2.35, 32.1, 17.4), (0.4, 0.8, 5.4), (38, 0, 0))
        k.box('leather', head, (s * 2.9, 33.6, 17.9), (0.4, 2.5, 2.5), (30, s * -16, 0))
        k.box('brass', head, (s * 2.1, 29.6, 20.8), (0.5, 1.2, 1.2), (37, 0, 0))
    for s in (-1, 1):
        k.box('red', body, (s * 4.0, 23.2, 9.8), (2.6, 9.8, 3.0), (20, 0, s * 11))
        k.box('red', body, (s * 1.9, 17.2, 11.9), (3.8, 2.4, 2.4), (20, 0, s * -30))
        k.box('iron', body, (s * 4.7, 23.6, 10.9), (0.9, 11.6, 1.0), (20, 0, s * 11))
        k.box('brass', body, (s * 3.8, 30.0, 13.0), (1.2, 1.4, 1.2), (20, 0, s * 11))
        k.box('iron', body, (s * 5.7, 19.6, 9.9), (0.8, 1.6, 1.8))
        # tirante do ferro da coalheira até o anel da garupa
        k.box('dark', body, (s * 5.75, 18.3, 1.6), (0.7, 1.3, 16.0), (-4, 0, 0))
        k.box('dark', croup, (s * 5.65, 17.9, -8.6), (0.7, 1.2, 6.4), (5, 0, 0))
        k.box('brass', body, (s * 6.2, 18.3, 1.2), (0.5, 1.5, 1.5))
        # alça do varal
        k.box('dark', body, (s * 6.0, 20.4, 0.4), (0.9, 5.4, 2.0), (0, 0, s * 3))
        k.box('leather', body, (s * 7.3, 17.1, 0.4), (3.2, 0.7, 2.0))
        k.box('dark', croup, (s * 5.0, 22.6, -7.4), (0.6, 7.2, 1.3), (0, 0, s * 5))
    k.box('red', body, (0, 26.4, 5.6), (4.8, 1.8, 4.2), (14, 0, 0))
    k.box('dark', body, (0, 25.8, 0.4), (9.4, 1.2, 3.2))
    k.box('leather', body, (0, 26.8, 0.4), (5.6, 1.5, 3.8))
    k.box('brass', body, (0, 28.0, 0.4), (1.0, 1.4, 1.0))
    k.box('dark', body, (0, 14.6, 0.4), (7.2, 0.8, 2.0))
    k.box('dark', croup, (0, 26.6, -5.2), (1.3, 0.7, 9.6), (7, 0, 0))
    k.box('dark', croup, (0, 17.8, -12.7), (9.4, 1.5, 0.7))
    # manta de carga com barra e medalhas de pedágio
    k.box('red', croup, (0, 26.2, -5.0), (7.4, 0.7, 4.8), (4, 0, 0))
    for s in (-1, 1):
        k.box('red', croup, (s * 5.25, 23.0, -5.0), (0.6, 6.4, 4.8), (0, 0, s * 4))
        k.box('ochre', croup, (s * 5.55, 20.2, -5.0), (0.6, 1.0, 5.0), (0, 0, s * 4))
        k.box('ouro', croup, (s * 5.75, 23.4, -5.0), (0.4, 1.8, 1.8), (45, 0, s * 4))
    # ---- cauda cheia, amarrada no alto
    k.box('hairk', tail, (0, 24.2, -12.8), (2.2, 3.4, 2.2), (40, 0, 0))
    k.box('red', tail, (0, 22.9, -13.7), (2.4, 0.9, 2.4), (30, 0, 0))
    k.box('hairk', tail, (0, 21.0, -14.3), (2.7, 4.6, 2.4), (16, 0, 0))
    k.box('hairk', tail2, (0, 17.0, -14.9), (3.2, 6.4, 2.8), (6, 0, 0))
    k.box('hairk', tail2, (0.7, 13.0, -15.0), (1.5, 4.8, 2.0), (3, 0, 5))
    k.box('hairk', tail2, (-0.8, 13.6, -15.2), (1.4, 4.2, 1.8), (6, 0, -6))
    # ---- pernas: braço forte, joelho marcado, canela, franja clara e casco
    for nome, sx, z in (('FL', 1, 7.2), ('FR', -1, 7.2), ('BL', 1, -8.4), ('BR', -1, -8.4)):
        tras = z < 0
        x = sx * (3.4 if tras else 3.2)
        zk = z - 1.6 if tras else z + 0.1
        yk = 9.4 if tras else 9.0
        leg = k.joint('Leg_' + nome, croup if tras else body, (x, 18.4, z))
        knee = k.joint('Knee_' + nome, leg, (x, yk, zk))
        hoof = k.joint('Hoof_' + nome, knee, (x, 3.6, zk + (0.3 if tras else 0)))
        if tras:
            k.box(m, leg, (x, 16.4, z + 0.5), (4.4, 7.2, 6.4), (6, 0, 0))
            k.box(m, leg, (x, 12.4, z - 0.4), (3.2, 5.6, 4.0), (18, 0, 0))
            k.box('baioe', knee, (x, yk, zk - 0.2), (2.6, 3.0, 3.2), (8, 0, 0))
        else:
            k.box(m, leg, (x, 16.0, z), (3.9, 6.6, 4.8), (-3, 0, 0))
            k.box(m, leg, (x, 12.0, z), (3.0, 5.4, 3.4))
            k.box('baioe', knee, (x, yk, zk + 0.15), (2.6, 2.8, 2.8))
        k.box('baioe', knee, (x, 6.4, zk), (2.0, 5.0, 2.2))
        k.box('white', hoof, (x, 3.3, zk), (2.9, 2.8, 3.0))
        for d in (-1, 1):
            k.box('white', hoof, (x + d * 1.2, 2.4, zk - 0.7), (1.1, 2.8, 2.2), (12, 0, d * 9))
        k.box('white', hoof, (x, 2.3, zk - 1.6), (2.2, 2.8, 1.2), (14, 0, 0))
        k.box('casco', hoof, (x, 0.95, zk + 0.5), (3.2, 1.9, 3.8))
        k.box('casco', hoof, (x, 1.7, zk + 0.5), (2.8, 1.0, 3.2), (-6, 0, 0))
        k.box('iron', hoof, (x, 0.2, zk + 0.55), (3.3, 0.38, 3.95))


def build(asset: str):
    k = Kit(asset)
    cavalo(k)
    return k.b
