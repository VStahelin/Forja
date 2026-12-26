"""Chão próprio dos atos de Stonepass (26/12/2026, segunda versão), a 20 px por metro, a densidade do calçamento.
Tudo é pintado a 80 px por metro, com relevo suave, e reduzido por média.
chao_obra.png e laje_ponte.png: 256 x 2048 (12,8 x 102,4 m). Cobrem a pista (até 3,5 m do meio) e o passeio, cada
faixa com a sua pintura. beira_obra.png: 256 x 256 de terra com cascalho, para o terreno atrás do passeio.
meio_fio_obra.png e meio_fio_ponte.png: 256 x 256 de pedra gasta, sem juntas: quem separa as pedras é a malha.
Todas se repetem sem emenda. O meio da estrada é x = 0.
Uso: python mr_lib/chao_stonepass.py <pasta de saída> [obra] [ponte] [mureta] [beira] [meio_fio]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

PX, S = 20, 4
PM = PX * S                                                  # pontos por metro na pintura
F = np.float32


def hexa(c):
    return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], F)


def suave(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mistura(a, b, t):
    return a + (b - a) * t[..., None]


class Tela:
    """Área periódica de `comp` x `larg` metros, com x = 0 no meio até `reduzir`."""

    def __init__(self, semente, comp, larg=12.8):
        self.rng = np.random.default_rng(semente)
        self.comp, self.larg = comp, larg
        self.h, self.w = round(comp * PM), round(larg * PM)
        self.z = ((np.arange(self.h) + 0.5) / PM).astype(F)
        self.x = ((np.arange(self.w) + 0.5) / PM - larg / 2).astype(F)
        self.X = np.broadcast_to(self.x, (self.h, self.w))

    def ruido(self, cz, cx=None):
        """Campo periódico de -1 a 1 com manchas de cz x cx metros."""
        h, w = self.h, self.w
        gy, gx = max(2, round(self.comp / cz)), max(2, round(self.larg / (cx or cz)))
        g = self.rng.uniform(-1, 1, (gy, gx)).astype(F)

        def eixo(n, m):
            t = np.arange(n) * m / n
            i = t.astype(int)
            f = (t - i).astype(F)
            return i, (i + 1) % m, f * f * f * (f * (f * 6 - 15) + 10)
        y0, y1, fy = eixo(h, gy)
        x0, x1, fx = eixo(w, gx)
        linhas = g[:, x0] * (1 - fx) + g[:, x1] * fx
        return linhas[y0] * (1 - fy)[:, None] + linhas[y1] * fy[:, None]

    def fractal(self, c, oitavas=4, queda=0.55, estica=1.0):
        v, a, soma = 0, 1.0, 0.0
        for k in range(oitavas):
            v = v + a * self.ruido(c * estica / 2 ** k, c / 2 ** k)
            soma += a
            a *= queda
        return v / soma * 1.5

    def linha(self, c):
        """Ruído de -1 a 1 ao longo da estrada."""
        n = max(2, round(self.comp / c))
        g = self.rng.uniform(-1, 1, n).astype(F)
        t = np.arange(self.h) * n / self.h
        i = t.astype(int)
        f = (t - i).astype(F)
        f = f * f * (3 - 2 * f)
        return g[i] * (1 - f) + g[(i + 1) % n] * f

    def borra(self, a, sigma):
        fy, fx = np.fft.fftfreq(self.h, 1 / PM)[:, None], np.fft.rfftfreq(self.w, 1 / PM)[None]
        k = np.exp(-2 * (np.pi * sigma) ** 2 * (fy ** 2 + fx ** 2))
        return np.fft.irfft2(np.fft.rfft2(a) * k, s=a.shape).astype(F)

    def janela(self, z, x, raio_z, raio_x=None):
        """Índices em volta de um ponto e as distâncias a ele em metros."""
        raio_x = raio_x or raio_z
        i = np.arange(int((z - raio_z) * PM), int((z + raio_z) * PM) + 2)
        j = np.arange(int((x + self.larg / 2 - raio_x) * PM), int((x + self.larg / 2 + raio_x) * PM) + 2)
        dz = ((i + 0.5) / PM - z).astype(F)[:, None]
        dx = ((j + 0.5) / PM - self.larg / 2 - x).astype(F)[None]
        return np.ix_(i % self.h, j % self.w), dz, dx

    def reduzir(self, img, grao=0.03):
        h, w = self.h // S, self.w // S
        p = np.clip(img, 0, 255).reshape(h, S, w, S, 3).mean((1, 3))
        p *= 1 + self.rng.uniform(-grao, grao, (h, w, 1))
        return np.roll(p, -w // 2, 1)


# ---------------------------------------------------------------- pedras soltas

def cascalho(t, img, pontos, tons):
    """Pedrinhas irregulares: [(z, x, raio)]. Cada uma afunda um pouco na terra."""
    r = t.rng
    for z, x, raio in pontos:
        idx, dz, dx = t.janela(z, x, raio * 2 + 0.03)
        a = r.uniform(0, np.pi)
        u, v = dx * np.cos(a) + dz * np.sin(a), (dz * np.cos(a) - dx * np.sin(a)) / r.uniform(0.55, 0.95)
        ang = np.arctan2(v, u)
        borda = raio * (1 + 0.2 * np.sin(2 * ang + r.uniform(0, 6)) + 0.14 * np.sin(3 * ang + r.uniform(0, 6)) + 0.07 * np.sin(5 * ang))
        d = borda - np.hypot(u, v)
        m = suave(-0.006, 0.010, d)
        fundo = suave(-0.035, 0.0, d) * 0.3
        tom = tons[r.integers(len(tons))] * r.uniform(0.78, 1.12)
        plano = 1 + 0.16 * np.sign(u * r.uniform(-1, 1) + v) * r.uniform(0.2, 1) - 0.12 * suave(0.02, 0.0, d)
        ali = img[idx] * (1 - fundo)[..., None]
        img[idx] = mistura(ali, tom * plano[..., None], m * r.uniform(0.7, 1))


def montes(t, n, onde, por_monte, espalha, raio):
    """Pontos de cascalho em grupos. `onde(z, x)` dá a chance de aceitar o centro."""
    r, pontos = t.rng, []
    while n > 0:
        z, x = r.uniform(0, t.comp), r.uniform(-t.larg / 2, t.larg / 2)
        if r.random() > onde(x):
            continue
        n -= 1
        s, alonga = r.uniform(*espalha), r.uniform(1, 2.6)
        for _ in range(int(r.uniform(*por_monte))):
            tam = raio[0] * (raio[1] / raio[0]) ** (r.random() ** 2.4)
            pontos.append((z + r.normal(0, s * alonga), x + r.normal(0, s), tam))
    return pontos


# ---------------------------------------------------------------- calçamento irregular

class Pedras:
    """Pedras de tamanhos desiguais encaixadas numa grade fina, sem fileiras. Guarda por ponto: distância à borda, tom,
    matiz e quanto a pedra afundou."""

    def __init__(self, t):
        self.t = t
        self.d = np.full((t.h, t.w), -0.2, F)
        self.tom = np.ones((t.h, t.w), F)
        self.matiz = np.zeros((t.h, t.w), F)
        self.funda = np.zeros((t.h, t.w), F)
        self.torto_x = 0.07 * t.ruido(1.3) + 0.025 * t.ruido(0.35)
        self.torto_z = 0.07 * t.ruido(1.3) + 0.025 * t.ruido(0.35)
        self.aspero = 0.016 * t.ruido(0.11) + 0.02 * t.ruido(0.38)

    def encaixa(self, x0, nx, cel, tamanhos, **jeito):
        t, r = self.t, self.t.rng
        nz = round(t.comp / cel)
        cz = t.comp / nz
        # Empilha sempre no ponto mais baixo. A emenda da volta usa o mesmo contorno desencontrado do começo.
        comeco = np.repeat(r.integers(0, 3, nx), 3)[:nx]
        topo, fim = comeco.copy(), comeco + nz
        baixo, numero = np.zeros(nx, int), 0
        while (topo < fim).any():
            altura = np.where(topo < fim, topo, 10 ** 9)
            k = altura.min()
            c = int(r.choice(np.flatnonzero(altura == k)))
            e = d = c
            while e > 0 and topo[e - 1] == k and fim[e - 1] > k:
                e -= 1
            while d < nx - 1 and topo[d + 1] == k and fim[d + 1] > k:
                d += 1
            vao, melhor = d - e + 1, None
            for _ in range(8):                               # evita junta em cima de junta
                larg, alto = tamanhos[r.integers(len(tamanhos))]
                a = min(larg, vao)
                if vao - a == 1:
                    a = vao if a < 4 else a - 1
                ini = e if r.random() < 0.5 else d - a + 1
                vizinhos = [topo[v] - k for v in (ini - 1, ini + a) if 0 <= v < nx]
                combina = [v for v in vizinhos if 2 <= v <= 5]
                if combina and r.random() < 0.6:             # nivela com o vizinho, para a próxima atravessar os dois
                    alto = int(r.choice(combina))
                resta = int((fim[ini:ini + a] - k).min())
                alto = resta if resta - alto <= 1 else alto
                nota = sum(baixo[v - 1] != baixo[v] for v in (ini, ini + a) if 0 < v < nx) + 0.5 * (a == 1) + 0.3 * r.random()
                if melhor is None or nota < melhor[0]:
                    melhor = (nota, ini, a, alto)
            _, ini, a, alto = melhor
            numero += 1
            topo[ini:ini + a] += alto
            baixo[ini:ini + a] = numero
            self.pedra(k * cz, (k + alto) * cz, x0 + ini * cel, x0 + (ini + a) * cel, **jeito)

    def pedra(self, z0, z1, x0, x1, junta=(0.012, 0.045), canto=(0.04, 0.16), tomba=0.045, quebra=0.0, remendo=0.0, afunda=0.0, tons=0.13):
        t, r = self.t, self.t.rng
        az, ax = z1 - z0, x1 - x0
        if r.random() < remendo and min(az, ax) > 0.6:       # laje que sumiu: pedra menor no lugar
            m = max(2, round(az / 0.36))
            for i in range(m):
                n = max(2, round(ax / r.uniform(0.3, 0.5)))
                p = r.uniform(-0.08, 0.08, n + 1)
                p[[0, -1]] = 0
                for j in range(n):
                    self.pedra(z0 + az * i / m, z0 + az * (i + 1) / m, x0 + ax * j / n + p[j], x0 + ax * (j + 1) / n + p[j + 1],
                               junta=(0.012, 0.035), canto=(0.05, 0.1), tomba=0.02, tons=0.2)
            return
        zc, xc = (z0 + z1) / 2, (x0 + x1) / 2
        idx, dz, dx = t.janela(zc, xc, az / 2 + 0.16, ax / 2 + 0.16)
        dz, dx = dz + self.torto_z[idx], dx + self.torto_x[idx]
        i, k = r.uniform(*junta, 4), r.uniform(-tomba, tomba, 4)
        afundou = r.random() < afunda
        if afundou:
            i += 0.018
        lado = np.minimum(dx + ax / 2 - i[0] + k[0] * dz, ax / 2 - dx - i[1] + k[1] * dz)
        topo = np.minimum(dz + az / 2 - i[2] + k[2] * dx, az / 2 - dz - i[3] + k[3] * dx)
        rc = min(r.uniform(*canto), 0.42 * min(az, ax))
        d = np.where((lado < rc) & (topo < rc), rc - np.hypot(np.minimum(lado - rc, 0), np.minimum(topo - rc, 0)), np.minimum(lado, topo))
        d = d + self.aspero[idx]
        for _ in range(r.integers(0, 3)):                    # lascas nos cantos e nas beiras
            if r.random() < 0.6:
                a, b = r.choice([-1, 1]), r.choice([-1, 1])
                if r.random() < 0.5:
                    a *= r.uniform(0.1, 0.9)
                p = np.hypot(dx - a * ax / 2, (dz - b * az / 2) * r.uniform(0.7, 1.4)) - r.uniform(0.04, 0.15)
                d = np.minimum(d, p + self.aspero[idx] * 1.5)
        tom = np.full(d.shape, r.uniform(1 - tons, 1 + tons), F)
        if r.random() < quebra:                              # partida em dois ou três pedaços
            a, ondas = r.uniform(0, np.pi), r.uniform(0, 6, 3)
            for _ in range(1 + (r.random() < 0.4)):
                u, v = dx * np.cos(a) + dz * np.sin(a), dz * np.cos(a) - dx * np.sin(a)
                racha = v - r.uniform(-0.2, 0.2) * az - 0.07 * np.sin(u * 4.1 + ondas[0]) - 0.035 * np.sin(u * 11 + ondas[1]) - self.aspero[idx] * 1.6
                boca = 0.004 + 0.016 * (0.5 + 0.5 * np.sin(u * 3 + ondas[2]))
                d = np.minimum(d, (np.abs(racha) - boca) * 1.0)
                tom = tom * np.where(racha > 0, r.uniform(0.9, 1.04), 1)
                a += r.uniform(0.7, 1.6)
        tom = tom * (1 + r.uniform(-0.09, 0.09) * dx / ax + r.uniform(-0.09, 0.09) * dz / az)
        ganha = d > self.d[idx]
        for mapa, valor in ((self.d, d), (self.tom, tom), (self.matiz, np.full(d.shape, r.uniform(-1, 1), F)), (self.funda, np.full(d.shape, float(afundou), F))):
            mapa[idx] = np.where(ganha, valor, mapa[idx])


# ---------------------------------------------------------------- ato 2, A Obra

SECA, TERRA, BARRO, MOLHADA, PO = (hexa(c) for c in ('897b67', '6a5d50', '655342', '40382f', '88817a'))
TONS_CASCALHO = [hexa(c) for c in ('9a9489', '807b74', 'aaa294', '6f6961', '8c7c68')]


def cor_da_terra(t):
    """Terra com manchas secas, úmidas e avermelhadas em várias escalas. Devolve a cor e a umidade."""
    grande, media = t.fractal(5.5, 5), t.fractal(1.7, 4)
    umida = suave(0.05, 0.62, t.fractal(4.2, 5, 0.6) + 0.12 * media)
    img = np.broadcast_to(TERRA, (t.h, t.w, 3)).astype(F).copy()
    img = mistura(img, SECA, 0.75 * suave(-0.05, 0.75, grande + 0.35 * media))
    img = mistura(img, BARRO, 0.7 * suave(0.05, 0.6, t.fractal(2.6, 4)))
    img = mistura(img, PO, 0.55 * suave(0.2, 0.7, t.fractal(1.9, 5)))
    img = mistura(img, MOLHADA, 0.8 * umida)
    img *= (1 + 0.12 * media + 0.17 * t.fractal(0.36, 3, 0.7) + 0.11 * t.ruido(0.08))[..., None]
    return img, umida


def aplica_relevo(t, img, alto, forca=1.0):
    """O fundo junta umidade e escurece, a crista seca e clareia."""
    oco = alto - t.borra(alto, 0.16)
    img *= np.clip(1 + forca * np.where(oco > 0, 0.9, 1.35) * oco, 0.45, 1.3)[..., None]


def trilhas(t, alto):
    """Sulcos de carroça: cada par de rodas serpenteia, some e volta, e cruza os outros."""
    r = t.rng
    torto = 0.05 * t.ruido(0.5) + 0.02 * t.ruido(0.14)
    esfarela = 0.55 + 0.45 * t.ruido(0.22, 0.12)
    fundo = np.zeros_like(alto)
    fase = 2 * np.pi * t.z / t.comp
    for base, forte in ((-1.0, 1.0), (0.55, 0.9), (1.35, 0.8), (-0.3, 0.75), (0.1, 0.6), (-1.5, 0.6)):
        eixo = base + sum(r.uniform(0.3, 0.6) * (3 / k) ** 0.45 * np.sin(k * fase + r.uniform(0, 6.3)) for k in (2, 3, 5, 9, 14))
        vivo = suave(-0.15, 0.55, t.linha(11) + 0.35 * t.linha(3)) * forte
        for roda in (-0.7, 0.7):
            larg = 0.115 + 0.045 * t.linha(1.7) + 0.02 * t.linha(0.4)
            prof = vivo * np.clip(0.62 + 0.5 * t.linha(2.3) + 0.25 * t.linha(0.7), 0, 1)
            d = np.abs(t.X - (eixo + roda + 0.05 * t.linha(1.1))[:, None] + torto)
            L, p = larg[:, None], prof[:, None]
            sulco = (1 - suave(0.35, 1.6, d / L)) * p
            crista = np.exp(-((d - L * 1.95) / 0.075) ** 2) * p * esfarela
            alto += 0.30 * crista * (1 - np.clip(fundo * 1.5, 0, 1)) - 0.40 * sulco
            fundo = np.maximum(fundo, sulco)
    return fundo


def pegadas(t, alto):
    r = t.rng
    for _ in range(22):
        z, x, rumo = r.uniform(0, t.comp), r.uniform(-2.8, 2.8), r.choice([0, np.pi]) + r.normal(0, 0.22)
        fundo = r.uniform(0.09, 0.22)
        for p in range(r.integers(7, 22)):
            rumo += r.normal(0, 0.05)
            z, x = z + 0.66 * np.cos(rumo), x + 0.66 * np.sin(rumo)
            if abs(x) > 3.3:
                break
            pe = 0.13 if p % 2 else -0.13
            idx, dz, dx = t.janela(z - pe * np.sin(rumo), x + pe * np.cos(rumo), 0.26)
            u, v = dz * np.cos(rumo) + dx * np.sin(rumo), dx * np.cos(rumo) - dz * np.sin(rumo)
            sola = np.hypot((u - 0.04) / 0.115, v / 0.056)
            salto = np.hypot((u + 0.115) / 0.045, v / 0.046)
            q = np.minimum(sola, salto)
            alto[idx] += fundo * r.uniform(0.6, 1) * (0.35 * np.exp(-((q - 1.45) / 0.3) ** 2) - (1 - suave(0.6, 1.35, q)))


def tabuas(t, img, alto):
    """Passarelas gastas: tábuas de comprimento, largura, tom e giro diferentes, meio enterradas."""
    r = t.rng
    tons = [hexa(c) for c in ('8f8373', '86694b', '6d573f', '9a7c5b', '7b6e5b')]
    veio, risco = t.ruido(0.035, 0.9), t.ruido(0.02, 0.45)
    cobre = t.fractal(0.8, 4)
    cantos = t.ruido(0.05)
    for z0, n, giro, meio in ((6, 8, 0.05, 0.1), (15, 3, 0.9, 1.9), (22, 4, -0.5, -1.6), (33.5, 6, -0.06, 0.5), (41, 3, 1.35, -2.0), (49, 4, 1.2, 1.7), (58, 9, 0.03, -0.2), (67, 3, -1.0, -1.7), (74, 5, 0.32, 1.2), (84, 6, -0.1, -0.5), (91, 3, 0.7, 2.0), (97, 4, 1.75, -1.6)):
        z = 0.0
        for k in range(n):
            larg, comp = r.uniform(0.2, 0.36), r.uniform(1.5, 3.3) if abs(giro) > 0.2 else r.uniform(3.2, 6.2)
            if r.random() < 0.22:
                comp *= 0.5
            a = giro + r.normal(0, 0.035 if abs(giro) < 0.2 else 0.12)
            z += larg + r.uniform(0.0, 0.06) + (r.uniform(0.15, 0.4) if r.random() < 0.14 else 0)
            sobra = max(0.0, 3.35 - comp / 2)
            cx = np.clip(meio + r.normal(0, 0.35), -sobra, sobra)
            # As tábuas se empilham na direção que cruza o comprimento delas.
            zc, xc = z0 + z * np.cos(giro), cx - z * np.sin(giro)
            idx, dz, dx = t.janela(zc, xc, abs(comp / 2 * np.sin(a)) + 0.45, abs(comp / 2 * np.cos(a)) + 0.45)
            u, v = dx * np.cos(a) + dz * np.sin(a), dz * np.cos(a) - dx * np.sin(a)
            iu = ((u + r.uniform(0, 9)) * PM).astype(int) % t.w
            iv = ((v + r.uniform(0, 90)) * PM).astype(int) % t.h
            fibra, fenda = veio[iv, iu], risco[iv, iu]
            ponta = comp / 2 - np.abs(u) + 0.05 * cantos[iv, (iu * 0 + 7)] + 0.03 * fibra
            beira = larg / 2 - np.abs(v + 0.012 * np.sin(u * 2.1 + k)) + 0.008 * cantos[idx]
            d = np.minimum(ponta, beira)
            m = suave(-0.006, 0.010, d)
            lado = r.uniform(-1, 1)
            enterra = suave(0.0, 0.5, cobre[idx] * 0.9 + lado * u / comp * 1.1 + r.uniform(-0.6, -0.05) + 0.25 * suave(0.05, 0.0, beira))
            tom = tons[r.integers(len(tons))] * r.uniform(0.76, 1.12)
            pinta = 1 + 0.15 * fibra - 0.42 * suave(0.45, 0.8, fenda) - 0.4 * suave(0.022, 0.0, d) + 0.1 * suave(0.05, 0.1, beira)
            for s in (-1, 1):
                for w in (-0.27, 0.27):
                    pinta = pinta * (1 - 0.6 * suave(0.026, 0.012, np.hypot(u - s * (comp / 2 - 0.16), v - w * larg)))
            cor = tom * np.clip(pinta, 0.3, 1.3)[..., None]
            cor = mistura(cor, img[idx], 0.30 * suave(-0.2, 0.6, cobre[idx]))
            sombra = suave(-0.06, 0.0, d) * 0.28 * (1 - enterra)
            ali = img[idx] * (1 - sombra)[..., None]
            img[idx] = mistura(ali, cor, m * (1 - enterra))


def chao_obra():
    t = Tela(41, 102.4)
    r = t.rng
    img, umida = cor_da_terra(t)
    lado = np.abs(t.X) + 0.22 * t.ruido(1.6) + 0.1 * t.ruido(0.4)
    passeio = suave(3.35, 3.85, lado)
    # relevo: torrões, trilhas e pegadas
    alto = 0.10 * t.fractal(0.7, 4) + 0.05 * t.ruido(0.13) + 0.16 * suave(0.25, 0.75, t.ruido(0.3)) * suave(-0.1, 0.5, t.fractal(3.0, 3))
    pista = np.zeros_like(alto)
    fundo = trilhas(t, pista)
    pegadas(t, pista)
    alto += pista * (1 - passeio)
    fundo *= 1 - passeio
    img = mistura(img, MOLHADA, 0.62 * fundo * (0.4 + 0.65 * umida))
    # lama empurrada para a beira da pista
    lama = np.exp(-((lado - 3.2) / 0.34) ** 2) * suave(-0.35, 0.5, t.ruido(2.4) + 0.4 * t.ruido(0.6))
    alto += 0.3 * lama * (0.6 + 0.4 * t.ruido(0.25, 0.15))
    img = mistura(img, mistura(np.broadcast_to(BARRO, img.shape), MOLHADA, 0.6 * umida), 0.6 * lama)
    # calçamento antigo: a pedra aparece onde a terra afina, uma a uma, e some coberta de pó
    p = Pedras(t)
    p.encaixa(-6.4, 64, 0.2, [(3, 2), (3, 3), (2, 3), (4, 3), (3, 2), (2, 2), (4, 2)], junta=(0.006, 0.03), canto=(0.04, 0.1), tomba=0.1, tons=0.18)
    campo = t.fractal(6.5, 3) + 0.22 * t.fractal(1.1, 3) - 0.35 * fundo - 0.2 * lama
    altura = (p.tom - 1) * 1.3 + 0.35 * suave(0.0, 0.10, p.d) - 0.35
    descoberto = suave(-0.10, 0.16, campo - 0.40 + altura)
    pedra = np.broadcast_to(hexa('857e75'), img.shape) * (p.tom * (1 + 0.09 * t.fractal(0.35, 3) - 0.22 * suave(0.05, 0.0, p.d)))[..., None]
    pedra = mistura(pedra, img, 0.1 + 0.4 * suave(-0.1, 0.6, t.fractal(0.9, 4)))
    vao = img * (0.72 + 0.12 * t.ruido(0.1))[..., None]
    img = mistura(img, mistura(vao, pedra, suave(-0.004, 0.018, p.d)), descoberto * suave(-0.03, 0.02, p.d) + 0.55 * descoberto * (1 - suave(-0.03, 0.02, p.d)))
    alto *= 1 - 0.75 * descoberto
    aplica_relevo(t, img, alto, 1.25)
    tabuas(t, img, alto)
    # passeio da obra: pó de pedra, argamassa caída e mais entulho miúdo
    img = mistura(img, PO * 0.92, passeio * 0.5 * suave(-0.2, 0.6, t.fractal(1.4, 4)))
    img = mistura(img, hexa('9a9384'), 0.42 * suave(0.5, 0.8, t.fractal(1.5, 5) + 0.12 * passeio) * suave(1.8, 3.6, lado))
    img *= (1 - 0.22 * suave(5.0, 6.0, lado) - 0.1 * np.exp(-((lado - 3.95) / 0.2) ** 2))[..., None]
    pontos = montes(t, 250, lambda x: 0.3 + 0.7 * (abs(x) > 2.5), (8, 55), (0.14, 0.7), (0.024, 0.13))
    pontos += montes(t, 60, lambda x: float(abs(x) > 3.7), (3, 14), (0.15, 0.5), (0.05, 0.19))
    pontos += [(r.uniform(0, t.comp), r.uniform(-6.4, 6.4), r.uniform(0.014, 0.034)) for _ in range(1500)]
    cascalho(t, img, pontos, TONS_CASCALHO)
    return t.reduzir(img)


def beira_obra():
    t = Tela(8, 12.8)
    img, umida = cor_da_terra(t)
    aplica_relevo(t, img, 0.12 * t.fractal(0.7, 4) + 0.05 * t.ruido(0.13), 1.2)
    img = mistura(img, PO, 0.4 * suave(-0.1, 0.6, t.fractal(1.4, 4)))
    cascalho(t, img, montes(t, 34, lambda x: 1.0, (6, 34), (0.12, 0.5), (0.014, 0.09)), TONS_CASCALHO)
    return t.reduzir(img)


# ---------------------------------------------------------------- ato 3, A Ponte

# Uma pedra só na ponte inteira. Pista em tom médio, passeio mais claro; a mureta (pedra_ponte.gd) fica mais escura.
PISTA = ('84807a', '8a8276', '7f7d78')
PASSEIO = ('cac1b1', 'cdc0ab', 'c0baae')
TERRA_PONTE = '6b6254'
MUSGO = ('46503a', '585c40')


def sujeira_ponte():
    """Máscaras da mureta, sem cor: R mancha da pedra, G musgo, B escorrido e fuligem. 12,8 x 12,8 m."""
    t = Tela(53, 12.8)
    mancha = 0.5 + 0.5 * np.clip(0.8 * t.fractal(1.4, 4) + 0.35 * t.fractal(0.25, 3), -1, 1)
    musgo = np.clip(0.5 + 0.5 * (0.8 * t.fractal(1.1, 5, 0.65) + 0.3 * t.fractal(0.2, 2)), 0, 1)
    escorre = np.clip(0.5 + 0.5 * t.fractal(0.4, 3, estica=4), 0, 1)
    return t.reduzir(np.stack([mancha, musgo, escorre], -1) * 255, 0.02)


def laje_ponte():
    t = Tela(17, 102.4)
    r = t.rng
    p = Pedras(t)
    grandes = [(4, 3), (5, 4), (3, 3), (6, 4), (4, 4), (3, 4), (5, 3), (2, 3), (4, 5), (3, 2), (2, 2), (6, 3)]
    p.encaixa(-3.5, 20, 0.35, grandes, junta=(0.008, 0.05), quebra=0.2, remendo=0.06, afunda=0.16, tons=0.15)
    for x0 in (-6.42, 3.5):                                  # passeio: pedra miúda, mais torta
        p.encaixa(x0, 13, 0.225, [(2, 2), (3, 2), (2, 3), (3, 3), (4, 3), (4, 2), (3, 4)], junta=(0.008, 0.04), canto=(0.04, 0.13), tomba=0.08, quebra=0.08, afunda=0.2, tons=0.17)
    ax = np.abs(t.X)
    passeio = suave(3.5, 3.7, ax)
    media, fina = t.fractal(0.9, 4), t.fractal(0.22, 3)
    # pedra: três matizes próximos, manchas que atravessam as lajes. O passeio tem a mesma temperatura, em tom próprio
    quente, fria = 0.75 * suave(0.05, 0.9, p.matiz + 0.4 * media), 0.75 * suave(0.05, 0.9, -p.matiz + 0.4 * media)
    img, lado = (mistura(mistura(np.broadcast_to(hexa(c[0]), (t.h, t.w, 3)).astype(F), hexa(c[1]), quente), hexa(c[2]), fria) for c in (PISTA, PASSEIO))
    img = mistura(img, lado, passeio)
    v = p.tom * (1 + 0.13 * media + 0.10 * fina) - 0.13 * p.funda
    v -= 0.16 * suave(0.35, 0.75, t.ruido(0.1)) * suave(0.0, 0.5, t.fractal(1.6, 3))      # covinhas
    # miolo polido pela passagem, com o rastro das rodas
    eixo = (0.5 * t.linha(17) + 0.2 * t.linha(5))[:, None]
    pisado = np.exp(-(((t.X - eixo) / 1.55) ** 2) ** 1.5) * np.clip(0.75 + 0.45 * t.fractal(1.3, 4), 0, 1)
    roda = sum(np.exp(-((t.X - eixo * 0.6 - s - 0.12 * t.linha(4)[:, None]) / 0.17) ** 2) for s in (-0.75, 0.75)) * suave(-0.4, 0.5, t.fractal(2.2, 3))
    v = v * (1 - 0.35 * pisado) + (1.03 * 0.35) * pisado + 0.11 * pisado + 0.07 * roda
    v += 0.07 * np.exp(-((p.d - 0.055) / 0.03) ** 2) * suave(-0.2, 0.6, media + pisado) - 0.20 * suave(0.045, 0.0, p.d)
    v = v + passeio * (0.4 * (1 - v) - 0.02)                 # no passeio, pedras de tom mais parelho
    img *= np.clip(v, 0.35, 1.35)[..., None]
    # terra nas juntas, nas lajes fundas e acumulada nas beiras
    sujo = suave(2.2, 3.5, ax + 0.3 * t.ruido(1.2) + 0.15 * t.ruido(0.35))
    terra = np.broadcast_to(hexa(TERRA_PONTE), img.shape) * (0.92 + 0.2 * t.fractal(0.3, 3) + 0.12 * media)[..., None]
    solto = suave(0.30, 0.95, t.fractal(1.5, 5) + 0.75 * suave(0.16, 0.0, p.d) + 0.35 * p.funda + 0.32 * sujo - 0.55 * pisado)
    img = mistura(img, terra, (0.5 - 0.22 * passeio) * solto)
    junta = 1 - suave(-0.006, 0.020, p.d)
    fundo = np.broadcast_to(hexa('4a453e'), img.shape) * (0.9 + 0.28 * t.fractal(0.35, 3))[..., None]
    fundo = mistura(fundo, hexa('322f2b'), 0.75 * suave(0.0, 0.5, t.fractal(0.8, 3)) * suave(-0.005, -0.03, p.d))
    img = mistura(img, fundo, junta * (1 - 0.6 * solto) * (1 - 0.3 * passeio))
    # umidade em manchas largas
    umida = suave(0.12, 0.6, t.fractal(3.6, 5, 0.6) + 0.1 * p.funda + 0.12 * sujo)
    img = mistura(img, img * hexa('dcdfe0') / 255 * 0.8, umida * (0.8 - 0.3 * pisado - 0.35 * passeio))
    # musgo: nasce na junta e se espalha em mancha
    vicio = t.fractal(2.8, 4) + 0.35 * sujo + 0.25 * umida - 0.75 * pisado
    perto = np.exp(-np.maximum(p.d, 0) / 0.09)
    musgo = suave(0.34, 0.92, vicio * 0.75 + 0.55 * perto + 0.30 * t.fractal(0.4, 4) - 0.27)
    verde = mistura(np.broadcast_to(hexa(MUSGO[0]), img.shape), hexa(MUSGO[1]), suave(-0.3, 0.6, t.fractal(0.5, 3)))
    verde = verde * (0.92 + 0.22 * t.fractal(0.16, 2))[..., None]
    img = mistura(img, verde, (0.8 - 0.35 * passeio) * musgo)
    img *= (1 - 0.12 * passeio * suave(4.7, 5.3, ax))[..., None]
    encosta = suave(4.15, 4.75, ax + 0.22 * t.fractal(0.7, 4))   # sujeira que junta ao pé da mureta
    img = mistura(img, terra * 0.85, 0.42 * encosta)
    pontos = montes(t, 70, lambda x: 0.12 + 0.88 * (abs(x) > 2.7), (4, 18), (0.08, 0.35), (0.012, 0.05))
    cascalho(t, img, pontos, [hexa(c) for c in ('7c7e7d', '6a6862', '8a857a', '5a5b5a')])
    return t.reduzir(img)


def meio_fio(semente, pedra, suja, verde, musgo='4d573c'):
    """Pedra gasta com terra e musgo. O meio-fio passa em x = 3,7: as manchas são da pedra, sem desenho de junta."""
    t = Tela(semente, 12.8)
    media = t.fractal(0.8, 4)
    img = np.broadcast_to(hexa(pedra), (t.h, t.w, 3)).astype(F) * (0.98 + 0.15 * media + 0.12 * t.fractal(0.2, 3))[..., None]
    img = mistura(img, hexa(suja), 0.75 * suave(0.0, 0.6, t.fractal(1.3, 5)))
    img = mistura(img, hexa(musgo), verde * suave(0.15, 0.6, t.fractal(1.1, 5)))
    return t.reduzir(img)


PECAS = {
    'obra': lambda: {'chao_obra': chao_obra()},
    'ponte': lambda: {'laje_ponte': laje_ponte()},
    'mureta': lambda: {'sujeira_ponte': sujeira_ponte()},
    'beira': lambda: {'beira_obra': beira_obra()},
    'meio_fio': lambda: {'meio_fio_obra': meio_fio(23, '8a847c', '6b5c4a', 0.15), 'meio_fio_ponte': meio_fio(29, '868177', '6b6456', 0.4, MUSGO[0])},
}

if __name__ == '__main__':
    for parte in sys.argv[2:] or PECAS:
        for nome, img in PECAS[parte]().items():
            Image.fromarray(np.clip(img, 0, 255).astype('uint8')).save(Path(sys.argv[1]) / (nome + '.png'))
