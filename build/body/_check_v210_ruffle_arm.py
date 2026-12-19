# v210 肩荷叶弹簧链 × 摆臂运动学扫描（只读 v205 VRM）：
# 固定肩荷叶关节在绑定姿，整体绕肩关节(LeftArm n93 / RightArm n112)旋转同侧手臂碰撞球（Arm/ForeArm/Hand），
# 下放角 θz 0..80°（T-pose 下放至体侧）× 前后摆 θx ±45°，记录关节到碰撞球面的最小净空（负=进入球内）。
import json, struct, math, io, numpy as np
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v205_ribbonspring.vrm"
OUT = r"F:\WhaleGirlPet\build\route_b\v210_ruffle_arm_sweep_report.txt"
L = []
def P(s=""):
    print(s); L.append(s)
d = open(SRC, "rb").read(); jl = struct.unpack_from("<I", d, 12)[0]; js = json.loads(d[20:20+jl]); N = js["nodes"]
PAR = {}
for i, n in enumerate(N):
    for c in n.get("children", []): PAR[c] = i
def world(i):
    chain = []; j = i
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
def anc(i, target):
    while True:
        if i == target: return True
        if i not in PAR: return False
        i = PAR[i]
sb = js["extensions"]["VRMC_springBone"]; cols = sb["colliders"]
cc = []; cr = []; cnode = []
for c in cols:
    sp = c["shape"]["sphere"]; off = np.array(sp.get("offset", [0,0,0])); M = world(c["node"])
    cc.append(M[:3,3] + M[:3,:3]@off); cr.append(sp["radius"]); cnode.append(c["node"])
cc = np.array(cc); cr = np.array(cr)
def Rx(a):
    c,s = math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Rz(a):
    c,s = math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
P("== v210 肩荷叶关节 × 摆臂碰撞球运动学扫描（v205 绑定姿；净空=球面距，负=关节在球内）==")
for side, arm_node, joints, sign in (("L", 93, [128,127,126], 1), ("R", 112, [161,160,159], -1)):
    pivot = world(arm_node)[:3,3]
    idx = [k for k,n in enumerate(cnode) if anc(n, arm_node)]
    jp = {j: world(j)[:3,3] for j in joints}
    rest = []
    for j in joints:
        clr = np.linalg.norm(cc[idx]-jp[j], axis=1) - cr[idx]
        rest.append(clr.min()*1000)
    P(f"-- {side} 侧（pivot {pivot.round(3)}；参与扫描碰撞球 {len(idx)} 个：{sorted(set(N[cnode[k]].get('name') for k in idx))}）--")
    P(f"   rest(T-pose)：关节净空 {dict(zip([N[j].get('name')[-2:] for j in joints], [round(v,1) for v in rest]))} mm")
    best = (1e9, None)
    rows = []
    for tz in range(0, 81, 5):
        for tx in range(-45, 46, 5):
            # 下放：左臂 Rz(−tz)、右臂 Rz(+tz)；前后摆 Rx(tx)
            Rm = Rx(math.radians(tx))@Rz(math.radians(-sign*tz))
            moved = pivot + (cc[idx]-pivot)@Rm.T
            worst = 1e9; who = None
            for j in joints:
                dd = np.linalg.norm(moved-jp[j], axis=1) - cr[idx]; k = int(dd.argmin())
                if dd[k] < worst: worst = dd[k]; who = (j, idx[k])
            if worst < best[0]: best = (worst, (tz, tx, who))
            if tx in (-45,0,45) and tz in (0,30,60,80): rows.append((tz,tx,worst*1000))
    P(f"   扫描 17 档下放角(0..80°,步5) × 19 档前后摆(−45..+45°,步5) = 323 姿态：最小净空 {best[0]*1000:+.1f} mm @ 下放 {best[1][0]}° 前后摆 {best[1][1]:+d}° 关节 {N[best[1][2][0]].get('name')} vs 球 {N[cnode[best[1][2][1]]].get('name')}(r{cr[best[1][2][1]]:.3f})")
    P("   抽样净空(mm) [下放角, 前后摆=0]：" + " ".join(f"{tz}°:{v:.1f}" for tz,tx,v in rows if tx==0))
io.open(OUT, "w", encoding="utf-8").write("\n".join(L)+"\n"); print("written", OUT)