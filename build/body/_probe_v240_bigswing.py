# v240 大角度急摆离线 LBS 穿模探针（只读 v218 VRM；不依赖引擎 setNodeRotation）
# 用 VRM 自带 skin/inverseBind/188 关节层级做线性混合蒙皮，对脊椎/头/尾/发施加合成大角度姿态，
# 复用 v221 的网格子集与 6 边段-三角求交，统计 尾×衣片、发×皮肤、发×衣片 交叉对与新增对。
import json, struct, time, numpy as np
from collections import defaultdict
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v218_relaxedhands.vrm"
OUT = r"F:\WhaleGirlPet\build\route_b\v240_bigswing_lbs_report.txt"
L=[]
def P(s=""):
    print(s); L.append(s)
d = open(SRC, "rb").read(); jl = struct.unpack_from("<I", d, 12)[0]; js = json.loads(d[20:20+jl]); b = d[20+jl+8:]
acc = js["accessors"]; bvs = js["bufferViews"]; CT = {5121:"u1",5123:"<u2",5125:"<u4",5126:"<f4"}; NC = {"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}
def rd(ai):
    a = acc[ai]; bv = bvs[a["bufferView"]]; o = bv.get("byteOffset",0)+a.get("byteOffset",0)
    dt = np.dtype(CT[a["componentType"]]); n = NC[a["type"]]; st = bv.get("byteStride",0) or dt.itemsize*n
    return np.ndarray((a["count"],n), dtype=dt, buffer=b, offset=o, strides=(st, dt.itemsize)).copy()
def prim(mi, pi):
    p = js["meshes"][mi]["primitives"][pi]
    Pr = rd(p["attributes"]["POSITION"]).astype(np.float64); I = rd(p["indices"]).ravel().astype(int).reshape(-1,3)
    J = rd(p["attributes"]["JOINTS_0"]).astype(int); W = rd(p["attributes"]["WEIGHTS_0"]).astype(np.float64)
    if W.max() > 1.001: W = W/255.0
    W = W/np.maximum(W.sum(1,keepdims=True),1e-9)
    return Pr, I, J, W
jn = js["skins"][0]["joints"]; N = js["nodes"]; NN = len(N)
NAMES = [N[i].get("name") for i in jn]; assert len(NAMES)==188
BONE2SLOT = {N[jn[s]].get("name"): s for s in range(188)}
NAME2NODE = {N[i].get("name"): i for i in range(NN)}
IBM = rd(js["skins"][0]["inverseBindMatrices"]).reshape(188,16).astype(np.float64)
PAR = {}; CH = [[] for _ in range(NN)]
for i,n in enumerate(N):
    for c in n.get("children",[]): PAR[c]=i; CH[i].append(c)
def q2R(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def local(n):
    M=np.eye(4); M[:3,:3]=q2R(n.get("rotation",[0,0,0,1]))*np.array(n.get("scale",[1,1,1])); M[:3,3]=n.get("translation",[0,0,0]); return M
desc_cache={}
def descendants(i):
    if i in desc_cache: return desc_cache[i]
    out=[]; st=[i]
    while st:
        k=st.pop(); out.append(k); st.extend(CH[k])
    desc_cache[i]=out; return out
def rest_world(i):
    M=local(N[i]); p=i
    while p in PAR:
        p=PAR[p]; M=local(N[p]) @ M
    return M
Wrest={i:rest_world(i) for i in range(NN)}
IBMt=[IBM[s].reshape(4,4).T for s in range(188)]
Mrest=[Wrest[jn[s]] @ IBMt[s] for s in range(188)]
def skin(Pm,J,W,Ms):
    out=np.zeros_like(Pm)
    for k in range(J.shape[1]):
        w=W[:,k]; idx=np.nonzero(w>1e-8)[0]
        if len(idx)==0: continue
        sl=J[idx,k]
        for s in np.unique(sl):
            mm=sl==s; ii=idx[mm]; M=Ms[int(s)]
            out[ii]+=w[ii,None]*(Pm[ii]@M[:3,:3].T+M[:3,3])
    return out
def submesh(mi,pi,zone):
    Pm,I,J,W=prim(mi,pi); T=Pm[I]; m=zone(T)
    I2=I[m]; vid=np.unique(I2); remap=-np.ones(len(Pm),int); remap[vid]=np.arange(len(vid))
    return Pm[vid], remap[I2], J[vid], W[vid]
PmT,IT,JT,WT=prim(4,0); restT0=skin(PmT,JT,WT,Mrest); restVT=skin(PmT,JT,WT,Mrest); T0=restVT[IT]
tlo=T0.reshape(-1,3).min(0); thi=T0.reshape(-1,3).max(0)
def zone_outfit0(T):
    lo=T.min(1); hi=T.max(1)
    return ((hi[:,0]>tlo[0]-0.12)&(lo[:,0]<thi[0]+0.12)&(hi[:,1]>tlo[1]-0.12)&(lo[:,1]<thi[1]+0.12)&(hi[:,2]>tlo[2]-0.12)&(lo[:,2]<thi[2]+0.12))
def zone_hair(T):
    c=T.mean(1); return (c[:,1]>1.15)&(c[:,1]<1.58)&(np.abs(c[:,0])<0.45)&(c[:,2]>-0.25)&(c[:,2]<0.38)
def zone_sh(T):
    c=T.mean(1); return (c[:,1]>1.15)&(c[:,1]<1.58)&(np.abs(c[:,0])>0.02)&(np.abs(c[:,0])<0.45)&(c[:,2]>-0.25)&(c[:,2]<0.38)
PmO,IO,JO,WO=submesh(6,0,zone_outfit0)
PmH,IH,JH,WH=submesh(5,0,zone_hair)
PmBS,IBS,JBS,WBS=submesh(0,0,zone_sh)
PmOS,IOS,JOS,WOS=submesh(6,0,zone_sh)
restO=skin(PmO,JO,WO,Mrest); restH=skin(PmH,JH,WH,Mrest); restBS=skin(PmBS,JBS,WBS,Mrest); restOS=skin(PmOS,JOS,WOS,Mrest)
def seg_tri_hits(TA,TB):
    if len(TA)==0 or len(TB)==0: return np.zeros(0,bool)
    def seg_tri(p,q,tri):
        dirv=q-p; e1=tri[:,1]-tri[:,0]; e2=tri[:,2]-tri[:,0]; v0=tri[:,0]; h=np.cross(dirv,e2); a=(e1*h).sum(1)
        ok=np.abs(a)>1e-12; f=np.where(ok,1.0/np.where(ok,a,1.0),0.0); s=p-v0; u=f*(s*h).sum(1); qv=np.cross(s,e1); v=f*(dirv*qv).sum(1); t=f*(e2*qv).sum(1)
        return ok&(u>=-1e-9)&(v>=-1e-9)&(u+v<=1+1e-9)&(t>=-1e-9)&(t<=1+1e-9)
    hit=np.zeros(len(TA),bool)
    for e in range(3): hit|=seg_tri(TA[:,e],TA[:,(e+1)%3],TB)
    for e in range(3): hit|=seg_tri(TB[:,e],TB[:,(e+1)%3],TA)
    return hit
def cross_pairs_grid(TA,TB,cell=0.04):
    if len(TA)==0 or len(TB)==0: return np.zeros((0,2),int)
    loA=TA.min(1); hiA=TA.max(1); loB=TB.min(1); hiB=TB.max(1); eps=1e-6
    grid=defaultdict(list)
    cB=np.floor(loB/cell).astype(int); dB=np.floor(hiB/cell).astype(int)
    for j in range(len(TB)):
        for ix in range(cB[j,0],dB[j,0]+1):
            for iy in range(cB[j,1],dB[j,1]+1):
                for iz in range(cB[j,2],dB[j,2]+1): grid[(ix,iy,iz)].append(j)
    cA=np.floor(loA/cell).astype(int); dA=np.floor(hiA/cell).astype(int); ci=[]; cj=[]
    for i in range(len(TA)):
        cand=set()
        for ix in range(cA[i,0],dA[i,0]+1):
            for iy in range(cA[i,1],dA[i,1]+1):
                for iz in range(cA[i,2],dA[i,2]+1):
                    v=grid.get((ix,iy,iz)); cand.update(v) if v else None
        if not cand: continue
        jj=np.fromiter(cand,int,len(cand)); m=np.all(loA[i]<=hiB[jj]+eps,1)&np.all(hiA[i]>=loB[jj]-eps,1); j2=jj[m]
        if len(j2): ci.append(np.full(len(j2),i)); cj.append(j2)
    if not ci: return np.zeros((0,2),int)
    ci=np.concatenate(ci); cj=np.concatenate(cj); hit=seg_tri_hits(TA[ci],TB[cj]); return np.stack([ci[hit],cj[hit]],1)
def pset(TA,TB,tag):
    pr=cross_pairs_grid(TA,TB); return {(tag,int(a),int(b)) for a,b in pr}
# baseline using LBS world matrices
def skin_pose(W):
    Ms=[W[jn[s]] @ IBMt[s] for s in range(188)]
    return (skin(PmO,JO,WO,Ms)[IO], skin(PmH,JH,WH,Ms)[IH], skin(PmBS,JBS,WBS,Ms)[IBS], skin(PmOS,JOS,WOS,Ms)[IOS], Ms)
restTailV=skin(PmT,JT,WT,Mrest); restTail=restTailV[IT]
restHairV=skin(PmH,JH,WH,Mrest); restHair=restHairV[IH]
restA=pset(restTail, restO[IO], "A_outfit0")
restBH=pset(restHair, restBS[IBS],"B_body"); restBO=pset(restHair, restOS[IOS],"B_outfit0")
P("== v240 大角度急摆离线 LBS 穿模探针（v218 VRM；合成姿态，不含引擎弹簧积分）==")
P(f"rest 基线(LBS复算): A 尾×m6p0={len(restA)}  B 发×皮肤={len(restBH)}  B 发×衣片={len(restBO)}")
def rotm(axis,deg):
    a=np.radians(deg); c=np.cos(a); s=np.sin(a)
    if axis=='X': return np.array([[1,0,0],[0,c,-s],[0,s,c]])
    if axis=='Y': return np.array([[c,0,s],[0,1,0],[-s,0,c]])
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def apply_op(W,name,axis,deg):
    if name not in NAME2NODE: raise KeyError(name)
    ni=NAME2NODE[name]; R=rotm(axis,deg); p=W[ni][:3,3].copy()
    M=np.eye(4); M[:3,:3]=R; M[:3,3]=p-R@p
    for k in descendants(ni): W[k]=M @ W[k]
def run_scene(label, ops):
    W={i:Wrest[i].copy() for i in range(NN)}
    for name,axis,deg in ops: apply_op(W,name,axis,deg)
    Ms=[W[jn[s]] @ IBMt[s] for s in range(188)]
    vT=skin(PmT,JT,WT,Ms); tailT=vT[IT]
    vO=skin(PmO,JO,WO,Ms); outfO=vO[IO]
    vH=skin(PmH,JH,WH,Ms); hairH=vH[IH]
    vBS=skin(PmBS,JBS,WBS,Ms); vOS=skin(PmOS,JOS,WOS,Ms)
    A=pset(tailT,outfO,"A_outfit0"); BH=pset(hairH,vBS[IBS],"B_body"); BO=pset(hairH,vOS[IOS],"B_outfit0")
    newA=len(A-restA); newBH=len(BH-restBH); newBO=len(BO-restBO)
    tdisp=float(np.linalg.norm(vT-restTailV,axis=1).max()*1000); hdisp=float(np.linalg.norm(vH-restHairV,axis=1).max()*1000)
    P(f"{label:34s} A={len(A):3d}(+{newA:3d}) B_body={len(BH):2d}(+{newBH:2d}) B_outfit={len(BO):4d}(+{newBO:4d}) tail_disp={tdisp:5.1f}mm hair_disp={hdisp:5.1f}mm")
    return (label,len(A),newA,len(BH),newBH,len(BO),newBO,tdisp,hdisp)
res=[]
P("[1] 脊椎大角度前屈/后仰（X 轴）")
for a in (15,30,45,60):
    for sg in (1,-1):
        res.append(run_scene(f"spine_X_{sg*a:+d}", [("J_Bip_C_Spine","X",sg*a)]))
P("[2] 脊椎侧弯（Z 轴）与扭转（Y 轴）")
for ax in ("Z","Y"):
    for a in (30,45):
        for sg in (1,-1):
            res.append(run_scene(f"spine_{ax}_{sg*a:+d}", [("J_Bip_C_Spine",ax,sg*a)]))
P("[3] 头/颈大角度转/仰")
for a in (30,45):
    for sg in (1,-1):
        res.append(run_scene(f"head_Y_{sg*a:+d}", [("J_Bip_C_Head","Y",sg*a)]))
        res.append(run_scene(f"neck_X_{sg*a:+d}", [("J_Bip_C_Neck","X",sg*a)]))
P("[4] 尾骨惯性滞后（脊椎前屈 + 尾骨反向甩）")
for sa in (30,45):
    for ta in (20,40):
        res.append(run_scene(f"spine_X_+{sa}_tail_X_-{ta}", [("J_Bip_C_Spine","X",sa),("Tail01","X",-ta)]))
        res.append(run_scene(f"spine_X_-{sa}_tail_X_+{ta}", [("J_Bip_C_Spine","X",-sa),("Tail01","X",ta)]))
        res.append(run_scene(f"spine_Z_+{sa}_tail_Z_-{ta}", [("J_Bip_C_Spine","Z",sa),("Tail01","Z",-ta)]))
P("[5] 发型弹簧滞后（脊椎前屈 + 15 条发链根同向甩）")
hair_roots=[n for n in NAME2NODE if isinstance(n,str) and n.startswith("J_Sec_Hair1_")]
for sa,ha in ((30,20),(45,20),(45,30)):
    for sg in (1,-1):
        ops=[("J_Bip_C_Spine","X",sg*sa)]+[(n,"X",-sg*ha) for n in sorted(hair_roots)]
        res.append(run_scene(f"spine_X_{sg*sa:+d}_hair_X_{-sg*ha:+d}", ops))
P("[6] 极端组合：脊椎前屈 45 + 头转 45 + 尾反向 40 + 发反向 20")
for sg in (1,-1):
    ops=[("J_Bip_C_Spine","X",sg*45),("J_Bip_C_Head","Y",sg*45),("Tail01","X",-sg*40)]+[(n,"X",-sg*20) for n in sorted(hair_roots)]
    res.append(run_scene(f"combo_{sg*45:+d}", ops))
worstA=max(r[2] for r in res); worstBH=max(r[4] for r in res); worstBO=max(r[6] for r in res)
P("")
P(f"汇总: 最大新增 A尾×衣片={worstA}  B发×皮肤={worstBH}  B发×衣片={worstBO}  （场景数={len(res)}）")
P("边界: 离线 LBS 合成姿态，未积分 36 条 SpringBone；用于给大角度急摆下的蒙皮/骨架相对位移上界，不等同引擎运行帧。")
open(OUT,"w",encoding="utf-8",newline="\n").write("\n".join(L)+"\n")
print("WROTE",OUT)



