"""Rosto animado dos personagens de blocos. No zero ele é neutro: sobrancelha reta, olho aberto, boca fechada.
Aqui só há peças e ossos; as expressões são do jogo (godot/dados/rosto/<quem>.tres e scripts/rosto_heroi.gd).

Ossos, iguais aos do Guerreiro (herois2.rosto_guerreiro): Jaw (queixo e lábio de baixo), Brow (sobrancelha), Lid (pálpebra),
Eye (pupila), Cheek (bochecha) e Mouth (canto da boca e bigode), com _L e _R. Só giram, porque o combate copia só o giro dos
clipes. O pivô fica atrás da frente do rosto: girar em X sobe e desce a peça; em Z, inclina. `Face` não mexe: guarda as
peças pequenas paradas, para a pintura dar mais pontos a elas (generate_uv.py).
Medidas em fração da cabeça, a partir do centro dela e da frente da pele.
"""
from __future__ import annotations

from mr_lib.aldeoes import Kit

QUEIXO, PIVO = 2.0, 0.8
OSSOS_UV = ('Face', 'Jaw', 'Brow_*', 'Lid_*', 'Eye_*', 'Cheek_*', 'Mouth_*')


# Rosto feminino: afina em degraus da maçã do rosto até um queixo pequeno (pedido do Vitor em 29/12/2026: o queixo em bloco
# ficava grande). Vale para todas as mulheres: sem_feicoes(..., fino=True) e Rosto.boca_fina().
# Cada degrau: (largura, topo, base, fundo, frente), em fração da cabeça.
FINO = dict(meio=(0.86, 0.05, -0.25, -0.86, -0.01), mandibula=(0.70, -0.23, -0.375, -0.74, 0.0),
            degrau=(0.52, -0.36, -0.44, -0.58, 0.006), queixo=(0.28, -0.42, -0.497, -0.40, 0.014))
# Homem sem barba: mais largo e quadrado, mas também em degraus. sem_feicoes(..., fino=MASCULINO) e Rosto.boca_lisa().
MASCULINO = dict(meio=(0.88, 0.05, -0.27, -0.86, -0.005), mandibula=(0.78, -0.25, -0.40, -0.76, 0.0),
                 degrau=(0.64, -0.37, -0.465, -0.60, 0.010), queixo=(0.40, -0.44, -0.515, -0.42, 0.022))


def degrau_do_rosto(medida, cy, hs, hz):
    """Centro e tamanho de um degrau de FINO ou MASCULINO."""
    w, topo, base, fundo, frente = medida
    return (0, cy + hs * (topo + base) / 2, hz + hs * 0.47 + hs * (fundo + frente) / 2), (hs * w, hs * (topo - base), hs * (frente - fundo))


def sem_feicoes(k, corpo, c, fino=False):
    """corpo() sem as feições fixas. O número de cada bloco tirado continua contado: a pintura e o jogo usam a numeração."""
    cabeca, original = [], k.box        # k.box, e não Kit.box: as variantes trocam cores e tiram blocos
    medidas = FINO if fino is True else fino

    def box(mat, grupo, centro, *resto):
        if grupo == 'Head' and fino:
            cabeca.append(1)
            if len(cabeca) in (3, 4):        # corpo(): pescoço, crânio, meio do rosto e mandíbula
                centro, tam = degrau_do_rosto(medidas['meio' if len(cabeca) == 3 else 'mandibula'], c['_cy'], c['cabeca'], c['_hz'])
                original(mat, grupo, centro, tam)
                return
        if grupo == 'Head' and centro[2] > 0.25 + c.get('corcunda', 0.0) + c['cabeca'] * 0.3:
            k.n += 1
        else:
            original(mat, grupo, centro, *resto)
    k.box = box
    try:
        return corpo(k, c)
    finally:
        del k.box


class Rosto:
    def __init__(self, k, head, cy, hs, hz, sobe=0.0, olho_x=0.25, olho_y=-0.055, sob_y=0.105):
        self.k, self.head, self.cy, self.hs, self.f = k, head, cy, hs, hz + hs * 0.47
        self.ex, self.ey, self.sy = olho_x, olho_y + sobe, sob_y
        self.osso = {'Jaw': k.joint('Jaw', head, (0, cy - hs * 0.45, self.f - hs * QUEIXO))}
        for nome, x, y in (('Brow', self.ex, self.ey + sob_y), ('Lid', self.ex, self.ey), ('Eye', self.ex, self.ey),
                           ('Mouth', 0.075, -0.32), ('Cheek', 0.28, self.ey - 0.095)):
            for lado, s in (('L', 1), ('R', -1)):
                self.osso[nome, s] = k.joint(nome + '_' + lado, head, (s * hs * x, cy + hs * y, self.f - hs * PIVO))
        self.osso['Face'] = k.joint('Face', head, (0, cy, self.f - hs * PIVO))

    def bloco(self, mat, x, y, w, h, fundo, frente, rot=(0, 0, 0), em='Face'):
        hs = self.hs
        self.k.box(mat, self.osso.get(em, em), (hs * x, self.cy + hs * y, self.f + hs * (fundo + frente) / 2),
                   (hs * w, hs * h, hs * (frente - fundo)), rot)

    def olhos(self, pele, sobrancelha, iris, w=0.20, h=0.12, sob=(0.21, 0.045), cilio=None):
        x, y = self.ex, self.ey
        for s in (-1, 1):
            # Branco, íris, pupila, bochecha e pálpebra em camadas bem separadas: coladas, a pupila aparece por cima da pele.
            self.bloco('pena', s * x, y, w, h, -0.04, 0.022)
            self.bloco(iris, s * (x - 0.012), y - 0.002, 0.105, h - 0.008, -0.03, 0.031, em=('Eye', s))
            self.bloco('eye', s * (x - 0.012), y - 0.002, 0.055, h * 0.58, -0.02, 0.040, em=('Eye', s))
            self.bloco(pele, s * x, y + h / 2 + (h + 0.01) / 2 - 0.007, w + 0.03, h + 0.01, -0.05, 0.070, em=('Lid', s))
            if cilio:
                self.bloco(cilio, s * (x + 0.012), y + h / 2 + 0.002, w + 0.045, 0.026, -0.03, 0.082, em=('Lid', s))
            self.bloco(sobrancelha, s * x, y + self.sy + (h - 0.12) / 2, sob[0], sob[1], -0.03, 0.095, em=('Brow', s))
            self.bloco(pele, s * (x + 0.02), y - h / 2 - 0.035, w + 0.08, 0.07, -0.06, 0.064, em=('Cheek', s))

    def nariz(self, pele, w=0.15, ponta=0.13, comprido=0.0):
        self.bloco(pele, 0, self.ey - 0.03, w * 0.72, 0.17, -0.05, 0.085, (-8, 0, 0))
        self.bloco(pele, 0, self.ey - 0.125 - comprido / 2, w, 0.085 + comprido, -0.05, ponta)

    def boca_fina(self, pele, labio, larg=0.13):
        """Boca do rosto feminino: só o lábio de baixo e um pedaço pequeno do queixo descem; o queixo fica parado atrás."""
        for parte in ('degrau', 'queixo'):
            w, topo, base, fundo, frente = FINO[parte]
            self.bloco(pele, 0, (topo + base) / 2, w, topo - base, fundo, frente)
        self.bloco('dark', 0, -0.366, larg + 0.05, 0.10, -0.06, 0.022)
        self.bloco('pena', 0, -0.334, larg, 0.03, -0.03, 0.030)
        self.bloco(pele, 0, -0.374, larg + 0.075, 0.094, -0.1, 0.036, em='Jaw')
        self.bloco(labio, 0, -0.351, larg * 0.92, 0.036, -0.03, 0.062, em='Jaw')
        self.bloco(labio, 0, -0.309, larg * 0.98, 0.022, -0.03, 0.060)
        self.bloco('dark', 0, -0.3265, larg, 0.013, -0.03, 0.058)
        for s in (-1, 1):
            self.bloco(labio, s * (larg / 2 + 0.034), -0.320, 0.092, 0.026, -0.03, 0.064, em=('Mouth', s))     # comprido para o sorriso aparecer

    def boca_lisa(self, pele, larg=0.15):
        """Boca do homem sem barba: desce só o lábio de baixo e a covinha acima do queixo; o queixo fica parado."""
        for parte in ('degrau', 'queixo'):
            w, topo, base, fundo, frente = MASCULINO[parte]
            self.bloco(pele, 0, (topo + base) / 2, w, topo - base, fundo, frente)
        self.bloco('dark', 0, -0.37, larg + 0.06, 0.106, -0.06, 0.026)
        self.bloco('pena', 0, -0.336, larg + 0.01, 0.034, -0.03, 0.034)
        self.bloco(pele, 0, -0.380, larg + 0.13, 0.106, -0.1, 0.046, em='Jaw')
        self.bloco('dark', 0, -0.322, larg, 0.02, -0.03, 0.062)
        for s in (-1, 1):
            self.bloco('dark', s * (larg / 2 + 0.028), -0.322, 0.07, 0.0202, -0.03, 0.064, em=('Mouth', s))

    def boca(self, pele, queixo=0.46, labio=None, larg=0.17, bigode=None, fundo_queixo=-0.53, dente=None):
        """Vão escuro e dentes de cima parados; o queixo sobe e tapa o vão quando a boca fecha."""
        self.bloco('dark', 0, -0.41, larg + 0.07, 0.19, -0.06, 0.022)
        self.bloco('pena', 0, -0.337, larg + 0.02, 0.036, -0.03, 0.032)
        if dente:
            self.bloco(dente, 0.05, -0.337, 0.045, 0.04, -0.03, 0.04)
        topo = -0.327
        self.bloco(pele, 0, (topo + fundo_queixo) / 2, queixo, topo - fundo_queixo, -0.2, 0.06, em='Jaw')
        if labio:
            self.bloco(labio, 0, topo - 0.030, larg * 0.92, 0.046, -0.03, 0.082, em='Jaw')
            self.bloco(labio, 0, -0.303, larg * 0.98, 0.022, -0.03, 0.079)
        self.bloco('dark', 0, -0.322, larg, 0.014 if labio else 0.022, -0.03, 0.078)
        for s in (-1, 1):
            if labio:      # canto fino e da cor do lábio: escuro e grosso, parecia bigode
                self.bloco(labio, s * (larg / 2 + 0.032), -0.316, 0.088, 0.024, -0.03, 0.08, em=('Mouth', s))
            else:
                self.bloco('dark', s * (larg / 2 + 0.03), -0.322, 0.075, 0.0222, -0.03, 0.08, em=('Mouth', s))
            if bigode:
                bigode(s)


def barba_viva(k, r, c, mat, n=3, larg=0.7, passo=0.24, bigode=0.062):
    """A barba em gomos dos aldeões, com boca: o bigode é o canto da boca e os gomos descem com o queixo."""
    for s in (-1, 1):
        r.bloco(mat, s * 0.42, -0.24, 0.14, 0.52, -0.4, 0.02, (0, 0, s * 4))

    def pelo(s):
        r.bloco(mat, s * 0.105, -0.262, 0.21, bigode, -0.03, 0.125, (0, 0, s * -7), ('Mouth', s))
        r.bloco(mat, s * 0.235, -0.285, 0.10, bigode, -0.03, 0.112, (0, 0, s * -34), ('Mouth', s))
    r.boca(c.get('pele', 'skin'), 0.40, None, 0.15, pelo)
    for i in range(n):
        w = larg * (1 - 0.2 * i)
        for d in (-1, 0, 1):
            topo, base = (-0.41, -0.44 - passo / 2 - 0.05) if i == 0 else (-0.44 - passo * (i - 0.5) + 0.05, -0.44 - passo * (i + 0.5) - 0.05)
            fundo = 0.27 - 0.03 * i
            r.bloco(mat, d * w * 0.31, (topo + base) / 2 - 0.04 * (d == 0), w * 0.36, topo - base, -fundo / 2, fundo / 2 + 0.01 * i + 0.02, (-5, 0, d * -7), 'Jaw')
    for s in (-1, 1):           # liga a costeleta ao queixo, dos lados da boca
        r.bloco(mat, s * 0.30, -0.42, 0.17, 0.20, -0.2, 0.085, (0, 0, s * 6), 'Jaw')
