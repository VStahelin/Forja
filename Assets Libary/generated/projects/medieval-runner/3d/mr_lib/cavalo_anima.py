"""Ciclos do cavalo de carga, com o casco preso no chão durante o apoio (cinemática inversa).

O que faz a perna parecer de cavalo, e não de gente:
- na dianteira o joelho (carpo) dobra para a frente e a canela recolhe para trás;
- na traseira o jarrete aponta para trás e a canela recolhe para a frente. É o contrário da dianteira;
- passo em quatro tempos, lateral: traseira E, dianteira E, traseira D, dianteira D;
- galope em quatro tempos: traseira E, traseira D, dianteira E, dianteira D (a que lidera), e só então
  o voo, com as quatro patas recolhidas embaixo do corpo.

Idle 2,4 s · Walk 1,0 s · Gallop 0,52 s · Flee 0,40 s (em laço) · Spook 1,1 s (empina e desce, uma vez).
Tudo no lugar: quem move o cavalo é o jogo. Para o casco não patinar, uma passada cobre PASSADA metros."""
from math import sin, cos, pi, tau, atan2, acos, hypot, degrees, radians

PERNAS = ('FL', 'FR', 'BL', 'BR')
PASSADA = dict(Walk=1.4, Gallop=3.6, Flee=4.4)
# Pivôs da receita cavalo.py, em (y, z).
CORPO, GARUPA = (18.5, -8.0), (21.0, -3.0)
PONTA = (-3.6, 2.4)     # do boleto até a ponta do casco


def _pivos(n):
    if n[0] == 'F':
        return (18.4, 7.2), (9.0, 7.3), (3.6, 7.3)
    return (18.4, -8.4), (9.4, -10.0), (3.6, -9.7)


def _gira(v, graus):
    a = radians(graus)
    return v[0] * cos(a) - v[1] * sin(a), v[0] * sin(a) + v[1] * cos(a)


def _ang(v):
    """0 = para baixo; positivo = para trás."""
    return atan2(-v[1], -v[0])


def _quadril(n, sobe, corpo, garupa):
    q = _pivos(n)[0]
    if n[0] == 'B':
        d = _gira((q[0] - GARUPA[0], q[1] - GARUPA[1]), garupa)
        q = (GARUPA[0] + d[0], GARUPA[1] + d[1])
    d = _gira((q[0] - CORPO[0], q[1] - CORPO[1]), corpo)
    return CORPO[0] + d[0] + sobe, CORPO[1] + d[1]


def _pousa(clip, t, n, ponta, casco, sobe=0.0, corpo=0.0, garupa=0.0, firme=0.0):
    """Leva a ponta do casco a (y, z) do mundo com o casco inclinado em `casco` graus. Devolve quanto faltou alcançar.

    `firme` (0 a 1): a escápula e a coxa deslizam dentro do corpo para a perna de apoio ficar quase reta."""
    q, j, b = _pivos(n)
    h = _quadril(n, sobe, corpo, garupa)
    p = _gira(PONTA, casco)
    alvo = (ponta[0] - p[0] - h[0], ponta[1] - p[1] - h[1])
    v1, v2 = (j[0] - q[0], j[1] - q[1]), (b[0] - j[0], b[1] - j[1])
    l1, l2 = hypot(*v1), hypot(*v2)
    pai = corpo + (garupa if n[0] == 'B' else 0)
    d0 = hypot(*alvo)
    sobra = max(-1.9, min(1.9, d0 - (l1 + l2) * (0.992 if n[0] == 'F' else 0.972))) * firme
    desliza = (alvo[0] / d0 * sobra, alvo[1] / d0 * sobra)
    clip.group('Leg_' + n).key(t, position=(0, *_gira(desliza, -pai)))
    alvo = (alvo[0] - desliza[0], alvo[1] - desliza[1])
    d0 = hypot(*alvo)
    d = max(abs(l1 - l2) + 0.3, min(l1 + l2 - 0.02, d0))
    dobra = acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    linha = _ang(alvo)
    cima = linha - dobra if n[0] == 'F' else linha + dobra
    joelho = (-l1 * cos(cima), -l1 * sin(cima))
    pe = (-d * cos(linha), -d * sin(linha))
    baixo = _ang((pe[0] - joelho[0], pe[1] - joelho[1]))
    a = degrees(cima - _ang(v1))
    k = degrees(baixo - _ang(v2))
    clip.group('Leg_' + n).key(t, rotation=(a - pai, 0, 0))
    clip.group('Knee_' + n).key(t, rotation=((k - a + 180) % 360 - 180, 0, 0))
    clip.group('Hoof_' + n).key(t, rotation=((casco - k + 180) % 360 - 180, 0, 0))
    return max(0.0, d0 - d)


def _suave(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _curva(s, pontos):
    """Catmull-Rom por (s, valor), com pontos de guarda antes de 0 e depois de 1."""
    for i in range(1, len(pontos) - 2):
        (s0, a), (s1, b), (s2, c), (s3, d) = pontos[i - 1:i + 3]
        if s <= s2 or i == len(pontos) - 3:
            u, w = (s - s1) / (s2 - s1), s2 - s1
            m1, m2 = (c - a) / (s2 - s0) * w, (d - b) / (s3 - s1) * w
            return (2 * u**3 - 3 * u * u + 1) * b + (u**3 - 2 * u * u + u) * m1 + (3 * u * u - 2 * u**3) * c + (u**3 - u * u) * m2


def _casco(u, apoio, centro, curso, alto, passa, rola, dobra):
    """Ponta do casco (y, z) e inclinação. u=0 é o toque no chão; no apoio o casco recua em velocidade constante."""
    u %= 1.0
    f, a = centro + curso / 2, centro - curso / 2
    if u < apoio:
        s = u / apoio
        return (0.0, f - curso * s), rola * _suave((s - 0.6) / 0.4)
    s = (u - apoio) / (1 - apoio)
    g = 0.12
    v = curso / apoio * (1 - apoio) * g     # recuo do chão num passo de guarda: continua a velocidade do apoio
    z = _curva(s, [(-g, a + v), (0, a), (0.18, a - passa), (0.52, centro + 0.5), (0.84, f + passa), (1, f), (1 + g, f - v)])
    y = _curva(s, [(-g, 0), (0, 0), (0.2, alto * 0.62), (0.46, alto), (0.8, alto * 0.42), (1, 0), (1 + g, 0)])
    r = _curva(s, [(-g, rola * 0.7), (0, rola), (0.22, dobra), (0.5, dobra * 0.8), (0.82, -10), (1, 0), (1 + g, 0)])
    return (max(0.0, y), z), r


def _firme(v, apoio):
    if v < apoio:
        return 1.0
    return 1 - _suave((v - apoio) / 0.14) + _suave((v - 0.86) / 0.14)


def _passada(editor, nome, D, toque, apoio, dian, tras, tronco, N=32):
    clip = editor.animation(nome, duration=D, loop=True)
    curso = PASSADA[nome] * 16 * apoio
    falta = 0.0
    for i in range(N + 1):
        u = i / N
        t, p = D * u, tau * u

        def turn(g, x=0.0, y=0.0, z=0.0):
            clip.group(g).key(t, rotation=(x, y, z))

        c = tronco(u)
        clip.group('Body').key(t, position=(0, c['sobe'], 0))
        turn('Body', c['corpo'])
        turn('Croup', c['garupa'])
        turn('Neck', c['pescoco'])
        turn('Head', c['cabeca'])
        for l in 'LR':
            turn('Ear_' + l, c['orelha'] + 4 * sin(2 * p))
        turn('Tail', c['cauda'] + 7 * sin(p - 0.6), 7 * sin(p))
        turn('Tail_2', c['cauda'] * 0.45 + 11 * sin(p - 1.5), 6 * sin(p - 0.8))
        for n in PERNAS:
            ponta, casco = _casco(u - toque[n], apoio, *((dian if n[0] == 'F' else tras)[:1]), curso, *((dian if n[0] == 'F' else tras)[1:]))
            v = (u - toque[n]) % 1
            f = _pousa(clip, t, n, ponta, casco, c['sobe'], c['corpo'], c['garupa'], _firme(v, apoio))
            if v < apoio:
                falta = max(falta, f)
    print(f'{nome}: casco fica a no máximo {falta / 16 * 100:.1f} cm do chão no apoio')


def _tronco_passo(u):
    p = tau * u
    # A cabeça balança duas vezes por passada, uma para cada dianteira.
    return dict(sobe=-0.7 + 0.25 * cos(2 * p), corpo=0.8 * sin(2 * p), garupa=0.8 * cos(2 * p), pescoco=6 + 3.5 * sin(2 * p + 0.6),
                cabeca=-1 + 2.5 * sin(2 * p - 0.3), orelha=0, cauda=5)


def _tronco_galope(alto, arfa, dobra, pescoco, orelha, cauda):
    def f(u):
        # Frente erguida enquanto as traseiras empurram; garupa erguida sobre as dianteiras; ponto mais alto no voo.
        empurra = cos(tau * (u - 0.17))
        return dict(sobe=-1.7 + alto * (0.5 + 0.5 * cos(tau * (u - 0.89))) ** 1.4, corpo=-arfa * empurra,
                    garupa=-dobra * cos(tau * (u - 0.95)), pescoco=pescoco - arfa * 1.3 * cos(tau * (u - 0.27)),
                    cabeca=-pescoco * 0.5 + arfa * 1.1 * cos(tau * (u - 0.34)), orelha=orelha, cauda=cauda)
    return f


def _idle(editor):
    D, N = 2.4, 23
    clip = editor.animation('Idle', duration=D, loop=True)
    for f in range(N + 1):
        u = f / N
        t, p = D * u, tau * u

        def turn(g, x=0.0, y=0.0, z=0.0):
            clip.group(g).key(t, rotation=(x, y, z))

        turn('Neck', 5 + 3 * sin(p), 4 * sin(p + 1), 0)
        turn('Head', 3 + 3 * sin(p - 0.6), 0, 0)
        turn('Ear_L', 0, 22 * max(0, sin(2 * p)) ** 3, 0)
        turn('Ear_R', 14 * max(0, sin(p + 2)) ** 3, 0, 0)
        turn('Tail', 4, 0, 16 * sin(p))
        turn('Tail_2', 0, 0, 14 * sin(p - 0.8))
        # A traseira direita descansa na ponta do casco, com o jarrete solto.
        _pousa(clip, t, 'BR', (0.0, -5.4), 34)


def _susto(editor):
    D = 1.1
    clip = editor.animation('Spook', duration=D, loop=False)
    # (t, empina, descida do quadril, pescoço, cabeça, braço, joelho)
    q = [(0, 0, 0, 0, 0, 0, 0), (0.12, 7, -1.4, 16, 8, 6, 8), (0.34, -40, -2.4, -8, 20, -48, 96), (0.46, -48, -2.0, -14, 28, -70, 78),
         (0.58, -50, -2.0, -6, 20, -50, 104), (0.70, -46, -2.2, -12, 26, -68, 76), (0.92, -8, -1.4, 10, 4, -26, 30), (1.1, 0, 0, 4, 0, 0, 0)]
    for i, (t, e, y, pes, cab, br, jo) in enumerate(q):
        def turn(g, x=0.0, yy=0.0, z=0.0):
            clip.group(g).key(t, rotation=(x, yy, z), interpolation='linear')
        clip.group('Body').key(t, position=(0, y, 0))
        turn('Body', e)
        turn('Croup', 0.12 * e)
        turn('Neck', pes)
        turn('Head', cab, 0, 10 * (-1) ** i if 1 < i < 6 else 0)
        for l in 'LR':
            turn('Ear_' + l, -46 if 0 < i < 7 else -8)
        turn('Tail', 34 if 1 < i < 6 else 8, 12 * (-1) ** i if i else 0, 0)
        turn('Tail_2', 24 if 1 < i < 6 else 4)
        for l, troca in (('L', 0), ('R', 1)):
            j = min(len(q) - 1, i + 1) if troca and 1 < i < 5 else i      # as mãos pedalam, uma pouco depois da outra
            if i in (0, 1, 7):
                _pousa(clip, t, 'F' + l, (0.0, 9.7), 0, y, e)
            else:
                turn('Leg_F' + l, q[j][5])
                turn('Knee_F' + l, q[j][6])
                turn('Hoof_F' + l, 0.45 * q[j][6])
            # Traseiras plantadas um pouco à frente, sob o peso, com o jarrete dobrado.
            _pousa(clip, t, 'B' + l, (0.0, -7.3), 0, y, e, 0.12 * e)


def ciclos(editor, grupos, asset):
    _idle(editor)
    # toque = momento em que cada casco chega ao chão. (centro, altura, sobra além do apoio, casco no fim do apoio, casco dobrado)
    _passada(editor, 'Walk', 1.0, dict(BL=0.0, FL=0.25, BR=0.5, FR=0.75), 0.62, (8.2, 3.2, 0.9, 26, 58), (-8.2, 2.4, 0.7, 26, 40), _tronco_passo)
    galope = dict(BL=0.0, BR=0.12, FL=0.36, FR=0.50)
    _passada(editor, 'Gallop', 0.52, galope, 0.26, (8.0, 6.4, 3.4, 34, 96), (-7.4, 4.8, 3.6, 34, 62), _tronco_galope(3.0, 5.0, 7.0, 14, -18, 34))
    _passada(editor, 'Flee', 0.40, galope, 0.23, (8.0, 7.0, 4.6, 36, 104), (-7.2, 5.4, 4.8, 36, 68), _tronco_galope(3.8, 6.5, 9.0, 24, -44, 54))
    _susto(editor)
