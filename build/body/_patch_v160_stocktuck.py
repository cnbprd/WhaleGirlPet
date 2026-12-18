"""v160 stocktuck — StockingsMesh (mesh12 p0, 476v) thigh-high top band pokes a flat grey triangle through the navy skirt
back beside the tail root (seen from back-right camera 0.6,1.05,-0.4 -> 0.15,1.02,-0.12; confirmed by per-prim hide test:
hiding mesh12 p0 clears the sliver, behind it is skirt navy 21,29,45). Tuck the stocking top band radially toward each leg
centre (cx=+-0.092, z=0) by up to 10% for y>0.87 (smooth ramp over 6 cm) so it stays under the skirt.
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v159_headpatch.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v160_stocktuck.vrm"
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


pr = j["meshes"][12]["primitives"][0]; at = pr["attributes"]
P = acc(at["POSITION"]).astype(float); N = acc(at["NORMAL"]).astype(float); U = acc(at["TEXCOORD_0"]).astype(float)
J = acc(at["JOINTS_0"]).astype(np.uint8); W = acc(at["WEIGHTS_0"]).astype("<f4"); I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
cx = np.where(P[:, 0] >= 0, 0.092, -0.092)
t = np.clip((P[:, 1] - 0.87) / 0.06, 0.0, 1.0)
t = t * t * (3 - 2 * t)
sc = 1.0 - 0.10 * t
P2 = P.copy(); P2[:, 0] = cx + (P[:, 0] - cx) * sc; P2[:, 2] = P[:, 2] * sc
print("stock verts", len(P), "touched", int((t > 0).sum()), "top band max radius %.3f -> %.3f" % (np.hypot(P[P[:, 1] > 0.95, 0] - np.sign(P[P[:, 1] > 0.95, 0]) * 0.092, P[P[:, 1] > 0.95, 2]).max(), np.hypot(P2[P2[:, 1] > 0.95, 0] - np.sign(P2[P2[:, 1] > 0.95, 0]) * 0.092, P2[P2[:, 1] > 0.95, 2]).max()))
at["POSITION"] = add_acc(P2.astype("<f4"), 5126, "VEC3", True)
at["NORMAL"] = add_acc(N.astype("<f4"), 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(U.astype("<f4"), 5126, "VEC2")
at["JOINTS_0"] = add_acc(J.astype("<u1"), 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(W.astype("<f4"), 5126, "VEC4")
pr["indices"] = add_acc(I.ravel().astype("<u2"), 5123, "SCALAR")
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)