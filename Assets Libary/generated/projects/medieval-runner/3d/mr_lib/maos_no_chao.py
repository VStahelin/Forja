"""Mãos que passavam para baixo do chão (29/12/2026): o ombro levanta o braço só o que falta para a mão encostar.

Usar depois dos clipes prontos e antes de `assenta` (arma_na_mao.py), que cuida da arma.
"""
from math import cos, radians, sin

import numpy as np

from mr_lib.arma_na_mao import _euler, _giro, _limpa, _pontos


def maos(editor, piso=0.0, quadros=60, fora=()):
    """Vale para todos os clipes, menos os de `fora`. Quadro em que a mão não toca o chão fica como estava."""
    mao = _pontos(editor, 'Wrist_L')
    for clip in editor._clips.values():
        if clip.name in fora:
            continue
        for lado, s in (('L', 1), ('R', -1)):
            ombro, punho = 'Shoulder_' + lado, 'Wrist_' + lado
            P = mao * (s, 1, 1) - np.array(editor.rest_point(punho))
            n = max(2, round(clip.duration * quadros))
            novos, mudou, antes = [], False, None
            for t in [min(round(clip.duration * i / n, 5), clip.duration) for i in range(n + 1)]:
                o = np.array(clip.world_point(ombro, t))
                w = np.array(clip.world_point(punho, t))
                pts = P @ _giro(editor, clip, punho, t).T + w - o
                R = np.eye(3)
                if (pts[:, 1] + o[1]).min() < piso:
                    mudou = True
                    d = w - o
                    e = np.cross(d, (0, 1, 0))
                    if np.linalg.norm(e) < 0.5:
                        e = np.array((-1.0, 0, 0))
                    x, y, z = e / np.linalg.norm(e)
                    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
                    gira = lambda a: np.eye(3) + sin(a) * K + (1 - cos(a)) * K @ K
                    baixo = lambda a: (pts @ gira(a).T)[:, 1].min() + o[1]
                    a = next((radians(g) for g in range(1, 120) if baixo(radians(g)) >= piso), radians(90))
                    lo, hi = a - radians(1), a
                    for _ in range(10):
                        m = (lo + hi) / 2
                        lo, hi = (lo, m) if baixo(m) >= piso else (m, hi)
                    R = gira(hi)
                pai = _giro(editor, clip, 'Body', t)
                r = np.array(_euler(pai.T @ R @ _giro(editor, clip, ombro, t)))
                if antes is not None:
                    r += 360 * np.round((antes - r) / 360)
                antes = r
                novos.append((t, tuple(r)))
            if mudou:
                _limpa(editor, clip, ombro)
                for t, r in novos:
                    clip.group(ombro).key(t, rotation=r)


def mede(editor, piso=0.0):
    """Quanto a mão ainda passa do chão em cada clipe, em unidades do modelo (16 por metro)."""
    mao = _pontos(editor, 'Wrist_L')
    for nome, clip in editor._clips.items():
        pior = 0
        for lado, s in (('L', 1), ('R', -1)):
            P = mao * (s, 1, 1) - np.array(editor.rest_point('Wrist_' + lado))
            for i in range(61):
                t = clip.duration * i / 60
                y = (P @ _giro(editor, clip, 'Wrist_' + lado, t).T)[:, 1].min() + clip.world_point('Wrist_' + lado, t)[1]
                pior = min(pior, y - piso)
        if pior < -0.3:
            print('MAO', nome, round(pior, 1))
