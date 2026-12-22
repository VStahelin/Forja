from Tools.recipe_context import recipe_paths
from lib import ModelBuilder, MeshDraft
ASSET_BUILD_GEOMETRY = 'recipe'


def build_model():
    asset = recipe_paths(__file__).model.parent.name
    b = ModelBuilder(asset,require_integer_dimensions=False)
    b.add_group("root")
    if 'ridge' in asset:
        # Six metre outcrops, broad base, asymmetric crown.
        variant = int(asset[-1])
        rings = [
            (0, 0, 0, 70, 72),
            (20, -3, 1, 63, 68),
            (45+6*variant, 6, 2, 51, 55),
            (68+8*variant, 12, -7, 44, 44),
            (76+13*variant, 22, -10, 27, 30)]
        draft = MeshDraft(closed=True)
        for i,(y,x,z,w,d) in enumerate(rings):
            ring = []
            for j,(u,v) in enumerate([(-1,-.72),(-.65,-1),(.74,-1),(1,-.62),
                                        (1,.76),(.66,1),(-.76,1),(-1,.57)]):
                key = f'v{i}_{j}'
                height = y + (0 if i==0 else (j*7+variant*i*3)%11)
                draft.vertex(key,((x+w*u)*48/70,height*.8,(z+d*v)*48/72))
                ring.append(key)
            if i:
                for j in range(8):
                    k=(j+1)%8
                    draft.face(f'a{i}_{j}',(prev[j],prev[k],ring[k]))
                    draft.face(f'b{i}_{j}',(prev[j],ring[k],ring[j]))
            else:
                base=ring
            prev=ring
        for label,loop in [('base',base),('top',ring)]:
            for j in range(1,7):
                draft.face(label+str(j),(loop[0],loop[j],loop[j+1]))
        b.add_mesh('rock','root',draft,allow_triangles=True)
    else:
        w,h,d = 32,2,32
        if 'wall' in asset:
            h,d = 16*int(asset[-1]),16
        if 'curb' in asset:
            w,h,d = 6,3,32
        if 'slab' in asset:
            h = 3
        b.add_cube("stone","root",from_=(-w/2,0,-d/2),to_=(w/2,h,d/2))
    return b


if __name__ == '__main__':
    build_model().export_bbmodel(recipe_paths(__file__).model)

