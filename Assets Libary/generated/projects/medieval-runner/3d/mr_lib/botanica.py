"""Plantas da botânica (24/12/2026): flores e ervas que a boticária usa, em tamanho de coleta na pista.

Medidas em metros, base em Y = 0, frente em +Z, 64 px/m. Folha e pétala são sólidos curvos, com nervura
central saliente, e não caixas. Cada vértice guarda a posição na folha (comprimento, largura), e a pintura
(botanica_pinta.py) usa isso para seguir a planta: nervuras, degradê da base à ponta, manchas e o que acende.
- planta_flor_do_sol: só abre na hora de sol. Girassol de duas coroas com sementes acesas.
- planta_urtiga_brasa: três hastes de folhas serrilhadas com veios em brasa e cachos pendurados.
- planta_cicuta_mansa: umbelas brancas, haste manchada de roxo e folha de renda.
"""
from __future__ import annotations

import math

from lib import MeshDraft
from mr_lib.muralha import Kit, U, add, cross, dot, mul, norm, sub

UP = (0.0, 1.0, 0.0)


def direcao(giro, sobe):
    """Vetor unitário: giro em graus em volta de Y (0 = +Z), sobe em graus acima do chão."""
    g, s = math.radians(giro), math.radians(sobe)
    return (math.sin(g) * math.cos(s), math.sin(s), math.cos(g) * math.cos(s))


def gira_em(v, eixo, graus):
    a = math.radians(graus)
    c, s = math.cos(a), math.sin(a)
    return add(add(mul(v, c), mul(cross(eixo, v), s)), mul(eixo, dot(eixo, v) * (1 - c)))


class Planta(Kit):
    def __init__(self, asset, seed):
        super().__init__(asset, seed)
        self.meta = {}      # nome do sólido -> {vértice: (s, t, lado)}, medidas em metros e semente

    def malha(self, mat, verts, faces, st, comp, larg):
        """Sólido fechado com faces já orientadas para fora."""
        self.n += 1
        d = MeshDraft(closed=True)
        for i, v in enumerate(verts):
            d.vertex(str(i), tuple(round(x * U, 4) for x in v))
        for i, f in enumerate(faces):
            d.face('f%d' % i, tuple(map(str, f)))
        nome = f'{mat}_{self.n:04d}_{self.part}'
        self.b.add_mesh(nome, 'root', d, allow_triangles=True)
        self.meta[nome] = {'st': {str(i): p for i, p in enumerate(st)}, 'comp': comp, 'larg': larg, 'seed': self.n}

    def caminho(self, p, d, comp, n, curva=0.0, torce=0.0):
        """Pontos de uma linha que se curva no plano vertical (curva < 0 cai) e torce para o lado. Graus no total."""
        pts = [p]
        for _ in range(n):
            lado = cross(d, UP)
            lado = norm(lado) if math.sqrt(dot(lado, lado)) > 1e-3 else (1.0, 0.0, 0.0)
            pts.append(add(pts[-1], mul(d, comp / n)))
            d = gira_em(gira_em(d, lado, curva / n), UP, torce / n)
        return pts

    def lamina(self, mat, pts, perfil, normal, esp=0.010, quilha=0.18, dente=0.0):
        """Folha ou pétala: anéis de 4 pontos (borda, dorso, borda, ventre) e a ponta num vértice.

        `perfil` são as meias larguras em cada ponto, menos o último. `quilha` afunda o meio da folha, como calha.
        `dente` recorta a borda: cada trecho termina mais estreito do que começa.
        """
        n = len(pts) - 1
        verts, st, aneis = [], [], []
        comp = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
        larg = max(perfil)
        def anel(p, T, w, s):
            lado = norm(cross(normal, T))
            N = norm(cross(T, lado))
            i = len(verts)
            fundo = add(p, mul(N, -w * quilha))
            e = min(esp, w * 0.5)
            verts.extend([add(p, mul(lado, -w)), add(fundo, mul(N, e)), add(p, mul(lado, w)), add(fundo, mul(N, -e))])
            st.extend([(s, -w / larg, 0), (s, 0.0, 1), (s, w / larg, 0), (s, 0.0, -1)])
            aneis.append((i, i + 1, i + 2, i + 3))
        for i in range(n):
            T = norm(sub(pts[min(i + 1, n)], pts[max(i - 1, 0)]))
            if dente and i:
                rec = add(pts[i], mul(sub(pts[i], pts[i - 1]), -0.14))
                anel(rec, T, perfil[i] * (1 + dente), (i - 0.14) / n)
            anel(pts[i], T, perfil[i] * (1 - dente if dente and i else 1), i / n)
        ponta = len(verts)
        verts.append(pts[-1])
        st.append((1.0, 0.0, 0))
        faces = [aneis[0]]
        for a, b in zip(aneis, aneis[1:]):
            for j in range(4):
                q = (j + 1) % 4
                faces.append((a[j], b[j], b[q], a[q]))
        a = aneis[-1]
        for j in range(4):
            faces.append((a[j], ponta, a[(j + 1) % 4]))
        if dente:           # o recorte da borda deixa o quadrilátero côncavo: parte em triângulos pela quilha
            faces = faces[:1] + [t for f in faces[1:] for t in ([f] if len(f) == 3 else
                                 [(f[0], f[1], f[2]), (f[0], f[2], f[3])] if f[0] % 2 else [(f[0], f[1], f[3]), (f[1], f[2], f[3])])]
        self.malha(mat, verts, self.para_fora(verts, faces), st, comp, larg * 2)

    @staticmethod
    def para_fora(verts, faces):
        """Vira todas as faces juntas se o volume sair negativo (todas já têm o mesmo sentido)."""
        vol = 0.0
        for f in faces:
            for i in range(1, len(f) - 1):
                vol += dot(verts[f[0]], cross(verts[f[i]], verts[f[i + 1]]))
        return faces if vol > 0 else [tuple(reversed(f)) for f in faces]

    def tubo(self, mat, pts, raios, lados=6, giro=0.0, fecha=True):
        """Haste ou corpo torneado seguindo `pts`."""
        verts, st, n = [], [], len(pts)
        ref = None
        comp = sum(math.dist(a, b) for a, b in zip(pts, pts[1:])) or 0.01
        s = 0.0
        for i, p in enumerate(pts):
            T = norm(sub(pts[min(i + 1, n - 1)], pts[max(i - 1, 0)]))
            if ref is None:
                ref = (0.0, 0.0, 1.0) if abs(T[2]) < 0.9 else (1.0, 0.0, 0.0)
            ref = norm(sub(ref, mul(T, dot(ref, T))))
            b = cross(T, ref)
            s += math.dist(p, pts[i - 1]) if i else 0
            for j in range(lados):
                a = math.radians(giro) + math.tau * j / lados
                verts.append(add(p, add(mul(ref, raios[i] * math.cos(a)), mul(b, raios[i] * math.sin(a)))))
                st.append((s / comp, j / lados, 0))
        faces = []
        for i in range(n - 1):
            for j in range(lados):
                q = (j + 1) % lados
                faces.append((i * lados + j, i * lados + q, (i + 1) * lados + q, (i + 1) * lados + j))
        for base, sinal in ((0, -1), ((n - 1) * lados, 1)):
            c = len(verts)
            verts.append(pts[0] if sinal < 0 else pts[-1])
            st.append((0.0 if sinal < 0 else 1.0, 0.0, 0))
            for j in range(lados):
                q = (j + 1) % lados
                faces.append((base + q, base + j, c) if sinal < 0 else (base + j, base + q, c))
        self.malha(mat, verts, self.para_fora(verts, faces), st, comp, math.tau * max(raios))

    def gota(self, mat, c, d, comp, r, lados=5):
        """Botão, semente ou flor miúda: fuso curto na direção `d`."""
        d = norm(d)
        self.tubo(mat, [add(c, mul(d, comp * f)) for f in (0.0, 0.35, 0.72, 1.0)], [r * 0.45, r, r * 0.80, r * 0.22], lados)


def torrao(k, raio=0.15):
    """Montinho de terra com pedrinhas, para a planta não brotar direto da laje."""
    r = k.rng
    k.part = 'Terra'
    k.tubo('terra', [(0, -0.004, 0), (0, 0.018, 0), (0, 0.040, 0)], [raio, raio * 0.80, raio * 0.40], 9, r.uniform(0, 40))
    for i in range(6):
        a = math.tau * (i + r.uniform(-0.3, 0.3)) / 6
        w = r.uniform(0.016, 0.032)
        k.gota('pedra', (math.sin(a) * raio * 0.95, 0.002, math.cos(a) * raio * 0.95), (r.uniform(-.5, .5), 1, r.uniform(-.5, .5)), w * 1.3, w, 5)


def folha_larga(k, mat, p, giro, sobe, comp, meia, n=6, curva=-70, torce=0, dente=0.0, cabo=0.12, quilha=0.30):
    """Folha com cabo: estreita na base, larga no primeiro terço e afilada na ponta."""
    d = direcao(giro, sobe)
    pts = k.caminho(p, d, comp, n, curva, torce)
    perfil = []
    for i in range(n):
        s = i / n
        perfil.append(meia * (cabo if i == 0 else math.sin(math.pi * min(1, s ** 0.72)) ** 0.85))
    k.lamina(mat, pts, perfil, norm(add(UP, mul(d, -dot(d, UP) * 0.5))), 0.009, quilha, dente)


# ---------------------------------------------------------------- flor-do-sol
def planta_flor_do_sol(k):
    r = k.rng
    torrao(k)
    k.part = 'Haste'
    haste = [(0, 0, 0), (0.035, 0.17, -0.02), (0.015, 0.36, -0.055), (-0.03, 0.55, -0.05), (-0.035, 0.70, -0.005), (-0.02, 0.785, 0.06)]
    k.tubo('haste', haste, [0.036, 0.029, 0.026, 0.024, 0.024, 0.032], 6)
    k.part = 'Folhas'
    for giro, sobe, comp, meia, i in ((25, 28, 0.36, 0.105, 0), (150, 34, 0.33, 0.10, 0), (262, 26, 0.37, 0.11, 0),
                                       (75, 42, 0.31, 0.088, 1), (215, 38, 0.29, 0.085, 1), (318, 44, 0.28, 0.08, 2), (112, 48, 0.21, 0.06, 3)):
        p = haste[i] if i else (haste[0][0], 0.05, haste[0][2])
        folha_larga(k, 'folha', p, giro, sobe, comp, meia, 6, -75, r.uniform(-18, 18), 0.10)

    # Cabeça virada para a frente e para cima.
    c, eixo = (-0.018, 0.80, 0.078), norm((0.06, 0.62, 0.78))
    a = norm(cross(UP, eixo))
    b = cross(eixo, a)
    def raio(t):
        return add(mul(a, math.cos(t)), mul(b, math.sin(t)))
    k.part = 'Calice'
    k.tubo('haste', [add(c, mul(eixo, f)) for f in (-0.055, -0.02, 0.018)], [0.030, 0.085, 0.112], 10)
    for i in range(9):
        t = math.tau * (i + 0.25) / 9
        d = norm(add(raio(t), mul(eixo, -0.25)))
        p = add(add(c, mul(raio(t), 0.075)), mul(eixo, -0.012))
        pts = [p, add(p, mul(d, 0.06)), add(add(p, mul(d, 0.115)), mul(eixo, -0.02)), add(add(p, mul(d, 0.16)), mul(eixo, -0.055))]
        k.lamina('folha', pts, [0.022, 0.034, 0.022], eixo, 0.007, 0.15)
    k.part = 'Petalas'
    for coroa, (n, comp, meia, abre, fora, mat) in enumerate(((13, 0.225, 0.044, 0.10, 0.092, 'petala'), (11, 0.160, 0.036, 0.62, 0.080, 'petalb'))):
        for i in range(n):
            t = math.tau * (i + 0.5 * coroa) / n + r.uniform(-0.05, 0.05)
            L = comp * r.uniform(0.92, 1.08)
            u = raio(t)
            p0 = add(add(c, mul(u, fora)), mul(eixo, 0.014 + 0.016 * coroa))
            d = norm(add(u, mul(eixo, abre)))
            pts, q = [p0], p0
            m = 5
            for j in range(m):
                q = add(q, mul(d, L / m))
                pts.append(q)
                d = norm(add(d, mul(eixo, -0.13 if coroa == 0 else 0.03)))
            k.lamina(mat, pts, [meia * w for w in (0.42, 0.82, 1.0, 0.90, 0.56)], eixo, 0.007, 0.28)
    k.part = 'Miolo'
    k.tubo('miolo', [add(c, mul(eixo, f)) for f in (0.0, 0.040, 0.066, 0.080)], [0.108, 0.106, 0.080, 0.034], 12)
    for i in range(46):         # espiral de sementes, do meio para a borda
        q = math.sqrt((i + 0.6) / 46)
        t = i * 2.399963
        rr = 0.101 * q
        alt = 0.081 - 0.041 * q ** 2.4
        s = 0.0095 + 0.004 * q
        p = add(add(c, mul(raio(t), rr)), mul(eixo, alt - 0.004))
        acesa = 0.42 < q < 0.80
        k.gota('brasa' if acesa else 'semente', p, norm(add(eixo, mul(raio(t), 0.9 * q))), 0.024, s, 4)
    k.part = 'Botao'            # um segundo botão, ainda fechado
    galho = k.caminho(haste[3], direcao(95, 40), 0.19, 4, 40)
    k.tubo('haste', galho, [0.015, 0.013, 0.012, 0.012, 0.016], 5)
    e = norm(sub(galho[-1], galho[-2]))
    k.gota('petalb', galho[-1], e, 0.105, 0.036, 7)
    for i in range(6):
        t = math.tau * i / 6
        u = norm(add(mul(norm(cross(e, (0, 0, 1))), math.cos(t)), mul(cross(e, norm(cross(e, (0, 0, 1)))), math.sin(t))))
        p = add(galho[-1], mul(u, 0.015))
        pts = [p, add(add(p, mul(u, 0.026)), mul(e, 0.03)), add(add(p, mul(u, 0.024)), mul(e, 0.062)), add(add(p, mul(u, 0.036)), mul(e, 0.092))]
        k.lamina('folha', pts, [0.012, 0.020, 0.014], u, 0.005, 0.1)


# ---------------------------------------------------------------- urtiga-brasa
def planta_urtiga_brasa(k):
    r = k.rng
    torrao(k)
    hastes = ((0.0, 0.0, 20, 0.80, 5), (-0.055, 0.03, 285, 0.62, 4), (0.055, 0.02, 80, 0.53, 4))
    for h, (x, z, giro, alt, nos) in enumerate(hastes):
        k.part = 'Haste'
        pts = k.caminho((x, 0, z), direcao(giro, 82 if h == 0 else 70), alt, 6, 10 if h == 0 else 22)
        k.tubo('hasteb', pts, [0.021, 0.019, 0.017, 0.015, 0.012, 0.010, 0.006], 4, 45)
        for i in range(nos):
            f = 0.20 + 0.76 * i / (nos - 1)
            j = min(5, int(f * 6))
            p = add(pts[j], mul(sub(pts[j + 1], pts[j]), f * 6 - j))
            tam = (0.300 - 0.150 * f) * (alt / 0.8) ** 0.35
            k.part = 'Folhas'
            for lado in (0, 180):
                folha_larga(k, 'urtiga', p, giro + 90 * i + lado + r.uniform(-14, 14), 22 + 30 * f, tam, tam * 0.34, 6,
                            -80 + 25 * f, r.uniform(-15, 15), 0.20, 0.16, 0.34)
            if nos - 3 <= i < nos - 1:
                k.part = 'Cachos'
                for lado in (45, 225):
                    fio = k.caminho(p, direcao(giro + 90 * i + lado, 25), 0.13, 5, -110)
                    k.tubo('hasteb', fio, [0.005] * 6, 3)
                    for q in range(1, 6):
                        for s in (-1, 1):
                            d = direcao(giro + 90 * i + lado + 90 * s, -10)
                            k.gota('brasa' if (q + s) % 3 else 'brasb', add(fio[q], mul(d, 0.002)), add(d, (0, -0.7, 0)), 0.022, 0.0105, 4)
        k.part = 'Topo'
        for q in range(5):
            d = direcao(giro + 72 * q, 48)
            k.gota('brasa', pts[-1], d, 0.034, 0.011, 4)


# ---------------------------------------------------------------- cicuta-mansa
def umbela(k, p, eixo, raio, raios, cheia=True):
    eixo = norm(eixo)
    a = norm(cross(eixo, (0.3, 0.1, 1.0)))
    b = cross(eixo, a)
    k.part = 'Umbelas'
    pontos = [(0.0, 0.0)] + [(0.52, math.tau * (i + 0.3) / 5) for i in range(5)] + [(1.0, math.tau * i / raios) for i in range(raios)]
    for q, t in pontos:
        u = add(mul(a, math.cos(t)), mul(b, math.sin(t)))
        topo = add(add(p, mul(eixo, raio * (0.80 - 0.26 * q * q))), mul(u, raio * q))
        meio = add(add(p, mul(sub(topo, p), 0.5)), mul(u, raio * 0.10 * q))
        k.tubo('raio', [p, meio, topo], [0.005, 0.004, 0.004], 3)
        n = norm(add(eixo, mul(u, 0.45 * q)))
        a2 = norm(cross(n, (0.2, 0.3, 1.0)))
        b2 = cross(n, a2)
        w = raio * (0.21 if cheia else 0.13)
        k.tubo('renda', [add(topo, mul(n, f)) for f in (-0.006, 0.004, 0.012)], [w * 0.35, w * 0.72, w * 0.45], 6)
        for i in range(6):      # florzinhas de quatro pétalas
            tt = math.tau * i / 5 + q * 3
            f = 0.0 if i == 5 else 1.0
            c = add(add(topo, mul(n, 0.012 + 0.006 * (1 - f))), mul(add(mul(a2, math.cos(tt)), mul(b2, math.sin(tt))), w * 0.78 * f))
            s = w * (0.36 if cheia else 0.30)
            ang = k.rng.uniform(0, 1.5)
            x = add(mul(a2, math.cos(ang)), mul(b2, math.sin(ang)))
            y = cross(n, x)
            k.florzinha(c, x, y, n, s)


def _florzinha(k, c, x, y, n, s):
    """Pastilha em cruz: oito pontas alternadas e um miolo mais alto."""
    verts = [add(c, add(mul(x, s * f * math.cos(t)), mul(y, s * f * math.sin(t))))
             for t, f in ((math.tau * i / 8, 1.0 if i % 2 == 0 else 0.55) for i in range(8))]
    verts += [add(c, mul(n, -0.005)), add(c, mul(n, 0.007))]
    st = [(1.0 if i % 2 == 0 else 0.55, i / 8, 1) for i in range(8)] + [(0.4, 0, 1), (0.4, 0, 1)]
    faces = [f for i in range(8) for f in (((i + 1) % 8, i, 8), (i, (i + 1) % 8, 9))]
    k.malha('flor', verts, k.para_fora(verts, faces), st, s, s)


Planta.florzinha = _florzinha


def folha_renda(k, p, giro, sobe, comp, pares):
    """Folha composta: nervura com pares de folíolos recortados, menores na ponta."""
    k.part = 'Folhas'
    n = pares + 1
    pts = k.caminho(p, direcao(giro, sobe), comp, n, -62)
    k.tubo('hasteroxa', pts, [0.009 - 0.0055 * i / n for i in range(n + 1)], 4)
    for i in range(1, n + 1):
        T = norm(sub(pts[i], pts[i - 1]))
        lado = norm(cross(T, UP))
        cima = cross(lado, T)
        L = comp * 0.44 * (1 - 0.68 * (i - 1) / n) * (0.72 if i == 1 else 1)
        alvos = ((T, 1.05),) if i == n else ((norm(add(lado, mul(T, 0.55))), 1), (norm(add(mul(lado, -1), mul(T, 0.55))), 1))
        for d, f in alvos:
            q, linha, dd = pts[i], [pts[i]], d
            for _ in range(4):
                q = add(q, mul(dd, L * f / 4))
                linha.append(q)
                dd = norm(add(dd, (0, -0.16, 0)))
            k.lamina('renda', linha, [L * w for w in (0.06, 0.21, 0.22, 0.13)], cima, 0.006, 0.22, 0.34)


def planta_cicuta_mansa(k):
    r = k.rng
    torrao(k)
    k.part = 'Haste'
    haste = k.caminho((0, 0, 0), direcao(35, 86), 0.80, 7, -10)
    k.tubo('hasteroxa', haste, [0.032, 0.027, 0.025, 0.023, 0.021, 0.018, 0.016, 0.013], 7)
    for i in (2, 4, 5):         # nós inchados onde saem folha e galho
        T = norm(sub(haste[i + 1], haste[i]))
        k.tubo('hasteroxa', [add(haste[i], mul(T, f)) for f in (-0.018, 0, 0.018)], [0.024, 0.033, 0.024], 7)
    for giro, sobe, comp, pares, i in ((20, 38, 0.42, 5, 0), (140, 42, 0.38, 5, 0), (258, 36, 0.42, 5, 0), (80, 40, 0.31, 4, 2), (312, 44, 0.30, 4, 2), (190, 46, 0.23, 3, 4)):
        p = haste[i] if i else (0, 0.035, 0)
        folha_renda(k, p, giro + r.uniform(-6, 6), sobe, comp, pares)
    umbela(k, haste[-1], sub(haste[-1], haste[-2]), 0.155, 10)
    for giro, sobe, comp, i, tam, cheia in ((285, 52, 0.27, 4, 0.115, True), (105, 50, 0.23, 5, 0.10, True), (15, 40, 0.17, 5, 0.062, False)):
        k.part = 'Haste'
        g = k.caminho(haste[i], direcao(giro, sobe), comp, 4, 30)
        k.tubo('hasteroxa', g, [0.014, 0.012, 0.011, 0.010, 0.009], 5)
        umbela(k, g[-1], sub(g[-1], g[-2]), tam, 8 if cheia else 6, cheia)


def planta(asset: str) -> Planta:
    nome = asset.replace('prop_', '', 1)[:-3]
    k = Planta(asset, 2412 + sum(map(ord, asset)))
    from mr_lib import botanica_objetos, botanica_pista, botanica_vasos       # peças da casa da boticária
    (globals().get(nome) or getattr(botanica_pista, nome, None) or getattr(botanica_vasos, nome, None) or getattr(botanica_objetos, nome))(k)
    return k


def build(asset: str):
    return planta(asset).b
