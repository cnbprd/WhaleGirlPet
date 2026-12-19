# v244 极端尾摆 × 头发 交叉统计与合并渲染
# 用 VRM 自带 skin/inverseBind/188 关节层级做线性混合蒙皮，对脊椎/头/尾/发施加合成大角度姿态，
# 复用 v221 的网格子集与 6 边段-三角求交，统计 尾×衣片、发×皮肤、发×衣片 交叉对与新增对。
import json, struct, time, numpy as np
from collections import defaultdict
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v218_relaxedhands.vrm"
OUTDIR = r"F:\WhaleGirlPet\build\route_b\v244_visible_sheets"
REPORT = r"F:\WhaleGirlPet\build\route_b\v244_tail_hair_report.txt"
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

import os
from PIL import Image, ImageDraw
os.makedirs(OUTDIR, exist_ok=True)
# 头发后侧子集（尾可能扫到的空间）
def zone_hair_tail(T):
    c=T.mean(1)
    return (c[:,1]>0.55)&(c[:,1]<1.75)&(c[:,2]<0.28)&(np.abs(c[:,0])<0.50)
PmHA,IHA,JHA,WHA = submesh(5,0,zone_hair_tail)
restTailV = skin(PmT,JT,WT,Mrest)
restHairAV = skin(PmHA,JHA,WHA,Mrest)
P("== v244 极端尾摆 × 头发 交叉统计（v218 VRM；离线 LBS）==")
P(f"hair tail-zone submesh: tris={len(IHA)}, verts={len(PmHA)}; tail tris={len(IT)}")
def scene_pairs(label, ops):
    Wm={i:Wrest[i].copy() for i in range(NN)}
    for name,axis,deg in ops: apply_op(Wm,name,axis,deg)
    Ms=[Wm[jn[s]] @ IBMt[s] for s in range(188)]
    tailT = skin(PmT,JT,WT,Ms)[IT]
    hairT = skin(PmHA,JHA,WHA,Ms)[IHA]
    pr = pset(tailT, hairT, "TH")
    tail_disp = float(np.linalg.norm(skin(PmT,JT,WT,Ms)-restTailV,axis=1).max()*1000)
    hair_disp = float(np.linalg.norm(skin(PmHA,JHA,WHA,Ms)-restHairAV,axis=1).max()*1000)
    return (label, len(pr), tail_disp, hair_disp, pr)
scenes = [
    ("rest", []),
    ("tail_X_+15", [("Tail01","X",15)]),
    ("tail_X_+30", [("Tail01","X",30)]),
    ("tail_X_+40", [("Tail01","X",40)]),
    ("spine_X_-15", [("J_Bip_C_Spine","X",-15)]),
    ("spine_X_-15+tail_X_+10", [("J_Bip_C_Spine","X",-15),("Tail01","X",10)]),
    ("spine_X_-30", [("J_Bip_C_Spine","X",-30)]),
    ("spine_X_-30+tail_X_+40", [("J_Bip_C_Spine","X",-30),("Tail01","X",40)]),
]
out=[]; restset=None
for label,ops in scenes:
    r=scene_pairs(label,ops)
    if restset is None: restset=r[4]
    newcnt=len(r[4]-restset)
    P(f"{label:26s} tail_x_hair={r[1]:4d}(+{newcnt:4d}) tail_disp={r[2]:5.1f}mm hair_disp={r[3]:5.1f}mm")
    out.append((label,r[1],newcnt,r[2],r[3]))
open(REPORT,"w",encoding="utf-8",newline="\n").write("\n".join(L)+"\n")
# z-buffer 合并渲染（衣片+围裙+头发+尾；隐藏皮肤）
def normalize(v):
    n=np.linalg.norm(v); return v/n if n>1e-9 else v
M6_COLS=[(58,68,104),(232,234,242),(202,212,232),(78,90,134),(226,222,212),(242,243,248),(64,74,112),(214,222,242)]
draw_prims=[]
for pi,c in enumerate(M6_COLS):
    try: Pm,I,J,W=prim(6,pi); draw_prims.append((Pm,I,J,W,c))
    except Exception: pass
for k,c in (((13,0),(244,244,250)),((5,0),(112,142,214)),((4,0),(60,185,242))):
    try: Pm,I,J,W=prim(*k); draw_prims.append((Pm,I,J,W,c))
    except Exception: pass
def render_zbuf(Ms, view, W=540, H=600, ylo=0.55, yhi=1.60):
    rgb=np.full((H,W,3),24,np.uint8); zb=np.full((H,W),np.inf,np.float32)
    yc=(ylo+yhi)*0.5; scale=H/(yhi-ylo); cx=W*0.5; cy=H*0.5
    light=normalize(np.array([0.35,0.55,-0.75]) if view=="back" else np.array([0.80,0.55,-0.15]))
    for Pm,I,J,Wt,col in draw_prims:
        V=skin(Pm,J,Wt,Ms); T=V[I]; ys=T[:,:,1]
        keep=(ys.max(1)>ylo-0.08)&(ys.min(1)<yhi+0.08)
        if not keep.any(): continue
        T=T[keep]
        if view=="back": sx=-T[:,:,0]; sy=T[:,:,1]; dep=T[:,:,2]
        else: sx=-T[:,:,2]; sy=T[:,:,1]; dep=-T[:,:,0]
        e1=T[:,1]-T[:,0]; e2=T[:,2]-T[:,0]; nrm=np.cross(e1,e2); nl=np.linalg.norm(nrm,axis=1); ok=nl>1e-12
        T=T[ok]; sx=sx[ok]; sy=sy[ok]; dep=dep[ok]; nrm=nrm[ok]/nl[ok,None]
        sh=0.40+0.60*np.abs(nrm@light); u=cx+sx*scale; v=cy-(sy-yc)*scale
        r0,g0,b0=col
        for k in range(len(T)):
            x0,y0=u[k,0],v[k,0]; x1,y1=u[k,1],v[k,1]; x2,y2=u[k,2],v[k,2]
            minx=max(0,int(np.floor(min(x0,x1,x2)))); maxx=min(W-1,int(np.ceil(max(x0,x1,x2))))
            miny=max(0,int(np.floor(min(y0,y1,y2)))); maxy=min(H-1,int(np.ceil(max(y0,y1,y2))))
            if minx>maxx or miny>maxy: continue
            den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
            if abs(den)<1e-9: continue
            px=np.arange(minx,maxx+1,dtype=np.float64); py=np.arange(miny,maxy+1,dtype=np.float64)
            gx,gy=np.meshgrid(px,py)
            w0=((y1-y2)*(gx-x2)+(x2-x1)*(gy-y2))/den; w1=((y2-y0)*(gx-x2)+(x0-x2)*(gy-y2))/den; w2=1.0-w0-w1
            msk=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)
            if not msk.any(): continue
            d=w0*dep[k,0]+w1*dep[k,1]+w2*dep[k,2]
            subz=zb[miny:maxy+1,minx:maxx+1]; up=msk&(d<subz)
            if not up.any(): continue
            s=float(sh[k]); cxx=np.array([int(r0*s),int(g0*s),int(b0*s)],dtype=np.uint8)
            subz[up]=d[up]; rgb[miny:maxy+1,minx:maxx+1][up]=cxx
    im=Image.fromarray(rgb,"RGB"); ImageDraw.Draw(im).text((8,8), view, fill=(230,230,235)); return im
scenes_r=[("rest",[]),("tail_X_+40",[("Tail01","X",40)]),("spine_X_-30 + Tail01_X_+40",[("J_Bip_C_Spine","X",-30),("Tail01","X",40)])]
lh=24; W=540; H=600
sheet=Image.new("RGB",(2*W,len(scenes_r)*(H+lh)),(18,20,24)); dd=ImageDraw.Draw(sheet)
for i,(name,ops) in enumerate(scenes_r):
    Wm={k:Wrest[k].copy() for k in range(NN)}
    for nm,ax,dg in ops: apply_op(Wm,nm,ax,dg)
    Ms=[Wm[jn[s]] @ IBMt[s] for s in range(188)]
    y0=i*(H+lh); dd.text((8,y0+5),name,fill=(255,235,150))
    for j,view in enumerate(("back","side")):
        sheet.paste(render_zbuf(Ms,view), (j*W, y0+lh))
outp=OUTDIR+r"\v244_tail_hair_sheet.png"; sheet.save(outp); print("WROTE",outp, sheet.size, "and", REPORT)
