import struct, json, numpy as np

src = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v93_headdress_lace.vrm"
dst = r"F:\WhaleGirlPet\build\route_b\whale_girl_b1_maid_v94_apron_lace.vrm"

b = open(src, "rb").read()
off = 12
jl, jt = struct.unpack_from("<I4s", b, off)
j = json.loads(b[off + 8:off + 8 + jl])
bo = off + 8 + jl
bl, bt = struct.unpack_from("<I4s", b, bo)
bn = bytearray(b[bo + 8:bo + 8 + bl])

def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]
    n = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}[a["type"]]
    dt = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}[a["componentType"]]
    o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bn, dtype=dt, count=a["count"] * n, offset=o).reshape(a["count"], n).copy()

def add_acc(data, ctype, atype, minmax=False):
    while len(bn) % 4: bn.append(0)
    o = len(bn); raw = data.tobytes(); bn.extend(raw)
    j["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(raw)})
    a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": ctype, "count": len(data), "type": atype}
    if minmax: a["min"] = data.min(0).tolist(); a["max"] = data.max(0).tolist()
    j["accessors"].append(a); return len(j["accessors"]) - 1

mi = 6
node = [n for n in j["nodes"] if n.get("mesh") == mi][0]
tr = np.array(node.get("translation", [0, 0, 0]))
pr1 = j["meshes"][mi]["primitives"][1]
P_ap = acc(pr1["attributes"]["POSITION"]) + tr
E = P_ap[(P_ap[:, 1] < 0.778) & (P_ap[:, 2] > 0.04)]
coef = np.polyfit(E[:, 0], E[:, 2], 4)

def zpoly(x):
    return np.polyval(coef, x)

# 围裙下摆白色扇贝蕾丝：沿下摆曲线 x∈[-0.242,0.242] 向下垂 3~5cm，10 齿扇贝边，微向前鼓
NS = 161; ROWS = 3
teeth = 10
scale = 0.238 / 0.242
P = np.zeros((NS, ROWS, 3))
for i in range(NS):
    s = -1.0 + 2.0 * i / (NS - 1)
    x = 0.242 * s * scale
    shape = 0.5 + 0.5 * np.cos(teeth * np.pi * s)   # 齿峰=1 下垂最多，齿谷=0
    drop = 0.016 + 0.030 * shape
    for r, u in enumerate([0.0, 0.5, 1.0]):
        yy = 0.790 - drop * u
        zz = zpoly(x) + 0.020 + 0.012 * u + 0.0035 * np.sin(teeth * np.pi * s) * u + 0.006 * u * (1 - s * s)
        xx = x * (1.0 + 0.055 * u)
        P[i, r] = [xx, yy, zz]
# 局部坐标（mesh 节点 translation 为 ty）
P_loc = P - tr
Pv = P_loc.reshape(-1, 3)
Nr = np.zeros_like(P)
for i in range(NS):
    for r in range(ROWS):
        di = P[min(i + 1, NS - 1), r] - P[max(i - 1, 0), r]
        dr = P[i, min(r + 1, ROWS - 1)] - P[i, max(r - 1, 0)]
        n = np.cross(di, dr)
        l = np.linalg.norm(n)
        if l < 1e-12: continue
        n = n / l
        if n[2] < 0: n = -n
        # 压低横向/纵向阴影分量，保留少量几何起伏的明暗，让白蕾丝与围裙有柔和层次
        pass  # 保留几何法线，扇贝褶皱产生柔和灰阶层次
        Nr[i, r] = n
Nv = Nr.reshape(-1, 3)
UV = np.tile(np.array([[0.09375, 0.5]], dtype="<f4"), (len(Pv), 1))
nV = len(Pv)
def vi(i, r): return i * ROWS + r
tris = []
for i in range(NS - 1):
    for r in range(ROWS - 1):
        a, b_, c, d = vi(i, r), vi(i + 1, r), vi(i + 1, r + 1), vi(i, r + 1)
        tris += [a, b_, c, a, c, d]
idx = np.array(tris, dtype="<u2")
A = {}
A["POSITION"] = add_acc(Pv.astype("<f4"), 5126, "VEC3", True)
A["NORMAL"] = add_acc(Nv.astype("<f4"), 5126, "VEC3")
A["TEXCOORD_0"] = add_acc(UV, 5126, "VEC2")
A["JOINTS_0"] = add_acc(np.tile(np.array([[0, 0, 0, 0]], dtype="<u2"), (nV, 1)), 5123, "VEC4")
A["WEIGHTS_0"] = add_acc(np.tile(np.array([[1, 0, 0, 0]], dtype="<f4"), (nV, 1)), 5126, "VEC4")
ii = add_acc(idx, 5123, "SCALAR")
prim_lace = {"attributes": A, "indices": ii, "material": 6}
j["meshes"][mi]["primitives"].append(prim_lace)
j["buffers"][0]["byteLength"] = len(bn)

out = bytearray()
out += struct.pack("<4sII", b"glTF", 2, 0)
jb = json.dumps(j, separators=(",", ":")).encode("utf-8"); jb += b" " * ((4 - len(jb) % 4) % 4)
out += struct.pack("<I4s", len(jb), b"JSON") + jb
out += struct.pack("<I4s", len(bn), b"BIN\x00") + bn
struct.pack_into("<I", out, 8, len(out))
open(dst, "wb").write(out)
print("v94 written", len(out), "aprón lace prim", nV, "v", len(idx) // 3, "tri; y", P_loc[:, :, 1].min().round(3), P_loc[:, :, 1].max().round(3), "z", P_loc[:, :, 2].min().round(3), P_loc[:, :, 2].max().round(3))