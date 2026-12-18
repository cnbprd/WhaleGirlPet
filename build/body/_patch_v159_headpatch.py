"""v159 headpatch — HeaddressMesh prim1 (mesh7 p1, 119v/138tri, all UV at palette cell6 bright blue 39,124,196, joint9 Head)
is a bow-shaped ribbon piece that sits centred behind the crown (x +-0.134, y 1.626..1.779, z -0.099..0.009). Most of it is
buried inside the hair; only two angular shards poke out through the outer strands at the crown-back and render as jarring
cyan patches. Collapse it to a 2.5% cluster inside the skull so it disappears from view while prim/accessor/mesh counts stay
unchanged (degenerate sliver inside the head).
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v158_shoeclip.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v159_headpatch.vrm"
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


pr = j["meshes"][7]["primitives"][1]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float); N = acc(at["NORMAL"]).astype(float); U = acc(at["TEXCOORD_0"]).astype(float)
J = acc(at["JOINTS_0"]).astype(np.uint8); W = acc(at["WEIGHTS_0"]).astype("<f4")
C = np.array([0.0, 1.69, 0.0])
P2 = C + (P - C) * 0.025
print("prim1 verts", len(P), "bbox", P.min(0).round(3), P.max(0).round(3), "-> collapsed", P2.min(0).round(4), P2.max(0).round(4))
at["POSITION"] = add_acc(P2.astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(N.astype("<f4"), 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(U.astype("<f4"), 5126, "VEC2")
at["JOINTS_0"] = add_acc(J.astype("<u1"), 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(W.astype("<f4"), 5126, "VEC4")
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)