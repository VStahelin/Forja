"""Carvalho gasto. Veios longitudinais e cortes de topo em coordenadas da viga."""
from Tools.recipe_context import recipe_paths
from Tools.TexturePainter import TexturePainter
import numpy as np


def noise(u, v):
    return np.mod(np.sin(u * 41.31 + v * 13.49) * 43758.54, 1) - .5


def oak(rows, part):
    x, y, z = np.asarray(rows.model_position).T
    nx, ny, nz = np.asarray(rows.model_normal)[0]
    if part == 'wood':
        along, across, end = y, x, abs(ny)
        knots = [(2, 16), (-1, 43), (1, 75), (-2, 95)]
    elif part == 'timber':
        along, across, end = x + 4.55, y - 46.02, abs(nx)
        knots = [(-1, 13), (1, 31)]
    else:
        dx, dy = x - 1.4, y - 32.2
        along = .565*dx + .825*dy
        across = .825*dx - .565*dy
        end = abs(.565*nx + .825*ny)
        knots = [(0, 18)]

    if end > .95:
        radius = np.hypot(across+.42, z-.57)
        tone = 1.03 + .18*np.sin(8.5*radius) - .29*((z < -.3) & (abs(across) < .34))
    else:
        side = abs(nz) < .5
        u = (z if side else across)*2
        v = along*2
        if side:
            v = v + 7
        grain = u + .37*np.sin(.16*v) + .14*np.sin(.43*v)
        rings = np.zeros_like(u)
        for center, height in knots:
            du, dv = u-center, (v-height)*.48
            r = np.hypot(du, dv)
            grain += .88*du*np.exp(-.36*r*r)
            rings += np.where(r < .85, -.47, np.where(r < 1.55, .21,
                              np.where(r < 2.0, -.18, 0.0)))
        # Fibras interrompidas, com pequenas lascas na luz e fendas finas.
        fiber = np.floor(grain + .5)
        tone = 1.06 + .15*np.cos(grain*1.71) + .13*np.sin(grain*3.2)
        tone += .28*noise(fiber, np.floor(v/8)) + .14*noise(fiber, np.floor(v/3))
        tone += .085*np.sin(.31*v + u*.42) + rings
        tone -= .30*((abs(grain+1.54)<.46) & (np.cos(.23*v)>.25))
        edge = (abs(u-u.min())<.25) | (abs(u-u.max())<.25)
        tone += .22*(edge & (np.sin(.53*v+u)>.1))
        if part == 'wood':
            # Umidade na base e sombra de contato nos encaixes.
            tone *= np.clip(.62 + y*.047, .62, 1)
            tone *= np.where((abs(y-46)<2.25) | (abs(y-32.2)<.72), .78, 1)
        if part == 'timber':
            tone *= np.where(abs(x-13.65)<1.14,.76,1)
    tone = np.round(np.clip(tone,.41,1.52)*12)/12
    rgb = np.stack([111*tone, 78*tone, 50*tone + 5], axis=1)
    return rgb


def sample(rows, material):
    x,y,z = np.asarray(rows.model_position).T
    if material in ('wood','brace','timber'):
        rgb = oak(rows, material)
    else:
        color = np.array([64,57,49]) if material!='coal' else np.array([94,52,23])
        tone = 1+.12*np.sin(np.floor(2*x)*51+np.floor(2*y)*7+np.floor(2*z)*23)
        rgb = tone[:,None]*color
    return np.column_stack([rgb,np.full(len(x),255)])


if __name__=='__main__':
    paths=recipe_paths(__file__)
    p=TexturePainter.from_bbmodel(paths.model)
    for e in p.all_elements():
        e.paint_surface_arrays(lambda rows,m=e.name.split('_')[0]:sample(rows,m))
    p.save(paths.texture,edge_dilation=1)

