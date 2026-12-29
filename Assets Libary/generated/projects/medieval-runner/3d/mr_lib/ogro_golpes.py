"""Golpes do Ogro do Pedágio com o corpo inteiro (28/12/2026).

Cada quadro-chave diz onde está a mão da clava, para onde a clava aponta, o quadril e o peito. A mão corre numa curva,
o quadril sai antes do peito e o peito antes do braço, e o braço é resolvido por IK. Assim a clava anda em arco, a outra
mão fica presa ao cabo quando o golpe é de duas mãos, e o quadro do impacto é exato. Quem planta os pés é o jogo
(ogre_stride.gd). Unidades do modelo: 16 por metro, +Z à frente, +X à esquerda dele."""
import numpy as np
from scipy.spatial.transform import Rotation as Rot

V = lambda *a: np.array(a, float)
PELVE, CORPO = V(0, 26, 0), V(0, 32, 0)
OMBRO = {'R': V(-11.29, 49.57, -.22), 'L': V(11.29, 49.57, -.22)}
COTOV = {'R': V(-15.38, 38.24, .18), 'L': V(15.38, 38.24, .18)}
PUNHO = {'R': V(-17.08, 28.22, .88), 'L': V(17.08, 28.22, .88)}
PEGA = {'R': V(-16.44, 21.97, 1.77), 'L': V(16.44, 21.97, 1.77)}
POLO = {'R': V(-.75, -.35, -.55), 'L': V(.75, -.35, -.55)}
CABO = 6.2          # da mão direita até a esquerda, para o lado do pomo
FPS = 60
# Quanto cada parte sai antes da mão, em segundos do clipe.
ADIANTA = dict(pel=.06, off=.05, chest=.03, head=.0)
CAMPOS = dict(pel=3, off=3, chest=3, head=3, jaw=1, R=3, C=3, L=3, duas=1, poloR=3, poloL=3, hipR=3, kneeR=1, ankR=1, hipL=3, kneeL=1, ankL=1)

rot = lambda e: Rot.from_euler('xyz', e, degrees=True).as_matrix()
uni = lambda v: v / (np.linalg.norm(v) + 1e-9)


def quadro(a, b):
    """Base ortonormal com x em a e o plano ab."""
    x = uni(a); z = uni(np.cross(x, b))
    return np.stack([x, np.cross(z, x), z], 1)


def corpo(pel, off, chest):
    P = rot(pel); p = PELVE + off
    B = P @ rot(chest); b = p + P @ (CORPO - PELVE)
    return P, p, B, b


def estado(p):
    """Estado a partir de uma pose antiga, escrita em ângulos."""
    g = lambda n: np.array(p.get(n, (0, 0, 0)), float)
    s = dict(pel=g('Pelvis'), off=g('offset'), chest=g('Body'), head=g('Head'), jaw=g('Jaw')[:1], duas=np.zeros(1), poloR=POLO['R'].copy(), poloL=POLO['L'].copy(),
             hipR=g('Hip_R'), kneeR=g('Knee_R')[:1], ankR=g('Ankle_R')[:1], hipL=g('Hip_L'), kneeL=g('Knee_L')[:1], ankL=g('Ankle_L')[:1])
    _, _, B, b = corpo(s['pel'], s['off'], s['chest'])
    for l in 'RL':
        S = B @ rot(g('Shoulder_' + l)); o = b + B @ (OMBRO[l] - CORPO)
        E = S @ rot(g('Elbow_' + l)); e = o + S @ (COTOV[l] - OMBRO[l])
        W = E @ rot(g('Wrist_' + l)); w = e + E @ (PUNHO[l] - COTOV[l])
        s[l] = w + W @ (PEGA[l] - PUNHO[l])
        if l == 'R':
            s['C'] = W @ rot(g('Grip_R')) @ V(0, 0, 1)
        a = uni(s[l] - o); d = (e - o) - a * ((e - o) @ a)
        if np.linalg.norm(d) > 1.5:
            s['polo' + l] = uni(d)
    if 'Hip_R' not in p:
        s.update(hipR=np.zeros(3), kneeR=np.zeros(1), ankR=np.zeros(1), hipL=np.zeros(3), kneeL=np.zeros(1), ankL=np.zeros(1))
    return s


def muda(s, **k):
    o = {c: v.copy() for c, v in s.items()}
    for c, v in k.items():
        o[c] = np.atleast_1d(np.array(v, float))
        if c in ('C', 'poloR', 'poloL'):
            o[c] = uni(o[c])
    return o


class Curva:
    """Hermite por trechos. Num impacto a mão chega acelerando e para de uma vez; no resto a curva não passa do ponto."""
    def __init__(s, chaves):
        s.T = np.array([c[0] for c in chaves]); s.bate = [len(c) > 2 and c[2] == 'bate' for c in chaves]
        s.Y = {c: np.array([np.resize(k[1][c], CAMPOS[c]) for k in chaves]) for c in CAMPOS}
        s.M = {}
        n = len(s.T); h = np.diff(s.T)
        for c, Y in s.Y.items():
            d = np.diff(Y, axis=0) / h[:, None]
            m = np.zeros_like(Y)
            for i in range(1, n - 1):
                a, b = d[i - 1], d[i]
                w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
                igual = a * b > 0
                m[i] = np.where(igual, (w1 + w2) / (w1 / np.where(igual, a, 1) + w2 / np.where(igual, b, 1)), 0)
            entra, sai = m.copy(), m.copy()
            for i in range(n):
                if s.bate[i] and i:
                    entra[i] = 1.25 * d[i - 1]; sai[i] = 0
            s.M[c] = (entra, sai)

    def em(s, c, t):
        t = min(max(t, s.T[0]), s.T[-1]); i = min(max(np.searchsorted(s.T, t, 'right') - 1, 0), len(s.T) - 2)
        h = s.T[i + 1] - s.T[i]; u = (t - s.T[i]) / h; Y = s.Y[c]; entra, sai = s.M[c]
        return (Y[i] * (1 + 2 * u) * (1 - u) ** 2 + sai[i] * h * u * (1 - u) ** 2
                + Y[i + 1] * u * u * (3 - 2 * u) + entra[i + 1] * h * u * u * (u - 1))


def alisa(x, peso, sigma=.055):
    """Média móvel no tempo, em que os quadros de pouco peso seguem os vizinhos."""
    n = len(x); r = int(sigma * FPS * 3) + 1; k = np.exp(-.5 * (np.arange(-r, r + 1) / (sigma * FPS)) ** 2)
    ex = lambda v: np.concatenate([np.full(r, v[0]), v, np.full(r, v[-1])])
    w = ex(peso + 1e-4)
    return np.convolve(ex(x) * w, k, 'valid') / np.convolve(w, k, 'valid')


def continuo(g, volta, puxa=.02):
    """Entre as leituras iguais de um ângulo (a cada `volta`), a sequência que gira menos."""
    op = np.arange(-2, 3) * volta; n = len(g); custo = np.abs(g[0] + op) * .3; de = []
    for t in range(1, n):
        m = np.abs((g[t] + op)[:, None] - (g[t - 1] + op)[None]) + custo[None]
        de.append(m.argmin(1)); custo = m.min(1) + puxa * np.abs(g[t] + op)
    k = custo.argmin(); s = [k]
    for d in reversed(de):
        k = d[k]; s.append(k)
    return g + op[np.array(s[::-1])]


def braco(l, B, b, alvo, eixo, polo, dois_lados):
    """Ombro, cotovelo e punho em todos os quadros: a mão chega em `alvo` com o punho fechado no `eixo` da clava.
    O giro do cotovelo e o do antebraço são alisados no tempo, para nenhum dos dois saltar."""
    n = len(alvo); O = [b[i] + B[i] @ (OMBRO[l] - CORPO) for i in range(n)]; A = np.linalg.norm(COTOV[l] - OMBRO[l])
    # Para que lado o cotovelo aponta, medido num par de eixos levado junto com o braço.
    a = [uni(alvo[i] - O[i]) for i in range(n)]; e1 = uni(np.cross(a[0], V(.3, .2, 1))); base = []
    for i in range(n):
        e1 = uni(e1 - a[i] * (e1 @ a[i])); base.append((e1, np.cross(a[i], e1)))
    q = [polo[i] - a[i] * (polo[i] @ a[i]) for i in range(n)]
    giro = alisa(np.unwrap([np.arctan2(q[i] @ base[i][1], q[i] @ base[i][0]) for i in range(n)]), np.array([np.linalg.norm(x) for x in q]) ** 2)
    Wr = [np.eye(3)] * n; mira = [x.copy() for x in alvo]
    for passo in range(5):
        Us, Es, f_, g_, w_, maos = [], [], [], [], [], []
        for i in range(n):
            F0 = (PUNHO[l] - COTOV[l]) + Wr[i] @ (PEGA[l] - PUNHO[l]); F = np.linalg.norm(F0)
            r = mira[i] - O[i]; d = min(np.linalg.norm(r), (A + F) * .995); u = uni(r)
            e = base[i][0] * np.cos(giro[i]) + base[i][1] * np.sin(giro[i]); e = uni(e - u * (e @ u))
            k = (A * A - F * F + d * d) / (2 * d); cot = O[i] + u * k + e * np.sqrt(max(A * A - k * k, 0)); x = np.cross(u, e); mao = O[i] + u * d
            f = uni(mao - cot)
            Us.append(quadro(cot - O[i], x) @ quadro(COTOV[l] - OMBRO[l], V(1, 0, 0)).T); E = quadro(f, x) @ quadro(F0, V(1, 0, 0)).T
            z = E @ V(0, 0, 1); z = uni(z - f * (z @ f)); p = eixo[i] - f * (eixo[i] @ f); w = np.linalg.norm(p)
            g_.append(np.arctan2(np.cross(z, uni(p)) @ f, z @ uni(p))); w_.append(w); Es.append(E); f_.append(f); maos.append(mao)
        # O antebraço gira no próprio eixo para o punho acompanhar o cabo, até onde um braço gira.
        g = continuo(np.array(g_), np.pi if dois_lados else 2 * np.pi)
        g = alisa(1.6 * np.tanh(g / 1.6), np.array(w_) ** 2)
        vs = []
        for i in range(n):
            Es[i] = Rot.from_rotvec(f_[i] * g[i]).as_matrix() @ Es[i]
            z = Es[i] @ V(0, 0, 1); c = eixo[i] if z @ eixo[i] > 0 or not dois_lados else -eixo[i]
            v = np.cross(z, c); s = np.linalg.norm(v); ang = np.arctan2(s, z @ c)
            vs.append(Es[i].T @ uni(v) * min(ang * .45, .5) * np.clip(s / .4, 0, 1) if s > 1e-6 else np.zeros(3))
        vs = np.array(vs); vs = np.stack([alisa(vs[:, k], np.ones(n)) for k in range(3)], 1)
        Wr = [Rot.from_rotvec(v).as_matrix() for v in vs]
    W = [Es[i] @ Wr[i] for i in range(n)]
    return [B[i].T @ Us[i] for i in range(n)], [Us[i].T @ Es[i] for i in range(n)], Wr, W, maos


def perto(e, antes):
    """A escrita em ângulos mais próxima da anterior, para a curva não dar volta."""
    if antes is None:
        return e
    op = [e, V(e[0] + 180, 180 - e[1], e[2] + 180)]
    op = [antes + (o - antes + 180) % 360 - 180 for o in op]
    return min(op, key=lambda o: np.abs(o - antes).sum())


def calcula(chaves):
    """Todos os quadros do clipe, a FPS por segundo."""
    cv = Curva(chaves); fim = chaves[-1][0]; n = round(fim * FPS); T = np.arange(n + 1) / FPS
    s = [{c: cv.em(c, t + ADIANTA.get(c, 0)) for c in CAMPOS} for t in T]
    Cp = [corpo(x['pel'], x['off'], x['chest']) for x in s]; B = [c[2] for c in Cp]; b = [c[3] for c in Cp]
    C = [uni(x['C']) for x in s]; w = [float(np.clip(x['duas'][0], 0, 1)) for x in s]
    Sr, Er, Wr, W, mao = braco('R', B, b, [x['R'] for x in s], C, [x['poloR'] for x in s], False)
    esq = [x['L'] * (1 - k) + (m - c * CABO) * k for x, k, m, c in zip(s, w, mao, C)]
    eixo = []
    for i in range(len(T)):
        livre = uni(V(0, -.15, 1) + .3 * (B[i] @ V(0, 0, 1))); k = w[i]
        lado = C[i] if C[i] @ (eixo[-1] if eixo else livre) > 0 else -C[i]
        eixo.append(uni(livre * (1 - k) + lado * k))
    Sl, El, Wl, _, _ = braco('L', B, b, esq, eixo, [x['poloL'] for x in s], True)
    ac = np.array([s[0]['pel'][0] + .3 * s[0]['chest'][0], s[0]['pel'][1]]); mx, mv = ac.copy(), np.zeros(2); antes = {}; saida = []; xg = W[0] @ V(1, 0, 0)
    eul = lambda M: Rot.from_matrix(M).as_euler('xyz', degrees=True)
    for i, x in enumerate(s):
        # A clava não roda no próprio eixo de um quadro para o outro mais do que a mão pede.
        q = W[i] @ V(1, 0, 0); xg = xg + .25 * (q - xg); xg = uni(xg - C[i] * (xg @ C[i])); G = np.stack([xg, np.cross(C[i], xg), C[i]], 1)
        # A cabeça continua olhando para a frente enquanto o tronco gira.
        f = B[i] @ V(0, 0, 1); vira = np.degrees(np.arctan2(f[0], f[2])); desce = np.degrees(np.arcsin(np.clip(-f[1], -1, 1)))
        head = x['head'] + V(-np.clip(desce * .62, -26, 34), -np.clip(vira * .72, -48, 48), 0)
        # A bolsa é um peso pendurado: atrasa e balança.
        ac = np.array([x['pel'][0] + .3 * x['chest'][0], x['pel'][1]])
        for _ in range(3):
            mv += ((ac - mx) * 130 - mv * 7) / (FPS * 3); mx += mv / (FPS * 3)
        bolsa = np.clip(V((mx - ac)[0], 0, (mx - ac)[1] * -.5), -32, 32)
        o = dict(Pelvis=x['pel'], Body=x['chest'], Head=head, Jaw=V(x['jaw'][0], 0, 0), Purse=bolsa, Shoulder_R=eul(Sr[i]), Elbow_R=eul(Er[i]), Wrist_R=eul(Wr[i]), Grip_R=eul(W[i].T @ G),
                 Shoulder_L=eul(Sl[i]), Elbow_L=eul(El[i]), Wrist_L=eul(Wl[i]), Hip_R=x['hipR'], Knee_R=V(x['kneeR'][0], 0, 0), Ankle_R=V(x['ankR'][0], 0, 0),
                 Hip_L=x['hipL'], Knee_L=V(x['kneeL'][0], 0, 0), Ankle_L=V(x['ankL'][0], 0, 0))
        for no in o:
            o[no] = perto(o[no], antes.get(no))
        antes = o; saida.append((o, x['off']))
    return T, saida


def grava(editor, nome, chaves, loop=False):
    a = editor.animation(nome, duration=chaves[-1][0], loop=loop)
    T, S = calcula(chaves); R = lambda v: Rot.from_euler('xyz', v, degrees=True)
    for no in S[0][0]:
        ult = -9
        for i, t in enumerate(T):
            # Um quadro ímpar só entra onde a curva é rápida demais para 30 por segundo.
            if i % 2 and i < len(T) - 1:
                m = (S[i - 1][0][no] + S[i + 1][0][no]) / 2
                if np.degrees((R(m).inv() * R(S[i][0][no])).magnitude()) < 1.2:
                    continue
            a.group(no).key(float(t), rotation=tuple(round(float(x), 3) for x in S[i][0][no]))
    for i, t in enumerate(T):
        a.group('Pelvis').key(float(t), position=tuple(round(float(x), 3) for x in S[i][1]))


# ---------------------------------------------------------------- os golpes
ALTO_R, ALTO_L = V(-.9, .1, .1), V(.9, .1, .1)     # cotovelos abertos com a clava acima da cabeça


def chaves(P):
    """Quadros-chave de cada golpe. `P`: poses antigas do parado e do salto. 'bate' marca o impacto."""
    I = estado(P['idle']); m = lambda **k: muda(I, **k)
    C = {}
    # --- Pancada: a clava desce para trás, sobe por fora, passa da cabeça e o corpo inteiro cai atrás dela.
    baixo = m(pel=(6, -20, -3), off=(-1.6, -2.6, -.5), chest=(14, -20, -4), head=(0, 4, 0), jaw=3, R=(-23, 23, -7), C=(-.25, -.25, -.94), L=(9, 24, 14))
    sobe = m(pel=(-2, -24, -3), off=(-2, -.6, -2), chest=(0, -20, -6), jaw=9, R=(-25, 48, -4), C=(-.35, .62, -.7), L=(3, 38, 17), duas=.1, poloR=(-.8, -.5, -.2))
    alto = m(pel=(-9, -7, 0), off=(-.6, 1.2, -3), chest=(-13, -8, 0), jaw=20, R=(-5, 72, -1), C=(.05, .5, -.86), duas=1, L=(3, 66, 8), poloR=ALTO_R, poloL=ALTO_L)
    alto2 = muda(alto, pel=(-11, -4, 0), off=(-.2, 1.7, -3.6), chest=(-17, -5, 0), jaw=26, R=(-4, 72, -4), C=(.05, .2, -.98))
    cai = m(pel=(6, 2, 0), off=(.3, -1.5, 3), chest=(8, 1, 0), jaw=28, R=(-3, 58, 37), C=(0, .9, .43), duas=1, L=(2, 54, 34), poloR=ALTO_R, poloL=ALTO_L)
    # Meio da descida: o peito espera a clava passar da frente do rosto, para o pomo não entrar na cabeça.
    desvia = m(pel=(8, 3, 0), off=(.3, -3, 4), chest=(13, 2, 0), jaw=26, R=(-3, 39, 44), C=(.01, .45, .89), duas=1, L=(2, 37, 36), poloR=ALTO_R, poloL=ALTO_L)
    bate = m(pel=(17, 4, 0), off=(.4, -6.6, 6), chest=(37, 3, 0), jaw=16, R=(-2.5, 16.5, 33), C=(.02, -.5, .87), duas=1, L=(2, 20, 28), poloR=(-.95, .1, -.3), poloL=(.95, .1, -.3))
    quica = muda(bate, pel=(14, 4, 0), off=(.4, -5.6, 5.6), chest=(33, 3, 0), R=(-2.5, 20, 33), C=(.02, -.38, .93), jaw=12)
    presa = muda(bate, pel=(16, 3, 0), off=(.3, -6.2, 5.6), chest=(36, 2, 0), jaw=8)
    puxa = m(pel=(8, -8, -2), off=(-1, -3.4, 1), chest=(20, -8, -2), jaw=6, R=(-15, 24, 19), C=(-.2, -.35, .92), L=(12, 24, 14), duas=.15)
    C['Slam'] = [(0, I), (.24, baixo), (.46, sobe), (.68, alto), (.82, alto2), (.91, cai), (.96, desvia), (1, bate, 'bate'), (1.09, quica), (1.2, presa), (1.42, muda(presa, off=(.1, -5.6, 5), jaw=5)), (1.62, puxa), (1.95, I)]
    # --- Varrida: enrola para a direita dele, pisa à frente e varre o chão com o braço esticado.
    enrola = m(pel=(5, -26, -5), off=(-2.6, -2, -1.5), chest=(10, -26, -7), jaw=6, R=(-27, 34, -9), C=(-.62, .1, -.78), L=(6, 34, 20), poloR=(-.5, .2, -.8))
    enrola2 = muda(enrola, pel=(6, -33, -6), off=(-3, -2.8, -2), chest=(11, -34, -8), jaw=12, R=(-26, 36, -15), C=(-.4, .12, -.91), L=(4, 35, 21))
    abre = m(pel=(9, -4, -1), off=(.4, -3.8, 2.4), chest=(17, -10, -3), jaw=26, R=(-29, 24, 13), C=(-.93, -.2, -.3), L=(16, 33, 8), poloR=(-.4, .4, -.8))
    varre = m(pel=(11, 14, 3), off=(1.8, -4.6, 4), chest=(20, 14, 3), jaw=22, R=(-9, 20, 30), C=(-.12, -.27, .95), L=(24, 34, -4), poloR=(-.8, .1, -.5))
    passa = m(pel=(9, 30, 5), off=(2.8, -4, 3), chest=(16, 32, 6), jaw=12, R=(13, 25, 27), C=(.86, -.12, .5), L=(22, 40, -12), poloR=(-.6, -.5, .3))
    segura = muda(passa, pel=(8, 33, 5), off=(3, -3.6, 2.4), chest=(14, 37, 6), jaw=7, R=(16, 30, 23), C=(.95, .1, .28), L=(24, 38, -12))
    volta = m(pel=(4, 12, 2), off=(1, -2, 1), chest=(12, 12, 2), jaw=3, R=(-4, 24, 24), C=(.45, -.35, .82), L=(19, 28, 0))
    C['Sweep'] = [(0, I), (.3, muda(enrola, R=(-26, 27, 2), C=(-.7, -.2, .3))), (.56, enrola), (.8, enrola2), (.92, abre), (1, varre, 'passa'), (1.1, passa), (1.3, segura), (1.55, volta), (1.85, I)]
    # --- Sequência: varrida, volta pelo mesmo caminho no embalo, e a clava sobe por cima e desce com as duas mãos.
    recolhe = m(pel=(7, 36, 6), off=(3.2, -3.4, .5), chest=(13, 42, 8), jaw=10, R=(18, 38, 16), C=(.72, .35, -.6), L=(20, 36, -14), poloR=(-.5, -.7, .5))
    reves = m(pel=(11, 4, 0), off=(-.4, -4.6, 4), chest=(20, 6, 0), jaw=24, R=(-6, 22, 31), C=(.25, -.25, .93), L=(20, 30, 4), poloR=(-.8, .2, -.3))
    reves2 = m(pel=(8, -24, -5), off=(-2.8, -3.6, 2), chest=(14, -26, -6), jaw=10, R=(-30, 30, 9), C=(-.92, .12, -.37), L=(12, 32, 16), poloR=(-.4, .3, -.8))
    gira = m(pel=(1, -26, -4), off=(-2.4, -1.4, -.5), chest=(4, -24, -6), jaw=12, R=(-27, 48, -4), C=(-.4, .5, -.77), L=(4, 40, 16), poloR=(-.8, -.4, -.3))
    C['Combo'] = C['Sweep'][:6] + [(1.1, passa), (1.3, muda(segura, R=(17, 33, 21), C=(.93, .22, .05))), (1.52, recolhe), (1.64, muda(passa, chest=(17, 24, 4), R=(12, 25, 28), C=(.8, -.1, .58), jaw=24)), (1.72, reves, 'passa'),
        (1.84, reves2), (2.05, gira), (2.3, alto), (2.5, alto2), (2.59, cai), (2.64, desvia), (2.68, bate, 'bate'), (2.77, quica), (2.9, presa), (3.15, muda(presa, off=(.1, -5.6, 5), jaw=5)), (3.35, puxa), (3.7, I)]
    # --- Rachadura: duas pancadas de cima, sem descansar entre elas. A segunda sai do ricochete da primeira.
    arranca = m(pel=(2, 10, 2), off=(1, -2, 1), chest=(10, 12, 3), jaw=12, R=(10, 40, 24), C=(.55, .2, .81), duas=1, L=(6, 38, 20), poloR=(-.7, -.6, .1), poloL=(.9, -.3, -.2))
    roda = m(pel=(-4, 12, 2), off=(1.2, .2, -2), chest=(-4, 14, 4), jaw=16, R=(11, 60, 5), C=(.5, .55, -.67), duas=1, L=(8, 56, 10), poloR=(-.6, .3, .6), poloL=ALTO_L)
    C['Crush'] = C['Slam'][:10] + [(1.38, arranca), (1.6, roda), (1.8, muda(alto2, off=(.2, 2.4, -4), chest=(-19, 3, 0), pel=(-12, 3, 0))), (1.91, cai), (1.96, muda(desvia, chest=(9, 2, 0), R=(-3, 40, 46))), (2, muda(bate, off=(.4, -8, 6), chest=(37, 2, 0)), 'bate'),
        (2.1, muda(quica, off=(.4, -7, 5.6))), (2.22, muda(presa, off=(.3, -7.6, 5.6), chest=(40, 2, 0))), (2.5, muda(presa, off=(.1, -6.6, 5), jaw=5))]
    # --- Tacada: gira por baixo e a clava sobe para o outro ombro.
    tee = m(pel=(12, -24, -4), off=(-2.4, -4.6, 0), chest=(20, -22, -5), jaw=6, R=(-21, 24, 0), C=(-.45, -.45, -.77), duas=1, L=(-8, 26, 8), poloR=(-.8, .1, -.6), poloL=(.6, -.5, .4))
    tee2 = muda(tee, pel=(13, -31, -5), off=(-3, -5.4, -1), chest=(21, -31, -6), jaw=10, R=(-24, 31, -9), C=(-.32, .1, -.94), L=(-14, 30, 2))
    pega = m(pel=(13, 6, 1), off=(.8, -5.8, 3), chest=(26, 2, 0), jaw=26, R=(-3, 20.5, 27), C=(-.12, -.6, .79), duas=1, L=(-2, 24, 18), poloR=(-.9, .1, -.4), poloL=(.9, -.2, -.3))
    passa_ = m(pel=(13, -12, -1), off=(-.6, -5.8, 2), chest=(25, -14, -2), jaw=20, R=(-18, 20, 19), C=(-.62, -.66, .42), duas=1, L=(-13, 24, 13), poloR=(-.85, .1, -.5), poloL=(.8, -.3, .1))
    sobe2 = m(pel=(1, 28, 4), off=(2.6, -1, 2), chest=(4, 30, 5), jaw=18, R=(13, 44, 25), C=(.6, .72, .35), duas=1, L=(8, 40, 22), poloR=(-.6, -.7, .3), poloL=(.8, -.5, -.3))
    ombro = m(pel=(-2, 36, 5), off=(3, .2, .5), chest=(-2, 40, 6), jaw=10, R=(17, 57, 12), C=(.45, .5, -.74), duas=1, L=(12, 54, 14), poloR=(-.4, -.6, .7), poloL=(.9, -.4, 0))
    C['Golf'] = [(0, I), (.17, m(pel=(6, -11, -2), off=(-1.2, -2.6, 0), chest=(13, -11, -2), jaw=4, R=(-23, 23, 4), C=(-.88, -.42, .12), duas=.25, L=(4, 24, 14))), (.34, tee), (.62, muda(tee, R=(-22, 27, -4), C=(-.4, -.2, -.89))), (.84, tee2), (.94, passa_), (1, pega, 'passa'), (1.12, sobe2), (1.26, ombro), (1.42, muda(ombro, chest=(-3, 42, 6))), (1.62, volta), (1.9, I)]
    # --- Arremesso: apanha uma pedra do alforje e joga por cima, três vezes no mesmo embalo.
    apanha = m(pel=(8, 16, 4), off=(1.6, -3.4, -1), chest=(20, 18, 7), jaw=4, L=(20, 24, -10), R=(-20, 28, 14), C=(-.4, -.3, .87), poloL=(.8, .2, -.5))
    arma = m(pel=(-5, 24, 3), off=(1.4, 0, -3), chest=(-8, 26, 6), jaw=12, L=(21, 63, -9), R=(-20, 32, 19), C=(-.35, .1, .93), poloL=(.8, -.3, .3))
    joga = m(pel=(6, -10, -2), off=(-.6, -2, 3.4), chest=(18, -14, -4), jaw=26, L=(8, 58, 25), R=(-22, 30, 2), C=(-.6, -.2, .3), poloL=(.9, .1, .1))
    solta = m(pel=(10, -20, -4), off=(-1.4, -3.4, 3.6), chest=(26, -26, -6), jaw=12, L=(-3, 28, 27), R=(-24, 28, -4), C=(-.7, -.1, -.1), poloL=(.9, .1, .1))
    C['Throw'] = [(0, I)]
    for i in range(3):
        a = .72 * i
        C['Throw'] += [(.36 + a, apanha), (.68 + a, arma), (.8 + a, muda(arma, chest=(-10, 27, 6), pel=(-6, 24, 3))), (.9 + a, joga, 'passa'), (1.03 + a, solta)]
    C['Throw'] += [(2.6, muda(solta, jaw=6, chest=(22, -20, -4))), (3, I)]
    # --- Giro: enrola, solta e roda com a clava esticada. Quem gira o corpo é o jogo; o trecho de 1,0 a 1,6 repete.
    g1 = m(pel=(8, -30, -5), off=(-2.8, -4, -1), chest=(14, -34, -7), jaw=8, R=(-27, 36, -9), C=(-.5, .1, -.86), L=(4, 34, 20), poloR=(-.4, .2, -.9))
    def roda_(k):
        a = 2 * np.pi * k
        return m(pel=(5 + 3 * np.sin(a), -10, 5 + 3 * np.cos(a)), off=(1.4 * np.sin(a), -4 + .9 * np.cos(2 * a), 1.4 * np.cos(a)), chest=(8 + 4 * np.sin(a + .5), -14, 8 + 3 * np.cos(a)), jaw=24,
                 R=(-28, 35 + 2.5 * np.sin(a), 9), C=(-.95, -.06 + .06 * np.sin(a), .1), L=(27, 44 + 2 * np.cos(a), -4), poloR=(-.2, .5, -.8), poloL=(.3, -.8, -.4), head=(2, 26, 0))
    C['Spin'] = [(0, I), (.36, muda(enrola, R=(-26, 27, 2), C=(-.7, -.2, .3))), (.66, g1), (.86, muda(g1, pel=(9, -36, -5), chest=(15, -42, -8), R=(-24, 38, -15), C=(-.35, .15, -.92)))]
    C['Spin'] += [(1 + .1 * i, roda_(i / 6)) for i in range(7)]
    C['Spin'] += [(1.8, m(pel=(13, 24, 7), off=(3.4, -4, 1), chest=(24, 20, 10), jaw=14, R=(-10, 20, 28), C=(.1, -.4, .9), L=(23, 34, -6))), (2.05, m(pel=(10, -4, -6), off=(-2.6, -4, 0), chest=(24, -6, -9), jaw=12, R=(-22, 22, 12), C=(-.4, -.45, .8), L=(16, 26, 12)))]
    # --- Investida: abaixa como um touro, arranca de ombro à frente e bate na mureta.
    bufa = m(pel=(14, 10, 0), off=(0, -5.4, -3.4), chest=(26, 12, 0), jaw=6, R=(-26, 27, -10), C=(-.35, -.05, -.94), L=(9, 24, 18), poloL=(1, .2, 0))
    bufa2 = muda(bufa, pel=(17, 14, 0), off=(0, -7, -5), chest=(30, 16, 0), jaw=14, R=(-25, 30, -15), C=(-.25, .15, -.95), L=(6, 27, 20))
    def corre(k):
        a = 2 * np.pi * k
        return m(pel=(17, 8 * np.sin(a), 3 * np.sin(a)), off=(1.2 * np.sin(a), -3.4 + 1.5 * np.cos(2 * a), 4), chest=(27 + 3 * np.cos(2 * a + .8), 20 - 13 * np.sin(a), 0), jaw=22, head=(-4, 0, 0),
                 R=(-25, 27 - 3 * np.cos(2 * a), -5 - 9 * np.sin(a)), C=(-.45, -.12 + .1 * np.cos(2 * a), -.88), L=(13, 36 + 2 * np.cos(2 * a), 24 + 5 * np.sin(a)), poloL=(1, .3, .1))
    esmaga = m(pel=(-6, 6, 4), off=(1, -3, 7), chest=(6, 18, 6), jaw=30, head=(-10, 0, 8), R=(-24, 40, 12), C=(-.5, .7, .3), L=(17, 46, 19), poloL=(1, .1, 0))
    C['Charge'] = [(0, I), (.3, bufa), (.52, muda(bufa, off=(0, -4.6, -2.6), chest=(22, 10, 0))), (.72, bufa2)] + [(.8 + .1 * i, corre(i / 6)) for i in range(7)]
    C['Charge'] += [(1.48, esmaga, 'bate'), (1.6, m(pel=(-14, -4, -6), off=(-1.6, -1.6, -2), chest=(-16, -8, -8), jaw=24, head=(-14, 0, -8), R=(-29, 38, -2), C=(-.8, .2, .4), L=(27, 42, 4))),
        (1.86, m(pel=(6, 4, 6), off=(2.4, -3.6, -1), chest=(16, 6, 8), jaw=16, head=(14, 0, 8), R=(-20, 23, 13), C=(-.3, -.5, .8), L=(17, 25, 11))), (2.1, m(pel=(5, 0, -5), off=(-1.8, -3.4, 0), chest=(20, 0, -7), jaw=14, head=(8, 0, -8), R=(-18, 22, 12), C=(-.3, -.6, .74), L=(16, 26, 10)))]
    # --- Salto: encolhe, sobe com a clava, cai inteiro em cima dela.
    q = estado(P['crouch']); sq = lambda p, **k: muda(estado(p), **k)
    encolhe = muda(q, pel=(10, -4, 0), off=(0, -7.5, -2), chest=(26, -6, 0), R=(-20, 22, -12), C=(-.2, -.15, -.96), L=(19, 26, -13), poloL=(.9, .1, .4), poloR=(-.9, .1, .4))
    encolhe2 = muda(encolhe, pel=(13, -6, 0), off=(0, -10, -2.6), chest=(31, -8, 0), R=(-19, 25, -16), L=(18, 29, -17))
    sai = muda(sq(P['takeoff']), pel=(-4, 0, 0), off=(0, 1.5, 2), chest=(-9, 0, 0), jaw=20, R=(-21, 54, 17), C=(-.2, .85, .3), L=(19, 54, 18), duas=.2)
    ar = muda(sq(P['lift']), pel=(-10, 0, 0), off=(0, 0, 0), chest=(-15, -3, 0), jaw=26, R=(-4, 71, 2), C=(.05, .3, -.95), duas=1, L=(3, 68, 8), poloR=ALTO_R, poloL=ALTO_L)
    desce = muda(sq(P['fall']), pel=(-4, 0, 0), off=(0, 0, 0), chest=(-10, 0, 0), jaw=30, R=(-4, 70, 6), C=(.05, .55, -.83), duas=1, L=(3, 68, 10), poloR=ALTO_R, poloL=ALTO_L)
    crava = muda(bate, pel=(20, 2, 0), off=(.3, -9.5, 5), chest=(43, 2, 0), jaw=20, R=(-2.5, 15.5, 36), C=(.02, -.42, .91), L=(2, 16, 30),
                 hipR=(-80, 0, -4), kneeR=110, ankR=-50, hipL=(-80, 0, 4), kneeL=110, ankL=-50)
    crava2 = muda(crava, off=(.3, -8.2, 5), chest=(38, 2, 0), R=(-2.5, 17.5, 36), jaw=12)
    C['Leap'] = [(0, I), (.34, encolhe), (.66, encolhe2), (.88, sai), (1.08, ar), (1.22, desce), (1.31, muda(cai, off=(0, -1, 2))), (1.365, muda(desvia, off=(0, -4.5, 2), pel=(7, 1, 0), chest=(6, 2, 0), R=(-3, 36, 46), C=(.01, .3, .95))), (1.4, crava, 'bate'), (1.5, crava2), (1.64, crava), (1.86, muda(crava2, jaw=6)), (2.05, puxa), (2.35, I)]
    pousa = muda(q, hipR=(-80, 0, -4), kneeR=110, ankR=-44, hipL=(-80, 0, 4), kneeL=110, ankL=-44,
                 pel=(14, 0, 0), off=(0, -9.5, 0), chest=(30, 0, 0), jaw=10, R=(-24, 24, 14), C=(-.4, -.25, .88), L=(24, 25, 14))
    C['JumpBack'] = [(0, I), (.22, encolhe), (.35, encolhe2), (.52, sai), (.76, muda(sq(P['air']), chest=(10, 4, 3))), (.97, sq(P['reach'])), (1.05, pousa, 'bate'), (1.16, muda(pousa, off=(0, -8.2, 0), chest=(26, 0, 0))), (1.28, pousa), (1.6, I)]
    return C


def golpes(editor, P):
    for nome, k in chaves(P).items():
        grava(editor, nome, k)
