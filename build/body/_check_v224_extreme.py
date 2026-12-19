# v221 动态穿模扩展（只读 v218 VRM + 引擎导出 188 关节矩阵）：
# A) 尾 × 整身衣片 m6p0（30,548 tri，按尾 rest bbox 扩 12cm 预筛）
# B) 头发 m5 × 肩部障碍（皮肤 m0p0 肩区 + 女仆装 m6p0 肩区，y1.15–1.58 预筛）
# 用 0.04m 均匀网格按动态三角 bbox 取候选对，再做精确 bbox + 6 边段-三角求交；统计与 rest 基线相比的动态新增交叉对。
import json, struct, time, numpy as np
from collections import defaultdict
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v218_relaxedhands.vrm"
RB = r"F:\WhaleGirlPet\build\route_b"
OUT = RB + r"\v224_extreme_penetration_report.txt"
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
    p = js["meshes"][mi]["primitives"][pi]
    Pr = rd(p["attributes"]["POSITION"]).astype(np.float64); I = rd(p["indices"]).ravel().astype(int).reshape(-1,3)
    J = rd(p["attributes"]["JOINTS_0"]).astype(int); W = rd(p["attributes"]["WEIGHTS_0"]).astype(np.float64)
    if W.max() > 1.001: W = W / 255.0
    W = W / np.maximum(W.sum(1, keepdims=True), 1e-9)
    return Pr, I, J, W
jn = js["skins"][0]["joints"]; N = js["nodes"]
NAMES = [N[i].get("name") for i in jn]; assert len(NAMES) == 188 and len(set(NAMES)) == 188
IBM = rd(js["skins"][0]["inverseBindMatrices"]).reshape(188,16).astype(np.float64)
# rest 世界矩阵
PAR = {}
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
Mrest = {s: rest_world(jn[s]) @ IBM[s].reshape(4,4).T for s in range(188)}
def skin(Pm, J, W, Ms):
    out = np.zeros_like(Pm)
    for k in range(J.shape[1]):
        w = W[:,k]; idx = np.nonzero(w > 1e-8)[0]
        if len(idx) == 0: continue
        sl = J[idx,k]
        for s in np.unique(sl):
            mm = sl == s; ii = idx[mm]; M = Ms[int(s)]
            out[ii] += w[ii,None] * (Pm[ii] @ M[:3,:3].T + M[:3,3])
    return out
def submesh(mi, pi, zone):
    Pm, I, J, W = prim(mi, pi); T = Pm[I]; m = zone(T)
    I2 = I[m]; vid = np.unique(I2); remap = -np.ones(len(Pm), int); remap[vid] = np.arange(len(vid))
    P(f"  submesh m{mi}p{pi}: tris {len(I)} -> {len(I2)}, verts {len(Pm)} -> {len(vid)}")
    return Pm[vid], remap[I2], J[vid], W[vid]
# 网格子集
P("== v224 极端外部激励穿模（v218 资产；188 关节引擎导出；drag / both，72 帧，skip30）==")
PmT, IT, JT, WT = prim(4, 0); restVT = skin(PmT, JT, WT, Mrest); restT = restVT[IT]
P("[A] 尾 × 整身衣片 m6p0")
tlo = restT.reshape(-1,3).min(0); thi = restT.reshape(-1,3).max(0); print("  tail rest bbox", np.round(tlo,3), np.round(thi,3))
def zone_outfit0(T):
    lo = T.min(1); hi = T.max(1)
    return ((hi[:,0] > tlo[0]-0.12) & (lo[:,0] < thi[0]+0.12) & (hi[:,1] > tlo[1]-0.12) & (lo[:,1] < thi[1]+0.12) & (hi[:,2] > tlo[2]-0.12) & (lo[:,2] < thi[2]+0.12))
PmO, IO, JO, WO = submesh(6, 0, zone_outfit0)
# 头发与肩部障碍
P("[B] 头发 m5 × 肩部（皮肤 m0p0 + 女仆装 m6p0，y1.15–1.58）")
def zone_hair(T):
    c = T.mean(1); return (c[:,1] > 1.15) & (c[:,1] < 1.58) & (np.abs(c[:,0]) < 0.45) & (c[:,2] > -0.25) & (c[:,2] < 0.38)
def zone_sh(T):
    c = T.mean(1); return (c[:,1] > 1.15) & (c[:,1] < 1.58) & (np.abs(c[:,0]) > 0.02) & (np.abs(c[:,0]) < 0.45) & (c[:,2] > -0.25) & (c[:,2] < 0.38)
PmH, IH, JH, WH = submesh(5, 0, zone_hair)
PmBS, IBS, JBS, WBS = submesh(0, 0, zone_sh)
PmOS, IOS, JOS, WOS = submesh(6, 0, zone_sh)
restO = skin(PmO, JO, WO, Mrest)[IO]
restVH = skin(PmH, JH, WH, Mrest); restH = restVH[IH]
restBS = skin(PmBS, JBS, WBS, Mrest)[IBS]
restOS = skin(PmOS, JOS, WOS, Mrest)[IOS]
# 精确三角交叉（bbox 已由网格筛过，这里只做 6 边段-三角）
def seg_tri_hits(TA, TB):
    if len(TA) == 0 or len(TB) == 0: return np.zeros(0, bool)
    def seg_tri(p, q, tri):
        dirv = q-p; e1 = tri[:,1]-tri[:,0]; e2 = tri[:,2]-tri[:,0]; v0 = tri[:,0]; h = np.cross(dirv,e2); a = (e1*h).sum(1)
        ok = np.abs(a) > 1e-12; f = np.where(ok, 1.0/np.where(ok,a,1.0), 0.0); s = p-v0; u = f*(s*h).sum(1); qv = np.cross(s,e1)
        v = f*(dirv*qv).sum(1); t = f*(e2*qv).sum(1)
        return ok & (u >= -1e-9) & (v >= -1e-9) & (u+v <= 1+1e-9) & (t >= -1e-9) & (t <= 1+1e-9)
    hit = np.zeros(len(TA), bool)
    for e in range(3): hit |= seg_tri(TA[:,e], TA[:,(e+1)%3], TB)
    for e in range(3): hit |= seg_tri(TB[:,e], TB[:,(e+1)%3], TA)
    return hit
def cross_pairs_grid(TA, TB, cell=0.04):
    if len(TA) == 0 or len(TB) == 0: return np.zeros((0,2), int)
    loA = TA.min(1); hiA = TA.max(1); loB = TB.min(1); hiB = TB.max(1); eps = 1e-6
    grid = defaultdict(list)
    cB = np.floor(loB/cell).astype(int); dB = np.floor(hiB/cell).astype(int)
    for j in range(len(TB)):
        for ix in range(cB[j,0], dB[j,0]+1):
            for iy in range(cB[j,1], dB[j,1]+1):
                for iz in range(cB[j,2], dB[j,2]+1):
                    grid[(ix,iy,iz)].append(j)
    cA = np.floor(loA/cell).astype(int); dA = np.floor(hiA/cell).astype(int)
    ci = []; cj = []
    for i in range(len(TA)):
        cand = set()
        for ix in range(cA[i,0], dA[i,0]+1):
            for iy in range(cA[i,1], dA[i,1]+1):
                for iz in range(cA[i,2], dA[i,2]+1):
                    v = grid.get((ix,iy,iz));  cand.update(v) if v else None
        if not cand: continue
        jj = np.fromiter(cand, int, len(cand))
        m = np.all(loA[i] <= hiB[jj]+eps,1) & np.all(hiA[i] >= loB[jj]-eps,1); j2 = jj[m]
        if len(j2): ci.append(np.full(len(j2), i)); cj.append(j2)
    if not ci: return np.zeros((0,2), int)
    ci = np.concatenate(ci); cj = np.concatenate(cj); hit = seg_tri_hits(TA[ci], TB[cj])
    return np.stack([ci[hit], cj[hit]],1)
def pairs_set(TA, TB, tag):
    pr = cross_pairs_grid(TA, TB)
    return {(tag, int(a), int(b)) for a,b in pr}
P("rest 基线交叉：")
restA = pairs_set(restT, restO, "A_outfit0") if len(IO) else set()
restBH = pairs_set(restH, restBS, "B_body"); restBO = pairs_set(restH, restOS, "B_outfit0")
rest_all = restA | restBH | restBO
P(f"  A 尾×m6p0={len(restA)}  B 发×皮肤={len(restBH)}  B 发×衣片={len(restBO)}  合计={len(rest_all)}")
def load_bin(fn):
    raw = open(RB + "\\" + fn, "rb").read(); nf, nj = struct.unpack_from("<ii", raw, 0); assert nj == 188
    return np.frombuffer(raw, dtype="<f4", offset=8).reshape(nf, nj, 12).astype(np.float64)
def build_Ms(rec):
    Ms = np.zeros((188,4,4))
    for s in range(188):
        R = np.stack([rec[s,3:6], rec[s,6:9], rec[s,9:12]], 1)
        M = np.eye(4); M[:3,:3] = R; M[:3,3] = rec[s,0:3]
        Ms[s] = M @ IBM[s].reshape(4,4).T
    return Ms

def load_bin_abs(path):
    raw = open(path, "rb").read(); nf, nj = struct.unpack_from("<ii", raw, 0); assert nj == 188
    return np.frombuffer(raw, dtype="<f4", offset=8).reshape(nf, nj, 12).astype(np.float64)
SCEN = [
    ("idle+drag(±120px/10f)", r"F:\WhaleGirlPet\build\route_b\v224_joints_idle_drag.bin"),
    ("walk+drag(±120px/10f)", r"F:\WhaleGirlPet\build\route_b\v224_joints_walk_drag.bin"),
]
for label, path in SCEN:
    arr = load_bin_abs(path); nf = arr.shape[0]; t0 = time.time()
    frames_new = {"A":0,"B_body":0,"B_outfit0":0}; total_new = {"A":0,"B_body":0,"B_outfit0":0}; peak = {"A":0,"B_body":0,"B_outfit0":0}; first = {"A":None,"B_body":None,"B_outfit0":None}
    cur = {"A":[],"B_body":[],"B_outfit0":[]}; peak_cur = {"A":0,"B_body":0,"B_outfit0":0}; peak_cur_fr = {"A":-1,"B_body":-1,"B_outfit0":-1}; uniq = {"A":set(),"B_body":set(),"B_outfit0":set()}
    restCnt = {"A":len(restA),"B_body":len(restBH),"B_outfit0":len(restBO)}
    maxHdisp = 0.0; maxTdisp = 0.0; maxTdisp_fr = -1
    for fr in range(nf):
        Ms = build_Ms(arr[fr])
        PvT = skin(PmT, JT, WT, Ms); td = float(np.linalg.norm(PvT-restVT, axis=1).max()); maxTdisp = max(maxTdisp, td)
        if td == maxTdisp: maxTdisp_fr = fr
        PvO = skin(PmO, JO, WO, Ms); setA = pairs_set(PvT[IT], PvO[IO], "A_outfit0"); newA = setA - rest_all
        PvH = skin(PmH, JH, WH, Ms); maxHdisp = max(maxHdisp, float(np.linalg.norm(PvH-restVH, axis=1).max()))
        PvBS = skin(PmBS, JBS, WBS, Ms); PvOS = skin(PmOS, JOS, WOS, Ms)
        setBH = pairs_set(PvH[IH], PvBS[IBS], "B_body"); newBH = setBH - rest_all
        setBO = pairs_set(PvH[IH], PvOS[IOS], "B_outfit0"); newBO = setBO - rest_all
        for key, st, rawset in (("A",newA,setA),("B_body",newBH,setBH),("B_outfit0",newBO,setBO)):
            cur[key].append(len(rawset)); uniq[key] |= st
            if len(rawset) > peak_cur[key]: peak_cur[key] = len(rawset); peak_cur_fr[key] = fr
            if st:
                frames_new[key] += 1; total_new[key] += len(st); peak[key] = max(peak[key], len(st))
                if first[key] is None: first[key] = fr
        if fr % 12 == 0: print(f"  [{label}] f{fr}/{nf} elapsed {time.time()-t0:.1f}s", flush=True)
    P(f"[{label}] frames={nf}")
    for key, lb in (("A","A 尾×m6p0"),("B_body","B 发×皮肤肩"),("B_outfit0","B 发×衣片肩")):
        arrc = np.array(cur[key]); base = restCnt[key]
        P(f"  {lb}: rest交叉={base} 当帧交叉 min/mean/max={arrc.min()}/{arrc.mean():.1f}/{arrc.max()}（峰值帧 f{peak_cur_fr[key]}） 新增帧={frames_new[key]}/{nf} 累计新增对次={total_new[key]} 单帧新增峰值={peak[key]} 独立新增对={len(uniq[key])} 首帧={first[key]}")
    P(f"  最大位移：尾={maxTdisp*1000:.1f}mm（f{maxTdisp_fr}） 发={maxHdisp*1000:.1f}mm")
P("说明：激励=setMotionInput 横向±120px/纵向±40px 每帧抖动（前 44 帧，后 28 帧归零回收）；共 72 帧。动态新增对=当帧交叉对−rest基线交叉对；独立新增对=全场景去重；网格候选 cell=0.04m，精确 bbox+6 边段-三角；未计仅接近未相交净空。另：setNodeRotation(Root/J_Bip_C_Hips, ±0.30rad) 实测返回 1，但 jointPosition/jointAxis 导出矩阵与纯 drag 完全一致（max abs diff 0.0），该激励未进入关节导出，故不计入结果。")
open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
print("wrote", OUT)
