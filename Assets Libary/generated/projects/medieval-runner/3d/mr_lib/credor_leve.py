"""O Credor leve (27/12/2026): o char_credor_dragao_01 com um décimo dos triângulos, para as cutscenes.

Roda o gerador do 01 (mr_lib/credor3.py) gravando cada bloco e, no mesmo passo, monta um casco simples nas mesmas juntas:
corpo em prismas de oito lados, chifres, dentes, garras e crista em peças que afinam, membrana em folha única e só os blocos
que mudam a silhueta. Face coberta não entra. Escamas, placas e emendas vão para a textura: de cada ponto do casco sai um raio
que lê o bloco do 01 que está ali, com a mesma pintura dele e sombra de contato.
"""
from __future__ import annotations

import linecache
import sys

import numpy as np

from lib import MeshDraft, ModelBuilder
from mr_lib import aldeoes, credor3 as c

V = c.V
FACES = ((0, 4, 6, 2), (1, 3, 7, 5), (0, 1, 5, 4), (2, 6, 7, 3), (0, 2, 3, 1), (4, 5, 7, 6))      # -x +x -y +y -z +z; vértice i = bits x, y, z


class Peca:
    """Sólido do casco: vértices no espaço do modelo, faces para fora e as marcas de quais blocos do 01 ele pode ler."""
    def __init__(s, mat, g, vs, fs, marca, alto, folha=False, partes=None):
        s.mat, s.g, s.vs, s.fs, s.marca, s.alto, s.folha = mat, g, np.array(vs, float), [tuple(f) for f in fs], marca, alto, folha
        if not folha:
            m = s.vs.mean(0)
            for i, f in enumerate(s.fs):
                n, o = s.plano(f)
                if n @ (o - (s.vs[partes[i]].mean(0) if partes else m)) < 0: s.fs[i] = f[::-1]
        s.convexos = [[k for k in range(len(s.fs))]] if not partes else None; s.partes = partes
    def plano(s, f):
        p = s.vs[list(f)]; n = np.cross(p[2] - p[0], p[(3 if len(f) > 3 else 1)] - p[1]) if len(f) > 3 else np.cross(p[1] - p[0], p[2] - p[0]); return n / max(1e-9, np.linalg.norm(n)), p.mean(0)


class Gravador:
    """Faz as vezes do Kit para o gerador do 01."""
    def __init__(s, nome): s.n = 0; s.b = s; s.juntas = []; s.fonte = []; s.leve = []; s.marca = 0; s.pilha = []; s.chifre = {}; s.dedo = {}; s.laje = {}
    def joint(s, nome, pai, piv, rot=(0, 0, 0)): s.juntas.append((nome, pai, tuple(float(x) for x in piv))); return nome
    def box(s, mat, g, p, t, r=(0, 0, 0)):
        s.n += 1; R = c.rot(*r); h = np.array(t, float) / 2; f = sys._getframe(2); linha = linecache.getline(f.f_code.co_filename, f.f_lineno); tipo, id_ = s.pilha[-1] if s.pilha else ('bloco', 0)
        if not s.pilha:
            if f.f_code.co_name == 'cabeca' and mat in ('chifre', 'chifree'): lado = 1 if p[0] > 0 else -1; tipo, id_ = 'chifre', 900000 + lado; s.chifre.setdefault((lado, g), []).append((V(*p), R, h))
            elif f.f_code.co_name == 'asa' and 'j' in f.f_locals and 'fp' not in f.f_locals and ("(t, t * 1.1, l * 1.1)" in linha or 't * .55' in linha):
                i = f.f_locals['i']; id_ = 910000 + 10 * f.f_locals['s'] + i; tipo = 'dedo'
                if '(t, t * 1.1, l * 1.1)' in linha: s.dedo.setdefault((id_, g), []).append((f.f_locals['a'], f.f_locals['b'], f.f_locals['t'], f.f_locals['s']))
            elif f.f_code.co_name == 'divida' and 'N' in f.f_locals and "'ferrugem' if i % 3" in linha or ('u * 1.7 * (1 - f)' in linha): i = f.f_locals['i']; tipo, id_ = 'elo', 920000 + i; s.dedo.setdefault((id_, g), f.f_locals['e'])
            elif f.f_code.co_name == 'panos': tipo, id_ = 'nervura', 0
        s.fonte.append(dict(mat=mat, num=s.n, g=g, c=V(*p), R=R, h=h, tipo=tipo, id=id_, nome=f.f_code.co_name))
    def add_mesh(s, nome, g, d, origin=None, **k):
        vs = [V(*d.vertices[f'a{i}']) / 2 + V(*d.vertices[f'b{i}']) / 2 + V(*origin) for i in range(4)]; s.leve.append(Peca(nome.split('_')[0], g, vs, [(0, 1, 2), (0, 2, 3)], ('laje', s.n), 2.2, folha=True))


K = None


def tubo(e_vs, mat, g, marca, alto, fecha=True):
    """Anéis de quatro vértices ligados, com tampa na ponta."""
    aneis = [e_vs[0]]
    for q in e_vs[1:]:          # sem torção: cada anel começa no canto mais perto do anterior
        op = [w[j:] + w[:j] for w in (list(q), list(q)[::-1]) for j in range(4)]; z = np.mean(q, 0) - np.mean(aneis[-1], 0); aneis.append(min(op, key=lambda w: sum(np.linalg.norm(x - y - z) for x, y in zip(w, aneis[-1]))))
    e_vs = aneis; n = len(e_vs); vs = [v for a in e_vs for v in a]; fs, partes = [], []
    for i in range(n - 1):
        for j in range(4): fs.append((4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j)); partes.append(list(range(4 * i, 4 * i + 8)))
    if fecha: fs.append(tuple(range(4 * n - 4, 4 * n))); partes.append(list(range(4 * n - 8, 4 * n)))
    K.leve.append(Peca(mat, g, vs, fs, marca, alto, partes=partes))


def anel(a, w, h, z=0.0, x=0.0, y=0.0): return [V(*a.ponto((x + sx * w / 2, y + sy * h / 2, z))) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def dentro_de(tipo, f):
    def g(*a, **k):
        K.marca += 1; K.pilha.append((tipo, K.marca))
        try: return f(*a, **k)
        finally: K.pilha.pop()
    return g


def _espinho(o):
    def f(e, mat, p, base, L, r=(0, 0, 0), curva=0, n=4, ponta=.22, fino=.8):
        if K.pilha: return o(e, mat, p, base, L, r, curva, n, ponta, fino)
        dentro_de('espinho', o)(e, mat, p, base, L, r, curva, n, ponta, fino); m = ('espinho', K.marca); a = e.em(p, c.rot(*r)); l = L / n; qs = [(a, base)]
        for i in range(n): a = a.em((0, 0, l), c.rot(curva, 0, 0)); qs.append((a, base * (1 - (1 - ponta) * min(i + .8, n - 1) / (n - .6))))
        fica = [0, n] if L < 5.6 and mat != 'garra' else ([0, (n + 1) // 2, n] if n < 5 else [0, 2, 4, n]); tubo([anel(qs[i][0], qs[i][1] * (1.06 if i < n else .8), qs[i][1] * fino * (1.06 if i < n else .8), z=(-.4 if i == 0 else .25 * (i == n))) for i in fica], mat if isinstance(mat, str) else mat[0], e.g, m, 1.2)
    return f


def _gomo(o):
    def f(e, r, W, H, L, ventre=True, sw=5.0, sl=5.5, esp=1.5, nucleo='couro'):
        dentro_de('gomo', o)(e, r, W, H, L, ventre, sw, sl, esp, nucleo); m = ('gomo', K.marca); vs = []
        for z, k in ((L / 2, .55), (-L / 2, 1.05)):
            q = esp * k; w, h = W / 2 + q, H / 2 + q; a, b = W * .29 + q * .4, H * .29 + q * .4
            vs += [V(*e.ponto((x, y, z))) for x, y in ((a, h), (w, b), (w, -b), (a, -h), (-a, -h), (-w, -b), (-w, b), (-a, h))]
        fs = [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)]
        for t in (0, 8): fs += [(t, t + 1, t + 2, t + 3), (t, t + 3, t + 4, t + 7), (t + 4, t + 5, t + 6, t + 7)]
        K.leve.append(Peca('esca', e.g, vs, fs, m, 3.6))
        if ventre: caixa(e, 'barriga', (0, -H * .5 - .5, 0), (W * .66, 2.6, L * 1.02), m, 1.6)
    return f


def _crista(o):
    def f(e, r, L, alt, n):
        for i in range(n):
            z = L / 2 - (i + .5) * L / n; a = alt * (1 - .1 * (i % 2)); q = e.em((0, 0, z), c.rot(-28)); K.marca += 1; m = ('crista', K.marca); K.pilha.append(m)
            q.box('escd', (0, .6, 0), (4.4, 2.6, L / n * .86)); q.box('chifree', (0, a * .34, 0), (2.7, a * .6, L / n * .66)); q.box('chifree', (0, a * .68, -.7), (1.9, a * .4, L / n * .44)); q.box('chifre', (0, a * .94, -1.3), (1.2, a * .3, L / n * .24)); K.pilha.pop()
            y = q.em((0, 0, 0), c.rot(-90)); D = L / n; tubo([anel(y, 4.2, D * .84, -.7), anel(y, 2.7, D * .66, a * .5, y=.0), anel(y, 1.3, D * .26, a * 1.08, y=-1.2 if y.R[1, 1] >= 0 else 1.2)] if False else [[V(*q.ponto((sx * w / 2, yy, zz + sz * d / 2))) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, d, yy, zz in ((4.2, D * .84, -.7, 0), (2.8, D * .68, a * .5, -.2), (1.4, D * .28, a * 1.08, -1.2))], 'chifree', e.g, m, 1.6)
    return f


def caixa(e, mat, p, t, marca, alto):
    vs = [V(*e.ponto(V(*p) + V(*[(t[k] / 2 if i & (1 << k) else -t[k] / 2) for k in range(3)]))) for i in range(8)]; K.leve.append(Peca(mat, e.g, vs, FACES, marca, alto))


FICA_SEMPRE = ('irisf', 'irise', 'brasa', 'pupila', 'palpa')


def escolhe(b):
    """Bloco solto do 01 que continua modelado. O resto vira pintura."""
    t = sorted(2 * b['h']); perto = b['g'] in ('Cabeca', 'Mandibula') or b['g'][:4] == 'Palp'
    if b['g'][:4] == 'Palp': return b['mat'] in ('palpa',) or t[2] > 6
    if b['mat'] in FICA_SEMPRE: return True
    if b['mat'] in ('gengiva', 'cicatriz', 'cobre', 'dark') or (b['mat'] == 'membranae' and b['nome'] == 'asa'): return b['mat'] == 'gengiva' and t[2] > 15
    if b['g'][:4] == 'Selo': return b['mat'] in ('ouro', 'perg') and t[2] > 5 or b['mat'] == 'lacre' and True
    if perto: return t[1] >= 2.9 and t[0] * t[1] * t[2] > 11
    return t[1] >= 3.2 and t[0] * t[1] * t[2] > 30


def grava():
    """Roda o gerador do 01 e devolve o gravador com as peças leves prontas."""
    global K
    antes = {n: getattr(c, n) for n in ('Kit', 'espinho', 'gomo', 'crista', 'fileiras')}; K = Gravador('')
    c.espinho, c.gomo, c.crista = _espinho(c.espinho), _gomo(c.gomo), _crista(c.crista); fl = c.fileiras
    c.fileiras = lambda *a, **k: fl(*a, **k) if K.pilha else dentro_escama(fl, *a, **k)
    def dentro_escama(f, *a, **k): K.pilha.append(('escama', 0)); f(*a, **k); K.pilha.pop()
    c.Kit = lambda nome: K
    try: c.build('')
    finally:
        for n, v in antes.items(): setattr(c, n, v)
    for b in K.fonte:
        if b['tipo'] == 'bloco' and escolhe(b): b['ficou'] = True; K.leve.append(Peca(b['mat'], b['g'], [b['c'] + b['R'] @ (b['h'] * V(*[(1 if i & (1 << k) else -1) for k in range(3)])) for i in range(8)], FACES, ('bloco', 0), 1.3)); K.leve[-1].num = b['num']
        elif b['tipo'] == 'bloco': b['tipo'] = 'escama'
    for (lado, g), bs in K.chifre.items():          # chifre grande: um tubo pelos nove segmentos
        bs = [b for i, b in enumerate(bs) if i % 3 == 0]; vs = []
        for i in (0, 2, 4, 6, 8):
            p, R, h = bs[i]; z = -h[2] if i < 8 else h[2]; vs.append([p + R @ V(sx * h[0] * 1.06, sy * h[1] * 1.06, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        tubo(vs, 'chifree', g, ('chifre', 900000 + lado), 1.4)
    for (id_, g), v in K.dedo.items():
        if id_ >= 920000:
            f = (id_ - 920000) % 2; caixa(v, 'iron', (0, 0, 0), (4.5, 1.35, 6.7) if f else (1.35, 4.5, 6.7), ('elo', id_), .9); continue
        vs, v = [], v[::2]          # dois blocos por segmento, um registro só
        for i in (0, 2, 4, 5, 6):
            a, b, t, s = v[i]; e, l = c.entre(K, g, a, b, s); vs.append(anel(e, t * 1.12, t * 1.22, -l / 2))
        a, b, t, s = v[6]; e, l = c.entre(K, g, a, b, s); vs.append(anel(e, t, t * 1.1, l / 2)); tubo([vs[0], vs[1], vs[2], vs[3], vs[5]], 'esca', g, ('dedo', id_), 1.2)
    limpa(K); return K


def planos(p):
    """Pedaços convexos da peça, cada um como lista de planos (normal, ponto)."""
    if p.folha: return []
    if p.partes is None: return [[p.plano(f) for f in p.fs]]
    out = []
    for i in sorted({min(q) for q in p.partes}):
        fs = [f for f, q in zip(p.fs, p.partes) if min(q) == i]; pl = [p.plano(f) for f in fs]; m = p.vs[i:i + 8].mean(0)
        for t in (range(i, i + 4), range(i + 4, i + 8)):
            n, o = p.plano(tuple(t)); pl.append((n if n @ (o - m) > 0 else -n, o))
        out.append(pl)
    return out


def limpa(k):
    """Tira as faces cobertas: as que ficam inteiras dentro de outra peça da mesma junta, ou bem fundo numa junta vizinha."""
    solidos = []
    for i, p in enumerate(k.leve):
        for pl in planos(p): solidos.append((i, p.g, np.array([n for n, _ in pl]), np.array([n @ o for n, o in pl]), p.vs.min(0), p.vs.max(0)))
    us = [(a, b) for a in np.linspace(.03, .97, 6) for b in np.linspace(.03, .97, 6)]; k.antes = sum(len(p.fs) for p in k.leve); k.tris = 0
    for i, p in enumerate(k.leve):
        if p.folha: p.vivas = list(range(len(p.fs))); k.tris += 2; continue
        p.vivas = []
        for fi, f in enumerate(p.fs):
            q = p.vs[list(f)]; n, _ = p.plano(f)
            if len(q) == 3: q = np.vstack([q, q[2]])
            pts = np.array([(1 - a) * (1 - b) * q[0] + a * (1 - b) * q[1] + a * b * q[2] + (1 - a) * b * q[3] for a, b in us]) + n * .04; livre = np.ones(len(pts), bool); mn, mx = pts.min(0), pts.max(0)
            for j, g, N, D, a0, a1 in solidos:
                if j == i or (a0 > mx).any() or (a1 < mn).any(): continue
                livre &= ~((pts @ N.T) <= D - (0 if g == p.g else 2.2)).all(1)
                if not livre.any(): break
            if livre.sum() > 1 and not (pts[:, 1] < -.5).all(): p.vivas.append(fi)
        while p.vivas:          # faces que só se tocam numa quina: devolve a menor face que as une
            solto = next((v for v in range(len(p.vs)) if len({t for (w, _), t in _leques(p, v).items()}) > 1), None)
            if solto is None: break
            p.vivas = sorted(p.vivas + [min((f for f in range(len(p.fs)) if f not in p.vivas and solto in p.fs[f]), key=lambda f: len(p.fs[f]))])
        k.tris += sum(len(p.fs[f]) - 2 for f in p.vivas)


def _leques(p, so=None):
    """Vértice e face para o leque a que pertencem; só há mais de um leque quando as faces se tocam apenas na quina."""
    out = {}
    for v in sorted({v for f in p.vivas for v in p.fs[f]} if so is None else [so]):
        fs = [f for f in p.vivas if v in p.fs[f]]; grupo = {f: f for f in fs}
        def viz(f): t = p.fs[f]; j = t.index(v); return {t[j - 1], t[(j + 1) % len(t)]}
        for x in fs:
            for y in fs:
                if x < y and viz(x) & viz(y): a, b = grupo[x], grupo[y]; grupo.update({f: a for f in fs if grupo[f] == b})
        for f in fs: out[v, f] = f'{v}_{grupo[f]}'
    return out


PECAS = ('char_credor_dragao_02',)


def build(asset):
    k = grava(); b = ModelBuilder(asset, modeling_mode='free', require_integer_dimensions=False, check_coplanar=False); b.add_group('root')
    for n, pai, piv in k.juntas: b.add_transform_group(n, pai, pivot=piv, rotation=(0, 0, 0))
    for i, p in enumerate(k.leve):
        if not p.vivas: continue
        o = p.vs.mean(0); d = MeshDraft(closed=False); nome = _leques(p)
        for (v, _), t in sorted(nome.items(), key=lambda x: x[1]):
            if t not in d.vertices: d.vertex(t, tuple(p.vs[v] - o))
        for f in p.vivas: d.face(f'f{f}', tuple(nome[v, f] for v in p.fs[f]))
        b.add_mesh(f'{p.mat}_{i:04d}', p.g, d, origin=tuple(o), allow_triangles=True)
    return b


# ---- Pintura: assa os blocos do 01 no casco -------------------------------------------------------------------------

def _raios(o, d, b, bloco=6000):
    """Primeiro bloco atingido por raio. o, d: (N,3). b: dict com c (M,3), R (M,3,3), h (M,3). Devolve distância, índice, eixo e sinal."""
    N = len(o); dist = np.full(N, np.inf); qual = np.full(N, -1); eixo = np.zeros(N, int)
    for a in range(0, N, bloco):
        s = slice(a, a + bloco); lo = np.einsum('mji,nmj->nmi', b['R'], o[s][:, None] - b['c'][None]); ld = np.einsum('mji,nj->nmi', b['R'], d[s]); ld = np.where(np.abs(ld) < 1e-7, 1e-7, ld)
        t1, t2 = (-b['h'] - lo) / ld, (b['h'] - lo) / ld; perto, longe = np.minimum(t1, t2), np.maximum(t1, t2); ent = perto.max(2); sai = longe.min(2); ok = (ent <= sai) & (sai > 0); ent = np.where(ok, np.maximum(ent, 0), np.inf)
        i = ent.argmin(1); l = np.arange(len(i)); dist[s] = ent[l, i]; qual[s] = np.where(np.isfinite(ent[l, i]), i, -1); eixo[s] = perto[l, i].argmax(1)
    return dist, qual, eixo


def _pinta_peca(rows, k, i, juntas):
    from types import SimpleNamespace
    p = k.leve[i]; P = np.asarray(rows.model_position, float); n = np.asarray(rows.model_normal, float); N = len(P); sai = np.zeros((N, 4)); sai[:, 3] = 255
    proprio = SimpleNamespace(model_position=P, element_normal=np.asarray(rows.element_normal, float), normalized_position=np.full((N, 3), .5)); sai[:] = c.cor(proprio, f'{p.mat}_{i:04d}')
    if p.mat in ('brasa', 'pupila'): return sai
    # Lê os blocos desta peça e os que viraram pintura na mesma junta, perto dela.
    mn, mx = p.vs.min(0) - 3, p.vs.max(0) + 3
    cand = [b for b in juntas[p.g] if (b['num'] == getattr(p, 'num', -1) if p.marca[0] == 'bloco' else (b['tipo'], b['id']) == p.marca) or b['tipo'] in ('escama', 'nervura')]
    cand = [b for b in cand if (np.abs(b['c'] - np.clip(b['c'], mn, mx)) <= np.linalg.norm(b['h'])).all()]
    if not cand: return sai
    a = dict(c=np.array([b['c'] for b in cand]), R=np.array([b['R'] for b in cand]), h=np.array([b['h'] for b in cand])); alto = p.alto; fundo = alto * 2 + 1.5
    o = P + n * alto; dist, q, eixo = _raios(o, -n, a); pega = (q >= 0) & (dist < fundo)
    # Vizinhos, para sombra de contato e fio claro na borda da escama.
    t = np.cross(n, np.where(np.abs(n[:, 1:2]) < .9, [[0, 1, 0]], [[1, 0, 0]])); t /= np.linalg.norm(t, axis=1, keepdims=True); u = np.cross(n, t); viz = []
    for w in (t, -t, u, -u): dv, qv, _ = _raios(o + w * .75, -n, a); viz.append(np.where((qv >= 0) & (dv < fundo), dv, fundo))
    d0 = np.where(pega, dist, fundo); rel = np.clip(d0[None] - np.array(viz), -1.6, 1.6)          # positivo: o vizinho está mais alto
    luz = 1 - .20 * np.clip(rel, 0, None).max(0) / 1.6 * 1.6 + .07 * np.clip(-rel, 0, None).max(0)
    for m in np.unique(q[pega]):
        s = np.where(pega & (q == m))[0]; b = cand[m]; hit = o[s] - n[s] * dist[s, None]; loc = (hit - b['c']) @ b['R']; en = np.zeros((len(s), 3)); e = eixo[s]; ld = -(n[s] @ b['R']); en[np.arange(len(s)), e] = -np.sign(ld[np.arange(len(s)), e])
        sai[s] = c.cor(SimpleNamespace(model_position=hit, element_normal=en, normalized_position=np.clip(loc / (2 * b['h']) + .5, 0, 1)), f"{b['mat']}_{b['num']:03d}")
        if b['mat'] not in ('brasa', 'pupila'): wn = en @ b['R'].T; luz[s] *= 1 + .16 * (wn[:, 1] - n[s][:, 1])
    if p.folha: luz = np.clip(luz, .8, 1.12)
    sai[:, :3] = np.clip(sai[:, :3] * np.clip(luz, .5, 1.25)[:, None], 0, 255)
    return sai


def paint(modelo, textura):
    from Tools.TexturePainter import TexturePainter
    k = grava(); juntas = {}
    for b in k.fonte: juntas.setdefault(b['g'], []).append(b)
    t = TexturePainter.from_bbmodel(modelo)
    for e in t.all_elements(): e.paint_surface_arrays(lambda rows, i=int(e.name.rsplit('_', 1)[1]): _pinta_peca(rows, k, i, juntas))
    t.save(textura, edge_dilation=1)
