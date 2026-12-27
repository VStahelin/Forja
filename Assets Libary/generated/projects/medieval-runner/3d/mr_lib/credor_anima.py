"""Esqueleto e movimentos do Credor (char_credor_dragao_02). A aparência não muda: aqui só entram juntas e clipes.

rig(j)            põe no bbmodel as juntas que faltavam: bacia, quatro dedos em cada asa e as faixas da membrana.
credor(piv)       lista de (nome, duração, repete, f), com f(t) -> {junta: ângulos (x, y, z)} e {'@junta': deslocamento}.
Ângulos em graus, somados ao modelo parado, na ordem y, x, z. x positivo abaixa a frente da junta. 16 unidades = 1 m.
As patas são presas ao chão por cálculo (IK). O jogo usa a mesma lista: art-work/abertura/credor.py importa este arquivo.
"""
from math import acos, atan2, cos, degrees, pi, radians, sin
import uuid

import numpy as np

INCL, MIRA = 14, 58            # inclinação da cabeça e para onde o olho aponta, iguais aos de mr_lib/credor3.py
PATAS = {'E': 1, 'D': -1}
FRENTE, TRAS = ('Corpo', 'Peito', 'Ombro_%s', 'Cotovelo_%s', 'Pulso_%s'), ('Corpo', 'Bacia', 'Quadril_%s', 'Joelho_%s', 'Tornozelo_%s')
MAO, COTOVELO, OMBRO = (np.array(p, float) for p in ((55, 103, 5), (35, 77, -3), (13, 56, 9)))      # asa esquerda
PONTAS = [np.array(p, float) for p in ((111, 122, -16), (117, 88, -25), (103, 55, -30), (77, 32, -30))]     # ponta de cada dedo
FUROS = {(0, 3, 2), (2, 4, 1), (1, 4, 3), (3, 3, 2)}      # rasgos da membrana, na ordem de credor3.asa


def rx(a): c, s = cos(radians(a)), sin(radians(a)); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = cos(radians(a)), sin(radians(a)); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = cos(radians(a)), sin(radians(a)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def euler(v): return ry(v[1]) @ rx(v[0]) @ rz(v[2])


def curva(ts, vs):
    """Hermite monótona: entra e sai macio, sem passar do valor."""
    n = len(ts)
    if n == 1: return lambda t: vs[0]
    h = [ts[i + 1] - ts[i] for i in range(n - 1)]; d = [(vs[i + 1] - vs[i]) / h[i] for i in range(n - 1)]; m = [0.0] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    def f(t):
        if t <= ts[0]: return vs[0]
        if t >= ts[-1]: return vs[-1]
        i = max(k for k in range(n - 1) if ts[k] <= t); u = (t - ts[i]) / h[i]
        return (2 * u**3 - 3 * u * u + 1) * vs[i] + (u**3 - 2 * u * u + u) * h[i] * m[i] + (3 * u * u - 2 * u**3) * vs[i + 1] + (u**3 - u * u) * h[i] * m[i + 1]
    return f


def chaves(ks, dura=None, extra=None):
    """ks: [(tempo, {canal: valores})]. Canal ausente numa chave não ganha ponto ali. extra(t, d) soma por cima."""
    canais = {}
    for t, d in ks:
        for c, v in d.items():
            v = v if isinstance(v, tuple) else (v,)
            canais.setdefault(c, []).append((t, v))
    fs = {}
    for c, l in canais.items():
        if dura: l = [(t - dura, v) for t, v in l] + l + [(t + dura, v) for t, v in l]
        fs[c] = [curva([t for t, _ in l], [v[i] for _, v in l]) for i in range(len(l[0][1]))]
    def f(t):
        d = {c: (tuple(g(t) for g in gs) if len(gs) > 1 else (gs[0](t) if c == 'ik' else (gs[0](t),))) for c, gs in fs.items()}
        return extra(t, d) if extra else d
    return f


def euler_de(m):
    return tuple(np.degrees((np.arcsin(max(-1, min(1, -m[1, 2]))), np.arctan2(m[0, 2], m[2, 2]), np.arctan2(m[1, 0], m[1, 1]))))


def palpebras(fecha):
    """fecha: 0 aberta, 1 fechada, e um pouco menos que 0 arregala."""
    d = {}
    for l, s in PATAS.items():
        b = rx(INCL) @ ry(s * MIRA)
        d['Palpebra_' + l] = euler_de(b @ rx(56 * fecha) @ b.T); d['PalpebraB_' + l] = euler_de(b @ rx(-27 * fecha) @ b.T)
    return d


def cadeia(piv, d, nomes):
    """Onde fica a última junta e quanto giraram as de cima."""
    R, o, ant = np.eye(3), np.zeros(3), np.zeros(3)
    for n in nomes:
        p = piv[n]; o = o + R @ (p - ant + np.array(d.get('@' + n, (0, 0, 0)), float)); ant = p; topo = R; R = R @ euler(d.get(n, (0, 0, 0)))
    return o, topo


def pisa(piv, d, alvos=None):
    """Acha os ângulos das pernas para cada pata ficar no lugar (mais o deslocamento pedido) e reta com o chão."""
    alvos = alvos or {}
    for l, s in PATAS.items():
        for nomes, dobra in ((FRENTE, 1), (TRAS, 1)):
            ns = [n % l if '%' in n else n for n in nomes]; a, b, pe = ns[-3:]; ex = alvos.get(pe, (0, 0, 0, 0)); alvo = piv[pe] + np.array(ex[:3], float); v = np.array(d.get('_' + pe, (0., 0., 0.)), float)
            def poe(v): d[a] = (v[0], 0, v[2]); d[b] = (v[1], 0, 0)
            for _ in range(14):
                poe(v); o, _t = cadeia(piv, d, ns); e = alvo - o
                if np.abs(e).max() < .02: break
                J = np.zeros((3, 3))
                for i in range(3): w = v.copy(); w[i] += .5; poe(w); J[:, i] = (cadeia(piv, d, ns)[0] - o) / .5
                v = v + np.clip(np.linalg.solve(J.T @ J + .004 * np.eye(3), J.T @ e), -14, 14); v = np.clip(v, (-95, -80, -50), (95, 80, 50))
            poe(v); _o, topo = cadeia(piv, d, ns); d[pe] = euler_de(topo.T @ rx(ex[3] if len(ex) > 3 else 0))
    return d


# ---------------------------------------------------------------- asas
def eixo(n, g):
    n = np.array(n, float) / np.linalg.norm(n); K = np.array([[0, -n[2], n[1]], [n[2], 0, -n[0]], [-n[1], n[0], 0]]); a = radians(g)
    return np.eye(3) + sin(a) * K + (1 - cos(a)) * K @ K


def parte(m, w):
    """Fração w de um giro."""
    a = degrees(acos(max(-1, min(1, (np.trace(m) - 1) / 2)))); v = np.array([m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1]])
    return np.eye(3) if a < 1e-4 or np.linalg.norm(v) < 1e-6 else eixo(v, a * w)


PLANO = np.cross(PONTAS[0] - MAO, PONTAS[3] - MAO)        # eixo em que os dedos abrem e fecham, como um leque
LEQUE = []
for _p in PONTAS:
    _a = (_p - MAO) / np.linalg.norm(_p - MAO); _b = (PONTAS[3] - MAO) / np.linalg.norm(PONTAS[3] - MAO); LEQUE.append(degrees(acos(max(-1, min(1, float(_a @ _b))))))


def asa(braco=0.0, ante=0.0, mao=0.0, torce=0.0, varre=(0.0, 0.0, 0.0), fecha=0.0):
    """As duas asas. braco, ante, mao: altura de cada parte em graus. torce: 0 membrana em pé, 60 deitada para voar.
    varre: cada parte para trás (+) ou para a frente (-). fecha: 0 leque aberto, 1 dedos juntos."""
    A, F, H = (rz(h) @ ry(v) @ rx(torce) for h, v in zip((braco, ante, mao), varre)); loc = {'Asa': A, 'Antebraco': A.T @ F, 'MaoDaAsa': F.T @ H}
    # O leque fecha sobre o último dedo; cada dedo sai um pouco do plano, para as faixas não ficarem uma dentro da outra.
    dedo = [eixo(PLANO, LEQUE[i] * .8 * fecha) @ eixo(PONTAS[i] - MAO, (-1) ** i * 7 * fecha) for i in range(4)]
    for i in range(4): loc[f'DedoDaAsa_{i + 1}'] = dedo[i]
    for i in range(3):
        for b in range(4): u = (b + .5) / 4; loc[f'Pano_{i}_{b}'] = eixo(PLANO, (LEQUE[i] * (1 - u) + LEQUE[i + 1] * u) * .8 * fecha + .0) @ eixo(PONTAS[i] - MAO, (-1) ** b * 2.5 * fecha)
    for b in range(4): loc[f'Pano_3_{b}'] = parte(loc['MaoDaAsa'] @ dedo[3], 1 - (b + .5) / 4)
    for b in range(3): loc[f'Pano_4_{b}'] = parte(loc['Antebraco'], 1 - (b + .5) / 3)
    M = np.diag([-1., 1, 1]); d = {}
    for n, m in loc.items(): d[n + '_E'] = euler_de(m); d[n + '_D'] = euler_de(M @ m @ M)
    return d


def asas(sobe=0.0, fecha=0.0, dobra=0.0): return asa(sobe, sobe - dobra, sobe - 1.7 * dobra, 0, (fecha, fecha * 1.5, fecha * 1.9), max(0, fecha) / 40)


def batida(p, forca=1.0, centro=-36.0, amplo=36.0, torce=58.0, varre=0.0):
    """Uma batida: p de 0 (asa no alto) a 1. Desce com força em 40% do tempo e sobe devagar, recolhida. A mão chega depois do braço."""
    def s(p): p %= 1; return cos(pi * p / .4) if p < .4 else -cos(pi * (p - .4) / .6)
    q = p % 1; sobe = sin(pi * (q - .4) / .6) ** 1.3 if q > .4 else 0.0; desce = sin(pi * q / .4) if q < .4 else 0.0; a = amplo * forca
    return dict(braco=centro + a * s(p), ante=centro + 21 + a * 1.05 * s(p - .05), mao=centro + 12 + a * 1.2 * s(p - .1), torce=torce - 13 * desce * forca + 12 * sobe * forca, varre=(varre + 8 * sobe, varre + 4 * sobe, varre * 1.3 + 44 * sobe * forca - 8 * desce), fecha=.62 * sobe * forca)


PLANANDO = dict(braco=-38., ante=-15., mao=-24., torce=60., varre=(0., 0., 0.), fecha=0.)
MERGULHO = dict(braco=-22., ante=-14., mao=-34., torce=64., varre=(20., 34., 74.), fecha=.6)
POUSADA = dict(braco=0., ante=0., mao=0., torce=0., varre=(0., 0., 0.), fecha=0.)
CONCHA = dict(braco=-2., ante=12., mao=6., torce=34., varre=(-12., -14., -20.), fecha=0.)
DOBRA = dict(braco=9., ante=12., mao=4., torce=6., varre=(10., 22., 34.), fecha=.5)
NO_ALTO = batida(0, 1, -16, 40, 24, -16)


def mistura(a, b, w):
    w = max(0., min(1., w)); w = w * w * (3 - 2 * w); return {k: tuple(x + (y - x) * w for x, y in zip(a[k], b[k])) if isinstance(a[k], tuple) else a[k] + (b[k] - a[k]) * w for k in a}


def rabo(t, T, forca=1.0, sobe=0.0):
    return {f'Cauda_{i}': (-sobe / 8, forca * (1 + .35 * i) * sin(2 * pi * t / T - .55 * i), 0) for i in range(1, 9)}


def vivo(t, T=4.0, k=1.0):
    """Respiração pesada, que passa pelo peito, pescoço, asas, cauda e pelos selos pendurados."""
    a = 2 * pi * t / T; f = sin(a)
    d = {'@Corpo': (0, .45 * f * k, 0), 'Peito': (-1.0 * f * k, 0, 0), 'Pescoco_1': (.9 * sin(a - .5) * k, 0, 0), 'Pescoco_2': (.6 * sin(a - .9) * k, 0, 0), 'Cabeca': (-.5 * sin(a - 1.2) * k, 0, 0), 'Mandibula': (1.6 * max(0, sin(a - .6)) * k, 0, 0), **rabo(t, T, 1.0 * k)}
    d['Bacia'] = (.6 * sin(a - .8) * k, 0, 0)
    for i in range(1, 6): d[f'Selo_{i}'] = (2.4 * sin(a - .8 - .4 * i) * k, 0, 1.6 * sin(a - .3 * i) * k)
    return d


def soma(*ds):
    out = {}
    for d in ds:
        for k, v in d.items(): out[k] = tuple(a + b for a, b in zip(out.get(k, (0, 0, 0)), v))
    return out


def dedos(abre, crava):
    d = {}
    for l, s in PATAS.items():
        for g, f in (('Dedo', 1), ('DedoT', .7)):
            for i in (1, 2, 3): d[f'{g}_{l}_{i}_1'] = (crava * f, s * (i - 2) * abre, 0); d[f'{g}_{l}_{i}_2'] = (crava * f * 1.2, 0, 0)
        d['Esporao_' + l] = (crava * .5, 0, 0)
    return d


# ---------------------------------------------------------------- voo
RECOLHE = {'Pulso': (-3., 10., -26.), 'Tornozelo': (-2., 12., -24.)}      # patas no ar, no eixo do corpo
BUSCA = {'Pulso': (1., 5., 14.), 'Tornozelo': (1., -5., 16.)}             # esticadas para o chão


def voando(piv, d, busca=0.0, chao=0.0):
    """Leva as patas com o corpo, recolhidas; busca estica para a frente e chao (0 a 1) prende onde vão pisar."""
    o, _ = cadeia(piv, d, ('Corpo',)); R = euler(d.get('Corpo', (0, 0, 0))); alvos = {}
    for l, s in PATAS.items():
        for n in RECOLHE:
            pe = piv[f'{n}_{l}']; a, b = np.array(RECOLHE[n]), np.array(BUSCA[n]); m = (a + (b - a) * busca) * (s, 1, 1)
            leva = o + R @ (pe + m - piv['Corpo']); alvo = leva + (pe - leva) * chao; alvo[1] = max(alvo[1], pe[1] if chao > 0 else -1e9)
            alvos[f'{n}_{l}'] = (*(alvo - pe), (d.get('Corpo', (0, 0, 0))[0] + 34 * (1 - busca) - 22 * busca) * (1 - chao))
    return pisa(piv, d, alvos)


def atrasa(f, t, passo, k=1.0):
    """Cauda: cada gomo segue o giro do corpo um pouco depois do anterior."""
    d = {}
    for i in range(1, 9):
        a, b = f(t - passo * i), f(t - passo * (i - 1)); d[f'Cauda_{i}'] = tuple(k * (x - y) for x, y in zip(a, b))
    return d


def cauda_no_alto(piv, d):
    """Ergue a cauda só o bastante para ela não entrar no chão."""
    ns = [f'Cauda_{i}' for i in range(1, 9)]; raio = [12, 11, 9.5, 8.5, 7.5, 6.5, 6, 11]
    def com(g): return {**d, **{n: (d[n][0] + g * (.4 if i < 1 else 1), *d[n][1:]) for i, n in enumerate(ns)}}
    def folga(q): return min(cadeia(piv, q, ('Corpo', 'Bacia', *ns[:i + 1]))[0][1] - min(raio[i], piv[ns[i]][1]) for i in range(8))
    if folga(d) >= -.5: return d
    a, b = 0., 24.
    for _ in range(12): m = (a + b) / 2; a, b = (a, m) if folga(com(m)) >= -.5 else (m, b)
    return com(b)


def no_ar(t, T, onda=1.0):
    """Pescoço esticado, cauda erguida e uma ondulação que corre da cabeça à ponta da cauda."""
    w = lambda i: sin(2 * pi * (t / T - .09 * i)); d = {'Pescoco_1': (7 + 1.6 * onda * w(2), 0, 0), 'Pescoco_2': (4 + 1.4 * onda * w(1), 0, 0), 'Cabeca': (-11 - 2.4 * onda * w(0), 0, 0), 'Peito': (1.2 * onda * w(3), 0, 0), 'Bacia': (1.6 + 1.6 * onda * w(4.5), 0, 0)}
    for i in range(1, 9): d[f'Cauda_{i}'] = (2.6 + 2.0 * onda * w(5 + i * .8), 1.3 * onda * w(3 + i), 0)
    for i in range(1, 6): d[f'Selo_{i}'] = (22 + 5 * w(i * 1.7), 0, 4 * w(i))
    return d


def planar(piv, t):
    T = 4.0; a = 2 * pi * t / T; w = dict(PLANANDO); w['braco'] += 2.5 * sin(a); w['ante'] += 3 * sin(a - .5); w['mao'] += 4.5 * sin(a - 1.0); w['torce'] += 3 * sin(a + .6)
    return voando(piv, {**soma(no_ar(t, T, .7), {'@Corpo': (0, 3 * sin(a - .4), 0), 'Corpo': (1.5 * sin(a), 0, 2.2 * sin(a + 1))}, palpebras(max(0, 1 - abs(t - 2.6) / .14)), dedos(-2, 9)), **asa(**w)})


def bater(piv, t, T=1.5):
    p = t / T; y = sin(2 * pi * (p - .27))
    return voando(piv, {**soma(no_ar(t, T, 1.0), {'@Corpo': (0, 7.5 * y, 1.5 * sin(2 * pi * (p - .1))), 'Corpo': (-4 + 3.2 * sin(2 * pi * (p - .05)), 0, 0)}, dedos(-2, 9), palpebras(0)), **asa(**batida(p))})


def mergulhar(piv, t):
    T = 2.0; a = 2 * pi * t / T; w = dict(MERGULHO); w['mao'] += 3 * sin(3 * a); w['ante'] += 1.6 * sin(3 * a + .6); w['braco'] += 1.2 * sin(a)
    return voando(piv, {**soma(no_ar(t, T, .9), {'@Corpo': (0, 1.5 * sin(a), 0), 'Corpo': (24 + 1.2 * sin(a), 0, 3 * sin(a + .7))}, dedos(-3, 10), palpebras(.25)), **asa(**w)})


# Chegada: plana, mergulha, abre as asas, freia em duas batidas, pousa e assenta. TOCA é o instante em que as patas batem.
TOCA, BATE, PERIODO = 3.95, 1.95, .9
CAMINHO = ([0, .9, 1.8, 2.5, 3.2, TOCA, 9], [(250, 170, 70, 18, -2, 0, 0), (360, 270, 150, 88, 44, 5, 5), (-620, -400, -205, -90, -30, 0, 0)])
_cx, _cy, _cz = (curva(CAMINHO[0], v) for v in CAMINHO[1])
_arfa = curva([0, .75, 1.3, 1.8, 2.3, 3.0, 3.55, TOCA, 4.2, 4.85, 5.6], [6, 12, 23, 10, -16, -32, -27, -9, 8, -1.5, 0])
_assenta = curva([0, TOCA, 4.17, 4.7, 5.3], [0, 0, -16, -3.5, -5])      # soma com a altura final do caminho (5)


def rumo(t):
    """Giro do corpo no voo: arfagem, proa na direção do caminho e inclinação para dentro da curva."""
    f = lambda t: degrees(atan2(_cx(t + .06) - _cx(t - .06), max(8, _cz(t + .06) - _cz(t - .06)))) * max(0, min(1, (3.3 - t) / 1.2))
    t = max(.06, t); g = sum(f(max(.06, t + k * .07)) for k in range(-3, 4)) / 7; v = sum(f(max(.06, t + .25 + k * .07)) for k in range(-3, 4)) / 7
    return _arfa(t), g, max(-26, min(26, (g - v) * 1.5))


def asas_da_chegada(t):
    if t < 1.35: return mistura(PLANANDO, MERGULHO, (t - .35) / .75)
    if t < BATE: return mistura(MERGULHO, NO_ALTO, (t - 1.35) / (BATE - 1.35))
    fim = BATE + 2 * PERIODO
    if t < fim: return batida((t - BATE) / PERIODO, 1, -16, 40, 24, -16)
    # A última puxada é curta e em concha, para a ponta não entrar no chão. Depois dobra como uma capa e assenta.
    if t < 4.2: return mistura(batida(2, 1, -16, 40, 24, -16), CONCHA, (t - fim) / (4.2 - fim))
    if t < 5.1: return mistura(CONCHA, DOBRA, (t - 4.2) / .9)
    return mistura(DOBRA, POUSADA, (t - 5.1) / 1.4)


def chegada(piv, t, anda=1.0):
    """anda: 1 com o caminho todo, 0 só a altura, para usar o pouso no lugar."""
    a, g, b = rumo(t); chao = max(0., min(1., (t - TOCA + .24) / .26)); chao = chao * chao * (3 - 2 * chao); ar = max(0., min(1., (TOCA + .1 - t) / .7)); q = min(1, max(0, (t - TOCA - .4) / 1.5)); impulso = 5 * sin(2 * pi * ((t - BATE) / PERIODO - .27)) if BATE < t < TOCA - .1 else 0.0
    corpo = {'@Corpo': (_cx(t) * anda, _cy(t) + _assenta(t) + impulso * min(1, (t - BATE) * 3) * min(1, (TOCA - .1 - t) * 3) if t < TOCA else _cy(t) + _assenta(t), _cz(t) * anda), 'Corpo': (a, g * anda, b * anda)}
    la = {k: tuple(x * ar for x in v) for k, v in no_ar(t, 1.8, .9).items()}; fica = {k: tuple(x * q for x in v) for k, v in vivo(t - TOCA, 4.0).items()}
    # A cabeça mira o chão e chega por último; no baque, pescoço e mandíbula acusam o peso.
    baque = lambda u: sin(pi * min(1, max(0, u) / .55)) * (1 if u < .55 else 0) - .35 * sin(pi * min(1, max(0, u - .55) / .6)); u = t - TOCA
    pesc = {'Pescoco_1': (-a * .22 + 9 * baque(u), -g * .1, 0), 'Pescoco_2': (-a * .2 + 7 * baque(u - .06), 0, 0), 'Cabeca': (-a * .3 - 6 * baque(u - .02) + 5 * baque(u - .16), 0, -b * .3 * anda), 'Mandibula': (4 * ar + 20 * max(0, sin(pi * min(1, max(0, (t - 2.6) / 2.1)))), 0, 0), 'Peito': (-a * .1 + 4 * baque(u), 0, 0), 'Bacia': (.4 * (rumo(max(.06, t - .16))[0] - a) - 5 * baque(u - .05), 0, 0)}
    cauda = atrasa(lambda s: (rumo(max(.06, s))[0], rumo(max(.06, s))[1] * anda, 0), t, .07, .8); 
    for i in range(1, 9): cauda[f'Cauda_{i}'] = tuple(x + y for x, y in zip(cauda[f'Cauda_{i}'], (-4.5 * baque(u - .05 * i), 0, 0)))
    crava = max(0., min(1., (u + .02) / .25)) * max(0., 1 - max(0., u - 1.0) / 1.2)
    d = {**soma(la, fica, corpo, pesc, cauda, dedos(-2 * ar + 9 * crava, 9 * ar * (t < 2.9) - 14 * max(0, min(1, (t - 2.8) / .5)) * (1 - chao) + 9 * crava), palpebras(.9 * max(0, 1 - abs(u - .1) / .16))), **asa(**asas_da_chegada(t))}
    return voando(piv, cauda_no_alto(piv, d) if 2.8 < t < 6.5 else d, max(0., min(1., (t - 2.7) / .8)), chao)


def credor(piv):
    P = palpebras
    out = [('Respirar', 4.0, True, lambda t: pisa(piv, {**soma(vivo(t), P(max(0, 1 - abs(t - 2.7) / .14))), **asas(2.4 * sin(pi * t / 2 - .5), 0, 1.4 * sin(pi * t / 2 - 1.0))}))]
    # Só o olho: abre pesado, para no meio, abre de vez; uma piscada; no fim fecha. A cabeça fica parada, o globo da cena é outro nó.
    f = curva([0, .45, 1.2, 1.6, 2.5, 2.8, 3.5, 3.72, 3.84, 4.3, 5.05, 5.25, 5.8], [1, 1, .58, .62, .0, .06, .03, 1, 1, .04, .08, 1, 1]); out.append(('Abrir', 5.8, False, lambda t: P(max(0, f(t)))))
    out.append(('Planar', 4.0, True, lambda t: planar(piv, t))); out.append(('Bater', 1.5, True, lambda t: bater(piv, t))); out.append(('Mergulhar', 2.0, True, lambda t: mergulhar(piv, t)))
    out.append(('Pousar', 5.0, False, lambda t: chegada(piv, t + BATE - .35, 0.0))); out.append(('Chegar', 8.0, False, lambda t: chegada(piv, t)))
    # Fareja o portão: agacha a frente, a cabeça desce até o chão, vira de um lado ao outro, bufa em 2,5 s e volta para o alto.
    baixo = dict(cy=-10.5, cz=2., cx=8., px=6., p1=17., p2=5.5, cab=-25.)
    def pose(k, g=0, m=0, sobe=0, rola=0):
        b = baixo; return {'@Corpo': (0, b['cy'] * k + sobe * .35, b['cz'] * k), 'Corpo': (b['cx'] * k, 0, 0), 'Peito': (b['px'] * k, g * .12, 0), 'Pescoco_1': (b['p1'] * k - sobe, g * .3, 0), 'Pescoco_2': (b['p2'] * k - sobe * .6, g * .3, 0), 'Cabeca': (b['cab'] * k + sobe * 1.3, g * .5, rola), 'Mandibula': (m, 0, 0), **asas(-8 * k, 10 * k, 6 * k)}
    ch = chaves([(0, pose(.42, -4)), (.8, pose(.8, -3, 2)), (1.5, pose(1.0, 0, 2, .8)), (1.75, pose(1.0, 1, 0, -1.2)), (1.95, pose(1.0, 1, 3, 1.0)), (2.12, pose(1.0, 2, 0, -1.0)), (2.4, pose(.97, 2, 3, 3.5)), (2.55, pose(1.0, 4, 15, -2)), (3.0, pose(1.0, 13, 10, -.5, 4)), (3.5, pose(1.0, 18, 4, 0, 7)), (4.1, pose(.98, 5, 2, 1, 2)), (4.5, pose(.9, 0, 0, 2)), (5.2, pose(.55, -3, 0, 1)), (6.0, pose(.2, 0, 0))])
    pis = lambda t: max(0, 1 - abs(t - 2.07) / .13, 1 - abs(t - 4.2) / .16)
    out.append(('Farejar', 6.0, False, lambda t: pisa(piv, soma(vivo(t, 3.0, .5), ch(t), dedos(2, 5 + 3 * sin(t * 2.1)), P(pis(t))))))
    # Rugido: puxa o ar, estica o pescoço, abre tudo e treme.
    ru = chaves([(0, pose(0)), (.55, {**pose(-.12, 0, 4, 6), **asas(10, 0, 0)}), (.95, {**pose(.3, 0, 30, 4), **asas(26, -8, -12)}), (1.9, {**pose(.34, 5, 32, 5), **asas(22, -8, -10)}), (2.5, {**pose(.1, 0, 6), **asas(4, 0, 0)}), (3.2, pose(0))])
    def rugir(t): tr = sin(2 * pi * 11 * t) * max(0, min(1, (t - .9) * 5, (2.1 - t) * 4)); return pisa(piv, soma(vivo(t, 3.2, .5), ru(t), {'Cabeca': (.9 * tr, .5 * tr, 0), 'Pescoco_2': (.5 * tr, 0, 0), 'Mandibula': (1.4 * tr, 0, 0)}, P(.3 if .9 < t < 2.1 else 0)))
    out.append(('Rugir', 3.2, False, rugir))
    ol = chaves([(0, pose(.1, 0)), (1.0, pose(.14, 24, 0, 0, 3)), (2.1, pose(.12, 26, 2, 0, 3)), (3.3, pose(.14, -24, 0, 0, -3)), (4.4, pose(.12, -25, 2, 0, -3)), (5.2, pose(.1, 0))])
    out.append(('Olhar', 5.2, True, lambda t: pisa(piv, soma(vivo(t, 5.2, .8), ol(t), P(max(0, 1 - abs(t - 2.7) / .15))))))
    return out


# ---------------------------------------------------------------- juntas novas no bbmodel
def juntas_novas():
    """(nome, pai, pivô) do que entra no esqueleto. A geometria, a UV e a textura não mudam, só o grupo de cada peça."""
    out = [('Bacia', 'Corpo', (0, 38, -19))]
    for l, s in PATAS.items():
        e = np.array([s, 1, 1]); L = '_' + l
        out += [(f'DedoDaAsa_{i}{L}', 'MaoDaAsa' + L, MAO * e) for i in range(1, 5)] + [(f'Pano_{i}_{b}{L}', 'MaoDaAsa' + L, MAO * e) for i in range(3) for b in range(4)]
        out += [(f'Pano_3_{b}{L}', 'Antebraco' + L, MAO * e) for b in range(4)] + [(f'Pano_4_{b}{L}', 'Asa' + L, COTOVELO * e) for b in range(3)]
    return out


def panos():
    """Pedaços da membrana na ordem em que foram feitos: (pano, da mão para a beira, de um dedo ao outro)."""
    return [[(i, a, b) for i in ids for a in range(nt) for b in range(nu) if (i, a, b) not in FUROS] for ids, nt, nu in (((0, 1, 2), 6, 4), ((3,), 5, 4), ((4,), 5, 3))]


def rig(j):
    """Acrescenta as juntas ao bbmodel já lido. Rodar de novo não repete nada."""
    G = {g['uuid']: g for g in j['groups']}; E = {e['uuid']: e for e in j['elements']}; nos = {}
    def anda(l):
        for x in l:
            if isinstance(x, dict): nos[G[x['uuid']]['name']] = x; anda(x['children'])
    anda(j['outliner'])
    if 'Bacia' in nos: return False
    base = next(g for g in j['groups'] if g['name'] == 'Corpo')
    for nome, pai, p in juntas_novas():
        u = str(uuid.uuid5(uuid.NAMESPACE_URL, 'credor/' + nome)); j['groups'].append({**base, 'name': nome, 'uuid': u, 'origin': [round(float(v), 4) for v in p], 'rotation': [0, 0, 0]})
        nos[nome] = {'uuid': u, 'isOpen': False, 'children': []}; nos[pai]['children'].append(nos[nome])
    def muda(filho, de, para): nos[de]['children'].remove(filho); nos[para]['children'].append(filho)
    for n in ('Quadril_E', 'Quadril_D', 'Cauda_1'): muda(nos[n], 'Corpo', 'Bacia')
    zs = lambda e: e['origin'][2] + sum(v[2] for v in e['vertices'].values()) / len(e['vertices'])
    for u in [c for c in nos['Corpo']['children'] if isinstance(c, str) and zs(E[c]) < -24]: muda(u, 'Corpo', 'Bacia')
    for l in PATAS:
        L = '_' + l; mao = [c for c in nos['MaoDaAsa' + L]['children'] if isinstance(c, str)]
        dedos_, garras = [c for c in mao if E[c]['name'].startswith('esca')], [c for c in mao if E[c]['name'].startswith('garra')][1:]
        if len(dedos_) != 4 or len(garras) != 4: raise SystemExit(f'[rig] a asa {l} não tem os quatro dedos esperados')
        # A ordem dos dedos é a altura da ponta: o primeiro é o mais alto.
        alto = lambda c: -max(E[c]['origin'][1] + v[1] for v in E[c]['vertices'].values()); fundo = lambda c: -min(E[c]['origin'][1] + v[1] for v in E[c]['vertices'].values())
        for lista, ordem in ((dedos_, fundo), (garras, alto)):
            for i, c in enumerate(sorted(lista, key=ordem)): muda(c, 'MaoDaAsa' + L, f'DedoDaAsa_{i + 1}{L}')
        for grupo, pecas in zip(('MaoDaAsa', 'Antebraco', 'Asa'), panos()):
            q = [c for c in nos[grupo + L]['children'] if isinstance(c, str) and E[c]['name'].startswith('membrana')]
            if len(q) != len(pecas): raise SystemExit(f'[rig] {grupo}{L}: {len(q)} pedaços de membrana, esperava {len(pecas)}')
            for c, (i, a, b) in zip(q, pecas): muda(c, grupo + L, f'Pano_{i}_{b}{L}')
    return True


def zyx(m):
    """Matriz para os ângulos do Blockbench, que gira em z, y, x."""
    return tuple(np.degrees((np.arctan2(m[2, 1], m[2, 2]), np.arcsin(max(-1, min(1, -m[2, 0]))), np.arctan2(m[1, 0], m[0, 0]))))


def clipes(editor, piv, fps=20):
    """Grava os movimentos no bbmodel, para ver no painel da Forja."""
    for nome, dura, repete, f in credor(piv):
        n = round(dura * fps); qs = [f(i * dura / n % dura if repete else i * dura / n) for i in range(n + 1)]; c = editor.animation(nome, duration=dura, loop=repete); ts = [round(i * dura / n, 5) for i in range(n)] + [dura]
        for q in sorted({k for d in qs for k in d if k[0] != '_'}):
            if q[0] == '@': v = [np.array(d.get(q, (0, 0, 0)), float) for d in qs]
            else:
                v = [np.array(zyx(euler(d.get(q, (0, 0, 0))))) for d in qs]
                for i in range(1, len(v)): v[i] = v[i] - 360 * np.round((v[i] - v[i - 1]) / 360)
            if max(np.abs(x).max() for x in v) < .01: continue
            tr = c.group(q.lstrip('@')); fica = [i for i in range(n + 1) if i in (0, n) or np.abs(v[i] * 2 - v[i - 1] - v[i + 1]).max() > .004 or i % 4 == 0]
            for i in fica: tr.key(ts[i], **{'position' if q[0] == '@' else 'rotation': tuple(float(x) for x in v[i])})
