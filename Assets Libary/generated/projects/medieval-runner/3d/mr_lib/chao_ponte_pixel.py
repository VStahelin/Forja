"""Chão da Ponte com o pixel das muretas: 20 por metro, a densidade das manchas de sujeira_ponte.png. É o desenho de
chao_ponte_alta.py, com as mesmas lajes, manchas e cores, mas cada pixel é decidido: ou é pedra ou é junta, nunca a média
das duas. Por isso a junta continua fina e escura e a pedra guarda o degradê.

O arquivo sai com cada pixel em um bloco de LADO x LADO pontos. O filtro suave do material só amacia a beira do bloco:
pixel nítido de perto, sem serrilhado, e mipmaps de longe. Os nomes, o UV por metro e os mapas são os da versão em alta.

  pista_*     7 m x 102,4 m        calcada_*   2 x 1,4 m x 102,4 m        meio_fio_*  1 m x 12,8 m
Uso: python mr_lib/chao_ponte_pixel.py <pasta de saída>
"""
import sys
from pathlib import Path

import numpy as np

import chao_ponte_alta as alta
import chao_stonepass as c
from chao_stonepass import F

PX, S, LADO = 20, 4, 6
COBRE = 0.33                                                 # quanto da junta precisa cair no pixel para ele ser junta


def media(a, peso=None):
    """Média de cada pixel. Com `peso`, só da parte que interessa."""
    h, w = a.shape[0] // S, a.shape[1] // S
    b = lambda v: v.reshape(h, S, w, S, *v.shape[2:]).mean((1, 3))
    if peso is None:
        return b(a)
    p = b(peso)
    m = b(a * (peso[..., None] if a.ndim == 3 else peso)) / np.maximum(p, 1e-4)[(...,) + (None,) * (a.ndim - 2)]
    return np.where((p > 0.02)[(...,) + (None,) * (a.ndim - 2)], m, b(a))


def pontos(img, alto, seco, d=None):
    if d is None:
        cor = liso = media(img)
        junta = None
    else:
        e_junta = (d < 0.004).astype(F)
        junta = media(e_junta) > COBRE
        pedra, fundo = media(img, 1 - e_junta), media(img, e_junta)
        cor = np.where(junta[..., None], fundo * 0.86, pedra)
        # Um tom a mais na beira de cima de cada laje e um a menos na de baixo: a pedra ganha volume com pixel grande.
        cima, baixo = np.roll(junta, 1, 0) & ~junta, np.roll(junta, -1, 0) & ~junta
        cor *= (1 + 0.09 * cima - 0.10 * baixo)[..., None]
        liso = np.where(junta[..., None], pedra, cor)        # a junta ao lado não conta no contraste da pedra
    # Contraste fino de volta: a média do pixel apaga metade dele.
    viz = sum(np.roll(liso, k, e) for e in (0, 1) for k in (-1, 1)) / 4
    sobe = 0.35 if junta is None else 0.35 * ~junta
    cor = cor + (cor - viz) * (sobe if junta is None else sobe[..., None])
    n = alta.relevo(media(alto), PX, 1.0)
    return cor, n, media(seco)


def gravar(pasta, nome, cor, relevo, rugosidade):
    cheio = lambda a, k: np.repeat(np.repeat(a, k, 0), k, 1)
    # A alta.gravar corta a rugosidade pela metade.
    alta.gravar(pasta, nome, cor=cheio(cor, LADO), relevo=cheio(relevo, LADO), rugosidade=cheio(rugosidade, LADO))


if __name__ == '__main__':
    pasta = Path(sys.argv[1])
    pasta.mkdir(parents=True, exist_ok=True)
    c.PM = PX * S
    guardadas = []

    class Pedras(c.Pedras):
        def __init__(self, t):
            super().__init__(t)
            guardadas.append(self)

    original, c.Pedras = c.Pedras, Pedras
    t, img, alto, seco = alta.ponte()
    c.Pedras = original
    cor, n, seco = pontos(img, alto, seco, guardadas[0].d)
    col = lambda x: round((x + 6.4) * PX)
    corte = lambda a: a[:, col(-3.5):col(3.5)]
    gravar(pasta, 'pista', corte(cor), corte(n), corte(seco))
    lados = lambda a: np.concatenate([a[:, col(-5.3):col(-3.9)], a[:, col(3.9):col(5.3)]], 1)
    gravar(pasta, 'calcada', lados(cor), lados(n), lados(seco))
    t, img, alto, seco = alta.meio_fio()
    gravar(pasta, 'meio_fio', *(a[:, col(3.5):col(4.5)] for a in pontos(img, alto, seco)))
