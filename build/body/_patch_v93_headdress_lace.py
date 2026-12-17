import struct, json, numpy as np

src = r"F:\WhaleGirlPet\build\route_b\whale_girl_b1_maid_v90_stock_white.vrm"
dst = r"F:\WhaleGirlPet\build\route_b\whale_girl_b1_maid_v93_headdress_lace.vrm"

b = open(src, "rb").read()
off = 12
jl, jt = struct.unpack_from("<I4s", b, off)
j = json.loads(b[off + 8:off + 8 + jl])
bo = off + 8 + jl
bl, bt = struct.unpack_from("<I4s", b, bo)
bn = bytearray(b[bo + 8:bo + 8 + bl])

def add_acc(data, ctype, atype, minmax=False):
    while len(bn) % 4: bn.append(0)
    o = len(bn); raw = data.tobytes(); bn.extend(raw)
    j["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(raw)})
    a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": ctype, "count": len(data), "type": atype}
    if minmax: a["min"] = data.min(0).tolist(); a["max"] = data.max(0).tolist()
    j["accessors"].append(a); return len(j["accessors"]) - 1

def make_prim(P, Nn, UV, idx, mat=6):
    n = len(P)
    A = {}
    A["POSITION"] = add_acc(P.astype("<f4"), 5126, "VEC3", True)
    A["NORMAL"] = add_acc(Nn.astype("<f4"), 5126, "VEC3")
    A["TEXCOORD_0"] = add_acc(UV.astype("<f4"), 5126, "VEC2")
    A["JOINTS_0"] = add_acc(np.tile(np.array([[9, 0, 0, 0]], dtype="<u2"), (n, 1)), 5123, "VEC4")
    A["WEIGHTS_0"] = add_acc(np.tile(np.array([[1, 0, 0, 0]], dtype="<f4"), (n, 1)), 5126, "VEC4")
    ii = add_acc(idx.astype("<u2"), 5123, "SCALAR")
    return {"attributes": A, "indices": ii, "material": mat}

# ============ 女仆头饰：耳到耳架在头顶的白色荷叶边发箍（冠状面拱形，2D 壳） ============
yc, ax, ay = 1.632, 0.120, 0.128
PHI = 1.36
NA = 65
ZW = [-0.060, -0.038, -0.014, 0.010, 0.032]   # 发箍前后宽度 9.2cm（略偏后）
WZ = [0.20, 0.72, 1.0, 0.72, 0.20]            # 宽度方向鼓起的褶边截面：两侧贴头、中间隆起
teeth = 7
Hbase, Hamp = 0.024, 0.026

def arch_pt(phi, rr, z):
    return [ax * np.sin(phi) * rr, yc + ay * np.cos(phi) * rr, z]

# 双层错位荷叶边：外层=主褶(phase 0)，内层=错半齿的次级蕾丝(phase π，略矮略窄略靠后)
layers = [
    dict(phase=0.0,        rr_off=0.0,   zscale=0.90, zshift=0.004, wz=[0.20, 0.72, 1.0, 0.72, 0.20], hs=1.0,  base=0.008, amp=Hamp),
    dict(phase=np.pi,      rr_off=0.006, zscale=0.78, zshift=-0.004, wz=[0.12, 0.60, 0.94, 0.60, 0.12], hs=0.74, base=0.006, amp=Hamp * 0.80),
]
allP = []; allN = []; allTris = []; base_v = 0
for ly in layers:
    P = np.zeros((NA, len(ZW), 3))
    for i in range(NA):
        phi = -PHI + 2 * PHI * i / (NA - 1)
        win = np.clip(np.cos(phi / PHI * (np.pi / 2)), 0, 1) ** 1.5
        ph = np.cos(teeth * phi * np.pi / PHI + ly["phase"])
        h = ly["base"] + (Hbase * ly["hs"] + ly["amp"] * (0.5 - 0.5 * ph)) * win
        for k, z in enumerate(ZW):
            zz = -0.014 + (z + 0.014) * ly["zscale"] + ly["zshift"]
            rr = 1.0 + 0.004 + (h / ay) * ly["wz"][k] + ly["rr_off"]
            P[i, k] = arch_pt(phi, rr, zz)
    Nr = np.zeros_like(P)
    for i in range(NA):
        for k in range(len(ZW)):
            di = P[min(i + 1, NA - 1), k] - P[max(i - 1, 0), k]
            dk = P[i, min(k + 1, len(ZW) - 1)] - P[i, max(k - 1, 0)]
            n = np.cross(di, dk)
            l = np.linalg.norm(n)
            if l < 1e-12: continue
            n = n / l
            out = np.array([P[i, k, 0], P[i, k, 1] - yc, 0.0])
            if np.dot(n, out) < 0: n = -n
            Nr[i, k] = n
    def vi(i, k): return base_v + i * len(ZW) + k
    for i in range(NA - 1):
        for k in range(len(ZW) - 1):
            a, b_, c, d = vi(i, k), vi(i + 1, k), vi(i + 1, k + 1), vi(i, k + 1)
            allTris += [a, b_, c, a, c, d]
    allP.append(P.reshape(-1, 3)); allN.append(Nr.reshape(-1, 3)); base_v += NA * len(ZW)
Pv = np.vstack(allP); Nv = np.vstack(allN)
UV = np.tile(np.array([[0.09375, 0.5]], dtype="<f4"), (len(Pv), 1))
tris = allTris
prim0 = make_prim(Pv, Nv, UV, np.array(tris))

# ============ prim1：底边藏青细滚边 + 脑后蝴蝶结 ============
P1 = []; N1 = []; UV1 = []; tris1 = []
cols = 33; Zw = [-0.040, -0.016, 0.008]
for i in range(cols):
    phi = -1.20 + 2.40 * i / (cols - 1)
    rr = 1.0 + 0.004 + 0.006 / ay
    for k, z in enumerate(Zw):
        P1.append(arch_pt(phi, rr, z)); N1.append([np.sin(phi), np.cos(phi), 0.0]); UV1.append([0.40625, 0.5])
def v1(i, r): return i * len(Zw) + r
for i in range(cols - 1):
    for r in range(len(Zw) - 1):
        a, b_, c, d = v1(i, r), v1(i + 1, r), v1(i + 1, r + 1), v1(i, r + 1)
        tris1 += [a, b_, c, a, c, d]
def addquad(z, pts, nx, ny, nz):
    base = len(P1)
    for x, y in pts:
        P1.append([x, y, z]); N1.append([nx, ny, nz]); UV1.append([0.40625, 0.5])
    tris1.extend([base, base + 1, base + 2, base, base + 2, base + 3])
yb = 1.700; zb = -0.088; bw = 0.052; bh = 0.032
addquad(zb, [[-0.006, yb - 0.009], [-bw, yb + bh * 0.7], [-bw - 0.006, yb - bh * 0.85], [-0.006, yb + 0.011]], 0, 0, -1)
addquad(zb, [[0.006, yb + 0.011], [bw + 0.006, yb - bh * 0.85], [bw, yb + bh * 0.7], [0.006, yb - 0.009]], 0, 0, -1)
addquad(zb - 0.002, [[-0.011, yb - 0.014], [0.011, yb - 0.014], [0.011, yb + 0.016], [-0.011, yb + 0.016]], 0, 0, -1)
addquad(zb, [[-0.016, yb - 0.011], [-0.004, yb - 0.013], [-0.013, yb - 0.070], [-0.032, yb - 0.058]], 0, 0, -1)
addquad(zb, [[0.004, yb - 0.013], [0.016, yb - 0.011], [0.032, yb - 0.058], [0.013, yb - 0.070]], 0, 0, -1)
P1 = np.array(P1); N1 = np.array(N1); UV1 = np.array(UV1, dtype="<f4")
prim1 = make_prim(P1, N1, UV1, np.array(tris1))

j["meshes"][7]["primitives"] = [prim0, prim1]
j["buffers"][0]["byteLength"] = len(bn)

out = bytearray()
out += struct.pack("<4sII", b"glTF", 2, 0)
jb = json.dumps(j, separators=(",", ":")).encode("utf-8"); jb += b" " * ((4 - len(jb) % 4) % 4)
out += struct.pack("<I4s", len(jb), b"JSON") + jb
out += struct.pack("<I4s", len(bn), b"BIN\x00") + bn
struct.pack_into("<I", out, 8, len(out))
open(dst, "wb").write(out)
print("v93 written", len(out), "prim0", len(Pv), "v", len(tris) // 3, "tri; prim1", len(P1), "v", len(tris1) // 3, "tri")