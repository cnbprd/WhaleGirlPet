# -*- coding: utf-8 -*-
"""v165 whalewise -- rebuild WhaleBadgeMesh (mesh11 p0, 123v/41tri) with smooth tessellation.
v164 badge close-up: 16-gon body fan + 10-gon belly + hexagon eye + hexagon droplet + 2 single-triangle tail thorns.
Keep exact silhouette params (blue z=0.2028, white overlays z=0.2038, droplet z=0.2057, all normals +z, joint1 weight1):
  body ellipse centre (-0.0084,1.01435) rx .04435 ry .02685 (64 seg fan)
  belly ellipse centre (-0.0127,1.0050) rx .0275 ry .0106 (40 seg fan)
  eye circle centre (-0.0317,1.0223) r .0042 (20 seg)
  droplet circle centre (-0.0129,1.0602) r .0043 (20 seg)
  dorsal fin: curved strip base (-0.0211,1.0393)-(0.0,1.0393) tip (-0.0149,1.0545)
  tail flukes: 8-step curved strips from base (A=(.0317,1.0166), C=(.0549,1.0185)) to tip B=(.0742,1.0450); lower mirror
"""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v164_buttonseat.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v165_whalewise.vrm"
b = open(SRC, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]; j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8
bl = struct.unpack_from("<I", b, 20 + jl)[0]; bn = bytearray(b[bo: bo + bl])
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NCc = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}


def add_acc(arr, ctype, atype, minmax=False):
    while len(bn) % 4: bn.append(0)
    o = len(bn); raw = arr.tobytes(); bn.extend(raw)
    j["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(raw)})
    a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": ctype, "count": int(len(arr)), "type": atype}
    if minmax: a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()
    j["accessors"].append(a); return len(j["accessors"]) - 1


U_BLUE, U_WHITE = 0.40625, 0.09375
Z_BODY, Z_OVER, Z_DROP = 0.2028, 0.2038, 0.2057
P, N, U, I = [], [], [], []


def vadd(x, y, z, u):
    P.append([x, y, z]); N.append([0.0, 0.0, 1.0]); U.append([u, 0.5]); return len(P) - 1


def fan(cx, cy, rx, ry, z, u, n, phase=0.0):
    c = vadd(cx, cy, z, u); ring = []
    for i in range(n):
        th = phase + 2 * np.pi * i / n
        ring.append(vadd(cx + rx * np.cos(th), cy + ry * np.sin(th), z, u))
    for i in range(n):
        I.append([c, ring[i], ring[(i + 1) % n]])


fan(-0.0084, 1.01435, 0.04435, 0.02685, Z_BODY, U_BLUE, 64)       # body
fan(-0.0127, 1.0054, 0.0258, 0.0098, Z_OVER, U_WHITE, 40)          # belly / mouth (shrunk 1.7mm so it stays inside body ellipse)
fan(-0.0317, 1.0223, 0.0042, 0.0042, Z_OVER, U_WHITE, 20)          # eye
fan(-0.0129, 1.0602, 0.0043, 0.0043, Z_DROP, U_BLUE, 20)           # droplet


def bez(p0, p1, p2, t):
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2


def fluke(A, C, B, bulge, ctrl2, n=8):
    A = np.array(A, float); C = np.array(C, float); B = np.array(B, float)
    m1 = (A + B) / 2 + np.array(bulge); m2 = (C + B) / 2 + np.array(ctrl2)
    rows = []
    for k in range(n + 1):
        t = k / n
        q1 = bez(A, m1, B, t); q2 = bez(C, m2, B, t)
        rows.append((vadd(q1[0], q1[1], Z_BODY, U_BLUE), vadd(q2[0], q2[1], Z_BODY, U_BLUE)))
    for k in range(n):
        a, c = rows[k]; b2, d = rows[k + 1]
        # orientation: (a,c,b2) and (c,d,b2) should face +z; verify once then keep
        I.append([a, c, b2]); I.append([c, d, b2])


# dorsal fin: original tri (-0.0211,1.0393)-(0.0,1.0393)-tip(-0.0149,1.0545); slight sweep
fluke((-0.0211, 1.0393), (0.0000, 1.0393), (-0.0149, 1.0545), (-0.0028, 0.0008), (0.0022, -0.0006))
fluke((0.0317, 1.0166), (0.0549, 1.0185), (0.0742, 1.0450), (-0.0050, 0.0075), (0.0035, -0.0030))
fluke((0.0317, 1.0166), (0.0549, 1.0147), (0.0739, 0.9829), (-0.0050, -0.0075), (0.0035, 0.0030))

P = np.array(P, "<f4"); N = np.array(N, "<f4"); U = np.array(U, "<f4"); I = np.array(I, int)
# winding check: all triangles must have +z cross product
va, vb, vc = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]
cz = np.cross(vb - va, vc - va)[:, 2]
bad = int((cz <= 0).sum()); I[cz <= 0] = I[cz <= 0][:, [0, 2, 1]]
print("verts", len(P), "tris", len(I), "flipped tris", bad)

pr = j["meshes"][11]["primitives"][0]; at = pr["attributes"]
Jv = np.tile(np.array([[1, 0, 0, 0]], np.uint8), (len(P), 1)); Wv = np.tile(np.array([[1, 0, 0, 0]], "<f4"), (len(P), 1))
at["POSITION"] = add_acc(P, 5126, "VEC3", True)
at["NORMAL"] = add_acc(N, 5126, "VEC3")
at["TEXCOORD_0"] = add_acc(U, 5126, "VEC2")
at["JOINTS_0"] = add_acc(Jv, 5121, "VEC4")
at["WEIGHTS_0"] = add_acc(Wv, 5126, "VEC4")
pr["indices"] = add_acc(I.ravel().astype("<u2"), 5123, "SCALAR")
j["buffers"][0]["byteLength"] = len(bn)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
tot = 12 + 8 + len(js) + 8 + len(bn)
open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
print("wrote", DST)