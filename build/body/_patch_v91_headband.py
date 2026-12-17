import struct, json, numpy as np

src = r"F:\WhaleGirlPet\build\route_b\whale_girl_b1_maid_v90_stock_white.vrm"
dst = r"F:\WhaleGirlPet\build\route_b\whale_girl_b1_maid_v91_headband_ring.vrm"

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

# ---- prim0: 环绕头部的褶边发箍 ----
N = 48; ROWS = 5
zc = -0.022
y_base, y_top = 1.690, 1.772
rx0, rz0 = 0.104, 0.124
rx1, rz1 = 0.130, 0.152
teeth = 12
P = np.zeros((ROWS, N, 3)); TH = np.zeros((ROWS, N))
for k in range(N):
    th = 2 * np.pi * k / N
    ph = np.cos(teeth * th)
    ytop = y_top - 0.022 * (0.5 - 0.5 * ph)          # 齿峰高、齿谷低
    for r in range(ROWS):
        t = r / (ROWS - 1)
        rx = rx0 + (rx1 - rx0) * t ** 1.15 + 0.009 * np.sin(teeth * th) * t
        rz = rz0 + (rz1 - rz0) * t ** 1.15 + 0.009 * np.sin(teeth * th) * t
        y = y_base + (ytop - y_base) * t - 0.012 * np.cos(th)
        P[r, k] = [rx * np.sin(th), y, zc + rz * np.cos(th)]
        TH[r, k] = th
Pv = P.reshape(-1, 3)
# 法线：网格差分，朝外
Nr = np.zeros_like(P)
for r in range(ROWS):
    for k in range(N):
        du = P[r, (k + 1) % N] - P[r, (k - 1) % N]
        dv = P[min(r + 1, ROWS - 1), k] - P[max(r - 1, 0), k]
        n = np.cross(dv, du)
        if np.dot(n, [P[r, k, 0], 0, P[r, k, 2] - zc]) < 0: n = -n
        l = np.linalg.norm(n); Nr[r, k] = n / (l if l > 1e-12 else 1)
Nv = Nr.reshape(-1, 3)
UV = np.tile(np.array([[0.09375, 0.5]], dtype="<f4"), (len(Pv), 1))
tris = []
for r in range(ROWS - 1):
    for k in range(N):
        a = r * N + k; bb = r * N + (k + 1) % N; c = (r + 1) * N + (k + 1) % N; d = (r + 1) * N + k
        tris += [a, d, c, a, c, bb]   # 外法线方向
prim0 = make_prim(Pv, Nv, UV, np.array(tris))

# ---- prim1: 发箍底部藏青细带 + 脑后蓝蝴蝶结 ----
zb = zc
ringP = []; ringN = []
for k in range(N):
    th = 2 * np.pi * k / N
    for (t, off) in [(0.0, 0.003), (0.14, 0.003)]:
        rx = rx0 + (rx1 - rx0) * t ** 1.15 + off
        rz = rz0 + (rz1 - rz0) * t ** 1.15 + off
        y = y_base - 0.006 + (0.0 + 0.0) * t
        ringP.append([rx * np.sin(th), y, zc + rz * np.cos(th)])
        ringN.append([np.sin(th) / rz, 0.0, np.cos(th) / rx])
ringP = np.array(ringP); ringN = ringN / np.linalg.norm(ringN, axis=1, keepdims=True)
ringUV = np.tile(np.array([[0.40625, 0.5]], dtype="<f4"), (len(ringP), 1))
tris1 = []
for k in range(N):
    a = 2 * k; bb = 2 * ((k + 1) % N); c = bb + 1; d = a + 1
    tris1 += [a, d, c, a, c, bb]
# 蝴蝶结（背面 z 方向，位于发箍后侧）
yb = y_base + 0.012
ybz = zc - (rz0 + 0.004)
bw = 0.058; bh = 0.034; bd = 0.012
bow = [
    # 左环 / 右环 / 结 / 两条飘带（平面 XY 置于背面，略向前倾斜）
]
def quad(z, x0, y0, x1, y1):
    return [[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]]
def addquad(z, pts):
    base = len(ringP) + len(bowP)
    bowP.extend([[p[0], p[1], z] for p in pts]); bowN.extend([[0, 0, -1]] * 4)
    return [base, base + 1, base + 2, base, base + 2, base + 3]
bowP = []; bowN = []
zb2 = ybz - 0.004
# 左环（外宽内窄的梯形）
tris1 += addquad(zb2, [[-0.006, yb - 0.009], [-bw, yb + bh * 0.7], [-bw - 0.006, yb - bh * 0.85], [-0.006, yb + 0.011]])
# 右环
tris1 += addquad(zb2, [[0.006, yb + 0.011], [bw + 0.006, yb - bh * 0.85], [bw, yb + bh * 0.7], [0.006, yb - 0.009]])
# 中心结
tris1 += addquad(zb2 - 0.002, [[-0.012, yb - 0.016], [0.012, yb - 0.016], [0.012, yb + 0.018], [-0.012, yb + 0.018]])
# 左飘带
tris1 += addquad(zb2, [[-0.018, yb - 0.012], [-0.004, yb - 0.014], [-0.014, yb - 0.082], [-0.036, yb - 0.068]])
# 右飘带
tris1 += addquad(zb2, [[0.004, yb - 0.014], [0.018, yb - 0.012], [0.036, yb - 0.068], [0.014, yb - 0.082]])
P1 = np.vstack([ringP, np.array(bowP)])
N1 = np.vstack([ringN, np.array(bowN, dtype=float)])
UV1 = np.vstack([ringUV, np.tile(np.array([[0.40625, 0.5]], dtype="<f4"), (len(bowP), 1))])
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
print("v91 written", len(out), "prim0", len(Pv), "v", len(tris) // 3, "tri; prim1", len(P1), "v", len(tris1) // 3, "tri")