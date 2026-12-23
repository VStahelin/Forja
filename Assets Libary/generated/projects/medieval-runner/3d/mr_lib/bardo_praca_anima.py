"""Ciclos da apresentação do bardo, em graus, nas juntas do herói.

- Sing_Banjo (2,4 s, quatro batidas): o corpo balança de um lado para o outro com os pés no chão, a mão
  direita dedilha a pele do banjo, a esquerda anda pelo braço e a boca abre nas sílabas.
- Sit_Watch (4,8 s) e Sit_Clap (2,4 s): sentado no banco, balançando no mesmo compasso.

As mãos são levadas ao alvo por cinemática inversa no espaço do tronco. O banjo é preso ao nó Body no Godot
com BANJO_POS (metros a partir da junta) e BANJO_GIRO, então mudou aqui, muda lá.
"""
from __future__ import annotations

from math import sin, cos, tau, pi, radians, degrees, acos, atan2

import numpy as np

from mr_lib.bardo_praca import COXA

U = 16.0
BANJO_POS = (-0.075, 0.235, 0.245)
BANJO_GIRO = -66.0
ASSENTO = 0.533 * U      # topo do banco da praça, em unidades


def _rx(a): c, s = cos(a), sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def _ry(a): c, s = cos(a), sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def _rz(a): c, s = cos(a), sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def braco(ombro, alvo, L1, L2, polo):
    """Ombro (x, y, z) e cotovelo (x) para o punho chegar ao alvo, com o cotovelo voltado para `polo`."""
    d = np.array(alvo, float) - np.array(ombro, float)
    r = min(np.linalg.norm(d), (L1 + L2) * 0.999)
    d = d / np.linalg.norm(d)
    dobra = pi - acos(max(-1, min(1, (L1 * L1 + L2 * L2 - r * r) / (2 * L1 * L2))))
    a1 = acos(max(-1, min(1, (L1 * L1 + r * r - L2 * L2) / (2 * L1 * r))))
    p = np.array(polo, float)
    p = p - d * p.dot(d)
    p /= np.linalg.norm(p)
    cima = d * cos(a1) + p * sin(a1)                       # direção do braço
    # Base do ombro: -Y ao longo do braço; dobrar o cotovelo em -X leva o antebraço para +Z local.
    y = -cima
    z = d - cima * d.dot(cima)
    z /= np.linalg.norm(z)
    x = np.cross(y, z)
    R = np.column_stack([x, y, z])                          # R = Rz · Ry · Rx
    ey = -np.arcsin(max(-1, min(1, R[2, 0])))
    ex, ez = atan2(R[2, 1], R[2, 2]), atan2(R[1, 0], R[0, 0])
    return (degrees(ex), degrees(ey), degrees(ez)), -degrees(dobra)


class Corpo:
    def __init__(self, hy, sy, sx):
        self.hy, self.sy, self.sx = hy, sy, sx
        ey = sy - (sy - hy) * 0.62
        wy = ey - (sy - hy) * 0.52
        self.L1, self.L2 = sy - ey, ey - wy
        self.coxa, self.canela = hy * 0.48, hy * 0.52

    def ombro(self, lado):
        return np.array([self.sx * lado, self.sy - self.hy, 0.0])


CORPOS = dict(char_praca_bardo_01=Corpo(12.6, 20.9, 4.35), char_praca_mulher_sentada_01=Corpo(12.6, 20.1, 3.75),
              char_praca_moca_sentada_01=Corpo(12.6, 20.1, 3.75), char_praca_homem_sentado_01=Corpo(13.0, 20.85, 4.35),
              char_praca_anao_sentado_01=Corpo(7.4, 15.4, 5.3))


def _no_banjo(x, y, z):
    """Ponto do banjo (metros, no espaço dele) no espaço do tronco, em unidades."""
    p = _rz(radians(BANJO_GIRO)) @ np.array([x, y, z]) + np.array(BANJO_POS)
    return p * U


def _canta(editor, c):
    D, N = 2.4, 97      # primo: nenhuma chave cai em cima das amostras do exportador
    clip = editor.animation('Sing_Banjo', duration=D, loop=True)
    # Sílabas: (início, fim) em fração do ciclo, com pausas para respirar.
    silabas = [(0.02, 0.11), (0.14, 0.21), (0.25, 0.42), (0.52, 0.60), (0.63, 0.70), (0.74, 0.93)]
    notas = [0.44, 0.50, 0.40, 0.33]                         # casa do braço em cada batida
    for f in range(N + 1):
        u = f / N
        t, p = D * u, tau * u

        def turn(g, x=0.0, y=0.0, z=0.0):
            clip.group(g).key(t, rotation=(x, y, z))

        lado = sin(p)                                        # um balanço completo por ciclo
        pulso = 0.5 - 0.5 * cos(4 * p)                       # quatro batidas
        desvio, baixa = 1.05 * lado, 0.10 + 0.34 * pulso
        clip.group('Pelvis').key(t, position=(desvio, -baixa, 0))
        turn('Pelvis', 0, 5 * sin(p - 0.3), -2.0 * lado)
        turn('Body', 3 + 2.2 * pulso, 5 * sin(p - 0.5), -6.5 * sin(p - 0.25))
        turn('Head', -9 - 5 * sin(2 * p + 0.6) + 2 * pulso, 9 * sin(p + 0.5), 7 * sin(p - 0.6))
        # Pés plantados: a perna compensa o desvio e a descida do quadril.
        dobra = degrees(acos(max(-1, min(1, 1 - baixa / c.coxa))))
        for l, s in (('L', 1), ('R', -1)):
            solta = 1.0 if (l == 'R') else 0.0
            pe = 13 * solta * max(0.0, sin(4 * p)) ** 1.5    # o pé direito marca o tempo
            z = -degrees(atan2(desvio, c.hy - 1.9)) + 2.0 * lado
            turn('Hip_' + l, -dobra, s * 7, z + s * 1.5)
            turn('Knee_' + l, dobra * 1.95)
            turn('Ankle_' + l, -dobra * 0.95 - pe, 0, degrees(atan2(desvio, c.hy - 1.9)) - s * 1.5)
        # Mão direita: vai e vem de dedilhado sobre a pele, duas vezes por batida.
        ded = sin(8 * p)
        alvo = _no_banjo(-0.055 + 0.018 * ded, -0.005 + 0.012 * sin(8 * p + 1), 0.085)
        omb, cot = braco(c.ombro(-1), alvo + np.array([-1.0, 0.55, 0.15]), c.L1, c.L2, (-0.8, -0.55, -0.25))
        turn('Shoulder_R', *omb)
        turn('Elbow_R', cot)
        turn('Wrist_R', 8 * ded, 0, 10 * ded)
        # Mão esquerda: escorrega entre quatro casas, uma por batida.
        b = u * 4
        i, fr = int(b) % 4, b - int(b)
        e = max(0.0, min(1.0, (fr - 0.72) / 0.28))
        e = e * e * (3 - 2 * e)
        casa = notas[i] + (notas[(i + 1) % 4] - notas[i]) * e
        alvo = _no_banjo(0.075, casa, -0.045)
        omb, cot = braco(c.ombro(1), alvo, c.L1, c.L2, (0.75, -0.6, -0.1))
        turn('Shoulder_L', *omb)
        turn('Elbow_L', cot)
        turn('Wrist_L', -10 + 5 * sin(4 * p))
        # Boca, capa e barra da capa.
        abre = 0.0
        for a, z in silabas:
            if a < u < z:
                abre = max(abre, min(1.0, 3.2 * sin(pi * (u - a) / (z - a))))
        clip.group('Boca').key(t, position=(0, 0, 1.0 * abre))
        turn('Cape', 5 + 2 * pulso, 0, 5 * sin(p - 0.8))
        turn('Hem', 4 + 3 * sin(2 * p - 1), 0, 6 * sin(p - 1.3))


def _senta(editor, c, nome, D, palmas, anao):
    N = 67      # primo, pelo mesmo motivo do canto
    clip = editor.animation(nome, duration=D, loop=True)
    voltas = round(D / 2.4)
    meia = 1.45 if not anao else 1.6                         # meia espessura da coxa
    coxa = COXA if not anao else 82.0
    for f in range(N + 1):
        u = f / N
        t, p = D * u, tau * u * voltas
        r = tau * u

        def turn(g, x=0.0, y=0.0, z=0.0):
            clip.group(g).key(t, rotation=(x, y, z))

        pulso = 0.5 - 0.5 * cos(4 * p)
        clip.group('Pelvis').key(t, position=(0, ASSENTO + meia - c.hy, 0))
        turn('Body', 3 + 1.2 * pulso, 2 * sin(r), 3.2 * sin(p))
        turn('Head', -5 + 3.5 * pulso, 5 * sin(r + 0.7), 5 * sin(p - 0.5))
        for l, s in (('L', 1), ('R', -1)):
            balanca = 16 * sin(p + (0 if s > 0 else pi)) if anao else 0.0
            pe = 9 * max(0.0, sin(4 * p)) if (l == 'R' and not anao) else 0.0
            turn('Hip_' + l, -coxa, s * (4 if not anao else 7), 0)
            turn('Knee_' + l, coxa - 4 + balanca)
            turn('Ankle_' + l, 4 - pe)
            if palmas:
                junta = abs(sin(2 * p)) ** 0.7               # bate quando chega a zero, na batida
                alvo = np.array([s * (0.55 + 2.7 * junta), 5.0 + 0.4 * junta, 5.6 if not anao else 7.4])
                polo = (s * 0.8, -0.8, -0.2)
            else:
                alvo = np.array([s * (2.0 if not anao else 2.9), 2.1 - 0.12 * pulso * (l == 'R'), 3.9 if not anao else 5.4])
                polo = (s * 0.9, -0.1, -0.5)
            omb, cot = braco(c.ombro(s), alvo, c.L1, c.L2, polo)
            turn('Shoulder_' + l, *omb)
            turn('Elbow_' + l, cot)
            turn('Wrist_' + l, 0 if palmas else 14)


def ciclos(editor, asset):
    c = CORPOS[asset]
    if asset == 'char_praca_bardo_01':
        _canta(editor, c)
        return
    anao = 'anao' in asset
    _senta(editor, c, 'Sit_Watch', 4.8, False, anao)
    _senta(editor, c, 'Sit_Clap', 2.4, True, anao)
