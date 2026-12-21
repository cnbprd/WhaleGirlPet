# v204 sleevespring: 复用剩余 4 条零权重死链中的 2 条 CoatSkirtSide_02（4 节）改挂左右钟形袖腹 comp 519/2905(+1339/3673), 185v/侧, 原 ~100% LeftArm/RightArm(slot49/68)
# 只改节点父子/位移/命名 + spring 10/13 参数 + m6 p0 这 369 个顶点的 JOINTS_0/WEIGHTS_0 + 8 关节 IBM；顶点/材质/骨骼数(188)/spring 数(36) 不变
import json, struct, numpy as np
SRC=r'F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v203_cuffsmooth.vrm'
DST=r'F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v204_sleevespring.vrm'
b=open(SRC,'rb').read(); jl=struct.unpack_from('<I',b,12)[0]; js=json.loads(b[20:20+jl]); bo=20+jl+8; bn=bytearray(b[bo:])
CT={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}; NC={'VEC3':3,'VEC2':2,'SCALAR':1,'VEC4':4,'MAT4':16}
def acc(i):
    a=js['accessors'][i]; bv=js['bufferViews'][a['bufferView']]; off=bv.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(bytes(bn),dtype=CT[a['componentType']],count=a['count']*NC[a['type']],offset=off).reshape(a['count'],NC[a['type']]).copy()
nodes=js['nodes']; jn=js['skins'][0]['joints']
assert len(jn)==188 and len(js['extensions']['VRMC_springBone']['springs'])==36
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
# 目标世界点：沿袖腹垂挂路径（腕侧上缘 → 最低摆缘）
PD={'L':[(0.385,1.360,0.035),(0.405,1.322,0.070),(0.428,1.286,0.098),(0.446,1.254,0.112)],
    'R':[(-0.385,1.360,0.035),(-0.405,1.322,0.070),(-0.428,1.286,0.098),(-0.446,1.254,0.112)]}
ID={'L':[145,144,143,142],'R':[178,177,176,175]}
NM={'L':['J_Sec_L_Sleeve_01','J_Sec_L_Sleeve_02','J_Sec_L_Sleeve_03','J_Sec_L_Sleeve_04'],
    'R':['J_Sec_R_Sleeve_01','J_Sec_R_Sleeve_02','J_Sec_R_Sleeve_03','J_Sec_R_Sleeve_04']}
OLDP={'L':148,'R':181}; ARMN={'L':93,'R':112}
WR={}; PR={}
for side in ('L','R'):
    an=ARMN[side]; W=world(an); WR[side]=W[:3,:3].copy(); PR[side]=W[:3,3].copy()
    ids=ID[side]; p=[np.array(x) for x in PD[side]]
    # 摘旧父（LowerLeg 148/181）、挂 LeftArm(93)/RightArm(112)
    nodes[OLDP[side]]['children']=[c for c in nodes[OLDP[side]]['children'] if c!=ids[0]]
    assert ids[0] not in nodes[OLDP[side]]['children']
    nodes[an]['children'].append(ids[0])
    for k,nid in enumerate(ids):
        n=nodes[nid]; n['name']=NM[side][k]; n['rotation']=[0.0,0.0,0.0,1.0]; n['scale']=[1.0,1.0,1.0]
        t = PR[side] if k==0 else p[k-1]
        loc = WR[side].T @ (p[k]-t)
        n['translation']=[float(x) for x in loc]
    print(side,'armP',np.round(PR[side],4).tolist(),'locals',[np.round(nodes[i]['translation'],4).tolist() for i in ids])
par2={}
for i,n in enumerate(nodes):
    for c in n.get('children',[]): par2[c]=i
for side in ('L','R'):
    ids=ID[side]; assert par2[ids[0]]==ARMN[side] and par2[ids[1]]==ids[0] and par2[ids[2]]==ids[1] and par2[ids[3]]==ids[2]
sb=js['extensions']['VRMC_springBone']
for si in (10,13):
    s=sb['springs'][si]; s['name']='Sleeve'; s['stiffness']=0.5; s['dragForce']=0.25; s['gravityPower']=0.0
# 定位钟形袖腹 comp（m6 p0）
pr=js['meshes'][6]['primitives'][0]
P=acc(pr['attributes']['POSITION']).astype(float); I=acc(pr['indices']).ravel().reshape(-1,3)
parr=np.arange(len(P))
def find(x):
    while parr[x]!=x: parr[x]=parr[parr[x]]; x=parr[x]
    return x
for a,bb,c in I:
    ra,rb,rc=find(a),find(bb),find(c); parr[rb]=ra; parr[find(rc)]=ra
roots=np.array([find(i) for i in range(len(P))])
COMP={'L':[519,1339],'R':[2905,3673]}
slot={int(n):i for i,n in enumerate(jn)}
assert slot[93]==49 and slot[112]==68
assert [slot[x] for x in ID['L']]==[161,162,163,164] and [slot[x] for x in ID['R']]==[181,182,183,184]
aJ=pr['attributes']['JOINTS_0']; aW=pr['attributes']['WEIGHTS_0']
J=acc(aJ); W=acc(aW)
assert J.dtype==np.uint8 and W.dtype==np.float32
for side in ('L','R'):
    ids=np.nonzero(np.isin(roots,COMP[side]))[0]; print(side,'sleeve verts',len(ids))
    anchors=[slot[ID[side][0]],slot[ID[side][1]],slot[ID[side][2]],slot[ID[side][3]]]
    ks=[0.0,1/3,2/3,1.0]; nchg=0; skipped=0; maxinf=0
    for vi in ids:
        nzi=np.nonzero(W[vi]>1e-4)[0]
        if len(nzi)>2: skipped+=1; continue
        ax=abs(P[vi,0]); y=P[vi,1]
        u=np.clip((ax-0.30)/0.16,0,1); v=np.clip((1.355-y)/0.105,0,1); s=np.sqrt(u*v)
        if s<1e-4: continue
        k=0
        while k<2 and s>ks[k+1]: k+=1
        f=(s-ks[k])/(ks[k+1]-ks[k])
        nj=[int(J[vi,i]) for i in nzi]; nw=[float(W[vi,i])*(1-s) for i in nzi]
        nj+=[anchors[k],anchors[k+1]]; nw+=[s*(1-f),s*f]
        assert len(nj)<=4
        maxinf=max(maxinf,len(nj))
        J[vi]=nj+[0]*(4-len(nj)); W[vi]=nw+[0.0]*(4-len(nw)); nchg+=1
    print(side,'changed',nchg,'skipped',skipped,'maxinfl',maxinf)
assert np.allclose(W.sum(1),1.0,atol=1e-5)
# 回写 BIN（in-place）
def back(ai,arr):
    a=js['accessors'][ai]; bv=js['bufferViews'][a['bufferView']]; off=bv.get('byteOffset',0)+a.get('byteOffset',0)
    raw=arr.astype(CT[a['componentType']] if a['componentType']!=5121 else np.uint8).tobytes()
    assert len(raw)==a['count']*NC[a['type']]*(4 if a['componentType']==5126 else 1)
    bn[off:off+len(raw)]=raw
back(aJ,J); back(aW,W)
# 同步 IBM
ibm_acc=js['skins'][0]['inverseBindMatrices']; IBM=acc(ibm_acc).reshape(188,16).copy()
for side in ('L','R'):
    an=ARMN[side]; sl=slot[an]; Mi=np.linalg.inv(world(an))
    print(side,'IBM arm maxerr',float(np.abs(IBM[sl].reshape(4,4).T-Mi).max()))
    assert np.allclose(IBM[sl].reshape(4,4).T, Mi, atol=2e-3)
    p=[np.array(x) for x in PD[side]]
    for k,nid in enumerate(ID[side]):
        sl=slot[nid]; assert jn[sl]==nid
        Wn=np.eye(4); Wn[:3,:3]=WR[side]; Wn[:3,3]=p[k]
        Mi=np.linalg.inv(Wn); IBM[sl]=Mi.T.reshape(-1)
        assert np.allclose(IBM[sl].reshape(4,4).T, Mi, atol=1e-5)
back(ibm_acc, IBM.reshape(-1))
js['skins'][0]['inverseBindMatrices']=ibm_acc
js['buffers'][0]['byteLength']=len(bn)
b32=bytes(bn)
js2=json.dumps(js,ensure_ascii=False,separators=(',',':')).encode('utf-8'); js2+=b' '*((4-len(js2)%4)%4)
tot=12+8+len(js2)+8+len(b32)
out=struct.pack('<4sII',b'glTF',2,tot)+struct.pack('<I4s',len(js2),b'JSON')+js2+struct.pack('<I4s',len(b32),b'BIN\x00')+b32
open(DST,'wb').write(out)
print('wrote',len(out),'bin',len(b32),'acc',len(js['accessors']),'bv',len(js['bufferViews']))