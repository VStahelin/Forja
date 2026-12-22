"""Stonepass. Blocos rígidos, +Z à frente e 16 unidades por metro."""
from lib import ModelBuilder, MeshDraft
from Tools.recipe_context import recipe_paths

ASSET_BUILD_GEOMETRY = 'recipe'


def build_model():
    b = ModelBuilder('char_warrior_square', modeling_mode='free', require_integer_dimensions=False)
    b.add_group('root')

    def joint(name, parent, pivot):
        b.add_transform_group(name, parent, pivot=pivot, rotation=(0,0,32 if name=="Torch" else 0))
        return name

    def box(name, group, center, size, rot=(0,0,0)):
        # Six quads, with fractional dimensions for the trim and horn tips.
        draft = MeshDraft(closed=True)
        for i in range(8):
            draft.vertex(str(i), tuple((d/2 if i & (1<<k) else -d/2)
                                        for k,(c,d) in enumerate(zip(center,size))))
        for i, face in enumerate(('0132','4675','0451','2376','0264','1573')):
            draft.face('f'+str(i), tuple(face))
        b.add_mesh(name, group, draft, origin=center, rotation=rot)

    hips = joint('Pelvis','root',(0,13,0))
    body = joint('Body',hips,(0,13,0))
    head = joint('Head',body,(0,22.25,.25))
    box('hide_coat',body,(0,16.7,0),(6.3,8,4.2))
    box('iron_breast',body,(0,19.4,.3),(7.4,4.6,4.6))
    box('dark_belt',body,(0,13.7,0),(6.9,1.2,4.7))
    box('brass_clasp',body,(0,13.7,2.45),(1.7,1,.35))
    box('cloth_collar',body,(0,22,0),(5,1.25,4.7))
    box('dark_hood',head,(0,24,.35),(3.9,3.6,4.2))
    box('steel_helm',head,(0,24.88,.25),(4.35,3.35,4.75))
    box('iron_band',head,(0,23.2,.25),(4.54,.65,4.96))
    box('dark_visor',head,(0,24.45,2.71),(4.24,.83,.36))
    box('steel_nose',head,(0,24,2.97),(.57,2.45,.38))
    box('steel_ridge',head,(0,27.25,.25),(.69,1.64,4.56))
    for side,s in [('L',1),('R',-1)]:
        def pair(name,parent,x,y,z,w,h,d,angle=0):
            box(name+'_'+side,parent,(s*x,y,z),(w,h,d),(0,0,angle*s))
        pair('steel_roof',head,1.23,26.85,.25,2.22,1.03,4.61,-32)
        pair('iron_temple',head,2.18,24.23,.13,.46,2.63,2.58)
        for j,(x,y,w,h) in enumerate([(2.55,24.99,.83,.93),(3.04,25.6,.65,.97),
                                        (3.42,26.34,.51,1.13),(3.64,27.39,.34,1.39),
                                        (3.7,28.38,.19,.74)]):
            pair('bone_step'+str(j),head,x,y,.19,w,h,w+.09)
        pair('hide_skirt',body,3.19,11.68,.1,1.43,4.58,4.21,13)
        pair('dark_fauld',body,1.46,11.92,2.14,2.56,3.53,.58,5)
        hip = joint('Hip_'+side,hips,(1.75*s,13,0))
        knee = joint('Knee_'+side,hip,(1.75*s,7,0))
        ankle = joint('Ankle_'+side,knee,(1.75*s,2,0))
        pair('cloth_leg',hip,1.75,10.04,0,2.95,6.52,3.31)
        pair('iron_knee',knee,1.75,7,.31,3.01,1.97,3.36)
        pair('hide_boot',knee,1.75,4.28,0,2.62,4.9,2.92)
        pair('iron_shin',knee,1.75,4.44,1.41,2.43,3.61,.62)
        pair('hide_cuff',knee,1.75,5.76,.05,2.98,.91,3.15)
        pair('hide_foot',ankle,1.75,1.21,.85,2.94,1.69,4.84)
        pair('dark_sole',ankle,1.75,.29,.84,3,.58,4.97)
        pair('iron_toe',ankle,1.75,1.38,2.76,2.98,1.5,1.26)
        arm = joint('Shoulder_'+side,body,(4.61*s,20.85,0))
        elbow = joint('Elbow_'+side,arm,(4.61*s,16,0))
        wrist = joint('Wrist_'+side,elbow,(4.61*s,12,0))
        pair('hide_arm',arm,4.61,18.52,0,2.24,5.08,2.48)
        pair('dark_wrap',arm,4.61,17.15,0,2.38,.49,2.57)
        pair('steel_pauldron',arm,4.94,21.03,.02,3.87,1.51,4.74,-42)
        pair('iron_lip',arm,5.54,20.09,0,3.31,.66,4.92,-42)
        pair('steel_plate',arm,4.65,21.94,.04,2.74,.49,4.47,-42)
        pair('dark_elbow',elbow,4.61,15.84,0,2.19,1.69,2.3)
        pair('iron_bracer',elbow,4.61,13.99,0,2.08,4.07,2.29)
        pair('steel_edge',elbow,4.61,15.14,0,2.25,.58,2.51)
        pair('dark_strap',elbow,4.61,12.5,0,2.17,.56,2.39)
        pair('glove_hand',wrist,4.61,11.15,0,1.89,1.91,1.94)
        pair('glove_thumb',wrist,3.73,11.4,.54,.73,1.04,1.32)
    torch = joint('Torch','Wrist_R',(-4.61,11.1,0))
    joint('FlameSocket',torch,(-4.61,17.92,0))
    for name,y,w,h in [('wood_handle',12.48,.77,9.44),('dark_pommel',7.96,.91,.58),
                       ('iron_cup',16.44,1.54,1.75),('brass_strip',16.11,1.69,.46),
                       ('iron_rim',17.42,2.03,.67),('coal_wick',17.81,1.69,.42)]:
        box(name,torch,(-4.61,y,0),(w,h,w))
    cape = joint('Cape',body,(0,22.17,-2.49))
    hem = joint('Hem',cape,(0,15.31,-2.94))
    box('cloth_mantle',cape,(0,20.93,-2.71),(7.24,2.43,.63))
    for j,length in enumerate([6.94,5.56,6.29,7.92,5.71,6.78,7.33,5.18,6.68]):
        x = (j-4)*.83
        z = -2.91 + [.1,-.12,.02][j%3]
        box('cape_fold'+str(j),cape,(x,18.56,z),(.83,6.81,.42))
        box('cape_tail'+str(j),hem,(x,15.155-length/2,z),(.83,length,.44))
    return b


if __name__ == '__main__':
    build_model().export_bbmodel(recipe_paths(__file__).model)

