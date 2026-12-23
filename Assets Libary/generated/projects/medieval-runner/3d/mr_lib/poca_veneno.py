"""Poça de veneno da run (22/12/2026). O líquido cabe num círculo de 1 m de raio: escale X e Z pelo raio do dano.
Juntas: Poca (líquido), Bolha_1 a Bolha_8 e Vapor_1 a Vapor_5. Clipes: Spawn (0,35 s), Boil (2,4 s, em laço) e
Fade (0,5 s). O material `veneno` é o que brilha no Godot."""
from __future__ import annotations

from math import cos, sin, tau, pi

from lib import MeshDraft
from mr_lib import aldeoes
from mr_lib.cavalo import Kit as KitBase

aldeoes.PALETA.update(venescuro="2f4a1c", venmedio="5c8a2e", vapor="b4e06a")

BOLHAS = ((4.5, 3.0, 1.35), (-6.0, 4.2, 1.1), (-2.2, -5.6, 1.5), (8.0, -4.4, 0.95), (0.6, 8.8, 1.0), (-9.2, -2.6, 0.85), (2.6, -10.2, 0.8), (10.2, 3.4, 0.7))
VAPORES = ((3.0, -2.0), (-5.0, 1.0), (0.5, 5.5), (6.5, 4.0), (-3.0, -7.0))


class Kit(KitBase):
    def disco(self, mat, grupo, pts, y0, y1):
        """Prisma de contorno livre no chão: pts em (x, z), sentido anti-horário visto de cima."""
        self.n += 1
        d = MeshDraft(closed=True)
        n = len(pts)
        cx, cz = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
        d.vertex('t', (cx, y1, cz)); d.vertex('b', (cx, y0, cz))
        for i, (x, z) in enumerate(pts):
            d.vertex(f'a{i}', (x, y0, z)); d.vertex(f'c{i}', (cx + (x - cx) * 0.975, y1, cz + (z - cz) * 0.975))
        for i in range(n):
            j = (i + 1) % n
            d.face(f't{i}', ('t', f'c{j}', f'c{i}'))
            d.face(f'b{i}', ('b', f'a{i}', f'a{j}'))
            d.face(f's{i}', (f'a{i}', f'c{i}', f'c{j}', f'a{j}'))
        self.b.add_mesh(f'{mat}_{self.n:03d}', grupo, d, allow_triangles=True)


def borda(r, n, fase, x=0.0, z=0.0, onda=0.09):
    pts = []
    for i in range(n):
        a = tau * i / n
        f = 1 - onda * (0.5 + 0.5 * sin(3 * a + fase)) - onda * 0.8 * (0.5 + 0.5 * sin(5 * a + 2.1 * fase + 1))
        pts.append((x + r * f * cos(a), z + r * f * sin(a)))
    return pts


def poca(k):
    p = k.joint('Poca', 'root', (0, 0, 0))
    k.disco('venescuro', p, borda(16.0, 28, 0.4), 0.02, 0.34)
    k.disco('venmedio', p, borda(13.9, 24, 1.1), 0.05, 0.58)
    k.disco('veneno', p, borda(8.0, 16, 2.0, -2.0, 1.6, 0.2), 0.08, 0.76)
    k.disco('veneno', p, borda(3.4, 10, 0.7, 7.6, -6.2, 0.2), 0.08, 0.74)
    k.disco('veneno', p, borda(2.4, 9, 3.0, 8.2, 6.6, 0.2), 0.08, 0.72)
    # respingos soltos na borda
    for x, z, r in ((14.6, 4.6, 0.9), (-13.4, 7.4, 1.0), (-7.0, -14.0, 0.8), (5.2, 14.4, 0.8)):
        k.disco('venmedio', p, borda(r, 7, x, x, z, 0.1), 0.03, 0.5)
    for i, (x, z, r) in enumerate(BOLHAS, 1):
        j = k.joint(f'Bolha_{i}', p, (x, 0.5, z))
        for g in (0, 45):
            k.box('veneno', j, (x, 0.5 + r * 0.42, z), (r * 1.7, r * 0.84, r * 1.7), (0, g, 0))
            k.box('veneno', j, (x, 0.5 + r * 0.98, z), (r * 1.1, r * 0.4, r * 1.1), (0, g + 20, 0))
        k.box('vapor', j, (x - r * 0.35, 0.5 + r * 1.2, z + r * 0.3), (r * 0.4, r * 0.24, r * 0.4), (0, 30, 0))
    for i, (x, z) in enumerate(VAPORES, 1):
        j = k.joint(f'Vapor_{i}', 'root', (x, 2.0, z))
        for a, b, c, t in ((0, 0, 0, 1.7), (0.5, 0.75, 0.25, 1.35), (-0.45, 0.95, -0.2, 1.1)):
            k.box('vapor', j, (x + a, 2.0 + b, z + c), (t, t, t), (12 * a, 30 + 40 * b, 10 * b))


def ciclos(editor, grupos, asset):
    NADA = 0.001
    D, N = 2.4, 48
    boil = editor.animation('Boil', duration=D, loop=True)
    for f in range(N + 1):
        u = f / N
        t = D * u
        boil.group('Poca').key(t, scale=(1 + 0.012 * sin(tau * u), 1, 1 - 0.012 * sin(tau * u)))
        for i in range(1, len(BOLHAS) + 1):
            v = (u * (2 if i % 3 == 0 else 1) + i * 0.37) % 1.0
            # incha, treme e estoura
            e = min(1.0, v / 0.62) ** 0.7 if v < 0.80 else max(0.0, 1.35 - (v - 0.80) * 27) if v < 0.86 else 0.0
            g = max(NADA, e)
            boil.group(f'Bolha_{i}').key(t, scale=(g, g * (1 + 0.12 * sin(v * 40)) if v < 0.8 else max(NADA, g * 0.5), g))
        for i in range(1, len(VAPORES) + 1):
            v = (u + i * 0.41) % 1.0
            g = max(NADA, sin(pi * v) ** 0.8)
            boil.group(f'Vapor_{i}').key(t, position=(1.6 * sin(tau * v + i), 17 * v, 1.2 * cos(tau * v)))
            boil.group(f'Vapor_{i}').key(t, scale=(g, g, g))
            boil.group(f'Vapor_{i}').key(t, rotation=(0, 90 * sin(pi * v), 0))
    todos = [f'Bolha_{i}' for i in range(1, len(BOLHAS) + 1)] + [f'Vapor_{i}' for i in range(1, len(VAPORES) + 1)]
    sp = editor.animation('Spawn', duration=0.35, loop=False)
    for t, s, y in ((0, 0.12, 2.5), (0.16, 0.86, 1.9), (0.25, 1.06, 0.8), (0.35, 1.0, 1.0)):
        sp.group('Poca').key(t, scale=(s, y, s))
    fa = editor.animation('Fade', duration=0.5, loop=False)
    for t, s, y in ((0, 1.0, 1.0), (0.25, 0.8, 0.7), (0.5, NADA, 0.3)):
        fa.group('Poca').key(t, scale=(s, y, s))
    for g in todos:
        for clip, fim in ((sp, 0.35), (fa, 0.5)):
            clip.group(g).key(0, scale=(NADA,) * 3)
            clip.group(g).key(fim, scale=(NADA,) * 3)


def build(asset: str):
    k = Kit(asset)
    poca(k)
    return k.b
