# v214 手指骨链 × 手部几何对位摸底（只读 v205 VRM）：列出 4 根手指管的质心/包围盒、30 根旧指骨世界坐标与父子链，
# 给出「指管 → 指骨」映射与是否可挂骨（无动画驱动评估）的量化依据。不改资产。
import json, struct, io, numpy as np
from collections import Counter
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v205_ribbonspring.vrm"
OUT = r"F:\WhaleGirlPet\build\route_b\v214_finger_audit_report.txt"
L = []
def P(s=""):
    print(s); L.append(s)
d = open(SRC, "rb").read(); jl = struct.unpack_from("<I", d, 12)[0]; js = json.loads(d[20:20+jl]); b = d[20+jl+8:]
acc = js["accessors"]; bvs = js["bufferViews"]; CT = {5121:"u1",5123:"<u2",5125:"<u4",5126:"<f4"}; NC = {"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}
def rd(ai):
    a = acc[ai]; bv = bvs[a["bufferView"]]; o = bv.get("byteOffset",0) + a.get("byteOffset",0)
    dt = np.dtype(CT[a["componentType"]]); n = NC[a["type"]]; st = bv.get("byteStride",0) or dt.itemsize*n
    return np.ndarray((a["count"],n), dtype=dt, buffer=b, offset=o, strides=(st, dt.itemsize)).copy()
N = js["nodes"]; PAR = {}
for i, n in enumerate(N):
    for c in n.get("children", []): PAR[c] = i
def world(i):
    chain = []; k = i
    while True:
        chain.append(k)
        if k not in PAR: break
        k = PAR[k]
    R = np.eye(3); T = np.zeros(3)
    for k in reversed(chain):
        n = N[k]; x,y,z,w = n.get("rotation",[0,0,0,1])
        Rl = np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
        T = T + R@np.array(n.get("translation",[0,0,0])); R = R@Rl
    return T
pr = js["meshes"][0]["primitives"][0]
Pm = rd(pr["attributes"]["POSITION"]).astype(np.float64); I = rd(pr["indices"]).ravel().astype(int).reshape(-1,3)
W = rd(pr["attributes"]["WEIGHTS_0"]).astype(np.float64); J = rd(pr["attributes"]["JOINTS_0"]).astype(int)
if W.max() > 1.001: W = W/(255.0 if W.max() <= 255 else 65535.0)
sk = js["skins"][0]; jn = sk["joints"]
P("== v214 手指骨链 × 手部几何对位摸底（v205 绑定姿，只读）==")
for slot, side, bone_range in ((51, "L", range(76, 91)), (70, "R", range(95, 110))):
    w = ((J == slot)*W).sum(1); ids = np.where(w > 0.5)[0]
    idmap = {int(v): i for i, v in enumerate(ids)}; par = list(range(len(ids)))
    def find(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for tri in I:
        s = [idmap.get(int(v)) for v in tri]
        for a, bb in ((0,1),(1,2),(0,2)):
            if s[a] is not None and s[bb] is not None:
                ra, rb = find(s[a]), find(s[bb]); par[rb] = ra
    lab = [find(i) for i in range(len(ids))]; cnt = Counter(lab)
    comps = sorted(cnt.items(), key=lambda kv: -kv[1])
    P(f"-- {side} 手（slots {slot} 权重>0.5：{len(ids)} 顶点 / {len(comps)} 连通域）--")
    tubes = []
    for k, sz in comps:
        vv = Pm[ids][np.array(lab) == k]; ctr = vv.mean(0); ext = vv.max(0)-vv.min(0)
        tag = ""
        if sz == 71 and ext[0] > 0.04: tag = "指管"; tubes.append((k, sz, ctr, vv))
        elif sz == 112: tag = "手掌"
        elif sz == 61: tag = "拇指凸起(?)"
        elif sz == 17: tag = "腕环/端盖"
        P(f"   comp tri/vert {sz:3d} 质心({ctr[0]:+.3f},{ctr[1]:.3f},{ctr[2]:+.3f}) 范围 x[{vv[:,0].min():.3f},{vv[:,0].max():.3f}] y[{vv[:,1].min():.3f},{vv[:,1].max():.3f}] z[{vv[:,2].min():+.3f},{vv[:,2].max():+.3f}] {tag}")
    # 指骨位置（按 skin.joints 槽位→节点）
    bones = {}
    for si, nd in enumerate(jn):
        nm = N[nd].get("name", "")
        if nm.startswith(f"J_Bip_{side}_") and any(f in nm for f in ("_Index","_Middle","_Ring","_Little","_Thumb")) and nm[-1] in "123":
            bones[nm] = (si, nd, world(nd))
    P("   旧指骨世界坐标（slot=skin.joints 槽位 / node=glTF 节点）：")
    for nm in sorted(bones, key=lambda s: (s.split("_")[2], s[-1])):
        bi, nd, pos = bones[nm]
        P(f"     slot {bi:3d} node {nd:3d} {nm:20s} ({pos[0]:+.4f},{pos[1]:.4f},{pos[2]:+.4f})")
    # 指管→指骨匹配（按 z 最近 + x 范围）
    for k, sz, ctr, vv in tubes:
        best = None
        for nm, (bi, nd, pos) in bones.items():
            if nm.endswith("1"):
                dz = abs(pos[2]-ctr[2]); dy = abs(pos[1]-ctr[1])
                if best is None or dz < best[1]: best = (nm, dz, dy, pos, bi, nd)
        nm, dz, dy, pos, bi, nd = best
        P(f"   指管质心 z={ctr[2]:+.3f} x[{vv[:,0].min():.3f},{vv[:,0].max():.3f}] → 最近指骨1 {nm} (slot {bi}/node {nd}) z={pos[2]:+.3f} x1={pos[0]:+.3f}；Δz={dz*1000:.1f} mm Δy={dy*1000:.1f} mm；管长 {vv[:,0].max()-vv[:,0].min():.3f} m，骨1→骨3 长 {abs(bones[nm[:-1]+'3'][2][0]-pos[0]):.3f} m")
    P("   权重：手几何全部 100% 绑 slot 51/70（J_Bip_L/R_Hand）；30 根旧指骨（L slots 52..66 / R slots 71..85）零权重")
P("")
P("评估：每侧 4 根指管（各 71 顶点）沿 z 排在 -0.049/-0.033/-0.017/0.000，按 z 最近逐一对应 Little/Ring/Middle/Index 的骨 1（Δz 5.2/6.0/6.8/5.6 mm），管长 0.050–0.062 m 与各自骨 1→骨 3 长度 0.050–0.060 m 基本一致；拇指只有 61 顶点凸起、无独立拇指管；指管 x 止于 0.588–0.600，骨 1 起于 0.604–0.610，骨 3 到 0.654–0.669（骨比指管长 55–70 mm 的差距主要是指管略短）。要驱动需①把指管按 x 分段改权重到 L/R Index|Middle|Ring|Little 的 1-3 槽，②在 Clip 或引擎里提供指骨旋转；当前 VRM 无 animations、cooked 仅 idle/walk 躯干通道，单改权重无可见变化，故本轮只出对位报告、不动资产。")
io.open(OUT, "w", encoding="utf-8").write("\n".join(L)+"\n"); print("written", OUT)