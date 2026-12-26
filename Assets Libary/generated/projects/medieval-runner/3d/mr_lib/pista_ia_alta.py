"""Da imagem de IA em 2K (7 m x 28 m) aos mapas da pista da Ponte, na densidade em que ela saiu: nada é reduzido nem ampliado.
Acerta a cor média com a versão do gerador, fecha a emenda de cima com baixo e tira altura, relevo e rugosidade da própria pintura:
junta, trinca e musgo são escuros ou verdes e ficam fundos; a pedra é plana, com a beira arredondada.
Uso: python mr_lib/pista_ia_alta.py <imagem> <pista_cor.png do gerador> <pasta de saída>
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from chao_ponte_alta import gravar, relevo
from chao_stonepass import F, suave

Image.MAX_IMAGE_PIXELS = None
METROS = 28.0


def borra(a, s):
    fy, fx = np.fft.fftfreq(a.shape[0])[:, None], np.fft.rfftfreq(a.shape[1])[None]
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * s) ** 2 * (fy ** 2 + fx ** 2)), s=a.shape).astype(F)


a = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(F)
alvo = np.asarray(Image.open(sys.argv[2]).convert('RGB').reduce(8)).astype(F)
# pingos avermelhados soltos na pedra
vermelho = suave(8, 22, a[..., 0] - a[..., 1] - 0.5 * np.maximum(a[..., 1] - a[..., 2], 0))[..., None]
a += (a.mean(-1, keepdims=True) - a) * 0.8 * vermelho
n = 14                                                       # a emenda já quase fecha: basta casar as últimas linhas
for i in range(n):
    p = 0.5 * (1 - i / n)
    a[i], a[-1 - i] = a[i] * (1 - p) + a[-1 - i] * p, a[-1 - i] * (1 - p) + a[i] * p
ganho = alvo.mean((0, 1)) / a.mean((0, 1))
print('ganho de cor', ganho.round(3))
a *= ganho
luz = a.mean(-1)
verde = suave(4, 14, borra(a[..., 1] - 0.5 * (a[..., 0] + a[..., 2]), 1.5))
pedra = suave(66, 88, borra(luz, 0.8)) * (1 - 0.8 * verde)
fino = luz - borra(luz, 6)
alto = 0.013 * (0.45 * borra(pedra, 1.6) + 0.55 * borra(pedra, 5)) + 0.00005 * borra(fino, 0.8) + 0.003 * verde
seco = 0.97 - 0.10 * borra(pedra, 2)
pasta = Path(sys.argv[3])
pasta.mkdir(parents=True, exist_ok=True)
gravar(pasta, 'pista_ia', cor=a, relevo=relevo(alto, a.shape[0] / METROS, 1.0), rugosidade=seco * 255)
