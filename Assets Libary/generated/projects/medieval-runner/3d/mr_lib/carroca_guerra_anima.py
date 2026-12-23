"""Clipes da carroça. Roll (2,4 s, em laço): as rodas giram para a frente e a caixa sacode; feito para 7,2 m/s,
então use speed_scale = velocidade / 7.2. Break (1,1 s, uma vez), só na quebrada: da carroça montada aos destroços."""
from math import sin, cos, pi, tau

from mr_lib.carroca_guerra import destrocos


def _roll(editor):
    D, N = 2.4, 96
    clip = editor.animation('Roll', duration=D, loop=True)
    for f in range(N + 1):
        u = f / N
        t, p = D * u, tau * u
        # 4 voltas na roda de trás e 5 na da frente: 17,3 m e 17,7 m no mesmo tempo.
        for n, v in (('BL', 4), ('BR', 4), ('FL', 5), ('FR', 5)):
            clip.group('Roda_' + n).key(t, rotation=(360 * v * u, 0, 0))
        pulo = 0.32 * abs(sin(3 * p)) + 0.22 * abs(sin(5 * p + 0.7))
        clip.group('Caixa').key(t, position=(0.18 * sin(2 * p), pulo, 0))
        clip.group('Caixa').key(t, rotation=(0.7 * sin(4 * p), 0, 1.3 * sin(2 * p) + 0.5 * sin(5 * p)))
        clip.group('Varais').key(t, rotation=(0.8 * sin(5 * p + 1), 0.5 * sin(2 * p), 0))


def _break(editor):
    D, N = 1.1, 22
    clip = editor.animation('Break', duration=D, loop=False)
    for i, (nome, (m, f, rot, h)) in enumerate(destrocos().items()):
        fim = 0.62 + 0.3 * ((i * 7) % 5) / 5            # cada peça cai no seu tempo
        for j in range(N + 1):
            u = j / N
            s = min(1.0, u / fim)
            q = 1 - (1 - s) ** 1.5
            y = h * 4 * s * (1 - s)
            if s >= 1 and u < 1:                        # quique curto
                b = (u - fim) / (1 - fim)
                y = 0.10 * h * sin(pi * min(1, b * 1.4)) if b * 1.4 < 1 else 0
            d = [(a - c) * (1 - q) for a, c in zip(m, f)]
            d[1] = (m[1] - f[1]) * (1 - s * s) + y
            clip.group(nome).key(D * u, position=tuple(d))
            clip.group(nome).key(D * u, rotation=tuple(-r * (1 - q) for r in rot))


def ciclos(editor, grupos, asset):
    _break(editor) if 'quebrada' in asset else _roll(editor)
