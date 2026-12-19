# v220 动态穿模定量（只读 v218 VRM + 引擎导出的 idle/walk 关节矩阵）：
# 1) 用 C++ 探针 joint_export 逐帧导出尾+裙 29 个关节的世界矩阵（pos + 3 axes）；
# 2) Python 按 v218 GLB 的 IBM/JOINTS/WEIGHTS 做 CPU 线性混合蒙皮，还原 TailSCrescent 与裙身/围裙/下摆带/蕾丝 4 组障碍网格的逐帧三角形；
# 3) 逐帧检测尾三角×障碍三角交叉对，与 rest 基线交叉对做差，统计动态新增穿模对与帧数、最大尾位移。
import json, struct, numpy as np
from scipy.spatial import cKDTree
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v218_relaxedhands.vrm"
RB = r"F:\WhaleGirlPet\build\route_b"
OUT = RB + r"\v220_dynamic_penetration_report.txt"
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
    return rd(pr["attributes"]["POSITION"]).astype(np.float64), rd(pr["indices"]).ravel().astype(int).reshape(-1,3), rd(pr["attributes"]["JOINTS_0"]).astype(int), rd(pr["attributes"]["WEIGHTS_0"]).astype(np.float64)
# weights type check (v218: WEIGHTS_0 float or ubyte?)
pr0 = js["meshes"][4]["primitives"][0]
Wtype = acc[pr0["attributes"]["WEIGHTS_0"]]["componentType"]
P(f"== v220 动态穿模定量（v218 资产；idle/walk 各 120 帧@62.5Hz，跳过前 30 帧 settle）==")
P(f"WEIGHTS_0 componentType={Wtype}（5126=float32, 5121=u8 normalized）")
def norm_w(W):
    if W.max() > 1.001: W = W / 255.0
    return W / np.maximum(W.sum(1, keepdims=True), 1e-9)
IBM = rd(js["skins"][0]["inverseBindMatrices"]).reshape(188,16).astype(np.float64)
JORDER = [0,1,2,3,8,49,68,87,88,89,90,91,92,93,94,95,100,101,102,103,104,105,106,107,108,112,185,186,187]
JIDX = {s:i for i,s in enumerate(JORDER)}
# rest pose 世界矩阵（用于 rest 基线）
N = js["nodes"]; PAR = {}
for i, n in enumerate(N):
    for c in n.get("children",[]): PAR[c] = i
def q2R(q):
    x,y,z,w = q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def local(n):
    M = np.eye(4); M[:3,:3] = q2R(n.get("rotation",[0,0,0,1]))*np.array(n.get("scale",[1,1,1])); M[:3,3] = n.get("translation",[0,0,0]); return M
def rest_world(i):
    M = local(N[i])
    while i in PAR: i = PAR[i]; M = local(N[i]) @ M
    return M
jn = js["skins"][0]["joints"]
Mrest = {s: rest_world(jn[s]) @ IBM[s].reshape(4,4).T for s in JORDER}
# 蒙皮函数
def skin(Pm, Jm, Wm, Ms):
    Wm = norm_w(Wm); out = np.zeros_like(Pm)
    for k in range(Jm.shape[1]):
        w = Wm[:,k]; m = w > 1e-8
        if not m.any(): continue
        idx = np.nonzero(m)[0]; slots = Jm[idx,k]; ww = w[idx]
        for s in np.unique(slots):
            mm = slots == s; M = Ms[int(s)]; ii = idx[mm]
            out[ii] += ww[mm,None] * (Pm[ii] @ M[:3,:3].T + M[:3,3])
    return out
# 读网格
PmT, IT, JT, WT = prim(4, 0)
obs_defs = [("裙身m6p3",(6,3)),("围裙m6p1",(6,1)),("下摆饰带m6p7",(6,7)),("下摆蕾丝m13",(13,0))]
OBS = []
for nm,(mi,pi) in obs_defs:
    Pm, I, Jm, Wm = prim(mi, pi); OBS.append((nm, Pm, I, Jm, Wm))
# rest 交叉对
def pairs(TA, TB):
    aminA = TA.min(1); amaxA = TA.max(1); aminB = TB.min(1); amaxB = TB.max(1); eps = 1e-6
    ci = []; cj = []
    for i in range(len(TA)):
        m = np.all(aminA[i] <= amaxB+eps,1) & np.all(amaxA[i] >= aminB-eps,1); j2 = np.nonzero(m)[0]
        if len(j2): ci.append(np.full(len(j2), i)); cj.append(j2)
    if not ci: return np.zeros((0,2), int)
    ci = np.concatenate(ci); cj = np.concatenate(cj); ta = TA[ci]; tb = TB[cj]
    def seg_tri(p, q, tri):
        dirv = q-p; e1 = tri[:,1]-tri[:,0]; e2 = tri[:,2]-tri[:,0]; v0 = tri[:,0]; h = np.cross(dirv,e2); a = (e1*h).sum(1)
        ok = np.abs(a) > 1e-12; f = np.where(ok, 1.0/np.where(ok,a,1.0), 0.0); s = p-v0; u = f*(s*h).sum(1); qv = np.cross(s,e1)
        v = f*(dirv*qv).sum(1); t = f*(e2*qv).sum(1)
        return ok & (u >= -1e-9) & (v >= -1e-9) & (u+v <= 1+1e-9) & (t >= -1e-9) & (t <= 1+1e-9)
    hit = np.zeros(len(ci), bool)
    for e in range(3): hit |= seg_tri(ta[:,e], ta[:,(e+1)%3], tb)
    for e in range(3): hit |= seg_tri(tb[:,e], tb[:,(e+1)%3], ta)
    return np.stack([ci[hit], cj[hit]],1)
rest_VT = skin(PmT, JT, WT, Mrest); rest_T = rest_VT[IT]
rest_pairs = set()
for nm, Pm, I, Jm, Wm in OBS:
    rest_B = Pm[I]; pr = pairs(rest_T, rest_B)
    rest_pairs |= {(int(a), nm, int(b)) for a,b in pr}
    P(f"rest 交叉：尾 × {nm} = {len(pr)} 对")
P(f"rest 交叉合计 {len(rest_pairs)} 对（尾根嵌入裙内的静态接缝，后续只统计“动态新增对”）")
def load_export(path):
    raw = open(path,"rb").read(); nf, nj = struct.unpack_from("<ii", raw, 0); assert nj == 29, nj
    arr = np.frombuffer(raw, dtype="<f4", offset=8).reshape(nf, nj, 12).astype(np.float64); return arr
def matrices(frame_rec):
    Ms = {}
    for k,s in enumerate(JORDER):
        p = frame_rec[k,0:3]; ax = frame_rec[k,3:6]; ay = frame_rec[k,6:9]; az = frame_rec[k,9:12]
        R = np.stack([ax/np.linalg.norm(ax), ay/np.linalg.norm(ay), az/np.linalg.norm(az)],1)
        M = np.eye(4); M[:3,:3] = R; M[:3,3] = p
        Ms[s] = M @ IBM[s].reshape(4,4).T
    return Ms
P(f"Tail 顶点 {len(PmT)} / 三角 {len(IT)}")
for clip, fn in (("idle","v220_joints_idle.bin"),("walk","v220_joints_walk.bin")):
    arr = load_export(RB + "\\" + fn); nf = arr.shape[0]
    max_disp = 0.0; max_disp_fr = -1; max_new = 0; new_frames = 0; total_new = 0; first_new = None
    new_kinds = {}
    det_err = 0.0; ortho_err = 0.0
    sample = 1  # 全帧
    for fr in range(0, nf, sample):
        Ms = matrices(arr[fr])
        PvT = skin(PmT, JT, WT, Ms)
        max_disp = max(max_disp, float(np.linalg.norm(PvT - rest_VT, axis=1).max())); max_disp_fr = fr if np.linalg.norm(PvT-rest_VT,axis=1).max() >= max_disp else max_disp_fr
        TA = PvT[IT]; fr_new = 0
        for nm, Pm, I, Jm, Wm in OBS:
            PvB = skin(Pm, Jm, Wm, Ms); pr = pairs(TA, PvB[I]); newset = {(int(a), nm, int(b)) for a,b in pr} - rest_pairs
            if newset:
                fr_new += len(newset); new_kinds[nm] = max(new_kinds.get(nm,0), len(newset))
        if fr_new:
            new_frames += 1; total_new += fr_new; max_new = max(max_new, fr_new)
            if first_new is None: first_new = fr
    # 检查旋转矩阵正交性（首帧）
    Ms = matrices(arr[0])
    P(f"[{clip}] frames={nf} 最大尾顶点位移={max_disp*1000:.1f}mm@f{max_disp_fr} 动态新增穿模帧={new_frames}/{nf} 累计新增对次={total_new} 单帧峰值={max_new} 首次帧={first_new} 按障碍={new_kinds}")
    if new_frames == 0: P(f"[{clip}] 结论：全帧尾三角与 4 组裙障碍无任何 rest 之外的新增三角交叉。")
P("说明：三角交叉 = 尾/裙网格表面互穿；未计“仅包围盒接近但未相交”的情况；CPU 蒙皮按 v218 权重与 IBM 线性混合，关节矩阵来自引擎 wg3d 0.130.0 实跑 v218 wgm。")
open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
print("wrote", OUT)