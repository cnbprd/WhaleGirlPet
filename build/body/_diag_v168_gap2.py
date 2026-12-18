# -*- coding: utf-8 -*-
"""v168 诊断B: 按长袜环(30层x24列)重建椭圆, 精确判定皮肤径向越界"""
import json, struct
import numpy as np

VRM = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v168_stocking.vrm"
b = open(VRM, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]
j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8
bl = struct.unpack_from("<I", b, 20 + jl)[0]; bn = b[bo:bo + bl]
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NC = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}
def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bn, dtype=CT[a["componentType"]], count=a["count"] * NC[a["type"]], offset=off).reshape(a["count"], -1)

P = acc(j["meshes"][12]["primitives"][0]["attributes"]["POSITION"]).astype(float)
PB = acc(j["meshes"][0]["primitives"][0]["attributes"]["POSITION"]).astype(float)

NROW, NCOL = P.shape[0] // 48, 24
def rings(side_sign):
    """side_sign=+1 取 x>0 半边"""
    idx = np.arange(P.shape[0])
    sub = P[(P[:, 0] * side_sign) > 0]
    # 环序: 每 NCOL 顶点一层, 按 y 排序分组
    order = np.argsort(-sub[:, 1], kind="stable")
    s = sub[order]
    return s.reshape(-1, NCOL, 3)
RL, RR = rings(1), rings(-1)
print("rings", RL.shape, RR.shape, "levels y", RL[0][:, 1].mean(), RL[-1][:, 1].mean())

def test(side_sign):
    R = RL if side_sign > 0 else RR
    yc = R[:, :, 1].mean(1)
    cx = np.median(R[:, :, 0], 1); cz = np.median(R[:, :, 2], 1)
    res = []
    m = (PB[:, 0] * side_sign > 0.012) & (PB[:, 1] > 0.13) & (PB[:, 1] < 0.95) & (np.abs(PB[:, 0]) < 0.16) & (np.abs(PB[:, 2]) < 0.14)
    for p in PB[m]:
        li = int(np.argmin(np.abs(yc - p[1])))
        r = R[li]
        th = np.arctan2(r[:, 2] - cz[li], r[:, 0] - cx[li])
        rr = np.hypot(r[:, 0] - cx[li], r[:, 2] - cz[li])
        o = np.argsort(th); th, rr = th[o], rr[o]
        tp = np.arctan2(p[2] - cz[li], p[0] - cx[li])
        rp = np.hypot(p[0] - cx[li], p[2] - cz[li])
        rlim = np.interp(tp, th, rr, period=2 * np.pi)
        res.append((p[1], rp - rlim, li, np.degrees(tp)))
    return np.array(res)

for s, name in ((1, "L"), (-1, "R")):
    a = test(s)
    over = a[a[:, 1] > 0.002]
    print(f"[{name}] verts={len(a)} 越界>2mm: {len(over)}  max={over[:,1].max()*1000 if len(over) else 0:.1f}mm")
    for lo in np.arange(0.15, 0.95, 0.10):
        mm = over[(over[:, 0] >= lo) & (over[:, 0] < lo + 0.10)]
        if len(mm):
            print(f"   y {lo:.2f}-{lo+0.10:.2f} n={len(mm):3d} max={mm[:,1].max()*1000:5.1f}mm  angle[{mm[:,3].min():.0f},{mm[:,3].max():.0f}]")