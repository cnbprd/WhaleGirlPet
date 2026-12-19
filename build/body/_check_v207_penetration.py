# v207 穿模定量体检（只读 v205 VRM，不改资产）：三角面相交（MT 边-三角）+ 表面最近顶点距
# 检查对：尾(m4 p0) × 裙/围裙/下摆(m6 p3/p7/p1, m13 p0)；头发(m5 p0) × 肩部/上身(m6 p0 指定 comp, m14 p0)
import json, struct, sys, io, numpy as np
from collections import Counter
from scipy.spatial import cKDTree
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v205_ribbonspring.vrm"
OUT = r"F:\WhaleGirlPet\build\route_b\v207_penetration_report.txt"
lines = []
def P(s=""):
    print(s); lines.append(s)
d = open(SRC, "rb").read(); jl = struct.unpack_from("<I", d, 12)[0]; js = json.loads(d[20:20+jl]); b = d[20+jl+8:]
acc = js["accessors"]; bvs = js["bufferViews"]; CT = {5121:"u1",5123:"<u2",5125:"<u4",5126:"<f4"}; NC = {"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}
def rd(ai):
    a = acc[ai]; bv = bvs[a["bufferView"]]; o = bv.get("byteOffset",0) + a.get("byteOffset",0)
    dt = np.dtype(CT[a["componentType"]]); n = NC[a["type"]]; st = bv.get("byteStride",0) or dt.itemsize*n
    return np.ndarray((a["count"],n), dtype=dt, buffer=b, offset=o, strides=(st, dt.itemsize)).copy()
def prim(mi, pi):
    pr = js["meshes"][mi]["primitives"][pi]
    Pm = rd(pr["attributes"]["POSITION"]).astype(np.float64); I = rd(pr["indices"]).ravel().astype(int).reshape(-1,3)
    return Pm, I
def labels(Pm, I):
    nv = len(Pm); par = np.arange(nv)
    def find(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for a, bb, c in I:
        ra, rb, rc = find(a), find(bb), find(c); par[rb] = ra; par[find(rc)] = ra
    return np.array([find(i) for i in range(nv)])
def subset(mi, pi, comps=None):
    Pm, I = prim(mi, pi)
    if comps is not None:
        lab = labels(Pm, I)
        mask = np.isin(lab[I[:,0]], comps)
        I = I[mask]
    return Pm, I
def tri_arrays(Pm, I):
    T = Pm[I]  # (nt,3,3)
    return T, T.min(1), T.max(1)
def seg_tri(p, q, v0, e1, e2):
    # Möller–Trumbore, p/q (K,3)
    dirv = q - p; h = np.cross(dirv, e2); a = (e1*h).sum(1)
    ok = np.abs(a) > 1e-12
    f = np.where(ok, 1.0/np.where(ok, a, 1.0), 0.0)
    s = p - v0; u = f*(s*h).sum(1)
    qv = np.cross(s, e1); v = f*(dirv*qv).sum(1) if False else f*((dirv*qv).sum(1))
    t = f*(e2*qv).sum(1)
    hit = ok & (u >= -1e-9) & (v >= -1e-9) & (u+v <= 1+1e-9) & (t >= -1e-9) & (t <= 1+1e-9)
    return hit
def crossings(A, B, label):
    PmA, IA = A; PmB, IB = B
    TA, aminA, amaxA = tri_arrays(PmA, IA); TB, aminB, amaxB = tri_arrays(PmB, IB)
    eps = 1e-6
    cand_i = []; cand_j = []
    for i in range(len(IA)):
        m = np.all(aminA[i] <= amaxB + eps, 1) & np.all(amaxA[i] >= aminB - eps, 1)
        js_ = np.nonzero(m)[0]
        if len(js_):
            cand_i.append(np.full(len(js_), i)); cand_j.append(js_)
    if not cand_i:
        P(f"[{label}] A tris={len(IA)} B tris={len(IB)} AABB候选对=0 交叉对=0"); return
    ci = np.concatenate(cand_i); cj = np.concatenate(cand_j)
    ta = TA[ci]; tb = TB[cj]
    h0 = np.zeros(len(ci), bool)
    for e in range(3):
        p = ta[:,e]; q = ta[:,(e+1)%3]
        h0 |= seg_tri(p, q, tb[:,0], tb[:,1]-tb[:,0], tb[:,2]-tb[:,0])
    h1 = np.zeros(len(ci), bool)
    for e in range(3):
        p = tb[:,e]; q = tb[:,(e+1)%3]
        h1 |= seg_tri(p, q, ta[:,0], ta[:,1]-ta[:,0], ta[:,2]-ta[:,0])
    hit = h0 | h1
    ui = np.unique(ci[hit]); uj = np.unique(cj[hit])
    P(f"[{label}] A tris={len(IA)} B tris={len(IB)} AABB候选对={len(ci)} 交叉对={int(hit.sum())} (A边穿B={int(h0.sum())} B边穿A={int(h1.sum())}) 涉及A三角={len(ui)} 涉及B三角={len(uj)}")
    if hit.sum():
        # 交叉位置簇：按 A 三角质心统计
        ca = TA[ci[hit]].mean(1)
        P(f"     交叉点A质心范围 x[{ca[:,0].min():+.3f},{ca[:,0].max():+.3f}] y[{ca[:,1].min():.3f},{ca[:,1].max():.3f}] z[{ca[:,2].min():+.3f},{ca[:,2].max():+.3f}]")
        P(f"     交叉点A质心均值 ({ca[:,0].mean():+.3f},{ca[:,1].mean():.3f},{ca[:,2].mean():+.3f})")
        # 深度代理：交叉边两端点相对对方三角平面的 |有符号距| 较大者
        def depth(p0, p1, tri):
            n = np.cross(tri[:,1]-tri[:,0], tri[:,2]-tri[:,0]); ln = np.linalg.norm(n, axis=1); n = n/np.maximum(ln,1e-15)[:,None]
            s0 = np.abs((n*(p0-tri[:,0])).sum(1)); s1 = np.abs((n*(p1-tri[:,0])).sum(1))
            return np.maximum(s0, s1)
        dd = []
        for e in range(3):
            m = h0
            dd.append(depth(ta[m,e], ta[m,(e+1)%3], tb[m]))
            dd.append(depth(tb[m,e], tb[m,(e+1)%3], ta[m]))
        dd = np.concatenate(dd)
        P(f"     穿透深度代理(穿出边远端到对方平面距) n={len(dd)} 中位 {np.median(dd)*1000:.1f} mm 最大 {dd.max()*1000:.1f} mm")
def clearance(A, B, label, bands=None):
    PmA, IA = A; PmB, IB = B
    vA = PmA[np.unique(IA)]; vB = PmB[np.unique(IB)]
    tr = cKDTree(vB); dist, _ = tr.query(vA)
    P(f"[{label}] 表面最近顶点距: min {dist.min()*1000:.1f} mm  p5 {np.percentile(dist,5)*1000:.1f} mm  中位 {np.median(dist)*1000:.1f} mm (A 顶点 {len(vA)} / B 顶点 {len(vB)})")
    if bands is not None:
        for nm, sel in bands:
            s = sel(vA)
            if s.sum(): P(f"     {nm}: n={int(s.sum())} min {dist[s].min()*1000:.1f} mm 中位 {np.median(dist[s])*1000:.1f} mm")

P("== v207 静态穿模定量（v205 VRM 绑定姿，单层布壳，用三角面交叉计数；深度为代理量）==")
tail = subset(4, 0)
skirt_body = subset(6, 3); hem_band = subset(6, 7); apron = subset(6, 1); lace = subset(13, 0)
for nm, B in [("尾×裙身 m6p3", skirt_body), ("尾×围裙 m6p1", apron), ("尾×下摆饰带 m6p7", hem_band), ("尾×下摆蕾丝 m13", lace)]:
    crossings(tail, B, nm)
    clearance(tail, B, nm)
P("")
hair = subset(5, 0)
tb = subset(6, 0, comps=[4359, 3460, 9030, 9056, 9232, 14748])
m14 = subset(14, 0)
for nm, B in [("发×上身/肩荷叶/袖泡 m6p0[4359,3460,9030,9056,9232,14748]", tb), ("发×m14", m14)]:
    crossings(hair, B, nm)
    clearance(hair, B, nm)
io.open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("written", OUT)