# v208 尾摆动运动学扫描（只读 v205 VRM）：按 v64 强输入饱和角方向（ax −12.5°, az ±14.3°）对 Tail01/02/03 链做 FK 摆尾，
# 每个方向把角度线性缩放到「尾网格顶点最大位移 = 96 mm（台账 9.6 cm 上界）」以及 1.5× 伸展档，再逐姿态重算交叉对与最近净空。
import json, struct, math, io, numpy as np
from scipy.spatial import cKDTree
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v205_ribbonspring.vrm"
OUT = r"F:\WhaleGirlPet\build\route_b\v208_tailsweep_report.txt"
L = []
def P(s=""):
    print(s); L.append(s)
d = open(SRC, "rb").read(); jl = struct.unpack_from("<I", d, 12)[0]; js = json.loads(d[20:20+jl]); b = d[20+jl+8:]
acc = js["accessors"]; bvs = js["bufferViews"]; CT = {5121:"u1",5123:"<u2",5125:"<u4",5126:"<f4"}; NC = {"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}
def rd(ai):
    a = acc[ai]; bv = bvs[a["bufferView"]]; o = bv.get("byteOffset",0) + a.get("byteOffset",0)
    dt = np.dtype(CT[a["componentType"]]); n = NC[a["type"]]; st = bv.get("byteStride",0) or dt.itemsize*n
    return np.ndarray((a["count"],n), dtype=dt, buffer=b, offset=o, strides=(st, dt.itemsize)).copy()
def prim(mi, pi):
    pr = js["meshes"][mi]["primitives"][pi]
    return rd(pr["attributes"]["POSITION"]).astype(np.float64), rd(pr["indices"]).ravel().astype(int).reshape(-1,3)
N = js["nodes"]
def world(i):
    m = np.eye(4)
    while True:
        t = N[i].get("translation",[0,0,0]); r = N[i].get("rotation",[0,0,0,1]); s = N[i].get("scale",[1,1,1]); x,y,z,w = r
        R = np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
        Lm = np.eye(4); Lm[:3,:3] = R*np.array(s); Lm[:3,3] = t; m = Lm@m
        if i not in PAR: break
        i = PAR[i]
    return m[:3,3]
PAR = {}
for i, n in enumerate(N):
    for c in n.get("children",[]): PAR[c] = i
P1 = world(205); P2 = world(206); P3 = world(207)
P("== v208 尾链 FK 摆动扫描（v205 绑定姿 + 运动学 FK；方向取自 v64 强输入饱和角，幅度标定到 9.6 cm 上界）==")
P(f"Tail01 {P1.round(4)} / Tail02 {P2.round(4)} / Tail03 {P3.round(4)}")
def Rx(a):
    c,s = math.cos(a), math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Rz(a):
    c,s = math.cos(a), math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def pose(Pm, J, W, ax, az):
    Rj = Rz(az)@Rx(ax); R1 = Rj; R2 = R1@Rj; R3 = R2@Rj
    p2 = P1 + R1@(P2-P1); p3 = p2 + R2@(P3-P2)
    out = np.zeros_like(Pm)
    for k in range(J.shape[1]):
        s = J[:,k]; w = W[:,k]
        for slot, (Rm, pv, pr) in ((185,(R1,P1,P1)), (186,(R2,p2,P2)), (187,(R3,p3,P3))):
            m = (s == slot) & (w > 0)
            if m.any(): out[m] += w[m,None]*(pv + (Pm[m]-pr)@Rm.T)
        m = ~np.isin(s, [185,186,187]) & (w > 0)
        if m.any(): out[m] += w[m,None]*Pm[m]
    return out
PmT, IT = prim(4, 0); pr4 = js["meshes"][4]["primitives"][0]
J = rd(pr4["attributes"]["JOINTS_0"]).astype(int); Wt = rd(pr4["attributes"]["WEIGHTS_0"]).astype(np.float64)
if Wt.max() > 1.001: Wt = Wt/255.0
Wt_raw = Wt.copy()
wsum = Wt.sum(1); P(f"尾权重行和：=1 的 {int((np.abs(wsum-1)<1e-3).sum())} 行，>1 的 {int((wsum>1.001).sum())} 行（最大 {wsum.max():.3f}），<1 的 {int((wsum<0.999).sum())} 行 —— FK 前按行和归一")
Wt = Wt/np.maximum(wsum, 1e-9)[:,None]
def crossings(TA, PmB, IB):
    TB = PmB[IB]; aminB = TB.min(1); amaxB = TB.max(1); aminA = TA.min(1); amaxA = TA.max(1); eps = 1e-6
    ci = []; cj = []
    for i in range(len(TA)):
        m = np.all(aminA[i] <= amaxB+eps,1) & np.all(amaxA[i] >= aminB-eps,1); j2 = np.nonzero(m)[0]
        if len(j2): ci.append(np.full(len(j2),i)); cj.append(j2)
    if not ci: return 0, None
    ci = np.concatenate(ci); cj = np.concatenate(cj); ta = TA[ci]; tb = TB[cj]
    def seg_tri(p, q):
        dirv = q-p; e1 = tb[:,1]-tb[:,0]; e2 = tb[:,2]-tb[:,0]; v0 = tb[:,0]; h = np.cross(dirv,e2); a = (e1*h).sum(1)
        ok = np.abs(a) > 1e-12; f = np.where(ok, 1.0/np.where(ok,a,1.0), 0.0); s = p-v0; u = f*(s*h).sum(1); qv = np.cross(s,e1)
        v = f*(dirv*qv).sum(1); t = f*(e2*qv).sum(1)
        return ok & (u >= -1e-9) & (v >= -1e-9) & (u+v <= 1+1e-9) & (t >= -1e-9) & (t <= 1+1e-9)
    hit = np.zeros(len(ci), bool)
    for e in range(3): hit |= seg_tri(ta[:,e], ta[:,(e+1)%3])
    for e in range(3):
        p = tb[:,e]; q = tb[:,(e+1)%3]; dirv = q-p; e1 = ta[:,1]-ta[:,0]; e2 = ta[:,2]-ta[:,0]; v0 = ta[:,0]
        h = np.cross(dirv,e2); a = (e1*h).sum(1); ok = np.abs(a) > 1e-12; f = np.where(ok,1.0/np.where(ok,a,1.0),0.0)
        s = p-v0; u = f*(s*h).sum(1); qv = np.cross(s,e1); v = f*(dirv*qv).sum(1); t = f*(e2*qv).sum(1)
        hit |= ok & (u >= -1e-9) & (v >= -1e-9) & (u+v <= 1+1e-9) & (t >= -1e-9) & (t <= 1+1e-9)
    return int(hit.sum()), (TA[ci[hit]].mean(1) if hit.any() else None)
B = {"裙身m6p3": prim(6,3), "围裙m6p1": prim(6,1), "下摆饰带m6p7": prim(6,7), "下摆蕾丝m13": prim(13,0), "女仆装m6p0": prim(6,0), "皮肤m0p0": prim(0,0)}
BT = {k: cKDTree(v[0][np.unique(v[1])]) for k, v in B.items()}
DIRS = [("ax−", -12.5, 0), ("az+", 0, 14.3), ("az−", 0, -14.3), ("ax−·az+", -12.5, 14.3), ("ax−·az−", -12.5, -14.3)]
for tag, target in [("96mm 上界", 0.096), ("144mm 1.5×伸展", 0.144)]:
    P(f"-- 标定档：{tag} --")
    for nm, ax0, az0 in DIRS:
        ax1, az1 = math.radians(ax0), math.radians(az0)
        Pv1 = pose(PmT, J, Wt, ax1, az1); disp1 = np.linalg.norm(Pv1-PmT, axis=1).max()
        k = target / disp1
        Pv = pose(PmT, J, Wt, ax1*k, az1*k); disp = np.linalg.norm(Pv-PmT, axis=1)
        TA = Pv[IT]; out = []
        for kk, (PmB, IB) in B.items():
            nc, ctr = crossings(TA, PmB, IB); dist = BT[kk].query(Pv)[0].min()*1000
            out.append(f"{kk}: 交叉{nc} 净空{dist:.1f}mm" + (f" @({ctr[:,0].mean():+.3f},{ctr[:,1].mean():.3f},{ctr[:,2].mean():+.3f})" if ctr is not None else ""))
        P(f"[{nm}] 角度缩放 k={k:.3f} (每关节 ax={ax0*k:+.2f}° az={az0*k:+.2f}°) 最大顶点位移 {disp.max()*1000:.1f} mm")
        P("   " + " | ".join(out))
io.open(OUT, "w", encoding="utf-8").write("\n".join(L)+"\n"); print("written", OUT)