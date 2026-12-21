"""v147 diagnostic: palette cell usage + maid_palette16 pixel dump + earfin close-up stats."""
import json, struct, io, sys
import numpy as np
from PIL import Image as PI

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v146_waistbow.vrm"
b = open(SRC, "rb").read(); off = 12
jl = struct.unpack_from("<I", b, off)[0]; j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
bl = struct.unpack_from("<I", b, bo)[0]; bn = b[bo + 8: bo + 8 + bl]
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}
NCc = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}


def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]
    n = a["count"] * NCc[a["type"]]
    return np.frombuffer(bn, dtype=CT[a["componentType"]], count=n,
                         offset=bv.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(a["count"], -1)


use = {}
for mi, m in enumerate(j["meshes"]):
    for pi, pr in enumerate(m["primitives"]):
        if pr.get("material") != 6:
            continue
        U = acc(pr["attributes"]["TEXCOORD_0"])
        c = np.round(U[:, 0] * 16 - 0.5).astype(int)
        nm = m.get("name", "")
        for k in sorted(set(c.tolist())):
            use.setdefault(k, []).append(f"m{mi}p{pi}({nm})")
for k in sorted(use):
    print("cell", k, "->", use[k])

im = j["images"][22]
print(im)
bv = j["bufferViews"][im["bufferView"]]
data = bn[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
p = PI.open(io.BytesIO(data))
print("palette png", p.size, p.mode, len(data), "bytes")
a = np.array(p.convert("RGBA"))
print("row0", [tuple(int(v) for v in a[0, x]) for x in range(a.shape[1])])
tex = j["textures"]
print("texture for image22:", [i for i, t in enumerate(tex) if t.get("source") == 22])

# reference art ear color sampling: print dominant colors in the ear area of the crop
ref = PI.open(r"F:\WhaleGirlPet\build\route_b\ref_ear_crop.png").convert("RGB")
print("ref size", ref.size)
ra = np.array(ref)
h, w, _ = ra.shape
for name, (y0, y1, x0, x1) in {
    "ear_top": (int(h * .12), int(h * .30), int(w * .10), int(w * .34)),
    "ear_bottom": (int(h * .30), int(h * .46), int(w * .12), int(w * .40)),
}.items():
    px = ra[y0:y1, x0:x1].reshape(-1, 3)
    # drop near-background (bright yellow bg ~ (255,255,220)?) -> keep bluish
    m = px[:, 2].astype(int) - px[:, 0].astype(int) > 15
    sel = px[m]
    if len(sel):
        print(name, "n", len(sel), "mean", sel.mean(0).round(0), "median", np.median(sel, 0))