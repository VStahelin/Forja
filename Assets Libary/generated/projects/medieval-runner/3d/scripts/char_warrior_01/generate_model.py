"""Guerreiro facetado. Unidades de 1/16 m, frente +Z."""
from math import cos, sin, pi
from lib import ModelBuilder, MeshDraft
from Tools.recipe_context import recipe_paths

ASSET_BUILD_GEOMETRY = 'recipe'


def build_model():
    b = ModelBuilder('char_warrior_01', require_integer_dimensions=False)
    b.add_group('root')

    def joint(name, parent, pivot):
        b.add_transform_group(name, parent, pivot=pivot)

    # Rings in XZ with independent centers and radii, from bottom to top.
    def shell(name, parent, rows, n=8):
        d = MeshDraft(closed=True)
        rings = []
        for i, (y, x, z, w, h) in enumerate(rows):
            ring = []
            for j in range(n):
                a = (2*j+1)*pi/n
                key = f'r{i}v{j}'
                d.vertex(key, (x+w*cos(a), y, z+h*sin(a)))
                ring.append(key)
            if rings:
                d.connect_rings(rings[-1], ring, prefix=f'band{i}')
            rings.append(ring)
        for ring, label in zip((rings[0], rings[-1]), ('base','top')):
            for j in range(1,n-1):
                d.face(label+str(j), (ring[0],ring[j],ring[j+1]))
        b.add_mesh(name,parent,d,allow_triangles=True)

    joint('Body','root',(0,13,0))
    joint('Head','Body',(0,22.6,.45))
    joint('Cape','Body',(0,22,-2))
    shell('hide_tunic','Body',[(9.8,0,0,4.55,2.95),(13,0,0,3.52,2.2),
        (16,0,0,3.18,2.1),(20,0,.3,4.5,2.85),(22,0,.4,3.3,2.1)],8)
    shell('iron_cuirass','Body',[(16,0,.12,3.42,2.4),(19.8,0,.35,4.64,3),
        (21.5,0,.4,4.15,2.6),(22.35,0,.45,2.3,2)],8)
    shell('dark_belt','Body',[(13,0,0,3.82,2.5),(14.25,0,0,3.62,2.4)],8)
    shell('gold_clasp','Body',[(13.1,0,2.4,.92,.28),(14.2,0,2.4,.92,.28)],4)
    shell('dark_coif','Head',[(21.8,0,.4,2,2),(24.9,0,.65,2.18,2.32)])
    shell('steel_helm','Head',[(23,0,.46,2.43,2.62),(25.45,0,.62,2.38,2.6),
        (26.7,0,.65,1.94,2.18),(27.65,0,.6,1,1.33),(28.21,0,.5,.21,.5)],12)
    shell('iron_rim','Head',[(22.83,0,.45,2.52,2.73),(23.38,0,.45,2.53,2.74)],10)
    shell('dark_visor','Head',[(24,0,2.51,1.97,.93),(24.73,0,2.48,2.01,.98)])
    shell('steel_guard','Head',[(22.8,0,3.27,.33,.36),(25.34,0,3.17,.46,.4)],4)
    shell('steel_ridge','Head',[(25.28,0,.61,.35,3.88),(26.85,0,.62,.34,3.18),
        (28.34,0,.5,.19,.74)],4)

    for s, side in ((1,'L'),(-1,'R')):
        hip, knee, arm, elbow = (part+'_'+side for part in ('Hip','Knee','Shoulder','Elbow'))
        joint(hip,'root',(s*1.79,13,0))
        joint(knee,hip,(s*1.96,7,.34))
        joint(arm,'Body',(s*4.65,20.87,.2))
        joint(elbow,arm,(s*6.55,16.15,.1))

        def part(name,parent,rows,n=6):
            shell(name+'_'+side,parent,[(y,s*x,z,w,h) for y,x,z,w,h in rows],n)

        part('bone_horn','Head',[(24.35,2.03,.44,.55,.59),(24.98,2.69,.4,.61,.59),
            (25.86,3.37,.33,.43,.44),(27.27,3.74,.3,.28,.29),(28.96,3.72,.52,.06,.07)])
        part('dark_thigh',hip,[(6.8,1.96,.32,1.37,1.44),(10.8,1.82,0,1.79,1.96),(13.3,1.79,0,1.5,1.65)])
        part('iron_knee',knee,[(6.1,1.96,.41,1.38,1.4),(7.12,1.96,.52,1.61,1.82),(8,1.96,.41,1.37,1.49)])
        part('hide_boot',knee,[(.45,2,.96,1.61,2.95),(1.56,2,.91,1.6,2.86),
            (2.53,2,0,1.24,1.44),(5.87,1.97,.11,1.57,1.58),(6.67,1.96,.27,1.37,1.42)],6)
        part('dark_sole',knee,[(0,2,.96,1.59,2.95),(.53,2,.96,1.67,3.03)],6)
        part('iron_greave',knee,[(2.5,2,.86,1.13,.93),(5.66,2,.94,1.54,1.12)])
        part('dark_cuff',knee,[(5.44,2,.17,1.67,1.75),(6,2,.17,1.71,1.76)],4)
        part('hide_sleeve',arm,[(15.65,6.6,.11,1.04,1.15),(18.77,5.78,.16,1.46,1.52),(21.25,4.7,.25,1.29,1.4)])
        part('steel_mantle',arm,[(19.16,5.75,.15,2.52,2.61),(20.02,5.64,.17,2.43,2.52),
            (21.71,4.86,.24,1.92,2.08),(22.51,4.06,.33,1.12,1.55)],8)
        part('iron_trim',arm,[(18.97,5.79,.15,2.59,2.68),(19.45,5.73,.16,2.61,2.7)],8)
        part('dark_joint',arm,[(15.51,6.67,.1,1.14,1.2),(16.63,6.47,.1,1.23,1.28)],4)
        reach = 8.34 if s<0 else 7.28
        part('iron_vambrace',elbow,[(12.5,reach,1.47,.98,1.12),(14.98,6.98,.49,1.38,1.48),(16.23,6.55,.1,1.17,1.18)])
        part('steel_band',elbow,[(14.81,7,.53,1.42,1.53),(15.34,6.84,.37,1.4,1.48)],4)
        part('glove_fist',elbow,[(11,reach,2,.89,1.05),(11.66,reach,1.97,1.12,1.29),(12.94,reach,1.51,.94,1.05)])

    joint('Torch','Elbow_R',(-8.34,11.9,1.98))
    for name,rows in [('wood_haft',[(-3,.43),(5,.49)]),('iron_basket',[(4,.59),(4.7,1.06),(6,1.23)]),
                      ('gold_rim',[(5.66,1.29),(6.14,1.3)]),('ember_coal',[(6,1.14),(6.56,.89)])]:
        shell(name,'Torch',[(11.9+t,-8.34-.4*t,1.98+.12*t,r,r) for t,r in rows],4)

    # Pleated mantle with a torn hem, wider and swept back at the bottom.
    cloth = MeshDraft(closed=False)
    hem = [0,1.7,.66,2.4,1.77,-.4,.78,2.64,1.6,.52,2.13,1.4,.25]
    for i,(y,width,z,shift,fold) in enumerate([(22.47,3.41,-1.77,0,.14),(20.6,4,-3.02,0,.28),
            (17.31,3.73,-3.45,.2,.37),(12.4,4.27,-4.41,.55,.49),(7.43,4.96,-6.52,1.12,.62)]):
        for j in range(13):
            u = j/6-1
            cloth.vertex(f'p{i}_{j}',(shift+width*u,y+.58*u*u+(hem[j] if i==4 else 0),
                z+1.11*u*u+fold*cos(j*2.31+i*.22)))
            if i and j:
                cloth.face(f'f{i}_{j}',[f'p{a}_{c}' for a,c in [(i-1,j-1),(i-1,j),(i,j),(i,j-1)]])
    b.add_mesh('cape_cloth','Cape',cloth)
    return b


if __name__ == '__main__':
    build_model().export_bbmodel(recipe_paths(__file__).model)

