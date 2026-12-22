"""Poste em console com mão francesa. 16 unidades/m, braço em +X."""
from math import hypot, atan2, degrees
from lib import ModelBuilder, MeshDraft
from Tools.recipe_context import recipe_paths

ASSET_BUILD_GEOMETRY = "recipe"


def build_model():
    b = ModelBuilder("prop_stonepass_lantern_02",require_integer_dimensions=False)
    b.add_group("root")
    axis = 13.65
    b.add_transform_group("Chain","root",pivot=(axis,44,0))
    b.add_transform_group("Basket","Chain",pivot=(axis,37.5,0))
    b.add_transform_group("FlameSocket","Basket",pivot=(axis,28.7,0))

    def block(name,center,dims,angle=0,parent="root"):
        d=MeshDraft(closed=True)
        for i in range(8):
            d.vertex(str(i), tuple(size*(.5 if i & (1<<k) else -.5) for k,size in enumerate(dims)))
        for i, face in enumerate(('0132','4675','0451','2376','0264','1573')):
            d.face('f'+str(i),tuple(face))
        b.add_mesh(name,parent,d,origin=center,rotation=(0,0,angle))

    def beam(name,x,y,x2,y2,width,depth,parent="root"):
        block(name,((x+x2)/2,(y+y2)/2,0),(width,hypot(x2-x,y2-y),depth),
              -degrees(atan2(x2-x,y2-y)),parent)

    block("wood_post",(0,25.6,0),(3.85,51.2,4.05))
    block("timber_arm",(6.1,46.02,0),(21.3,3.27,3.39))
    beam("brace_strut",1.4,32.2,10.1,44.9,1.44,2.24)
    block("iron_saddle",(axis,46,0),(1.2,3.56,3.76))
    block("pin_bolt",(0,46,0),(.78,.78,4.41))
    # Cada elo tem vão central. Alternam entre os planos XY e YZ.
    for i in range(6):
        y=43.92-1.24*i
        for j,(offset,dy,w,h) in enumerate([(-.51,0,.32,1.38),(.51,0,.32,1.38),
                                           (0,.86,1.23,.34),(0,-.86,1.23,.34)]):
            center=(axis+offset,y+dy,0) if i%2==0 else (axis,y+dy,offset)
            size=(w,h,.36) if i%2==0 else (.36,h,w)
            block(f"link_{i}_{j}",center,size,parent="Chain")
    for sign in (-1,1):
        beam(f"iron_bail{sign}",axis+.22*sign,37.5,axis+sign*2.48,33.21,.43,.58,"Basket")
    for i,(y,span,h) in enumerate([(27.89,5.19,.88),(28.78,5.89,.72),(33.02,6.5,.94)]):
        if not i:
            block("iron_pan",(axis,y,0),(span,h,span),parent="Basket")
            continue
        for s in (-1,1):
            block(f"iron_rail{i}_{s}",(axis,y,s*(span-.49)/2),(span,h,.49),parent="Basket")
            block(f"iron_side{i}_{s}",(axis+s*(span-.49)/2,y,0),(.49,h,span-.98),parent="Basket")
    for s in (-1,1):
        for q in (-1,1):
            block(f"iron_upright{s}_{q}",(axis+s*2.53,31.04,q*2.52),(.57,6.19,.61),-s*4,"Basket")
        block(f"iron_bar{s}",(axis,30.91,s*2.58),(.49,5.17,.51),parent="Basket")
    block("coal_bed",(axis,28.59,0),(4.43,.64,4.31),parent="Basket")
    block("iron_finial",(axis,27.01,0),(1.48,1.21,1.48),parent="Basket")
    return b


if __name__ == '__main__':
    build_model().export_bbmodel(recipe_paths(__file__).model)

