"""Cuspidor: esqueleto arqueado com reservatório de magia sob a mandíbula."""
from lib import ModelBuilder, Profile, SegmentSection
from Tools.recipe_context import recipe_paths


def build_cuspidor_model():
    model = ModelBuilder("cuspidor", modeling_mode="free", require_integer_dimensions=False)
    model.add_group("root")

    def span(name, start, end, sections, group="root"):
        model.add_segment(name, group, start=start, end=end,
            sections=[SegmentSection("ring_" + str(i), profile=Profile.ellipse(w, d, segments=20), t=t)
                      for i, (t, w, d) in enumerate(sections)],
            tags=("assembly:cuspidor",))

    def bone(name, a, b, width, group):
        span(name, a, b, [(0,width,width*.85),(.16,width*1.12,width),
            (.62,width*.66,width*.7),(.88,width,width), (1,width*.84,width*.8)],group)

    def mass(name, x,y,z, w,h,d, group="root"):
        span(name,(x,y-h/2,z),(x,y+h/2,z),[(0,w*.30,d*.32),(.07,w*.59,d*.55),(.16,w*.80,d*.76),(.28,w*.93,d*.89),
            (.48,w,d),(.65,w*.96,d*.96),(.80,w*.83,d*.86),(.93,w*.57,d*.63),(1,w*.30,d*.32)],group)

    def spike(name,a,b,width,group):
        span(name,a,b,[(0,width,width*.88),(.3,width*.87,width*.8),(1,.10,.12)],group)

    mass("pelvis",0,13,-2,7,5,5)
    span("hunched_back",(0,13,-2),(0,25,2),[(0,4,4),(.38,5.2,6),(.8,10,7),(1,7,6)])
    mass("cranium",0,24.8,5.3,6.8,5.6,6.5)
    mass("muzzle",0,23.1,7.3,4.9,2.1,3.5)
    mass("lower_jaw",0,20.7,7.4,4.6,1.15,3.5)
    mass("orb_throat",0,18.6,5.9,6.9,7,5.6)
    for i in range(4):
        y=18.5+i*2.0
        z=-3.7+i*.44
        spike(f"dorsal_spur_{i}",(0,y,z),(0,y+3.4,z-2.1),2.1,"root")
    for s,side in [(1,"L"),(-1,"R")]:
        g="limbs_"+side
        model.add_transform_group(g,"root",pivot=(0,0,0))
        def p(x,y,z): return (s*x,y,z)
        def limb(n,a,b,w): bone(n+"_"+side,p(*a),p(*b),w,g)
        def claw(n,a,b,w): spike(n+"_"+side,p(*a),p(*b),w,g)
        mass("eye_socket_"+side,s*1.72,24.7,7.84,2.25,2.05,1.4,g)
        mass("eye_ember_"+side,s*1.72,24.65,8.48,1.02,.82,.68,g)
        limb("brow",(0.75,25.05,8.1),(2.85,25.85,7.4),1.05)
        limb("cheek_arch",(2.85,24.8,6.45),(2.1,23.1,8.1),1.26)
        limb("jaw_hinge",(2.52,23.4,6.2),(1.85,20.85,7.35),.84)
        claw("temple_ridge",(2.6,25.1,5.8),(3.32,27.0,4.2),1.3)
        limb("nasal_arch",(.35,24.6,8.15),(.72,23.2,8.88),.62)
        limb("throat_tendon",(2.1,21.6,7.24),(2.8,18.6,7.24),.64)
        limb("sac_ligament",(2.8,18.6,7.24),(1.5,15.9,6.65),.43)
        for i in range(3): claw(f"fang_{i}",(1.72-i*.58,22.65,8.2),(1.70-i*.58,21.55+i*.22,8.5),.65)
        mass("shoulder_"+side,s*5,23.7,0,5.1,5.0,5.5,g)
        claw("scapular_spike",(5,25.1,-1),(6.8,28.4,-2.3),2.2)
        limb("upper_arm",(5.6,23.2,0),(8.6,16.2,-1.2),2.9)
        limb("forearm",(8.6,16.2,-1.2),(9.0,9.1,2.2),2.55)
        mass("palm_"+side,s*9,8.5,2.4,2.75,2.7,2.0,g)
        for i in range(3):
            claw(f"finger_{i}",(8.2+i*.8,8.1,2.6),(8.0+i*1.02,4.95+abs(i-1)*.55,3.8),.84)
        limb("femur",(2.55,13,-2),(4.7,8.25,1.6),3.45)
        limb("shin",(4.7,8.25,1.6),(4.3,2.0,-2.3),2.65)
        mass("heel_"+side,s*4.3,1.05,-1.2,3.2,2.1,4.0,g)
        for i in range(2): claw(f"toe_{i}",(3.65+i*1.3,1,0),(3.35+i*1.7,.20,3.7),1.22)
        for i in range(3):
            y=17+i*1.82
            limb(f"rib_outer_{i}",(2.5,y+1.8,-1.8),(4.2+i*.27,y+.35,1.7),1.35)
            limb(f"rib_hook_{i}",(4.2+i*.27,y+.35,1.7),(2.1,y-.25,4.0),1.20)
    return model


if __name__ == "__main__":
    build_cuspidor_model().export_bbmodel(recipe_paths(__file__).model)

ASSET_BUILD_GEOMETRY = "manual"
