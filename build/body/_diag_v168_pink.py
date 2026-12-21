# -*- coding: utf-8 -*-
"""v168 诊断C: 找出小腿后侧粉色块属于哪个 mesh/prim, 并采样其 UV 在图集上的颜色"""
import json, struct, io
import numpy as np
from PIL import Image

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

def img(i):
    im = j["images"][i]
    bv = j["bufferViews"][im["bufferView"]]
    off = bv.get("byteOffset", 0); ln = bv["byteLength"]
    return Image.open(io.BytesIO(bn[off:off + ln])).convert("RGB")

tex = img(22) if len(j["images"]) > 22 else None
T = np.array(tex) if tex else None
print("atlas", T.shape if T is not None else None)

REG = lambda p: (p[:, 1] > 0.20) & (p[:, 1] < 0.62) & (np.abs(p[:, 0]) < 0.08) & (p[:, 2] < 0.02)
for mi, m in enumerate(j["meshes"]):
    for pi, pr in enumerate(m["primitives"]):
        P = acc(pr["attributes"]["POSITION"]).astype(float)
        mk = REG(P)
        if mk.sum() < 3:
            continue
        uv = acc(pr["attributes"]["TEXCOORD_0"]).astype(float)[mk]
        mat = pr.get("material")
        mats = [j["materials"][mat].get("name")] if mat is not None else ["-"]
        # 采样颜色
        cols = ""
        if T is not None and mat == 6:
            xs = np.clip((uv[:, 0] % 1.0 * T.shape[1]).astype(int), 0, T.shape[1] - 1)
            ys = np.clip((uv[:, 1] % 1.0 * T.shape[0]).astype(int), 0, T.shape[0] - 1)
            c = T[ys, xs]
            cols = " colors=" + str(np.unique(c.reshape(-1, 3), axis=0)[:4].tolist())
        print(f"mesh{mi}({m.get('name')}) prim{pi} mat{mat}{mats} n={mk.sum():4d} "
              f"uvx[{uv[:,0].min():.3f},{uv[:,0].max():.3f}] uvy[{uv[:,1].min():.3f},{uv[:,1].max():.3f}] "
              f"y[{P[mk,1].min():.3f},{P[mk,1].max():.3f}] z[{P[mk,2].min():.3f},{P[mk,2].max():.3f}]{cols}")