"""Corta a folha da poça de veneno feita no Nano Banana (assets/ia/runfx/veneno_folha.png, 4 x 4 sobre magenta)
em duas fitas de 8 quadros com transparência: vapor e bolha. Uso: python cortar_veneno.py [pasta do jogo]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

A = Path(__file__).resolve().parent.parent / 'assets'
im = np.asarray(Image.open(A / 'ia/runfx/veneno_folha.png').convert('RGB')).astype(float)
L = im.shape[0] // 4
fundo = np.median(im[:12].reshape(-1, 3), 0)
# Quanto do magenta sobra em cada ponto: o verde nunca tem vermelho e azul altos juntos.
sobra = np.clip((np.minimum(im[..., 0], im[..., 2]) - im[..., 1]) / (min(fundo[0], fundo[2]) - fundo[1]), 0, 1)
alfa = np.clip((1 - sobra - 0.08) / 0.84, 0, 1)
cor = np.clip((im - fundo * (1 - alfa[..., None])) / np.maximum(alfa[..., None], 0.05), 0, 255)
cor[..., 2] = np.minimum(cor[..., 2], cor[..., 1] * 0.75)
cor[..., 0] = np.minimum(cor[..., 0], cor[..., 1] * 0.98)
rgba = np.dstack([cor, alfa * 255]).astype('uint8')
for nome, linha in (('FX_Veneno_Vapor', 0), ('FX_Veneno_Bolha', 2)):
    fita = Image.new('RGBA', (L * 8, L))
    for i in range(8):
        y, x = (linha + i // 4) * L, (i % 4) * L
        q = Image.fromarray(rgba[y:y + L, x:x + L])
        m = np.asarray(q)[..., 3] > 100
        ys = np.where(m.any(1))[0]
        # Mesmo chão em todos os quadros: o pé fica 12 px acima da base. O vapor desfeito guarda a altura dele.
        dy = 0 if linha == 0 and i > 5 else (L - 12) - int(ys[-1])
        if linha == 0 and i > 5: dy = ultimo
        ultimo = dy
        fita.paste(q, (i * L, dy))
    fita.save(A / f'runfx/{nome}.png')
    if len(sys.argv) > 1: fita.save(Path(sys.argv[1]) / f'godot/assets/vfx/run/{nome[3:].lower()}.png')
    print(nome, fita.size)
