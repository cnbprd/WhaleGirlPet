# v215 fingerrig: 手指骨架重定位 + 四指指管分段权重（不改变静止外形；为 ③ 手指可驱动打底）
# 对象：m0 p0 skin prim，每侧 4 根指管（各 71v，Little/Ring/Middle/Index）原 100% Hand。
# 改动：① 30 根旧指骨里实际用到的 8 根手指×3 节 = 24 根（L/R Index/Middle/Ring/Little 1-3）重定位到指管内部：
#       骨 1 = 管根 (t=0.00)，骨 2 = 0.40L，骨 3 = 0.72L，y/z 对齐指管中轴；改 24 个节点 translation 并重算对应 IBM。
#       拇指 6 根指骨（Thumb1-3 ×2）不动、仍零权重（无拇指管，只有 61v 凸起）。
#       ② 指管 8×71=568 顶点按 t=沿管长度做 smoothstep 三段权重：骨1 / 骨2 / 骨3（过渡半宽 h=0.18）。
# 不变：顶点/面数/UV/材质/节点数/骨骼数 188/spring 36/morph 570。
import json, struct, numpy as np
SRC=r'F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v205_ribbonspring.vrm'
DST=r'F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v215_fingerrig.vrm'
b=open(SRC,'rb').read(); jl=struct.unpack_from('<I',b,12)[0]; js=json.loads(b[20:20+jl]); bo=20+jl+8; bn=bytearray(b[bo:])
CT={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}; NC={'VEC3':3,'VEC2':2,'SCALAR':1,'VEC4':4,'MAT4':16}
def acc(i):
    a=js['accessors'][i]; bv=js['bufferViews'][a['bufferView']]; off=bv.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(bytes(bn),dtype=CT[a['componentType']],count=a['count']*NC[a['type']],offset=off).reshape(a['count'],NC[a['type']]).copy()
def back(ai,arr):
    a=js['accessors'][ai]; bv=js['bufferViews'][a['bufferView']]; off=bv.get('byteOffset',0)+a.get('byteOffset',0)
    dt=CT[a['componentType']]; raw=np.asarray(arr).astype(np.uint8 if a['componentType']==5121 else dt).tobytes()
    assert len(raw)==a['count']*NC[a['type']]*np.dtype(dt).itemsize,(len(raw),a)
    bn[off:off+len(raw)]=raw
nodes=js['nodes']; jn=js['skins'][0]['joints']
assert len(jn)==188 and len(js['extensions']['VRMC_springBone']['springs'])==36 and len(js['meshes'])==15
def q2R(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def localM(n):
    M=np.eye(4); M[:3,:3]=q2R(n.get('rotation',[0,0,0,1]))*np.array(n.get('scale',[1,1,1])); M[:3,3]=n.get('translation',[0,0,0]); return M
par={}
for i,n in enumerate(nodes):
    for c in n.get('children',[]): par[c]=i
def world(i):
    M=localM(nodes[i])
    while i in par:
        i=par[i]; M=localM(nodes[i])@M
    return M
slot={int(n):i for i,n in enumerate(jn)}
node_by_name={n.get('name'):i for i,n in enumerate(nodes)}
# 1) 读 m0 p0 几何与权重
pr=js['meshes'][0]['primitives'][0]; at=pr['attributes']
P=acc(at['POSITION']).astype(float); W=acc(at['WEIGHTS_0']).astype(float); J=acc(at['JOINTS_0']).astype(int); I=acc(pr['indices']).ravel().astype(int).reshape(-1,3)
assert js['accessors'][at['JOINTS_0']]['componentType']==5121 and js['accessors'][at['WEIGHTS_0']]['componentType']==5126
assert js['bufferViews'][js['accessors'][at['JOINTS_0']]['bufferView']] is not None
# 只有该 accessor 用这个 bufferView，才能原地改
for k in ('JOINTS_0','WEIGHTS_0'):
    bvi=js['accessors'][at[k]]['bufferView']
    users=[ai for ai,a in enumerate(js['accessors']) if a.get('bufferView')==bvi]
    assert users==[at[k]],(k,users)
ibm_acc=js['skins'][0]['inverseBindMatrices']; IBM=acc(ibm_acc).reshape(188,16).astype(float).copy()
FINGERS=['Index','Middle','Ring','Little']; T=[0.0,0.18,0.595]; H=[0.09,0.2075]  # 关节落在指管 4 环的 t=0/0.18/0.595（与环位对齐）；半宽 H 为 smoothstep 过渡区
# 2) 每侧：取 Hand 主导顶点 → 连通域 → 71v 指管按 z 最近匹配指骨
report=[]
for side,hand_slot,sign in (('L',51,1.0),('R',70,-1.0)):
    Mres=world(jn[hand_slot])@IBM[hand_slot].reshape(4,4).T  # v205 原 Hand 静止蒙皮矩阵 = 单位阵 + (0,-0.001443,0) 平移残差；新指骨沿用同一残差，静止画面才能逐像素不变
    w=((J==hand_slot)*W).sum(1); ids=np.where(w>0.5)[0]; idmap={int(v):i for i,v in enumerate(ids)}; p=list(range(len(ids)))
    def find(x):
        while p[x]!=x: p[x]=p[p[x]]; x=p[x]
        return x
    for tri in I:
        s=[idmap.get(int(v)) for v in tri]
        for a,bb in ((0,1),(1,2),(0,2)):
            if s[a] is not None and s[bb] is not None:
                ra,rb=find(s[a]),find(s[bb]); p[rb]=ra
    from collections import defaultdict
    comps=defaultdict(list)
    for i in range(len(ids)): comps[find(i)].append(int(ids[i]))
    tubes={}
    for vs in comps.values():
        if len(vs)==71:
            z=float(P[vs,2].mean()); assert abs(z)<0.07
            tubes[len(tubes)]=(vs,z)
    assert len(tubes)==4,(side,len(tubes))
    # 与 v214 相同的 z 映射：Little -0.049 / Ring -0.033 / Middle -0.017 / Index -0.000
    ztarget={'Little':-0.0482 if side=='L' else -0.0490,'Ring':-0.0323 if side=='L' else -0.0330,'Middle':-0.0173 if side=='L' else -0.0166,'Index':-0.0014 if side=='L' else -0.0002}
    used=set()
    for fname in FINGERS:
        # 选 z 最接近该指骨旧 rest z 的未用管
        b1n=node_by_name[f'J_Bip_{side}_{fname}1']; b1z=world(b1n)[2,3]
        cand=sorted([(abs(z-b1z),k) for k,(vs,z) in tubes.items() if k not in used])
        assert cand[0][0]<0.012,(side,fname,cand[0][0])
        used.add(cand[0][1]); vs=tubes[cand[0][1]][0]
        vv=P[vs]; xr=float(np.abs(vv[:,0]).min()); xt=float(np.abs(vv[:,0]).max()); L=xt-xr
        yc=float((vv[:,1].min()+vv[:,1].max())/2); zc=float((vv[:,2].min()+vv[:,2].max())/2)
        assert abs(float(np.abs(vv[:,0]).min())-0.538)<2e-3,(side,fname,xr)
        names=[f'J_Bip_{side}_{fname}{k+1}' for k in range(3)]; nids=[node_by_name[nm] for nm in names]; sls=[slot[n] for n in nids]
        par_nid=par[nids[0]]; assert nodes[par_nid]['name']==f'J_Bip_{side}_Hand',nodes[par_nid]['name']
        for nm,nid,sl in zip(names,nids,sls):
            oldW=world(nid); Pold_new=oldW[:3,3].copy()
            t=T[len([x for x in report if x['side']==side and x['finger']==fname])]
            Pnew=np.array([sign*(xr+t*L), yc, zc]); Wp=world(par[nid])
            tl=np.linalg.inv(Wp)@np.append(Pnew,1.0); nodes[nid]['translation']=[float(x) for x in tl[:3]]
            Wn=world(nid); err=float(np.abs(Wn[:3,3]-Pnew).max()); assert err<1e-5,(nm,err)
            IBM[sl]=(np.linalg.inv(Wn)@Mres).T.reshape(-1)
            olderr=float(np.abs(np.linalg.inv(oldW).T.reshape(-1)-IBM[sl] if False else 0))
            report.append(dict(side=side,finger=fname,part=nm,t=t,x=xr+t*L,old=tuple(np.round(Pold_new,4)),new=tuple(np.round(Pnew,4)),err=err,slot=sl,node=nid))
        # 权重
        for vi in vs:
            t=(abs(float(P[vi,0]))-xr)/L
            s2=np.clip((t-(T[1]-H[0]))/(2*H[0]),0,1); s3=np.clip((t-(T[2]-H[1]))/(2*H[1]),0,1)
            s2=s2*s2*(3-2*s2); s3=s3*s3*(3-2*s3)
            J[vi]=[sls[0],sls[1],sls[2],0]; W[vi]=[1-s2,s2-s3,s3,0.0]
        report.append(dict(side=side,finger=fname,tube=True,n=len(vs),xr=xr,xt=xt,L=L,yc=yc,zc=zc,bones=sls))
assert np.allclose(W.sum(1),1.0,atol=1e-6)
assert (W[:,0]>=-1e-9).all()
# 3) 回写
back(at['JOINTS_0'],J); back(at['WEIGHTS_0'],W); back(ibm_acc,IBM.reshape(-1))
js['buffers'][0]['byteLength']=len(bn)
b32=bytes(bn); js2=json.dumps(js,ensure_ascii=False,separators=(',',':')).encode('utf-8'); js2+=b' '*((4-len(js2)%4)%4)
tot=12+8+len(js2)+8+len(b32)
out=struct.pack('<4sII',b'glTF',2,tot)+struct.pack('<I4s',len(js2),b'JSON')+js2+struct.pack('<I4s',len(b32),b'BIN\x00')+b32
open(DST,'wb').write(out)
for r in report:
    if r.get('tube'): print('TUBE',r['side'],r['finger'],'verts',r['n'],f"x[{r['xr']:.4f},{r['xt']:.4f}] L={r['L']:.4f} axis=({r['yc']:.4f},{r['zc']:.4f}) bones={r['bones']}")
    else: print('BONE',r['side'],r['finger'],'t',r['t'],'x',round(r['x'],4),'old',r['old'],'new',r['new'],'err',f"{r['err']:.1e}")
print('wrote',len(out),'bin',len(b32),'acc',len(js['accessors']),'bv',len(js['bufferViews']))