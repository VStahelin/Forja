"""Chão da Ponte em alta resolução, em uso no ato 3 desde 26/12/2026. Mesmas pedras, manchas e cores de laje_ponte(), em
chao_stonepass.py, repintadas na densidade final: nada é ampliado. O desenho nasce em metros, então a semente dá a mesma
estrada em qualquer densidade. O detalhe novo (beira gasta, poros, terra na junta) usa outro sorteio.

Saída, para malha com UV próprio (V = z / comprimento):
  pista_*     7 m x 102,4 m, U de borda a borda
  calcada_*   as duas calçadas lado a lado: esquerda em U 0 a 0,5, direita em 0,5 a 1; cada uma com BORDA m de x = 3,9 em diante
  meio_fio_*  0,875 m x 12,8 m, pedra gasta sem junta
  *_cor, *_relevo (normal, Y para cima) e *_rugosidade
Uso: python mr_lib/chao_ponte_alta.py <pasta de saída> [pontos por metro, padrão 1024/7]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import chao_stonepass as c
from chao_stonepass import F, hexa, mistura, suave

COMP = 102.4
CALCADA = 1.3                                                # da guia (3,9 m) até a mureta


class Tela(c.Tela):
    """A mesma tela, com um segundo sorteio para o detalhe fino, que não mexe na sequência do desenho."""

    def __init__(self, semente, comp, larg=12.8):
        super().__init__(semente, comp, larg)
        self.fino = np.random.default_rng(semente + 1000)

    def detalhe(self, tamanho, oitavas=1, queda=0.55):
        guarda, self.rng = self.rng, self.fino
        v = self.fractal(tamanho, oitavas, queda) if oitavas > 1 else self.ruido(tamanho)
        self.rng = guarda
        return v

    def torce(self, a, quanto=0.05):
        """Desloca o desenho por um ruído suave: tira a cara quadrada das manchas pequenas."""
        dz, dx = (np.round((self.detalhe(0.16) * 0.7 + self.detalhe(0.07) * 0.3) * quanto * c.PM).astype(np.int32) for _ in 'zx')
        return a[(np.arange(self.h)[:, None] + dz) % self.h, (np.arange(self.w)[None] + dx) % self.w]


def relevo(alto, pm, forca):
    """Normal em RGB a partir da altura em metros. Y para cima, como o Godot espera."""
    dx = (np.roll(alto, -1, 1) - np.roll(alto, 1, 1)) * pm / 2 * forca
    dx[:, 0], dx[:, -1] = dx[:, 1], dx[:, -2]
    dz = (np.roll(alto, -1, 0) - np.roll(alto, 1, 0)) * pm / 2 * forca
    n = np.stack([-dx, dz, np.ones_like(dx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 127.5 + 127.5


def ponte():
    t = Tela(17, COMP)
    r = t.rng
    p = c.Pedras(t)
    p.aspero = p.aspero + 0.0045 * t.detalhe(0.05) + 0.0025 * t.detalhe(0.02)
    grandes = [(4, 3), (5, 4), (3, 3), (6, 4), (4, 4), (3, 4), (5, 3), (2, 3), (4, 5), (3, 2), (2, 2), (6, 3)]
    p.encaixa(-3.5, 20, 0.35, grandes, junta=(0.008, 0.05), quebra=0.2, remendo=0.06, afunda=0.16, tons=0.15)
    for x0 in (-6.42, 3.5):
        p.encaixa(x0, 13, 0.225, [(2, 2), (3, 2), (2, 3), (3, 3), (4, 3), (4, 2), (3, 4)], junta=(0.008, 0.04), canto=(0.04, 0.13), tomba=0.08, quebra=0.08, afunda=0.2, tons=0.17)
    ax = np.abs(t.X)
    passeio = suave(3.5, 3.7, ax)
    media, fina = t.fractal(0.9, 4), t.fractal(0.22, 3)
    quente, fria = 0.75 * suave(0.05, 0.9, p.matiz + 0.4 * media), 0.75 * suave(0.05, 0.9, -p.matiz + 0.4 * media)
    img, lado = (mistura(mistura(np.broadcast_to(hexa(k[0]), (t.h, t.w, 3)).astype(F), hexa(k[1]), quente), hexa(k[2]), fria) for k in (c.PISTA, c.PASSEIO))
    img = mistura(img, lado, passeio)
    del lado
    v = p.tom * (1 + 0.13 * media + 0.10 * fina) - 0.13 * p.funda
    covas = suave(0.35, 0.75, t.ruido(0.1)) * suave(0.0, 0.5, t.fractal(1.6, 3))
    covas = t.torce(covas, 0.07)
    v -= 0.12 * covas
    eixo = (0.5 * t.linha(17) + 0.2 * t.linha(5))[:, None]
    pisado = np.exp(-(((t.X - eixo) / 1.55) ** 2) ** 1.5) * np.clip(0.75 + 0.45 * t.fractal(1.3, 4), 0, 1)
    roda = sum(np.exp(-((t.X - eixo * 0.6 - s - 0.12 * t.linha(4)[:, None]) / 0.17) ** 2) for s in (-0.75, 0.75)) * suave(-0.4, 0.5, t.fractal(2.2, 3))
    v = v * (1 - 0.35 * pisado) + (1.03 * 0.35) * pisado + 0.11 * pisado + 0.07 * roda
    v += 0.07 * np.exp(-((p.d - 0.055) / 0.03) ** 2) * suave(-0.2, 0.6, media + pisado) - 0.20 * suave(0.022, 0.0, p.d)
    v = v + passeio * (0.4 * (1 - v) - 0.02)
    # ---- detalhe fino, pintado nesta densidade
    planos = t.detalhe(0.26, 3)                                              # pinceladas largas, de beira definida
    chapa = suave(-0.10, 0.06, planos) - 0.5
    grao = t.detalhe(0.045, 3, 0.7)
    poros = t.torce(suave(0.5, 0.95, t.detalhe(0.036)), 0.02) * suave(0.0, 0.6, t.detalhe(0.5, 2))
    beira = np.exp(-((p.d - 0.017) / 0.009) ** 2) * suave(-0.35, 0.45, t.detalhe(0.16, 2))
    v += 0.085 * chapa + 0.06 * grao - 0.13 * poros + 0.15 * beira
    img *= np.clip(v, 0.35, 1.35)[..., None]
    # ---- terra, umidade e musgo, como na textura atual
    sujo = suave(2.2, 3.5, ax + 0.3 * t.ruido(1.2) + 0.15 * t.ruido(0.35))
    terra = np.broadcast_to(hexa(c.TERRA_PONTE), img.shape) * (0.92 + 0.2 * t.fractal(0.3, 3) + 0.12 * media + 0.10 * grao)[..., None]
    solto = suave(0.30, 0.95, t.fractal(1.5, 5) + 0.75 * suave(0.075, 0.0, p.d) + 0.35 * p.funda + 0.32 * sujo - 0.55 * pisado + 0.30 * grao)
    img = mistura(img, terra, (0.5 - 0.22 * passeio) * solto)
    junta = 1 - suave(-0.003, 0.006, p.d)
    fundo = np.broadcast_to(hexa('4a453e'), img.shape) * (0.9 + 0.28 * t.fractal(0.35, 3) + 0.16 * grao)[..., None]
    fundo = mistura(fundo, hexa('322f2b'), 0.75 * suave(0.0, 0.5, t.fractal(0.8, 3)) * suave(-0.005, -0.03, p.d))
    img = mistura(img, fundo, junta * (1 - 0.6 * solto) * (1 - 0.3 * passeio))
    umida = suave(0.12, 0.6, t.fractal(3.6, 5, 0.6) + 0.1 * p.funda + 0.12 * sujo)
    img = mistura(img, img * hexa('dcdfe0') / 255 * 0.8, umida * (0.8 - 0.3 * pisado - 0.35 * passeio))
    vicio = t.fractal(2.8, 4) + 0.35 * sujo + 0.25 * umida - 0.75 * pisado
    perto = np.exp(-np.maximum(p.d, 0) / 0.055)
    tufo = t.detalhe(0.05, 3, 0.7)
    musgo = suave(0.34, 0.92, vicio * 0.75 + 0.55 * perto + 0.30 * t.fractal(0.4, 4) - 0.27 + 0.26 * tufo)
    verde = mistura(np.broadcast_to(hexa(c.MUSGO[0]), img.shape), hexa(c.MUSGO[1]), suave(-0.3, 0.6, t.fractal(0.5, 3)))
    verde = verde * (0.92 + 0.22 * t.fractal(0.16, 2) + 0.16 * tufo)[..., None]
    img = mistura(img, verde, (0.8 - 0.35 * passeio) * musgo)
    img *= (1 - 0.12 * passeio * suave(4.7, 5.3, ax))[..., None]
    encosta = suave(4.15, 4.75, ax + 0.22 * t.fractal(0.7, 4))
    img = mistura(img, terra * 0.85, 0.42 * encosta)
    pontos = c.montes(t, 70, lambda x: 0.12 + 0.88 * (abs(x) > 2.7), (4, 18), (0.08, 0.35), (0.012, 0.05))
    c.cascalho(t, img, pontos, [hexa(k) for k in ('7c7e7d', '6a6862', '8a857a', '5a5b5a')])
    # ---- altura em metros: topo plano, beira arredondada, junta com terra
    alto = 0.016 * suave(-0.012, 0.035, p.d) - 0.006 * p.funda + 0.0022 * fina + 0.0010 * chapa + 0.0007 * grao
    alto += 0.05 * (p.tom - 1) * suave(0.0, 0.04, p.d)
    alto -= 0.0014 * poros + 0.0020 * covas
    alto += (0.0035 * musgo + 0.002 * solto) * (1 + 0.5 * tufo)
    seco = 0.90 - 0.10 * pisado * suave(0.0, 0.05, p.d) - 0.05 * umida + 0.03 * chapa + 0.10 * np.maximum(junta, np.maximum(musgo, 0.7 * solto))
    return t, img, alto, np.clip(seco, 0.7, 1) * 255


def meio_fio():
    """meio_fio_ponte de chao_stonepass.py, com o mesmo sorteio."""
    t = Tela(29, 12.8)
    media = t.fractal(0.8, 4)
    fina = t.fractal(0.2, 3)
    grao, chapa = t.detalhe(0.045, 3, 0.7), suave(-0.1, 0.06, t.detalhe(0.22, 3)) - 0.5
    poros = suave(0.5, 0.85, t.detalhe(0.032)) * suave(-0.1, 0.5, t.detalhe(0.5, 2))
    img = np.broadcast_to(hexa('868177'), (t.h, t.w, 3)).astype(F) * (0.98 + 0.15 * media + 0.12 * fina + 0.07 * chapa + 0.05 * grao - 0.13 * poros)[..., None]
    img = mistura(img, hexa('6b6456'), 0.75 * suave(0.0, 0.6, t.fractal(1.3, 5) + 0.10 * grao))
    musgo = suave(0.15, 0.6, t.fractal(1.1, 5) + 0.10 * grao)
    img = mistura(img, hexa(c.MUSGO[0]), 0.4 * musgo)
    alto = 0.003 * fina + 0.0012 * chapa + 0.0007 * grao - 0.0018 * poros + 0.002 * musgo
    return t, img, alto, np.clip(0.9 + 0.08 * musgo + 0.03 * chapa, 0, 1) * 255


def gravar(pasta, nome, **mapas):
    for tipo, a in mapas.items():
        if tipo == 'rugosidade':                             # muda devagar: metade do tamanho basta
            a = a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2).mean((1, 3))
        Image.fromarray(np.clip(a, 0, 255).round().astype('uint8')).save(pasta / f'{nome}_{tipo}.png')
        print(nome, tipo, a.shape[1], 'x', a.shape[0])


if __name__ == '__main__':
    pasta = Path(sys.argv[1])
    pasta.mkdir(parents=True, exist_ok=True)
    pm = float(sys.argv[2]) if len(sys.argv) > 2 else 1024 / 7
    c.PM = round(COMP * pm / 4) * 4 / COMP                   # comprimento múltiplo de 4, para a compressão de vídeo
    larg = round(7 * c.PM / 4) * 4
    borda = -(-round(CALCADA * c.PM) // 4) * 4

    t, img, alto, seco = ponte()
    cols = lambda x0, n: slice(round((x0 + 6.4) * c.PM), round((x0 + 6.4) * c.PM) + n)
    n = relevo(alto, c.PM, 1.0)
    pista = cols(-3.5, larg)
    gravar(pasta, 'pista', cor=img[:, pista], relevo=n[:, pista], rugosidade=seco[:, pista], altura=(alto[:, pista] + 0.02) * 5000)
    e, d = slice(cols(-3.9, 0).start - borda, cols(-3.9, 0).start), cols(3.9, borda)
    junta = lambda a: np.concatenate([a[:, e], a[:, d]], 1)
    gravar(pasta, 'calcada', cor=junta(img), relevo=junta(n), rugosidade=junta(seco))
    print('calcada: cada lado cobre', borda / c.PM, 'm')
    t, img, alto, seco = meio_fio()
    n = relevo(alto, c.PM, 1.0)
    guia = slice(round(9.9 * c.PM), round(9.9 * c.PM) + 128)
    linhas = t.h // 4 * 4
    gravar(pasta, 'meio_fio', cor=img[:linhas, guia], relevo=n[:linhas, guia], rugosidade=seco[:linhas, guia])
    print('pontos por metro', c.PM)
