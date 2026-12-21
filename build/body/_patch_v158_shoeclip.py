"""v158 shoefleck — remove two stray 5mm gold cubes in prim2 (gold trim prim of MaidOutfitMesh) sitting at
x +-0.125..0.130, y 0.100..0.108, z 0.093..0.099 (1-2.5 cm off the outer shoe surface), which render as tiny floating
gold squares beside both shoes. Keeps everything else identical.
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v157_chestclean.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v158_shoeclip.vrm"

b = open(SRC, "rb").read(); off = 12
jl = struct.unpack_from("<I", b, off)[0]; j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
bl = struct.unpack_from("<I", b, bo)[0]; bn = bytearray(b[bo + 8: bo + 8 + bl])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NCc = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}


def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NCc[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bytes(bn), dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n).copy()


def add_acc(arr, ctype, atype, minmax=False):
    while len(bn) % 4: bn.append(0)
    o = len(bn); raw = arr.tobytes(); bn.extend(raw)
    j["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(raw)})
    a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": ctype, "count": int(len(arr)), "type": atype}
    if minmax: a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()
    j["accessors"].append(a); return len(j["accessors"]) - 1


pr = j["meshes"][6]["primitives"][2]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float); N = acc(at["NORMAL"]).astype(float); U = acc(at["TEXCOORD_0"]).astype(float)
J = acc(at["JOINTS_0"]).astype(np.uint8); W = acc(at["WEIGHTS_0"]).astype("<f4"); I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
kill = (P[:, 1] < 0.30) & (np.abs(P[:, 0]) > 0.10)
print("prim2: kill verts", int(kill.sum()), "(R", int((kill & (P[:, 0] > 0)).sum()), "L", int((kill & (P[:, 0] < 0)).sum()), ") y", P[kill, 1].min().round(3), P[kill, 1].max().round(3))
keep = ~kill
I2 = I[(keep[I]).all(1)]
used = np.unique(I2)
remap = -np.ones(len(P), int); remap[used] = np.arange(len(used)); I2 = remap[I2]
print("prim2 verts %d -> %d, tris %d -> %d" % (len(P), len(used), len(I), len(I2)))
at["POSITION"] = add_acc(P[used].astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(N[used].astype("<f4"), 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(U[used].astype("<f4"), 5126, "VEC2")
at["JOINTS_0"] = add_acc(J[used].astype("<u1"), 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(W[used].astype("<f4"), 5126, "VEC4")
pr["indices"] = add_acc(I2.ravel().astype("<u2"), 5123, "SCALAR")
print("prim2 keep bbox y %.3f..%.3f" % (P[used, 1].min(), P[used, 1].max()))

j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)