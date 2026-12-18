# -*- coding: utf-8 -*-
"""v164 buttonseat -- seat the 6 apron buttons (mesh6 p4, 90v) on the bib surface (mesh6 p1) +3mm.
v163 close-up: buttons sit on a near-vertical plane z 0.189..0.208 while the bib slopes z 0.15->0.218;
bottom buttons float ~2.3cm in front of cloth, top button is buried behind bib fold (half-moon).
Per-button: z_front = max bib z within 2.2cm radius of button centre (x,y); shift comp in z so zmax = z_front + 0.003.
"""
import json, struct
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v163_cuffjunk.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v164_buttonseat.vrm"
b = open(SRC, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]; j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8
bl = struct.unpack_from("<I", b, 20 + jl)[0]; bn = bytearray(b[bo: bo + bl])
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


PB = acc(j["meshes"][6]["primitives"][1]["attributes"]["POSITION"]).astype(float)
PR = j["meshes"][6]["primitives"][4]; at = PR["attributes"]
P = acc(at["POSITION"]).astype(float); I = acc(PR["indices"]).ravel().reshape(-1, 3).astype(int)
g = coo_matrix((np.ones(len(I) * 3), (np.concatenate([I[:, 0], I[:, 1], I[:, 2]]), np.concatenate([I[:, 1], I[:, 2], I[:, 0]]))), shape=(len(P), len(P)))
nc, lab = connected_components(g, directed=False)
print("buttons comps", nc, "verts", len(P))
for c in range(nc):
    q = np.where(lab == c)[0]; Q = P[q]; cx, cy = Q[:, 0].mean(), Q[:, 1].mean()
    near = (np.abs(PB[:, 0] - cx) < 0.022) & (np.abs(PB[:, 1] - cy) < 0.016)
    zf = PB[near, 2].max()
    dz = (zf + 0.003) - Q[:, 2].min()
    P[q, 2] += dz
    print("  ctr (%.3f,%.3f) bib_z=%.4f old_zmax=%.4f dz=%+.4f new_z %.4f..%.4f" % (cx, cy, zf, Q[:, 2].max() - dz, dz, P[q, 2].min(), P[q, 2].max()))
at["POSITION"] = add_acc(P.astype("<f4"), 5126, "VEC3", True)
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)