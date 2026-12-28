"""Punho das armas compridas (28/12/2026): cajado, lança e arco. E o braço do escudo de torre.

Essas peças são modeladas em pé, então ficam paralelas ao antebraço: quando o braço sobe, elas viram de ponta-cabeça.
Aqui o punho é resolvido depois que os clipes foram feitos, para a peça apontar para onde o golpe pede. O ângulo é o
tombo da ponta: 0 em pé, 90 deitada para a frente, -90 deitada para trás. Nada muda na duração nem nos outros membros,
fora o braço que carrega a peça onde está dito. March e Thrust (atos_anima.py) ficam como estão.
"""
from math import asin, atan2, cos, degrees, radians, sin, tau

import numpy as np

QUADROS = 30


def _giro(editor, clip, junta, t):
    """Rotação da junta no mundo, coluna por eixo."""
    o = np.array(clip.world_point(junta, t))
    p = np.array(editor.rest_point(junta))
    return np.column_stack([np.array(clip.world_point(junta, t, tuple(p + e))) - o for e in np.eye(3)])


def _angulos(v):
    """Menor giro que leva +Y até v, em graus x, y, z (Rz · Ry · Rx)."""
    v = v / np.linalg.norm(v)
    eixo = np.cross((0, 1, 0), v)
    s, c = np.linalg.norm(eixo), v[1]
    if s < 1e-6:
        return (0.0, 0.0, 0.0) if c > 0 else (180.0, 0.0, 0.0)
    x, y, z = eixo / s
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    R = np.eye(3) + s * K + (1 - c) * K @ K
    return tuple(degrees(a) for a in (atan2(R[2, 1], R[2, 2]), -asin(max(-1, min(1, R[2, 0]))), atan2(R[1, 0], R[0, 0])))


def _entre(chaves, t):
    if not isinstance(chaves, (list, tuple)):
        return chaves
    if t <= chaves[0][0]:
        return chaves[0][1]
    for (t0, a), (t1, b) in zip(chaves, chaves[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0)
            u = u * u * (3 - 2 * u)
            return tuple(x + (y - x) * u for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * u
    return chaves[-1][1]


def _limpa(editor, clip, junta):
    clip._tracks.pop(editor._resolve('group', junta).uuid, None)


def _tempos(clip, extra=()):
    n = max(2, round(clip.duration * QUADROS))
    ts = sorted({round(clip.duration * i / n, 5) for i in range(n)} | {t for t in extra if t < clip.duration} | {clip.duration})
    return ts


def braco(editor, nome, **juntas):
    """Troca o braço num clipe: cada junta recebe uma função do tempo ou uma lista de (tempo, rotação)."""
    clip = editor._clips[nome]
    for junta, valor in juntas.items():
        _limpa(editor, clip, junta)
        for t in _tempos(clip, () if callable(valor) else [q[0] for q in valor]):
            clip.group(junta).key(t, rotation=valor(t) if callable(valor) else _entre(valor, t))


def aponta(editor, nome, punho, tombo):
    """Resolve o punho para a peça ficar no `tombo` pedido, fixo ou em (tempo, graus)."""
    clip = editor._clips[nome]
    _limpa(editor, clip, punho)
    antebraco = punho.replace('Wrist', 'Elbow')
    antes = None
    extra = [q[0] for q in tombo] if isinstance(tombo, (list, tuple)) else []
    for t in _tempos(clip, extra):
        a = radians(_entre(tombo, t))
        v = _giro(editor, clip, antebraco, t).T @ np.array((0, cos(a), sin(a)))
        r = np.array(_angulos(v))
        if antes is not None:
            r += 360 * np.round((antes - r) / 360)
        antes = r
        clip.group(punho).key(t, rotation=tuple(r))


def _carrega(editor, lado, ombro, cotovelo, balanca=5.0):
    """Braço meio dobrado que leva a peça longe do chão, balançando pouco."""
    s = 1 if lado == 'L' else -1
    for nome, forca in (('Idle', .15), ('Walk', .7), ('Run', 1.0)):
        D = editor._clips[nome].duration
        braco(editor, nome, **{
            'Shoulder_' + lado: lambda t, D=D, f=forca: (ombro - s * balanca * f * sin(tau * t / D), 0, 12 * s),
            'Elbow_' + lado: lambda t, D=D, f=forca: (cotovelo + 3 * f * cos(2 * tau * t / D), 0, 0)})


def _morre(editor, lado, deitado=-4):
    """Cai com o braço aberto no chão e a peça deitada ao lado."""
    s = 1 if lado == 'L' else -1
    braco(editor, 'Death', **{'Shoulder_' + lado: [(0, (0, 0, 0)), (.25, (-34, 0, 20 * s)), (.55, (deitado - 2, 0, 44 * s)), (.7, (deitado, 0, 46 * s))],
                              'Elbow_' + lado: [(0, (-20, 0, 0)), (.55, (-6, 0, 0)), (.7, (-4, 0, 0))]})
    aponta(editor, 'Death', 'Wrist_' + lado, [(0, 5), (.25, -20), (.55, -88), (.7, -90)])
    aponta(editor, 'Death_Slam', 'Wrist_' + lado, [(0, 10), (.07, 60), (.2, 90), (.75, 90)])


def _xama(editor):
    _carrega(editor, 'R', -20, -64)
    for nome, a in (('Idle', 4), ('Walk', 8), ('Run', 14), ('Ride_Idle', 6), ('Brake', 8)):
        aponta(editor, nome, 'Wrist_R', a)
    R, E = (-20, 0, -12), (-64, 0, 0)
    # Conjura com o cajado erguido na frente e a mão livre no alto; empurra a ponta para o alvo.
    braco(editor, 'Cast', Shoulder_R=[(0, R), (.3, (-88, 0, -22)), (.6, (-74, 0, -6)), (.9, R)], Elbow_R=[(0, E), (.3, (-34, 0, 0)), (.6, (-8, 0, 0)), (.9, E)])
    aponta(editor, 'Cast', 'Wrist_R', [(0, 4), (.3, -10), (.45, -10), (.6, 42), (.9, 4)])
    r, e = (-24, 0, -24), (-48, 0, 0)
    braco(editor, 'Ride_Cast', Shoulder_R=[(0, r), (.28, (-88, 0, -22)), (.5, (-92, 0, -22)), (.6, (-74, 0, -6)), (.78, (-72, 0, -8)), (1.1, r)],
          Elbow_R=[(0, e), (.28, (-34, 0, 0)), (.5, (-36, 0, 0)), (.6, (-6, 0, 0)), (.78, (-10, 0, 0)), (1.1, e)])
    aponta(editor, 'Ride_Cast', 'Wrist_R', [(0, 6), (.28, -10), (.5, -12), (.6, 42), (.78, 38), (1.1, 6)])
    # De perto ele desce o cristal em cima do herói.
    aponta(editor, 'Windup', 'Wrist_R', [(0, 4), (.2, -30), (.6, -34)])
    aponta(editor, 'Strike', 'Wrist_R', [(0, -34), (.07, 74), (.24, 80), (.42, 4)])
    aponta(editor, 'Attack', 'Wrist_R', [(0, 4), (.18, -30), (.3, 74), (.6, 4)])
    _morre(editor, 'R')


def _esqueleto(editor):
    for nome, a in (('Idle', 3), ('Walk', 12), ('Run', 22), ('Brake', 14)):
        aponta(editor, nome, 'Wrist_R', a)
    aponta(editor, 'Windup', 'Wrist_R', [(0, 10), (.2, 88), (.6, 88)])
    aponta(editor, 'Strike', 'Wrist_R', [(0, 88), (.07, 92), (.24, 90), (.42, 10)])
    aponta(editor, 'Attack', 'Wrist_R', [(0, 10), (.18, 98), (.3, 96), (.42, 90), (.6, 10)])
    _morre(editor, 'R', -22)


def _arqueiro(editor):
    _carrega(editor, 'L', -18, -52)
    for nome, a in (('Idle', 18), ('Walk', 24), ('Run', 30), ('Ride_Idle', 14), ('Brake', 20)):
        aponta(editor, nome, 'Wrist_L', a)
    aponta(editor, 'Shoot', 'Wrist_L', [(0, 18), (.15, 0), (.6, 0), (.9, 18)])
    aponta(editor, 'Ride_Shoot', 'Wrist_L', [(0, 14), (.18, 0), (.66, 0), (1.0, 14)])
    for nome in ('Windup', 'Strike', 'Attack'):
        aponta(editor, nome, 'Wrist_L', 18)
    _morre(editor, 'L')


def _euler(R):
    return tuple(degrees(a) for a in (atan2(R[2, 1], R[2, 2]), -asin(max(-1, min(1, R[2, 0]))), atan2(R[1, 0], R[0, 0])))


def _escudeiro(editor):
    # O escudo de torre é preso ao antebraço: arma o machado com o braço baixo e o escudo em pé, voltado para o herói.
    clip = editor._clips['Windup']
    frente = {t: _euler(_giro(editor, clip, 'Body', t).T) for t in (.2, .6)}
    solto, dobra = (-10, 0, 10), (-40, 0, 0)
    braco(editor, 'Windup', Shoulder_L=[(0, solto), (.2, frente[.2]), (.6, frente[.6])], Elbow_L=[(0, dobra), (.2, (0, 0, 0)), (.6, (0, 0, 0))])
    braco(editor, 'Strike', Shoulder_L=[(0, frente[.2]), (.07, (38, 0, 30)), (.24, (38, 0, 30)), (.42, solto)],
          Elbow_L=[(0, (0, 0, 0)), (.07, dobra), (.42, dobra)])


def _pontos(editor, junta):
    """Vértices de tudo que está preso direto na junta, na pose parada."""
    d = editor._data
    pecas = {e['uuid']: e for e in d['elements']}
    grupos = {g['uuid']: g for g in d.get('groups', [])}
    achados = []

    def desce(no, dono):
        if isinstance(no, str):
            if dono == junta:
                e = pecas[no]
                x, y, z = np.radians(e.get('rotation', [0, 0, 0]))
                R = (np.array([[cos(z), -sin(z), 0], [sin(z), cos(z), 0], [0, 0, 1]]) @ np.array([[cos(y), 0, sin(y)], [0, 1, 0], [-sin(y), 0, cos(y)]])
                     @ np.array([[1, 0, 0], [0, cos(x), -sin(x)], [0, sin(x), cos(x)]]))
                achados.append(np.array(list(e['vertices'].values())) @ R.T + np.array(e['origin']))
            return
        nome = grupos.get(no['uuid'], no).get('name')
        for c in no['children']:
            desce(c, dono if nome.endswith('_content') else nome)
    for no in d['outliner']:
        desce(no, None)
    return np.vstack(achados)


def assenta(editor, punho='Wrist_R', cabo=(0, 0, 1), piso=-0.5, quadros=60):
    """Arma pesada que passava para baixo do chão: o punho levanta só o que falta para ela encostar no piso.
    Vale para todos os clipes; quadro em que a arma não toca o chão fica como estava. `cabo` aponta da mão para a ponta."""
    P = _pontos(editor, punho) - np.array(editor.rest_point(punho))
    cotovelo = punho.replace('Wrist', 'Elbow')
    for clip in editor._clips.values():
        n = max(2, round(clip.duration * quadros))
        novos, mudou, antes = [], False, None
        for t in [min(round(clip.duration * i / n, 5), clip.duration) for i in range(n + 1)]:
            G, o = _giro(editor, clip, punho, t), np.array(clip.world_point(punho, t))
            mais_baixo = lambda R: (P @ (R @ G).T)[:, 1].min() + o[1]
            R = np.eye(3)
            if mais_baixo(R) < piso:
                mudou = True
                d = G @ np.array(cabo, float)
                h = np.array((d[0], 0, d[2] + .35))
                eixo = np.cross(d, h / np.linalg.norm(h) + np.array((0, .5, 0)))
                x, y, z = eixo / np.linalg.norm(eixo)
                K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
                gira = lambda a: np.eye(3) + sin(a) * K + (1 - cos(a)) * K @ K
                a = next((radians(g) for g in range(1, 150) if mais_baixo(gira(radians(g))) >= piso), None)
                if a is None:
                    a = max((radians(g) for g in range(150)), key=lambda g: mais_baixo(gira(g)))
                lo, hi = a - radians(1), a
                for _ in range(12):
                    m = (lo + hi) / 2
                    lo, hi = (lo, m) if mais_baixo(gira(m)) >= piso else (m, hi)
                R = gira(hi)
            r = np.array(_euler(_giro(editor, clip, cotovelo, t).T @ R @ G))
            if antes is not None:
                r += 360 * np.round((antes - r) / 360)
            antes = r
            novos.append((t, tuple(r)))
        if mudou:
            _limpa(editor, clip, punho)
            for t, r in novos:
                clip.group(punho).key(t, rotation=r)


DO_TIPO = dict(xama=_xama, esqueleto=_esqueleto, arqueiro=_arqueiro, escudeiro=_escudeiro)


def firma(editor, tipo):
    if tipo in DO_TIPO:
        DO_TIPO[tipo](editor)
