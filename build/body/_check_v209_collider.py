# v209 弹簧链 × 碰撞体净空体检（只读 v205 VRM）：对未挂 colliderGroups 的每条 spring，计算各关节世界坐标到每个碰撞球
# 的「表面净空 = 距离 − 半径」（负数=关节中心落在碰撞球内 → 挂碰撞会把整条链推离），给出是否适合挂碰撞的量化依据。
import json, struct, io, numpy as np
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v205_ribbonspring.vrm"
OUT = r"F:\WhaleGirlPet\build\route_b\v209_collider_clearance_report.txt"
L = []
def P(s=""):
    print(s); L.append(s)
d = open(SRC, "rb").read(); jl = struct.unpack_from("<I", d, 12)[0]; js = json.loads(d[20:20+jl])
N = js["nodes"]; PAR = {}
for i, n in enumerate(N):
    for c in n.get("children", []): PAR[c] = i
def qmul(a, b):
    x1,y1,z1,w1 = a; x2,y2,z2,w2 = b
    return np.array([w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2])
def world(i):
    chain = []
    j = i
    while True:
        chain.append(j)
        if j not in PAR: break
        j = PAR[j]
    M = np.eye(4)
    for j in reversed(chain):
        n = N[j]; x,y,z,w = n.get("rotation",[0,0,0,1]); s = np.array(n.get("scale",[1,1,1]))
        Rl = np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*s
        Lm = np.eye(4); Lm[:3,:3] = Rl; Lm[:3,3] = n.get("translation",[0,0,0]); M = M@Lm
    return M
sb = js["extensions"]["VRMC_springBone"]
cols = sb["colliders"]
names = {c["node"]: N[c["node"]].get("name", str(c["node"])) for c in cols}
cc, cr, cn = [], [], []
for c in cols:
    sp = c["shape"]["sphere"]; off = np.array(sp.get("offset", [0,0,0])); M = world(c["node"]); p = M[:3,3] + M[:3,:3]@off
    cc.append(p); cr.append(sp["radius"]); cn.append(f"{names[c['node']]}(n{c['node']})")
cc = np.array(cc); cr = np.array(cr)
P("== v209 未挂碰撞体的弹簧链 × 28 碰撞球 净空体检（v205 绑定姿；净空=球心距−半径，负=关节落在球内）==")
P("碰撞体：" + "；".join(f"{names[c['node']]} r{cr[i]:.3f}" for i,c in enumerate(cols)))
def joints_of(j): return world(j)[:3,3]
for si, sp in enumerate(sb["springs"]):
    if sp.get("colliderGroups"): continue
    js_ = []; out = []
    for j in sp["joints"]:
        p = joints_of(j); dist = np.linalg.norm(cc - p, axis=1); clr = dist - cr; k = int(clr.argmin())
        out.append(f"{N[j].get('name',j)}(n{j}) 净空 {clr[k]*1000:+.1f} mm @{cn[k]}")
    P(f"[spring {si:2d} {sp.get('name','?'):14s} stiff {sp.get('stiffness'):.2f} drag {sp.get('dragForce'):.2f}] " + " | ".join(out))
P("-- 已挂碰撞组 --")
for si, sp in enumerate(sb["springs"]):
    if not sp.get("colliderGroups"): continue
    P(f"[spring {si:2d} {sp.get('name','?'):14s}] colliderGroups={sp['colliderGroups']} joints={sp['joints']}")
io.open(OUT, "w", encoding="utf-8").write("\n".join(L)+"\n"); print("written", OUT)
