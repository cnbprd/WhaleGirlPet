# -*- coding: utf-8 -*-
"""v168 诊断: 量化腿部皮肤相对长袜筒的径向穿透, 定位粉块来源"""
import json, struct
import numpy as np

VRM = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v168_stocking.vrm"
b = open(VRM, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]
j = json.loads(b[20:20 + jl])
bo = 20 + jl + 8
bl = struct.unpack_from("<I", b, 20 + jl)[0]
bn = b[bo:bo + bl]
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}
NC = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}


def acc(ai):
    a = j["accessors"][ai]
    bv = j["bufferViews"][a["bufferView"]]
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    n = a["count"] * NC[a["type"]]
    return np.frombuffer(bn, dtype=CT[a["componentType"]], count=n, offset=off).reshape(a["count"], -1)


# 长袜 mesh12
m12 = j["meshes"][12]["primitives"][0]
P = acc(m12["attributes"]["POSITION"]).astype(float)
IDX = acc(m12["indices"]).ravel().astype(np.int32)
print("stocking verts", len(P), "tris", len(IDX) // 3)

# 腿部皮肤: mesh0 prim0 的 c5/c7 (按 y 0.135-0.97 且 |x| 适中筛)
m0 = j["meshes"][0]["primitives"][0]
PB = acc(m0["attributes"]["POSITION"]).astype(float)
LEG = (PB[:, 1] > 0.12) & (PB[:, 1] < 0.98) & (np.abs(PB[:, 0]) > 0.02) & (np.abs(PB[:, 0]) < 0.16) & (np.abs(PB[:, 2]) < 0.15)
Q = PB[LEG]
print("leg skin verts", len(Q))

# 长袜解析椭圆: 从顶部/底部反推不可靠, 直接用最近三角面判定
def nearest_signed(p):
    v0 = P[IDX[0::3]]; v1 = P[IDX[1::3]]; v2 = P[IDX[2::3]]
    c = (v0 + v1 + v2) / 3.0
    d = ((c - p) ** 2).sum(1)
    k = np.argmin(d)
    # 平面投影
    a, bb, cc = v0[k], v1[k], v2[k]
    n = np.cross(bb - a, cc - a)
    n /= (np.linalg.norm(n) + 1e-12)
    s = np.dot(p - a, n)
    # 面法线方向是否朝外: 用三角面中心相对该层轴心的径向
    return s, np.linalg.norm(c[k] - p)

bad = []
for p in Q:
    s, dist = nearest_signed(p)
    if s > 0.0015 and dist < 0.30:
        bad.append((p[0], p[1], p[2], s, dist))
bad = np.array(bad) if bad else np.zeros((0, 5))
print("skin verts outside stocking (>1.5mm):", len(bad))
if len(bad):
    for lo in np.arange(0.10, 0.98, 0.10):
        m = (bad[:, 1] >= lo) & (bad[:, 1] < lo + 0.10)
        if m.sum():
            print(f"  y {lo:.2f}-{lo+0.10:.2f}: n={m.sum():4d} max_s={bad[m,3].max()*1000:.1f}mm  mean_s={bad[m,3].mean()*1000:.1f}mm  x[{bad[m,0].min():.3f},{bad[m,0].max():.3f}] z[{bad[m,2].min():.3f},{bad[m,2].max():.3f}]")