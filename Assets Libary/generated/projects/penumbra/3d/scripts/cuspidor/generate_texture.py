import json
from Tools.TexturePainter import Field, TexturePainter
from Tools.recipe_context import recipe_paths

def paint():
    paths = recipe_paths(__file__)
    painter = TexturePainter.from_bbmodel(paths.model)
    painter.fill_all((40, 33, 42, 255))
    grain = Field.gradient(0.65, seed=21).fbm(3)
    pits = Field.cells(1.4, seed=18, mode="edge")
    bone = grain.mix(Field.value(1.6, seed=2, stretch=(1,0.22,1)),0.28).mix(Field.facing((0,1,0)),0.2)
    hide = pits.warp(grain,0.38).mix(grain,0.5)
    veins = Field.cells(0.54, seed=43, mode="edge").warp(grain,0.48).mix(grain,0.21)
    materials = {
        "ivory": bone.ramp(["#403c46","#817766","#ccc3a3","#f4e6c2"]),
        "skin": hide.ramp(["#242433","#3a3042","#654753","#aa7972"]),
        "sac": veins.ramp(["#184456","#337f7c","#7be9c2","#d5ffce"]),
        "socket": grain.ramp(["#171520","#292232","#49343b"]),
        "eye": Field.facing((0,0,1)).ramp(["#982332","#ef4140","#ffed9e"])
    }
    for elem in json.loads(paths.model.read_text(encoding="utf8"))["elements"]:
        name = elem["name"]
        material = "ivory"
        if name.startswith(("pelvis","hunched","shoulder","palm","heel","throat_tendon","sac_ligament")): material="skin"
        elif name.startswith("orb"): material="sac"
        elif name.startswith("eye_socket"): material="socket"
        elif name.startswith("eye_ember"): material="eye"
        painter.element(name).paint_field(materials[material])
    painter.save(paths.texture,edge_dilation=1)

if __name__ == "__main__":
    paint()
