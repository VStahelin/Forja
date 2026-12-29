"""Chicote do Cocheiro (29/12/2026): os elos seguem um desenho no mundo e nenhum passa para baixo do chão.

`no_chao` corrige os clipes que já existem: o elo que afundaria deita no piso. `desenha` faz o fio de um golpe novo a
partir de (tempo, rumo, tombo, rumo por elo, tombo por elo), em graus: rumo 0 é a frente, 90 a esquerda dele; tombo 0 é
deitado, 90 aponta para baixo. O atraso da ponta é o rumo por elo, contrário ao movimento.
"""
from math import cos, radians, sin

import numpy as np

from mr_lib.arma_na_mao import _euler, _giro, _limpa

PISO = 0.7          # meia espessura do couro
FPS = 40


def _leva(a, b):
    """Menor giro que leva o vetor a até b."""
    v, c = np.cross(a, b), float(a @ b)
    s = np.linalg.norm(v)
    if s < 1e-7:
        return np.eye(3)
    x, y, z = v / s
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + s * K + (1 - c) * K @ K


def _deita(d, o, L, rumo):
    """Direção do elo que sai de `o` sem a ponta furar o piso."""
    baixo = (PISO - o[1]) / L
    if d[1] >= baixo:
        return d
    y = min(1.0, max(-1.0, baixo))
    h = np.array((d[0], 0.0, d[2]))
    # Elo quase em pé não tem rumo próprio: segue o anterior.
    h = h + rumo * max(0.0, .5 - np.linalg.norm(h))
    h = h / (np.linalg.norm(h) + 1e-9)
    return np.array((0, y, 0)) + h * np.sqrt(max(0.0, 1 - y * y))


def _resolve(editor, clip, elos, L, direcao):
    """Regrava os elos do clipe. `direcao(i, t, G)` diz para onde o elo i aponta; G é o giro do elo anterior."""
    n = max(2, round(clip.duration * FPS))
    tempos = [min(round(clip.duration * i / n, 5), clip.duration) for i in range(n + 1)]
    z = np.array((0, 0, 1.0))
    feito = []
    for t in tempos:
        G, o = _giro(editor, clip, 'Wrist_R', t), np.array(clip.world_point(elos[0], t))
        rumo = np.array((G[0, 2], 0, G[2, 2])) + np.array((-.3, 0, .6))
        rumo = rumo / (np.linalg.norm(rumo) + 1e-9)
        r = []
        for i in range(len(elos)):
            d, base = direcao(i, t, G)
            d = _deita(d / np.linalg.norm(d), o, L, rumo)
            R = _leva(base @ z, d) @ base
            r.append(_euler(G.T @ R))
            G, o = R, o + d * L
            h = np.array((d[0], 0, d[2]))
            if np.linalg.norm(h) > .2:
                rumo = h / np.linalg.norm(h)
        feito.append(r)
    for i, nome in enumerate(elos):
        _limpa(editor, clip, nome)
        antes = None
        for t, r in zip(tempos, feito):
            a = np.array(r[i])
            if antes is not None:
                a += 360 * np.round((antes - a) / 360)
            antes = a
            clip.group(nome).key(t, rotation=tuple(a))


def no_chao(editor, nome, elos, L):
    clip = editor._clips[nome]
    # As rotações de antes, lidas inteiras: os elos são regravados um por um.
    guarda = {}
    n = max(2, round(clip.duration * FPS))
    for i in range(n + 1):
        t = min(round(clip.duration * i / n, 5), clip.duration)
        Gs = [_giro(editor, clip, j, t) for j in ['Wrist_R'] + elos]
        guarda[t] = [a.T @ b for a, b in zip(Gs, Gs[1:])]

    def direcao(i, t, G):
        R = G @ guarda[t][i]
        return R @ np.array((0, 0, 1.0)), R
    _resolve(editor, clip, elos, L, direcao)


def desenha(editor, nome, elos, L, chaves):
    clip = editor._clips[nome]

    def valor(t):
        for a, b in zip(chaves, chaves[1:]):
            if t <= b[0] + 1e-6:
                u = min(1, max(0, (t - a[0]) / (b[0] - a[0])))
                u = u if len(b) > 5 and b[5] == 'lin' else u * u * (3 - 2 * u)
                return [x + (y - x) * u for x, y in zip(a[1:5], b[1:5])]
        return chaves[-1][1:5]

    def direcao(i, t, G):
        r, p, dr, dp = valor(t)
        r, p = radians(r + dr * i), radians(p + dp * i)
        return np.array((sin(r) * cos(p), -sin(p), cos(r) * cos(p))), G
    _resolve(editor, clip, elos, L, direcao)
