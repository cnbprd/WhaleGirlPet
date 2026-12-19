# v201 bowspr: 复用另 4 条零权重死链，给后腰白蝴蝶结的 4 个刚性片（原 100% Spine 槽位1）加 SpringBone
# spring 4/7(4节) → 左右结环 comp15856/15857 (144v each)；spring 3/6(3节) → 左右垂带 comp6991/6989 (35v each)
# 只改节点父子/位移/命名 + spring 3/4/6/7 参数 + m6 p0 这 358 顶点的 JOINTS_0/WEIGHTS_0 + 14 个关节 IBM；数量不变
import json, struct, numpy as np
SRC=r'F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v200_ruffspring.vrm'
DST=r'F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v201_bowspr.vrm'
b=open(SRC,'rb').read(); jl=struct.unpack_from('<I',b,12)[0]; js=json.loads(b[20:20+jl]); bo=20+jl+8; bn=bytearray(b[bo:])
CT={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}; NC={'VEC3':3,'VEC2':2,'SCALAR':1,'VEC4':4,'MAT4':16}
def acc(i):
    a=js['accessors'][i]; bv=js['bufferViews'][a['bufferView']]; off=bv.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(bytes(bn),dtype=CT[a['componentType']],count=a['count']*NC[a['type']],offset=off).reshape(a['count'],NC[a['type']]).copy()
def back(ai,arr):
    a=js['accessors'][ai]; bv=js['bufferViews'][a['bufferView']]; off=bv.get('byteOffset',0)+a.get('byteOffset',0)
    raw=arr.astype(np.uint8 if a['componentType']==5121 else np.float32).tobytes()
    assert len(raw)==a['count']*NC[a['type']]*(1 if a['componentType']==5121 else 4)
    bn[off:off+len(raw)]=raw
nodes=js['nodes']; jn=js['skins'][0]['joints']
assert len(jn)==188 and len(js['extensions']['VRMC_springBone']['springs'])==36
slot={int(n):i for i,n in enumerate(jn)}
def q2R(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def localM(n):
    M=np.eye(4); M[:3,:3]=q2R(n.get('rotation',[0,0,0,1])); M[:3,3]=n.get('translation',[0,0,0]); return M
par={}
for i,n in enumerate(nodes):
    for c in n.get('children',[]): par[c]=i
def world(i):
    M=localM(nodes[i])
    while i in par:
        i=par[i]; M=localM(nodes[i])@M
    return M
PARENT=116; assert nodes[PARENT]['name']=='J_Bip_C_Spine'
WP=world(PARENT); RP=WP[:3,:3].copy(); PP=WP[:3,3].copy()
print('Spine pos',np.round(PP,4))
CH={
 'Lloop':dict(ids=[135,134,133,132],old=[148],pts=[(0.012,1.046,-0.186),(0.052,1.043,-0.186),(0.104,1.047,-0.186),(0.158,1.052,-0.186)],names=['J_Sec_L_BowLoop_01','J_Sec_L_BowLoop_02','J_Sec_L_BowLoop_03','J_Sec_L_BowLoop_04'],si=4,sname='BowLoop',slots=[151,152,153,154]),
 'Rloop':dict(ids=[168,167,166,165],old=[181],pts=[(-0.012,1.046,-0.186),(-0.052,1.043,-0.186),(-0.104,1.047,-0.186),(-0.158,1.052,-0.186)],names=['J_Sec_R_BowLoop_01','J_Sec_R_BowLoop_02','J_Sec_R_BowLoop_03','J_Sec_R_BowLoop_04'],si=7,sname='BowLoop',slots=[171,172,173,174]),
 'Ltail':dict(ids=[131,130,129],old=[148],pts=[(0.004,1.022,-0.188),(0.026,0.974,-0.200),(0.050,0.914,-0.207)],names=['J_Sec_L_BowTail_01','J_Sec_L_BowTail_02','J_Sec_L_BowTail_03'],si=3,sname='BowTail',slots=[149,150,151] if False else None),
 'Rtail':dict(ids=[164,163,162],old=[181],pts=[(-0.004,1.022,-0.188),(-0.026,0.974,-0.200),(-0.050,0.914,-0.207)],names=['J_Sec_R_BowTail_01','J_Sec_R_BowTail_02','J_Sec_R_BowTail_03'],si=6,sname='BowTail',slots=None),
}
sb=js['extensions']['VRMC_springBone']
for key,c in CH.items():
    ids=c['ids']; p=[np.array(x) for x in c['pts']]
    assert sb['springs'][c['si']]['joints']==ids, (key,sb['springs'][c['si']]['joints'])
    c['slots']=[slot[i] for i in ids]
    # 摘旧父、挂 Spine
    for op in c['old']:
        if ids[0] in nodes[op].get('children',[]): nodes[op]['children'].remove(ids[0])
    nodes[PARENT].setdefault('children',[]).append(ids[0])
    for k,nid in enumerate(ids):
        n=nodes[nid]; n['name']=c['names'][k]; n['rotation']=[0.0,0.0,0.0,1.0]; n['scale']=[1.0,1.0,1.0]
        t = PP if k==0 else p[k-1]
        n['translation']=[float(x) for x in (RP.T @ (p[k]-t))]
    s=sb['springs'][c['si']]; s['name']=c['sname']; s['stiffness']=0.4; s['dragForce']=0.25; s['gravityPower']=0.0
    print(key,'slots',c['slots'],'locals',[np.round(nodes[i]['translation'],4).tolist() for i in ids])
# 校验父子链
par2={}
for i,n in enumerate(nodes):
    for cc in n.get('children',[]): par2[cc]=i
for key,c in CH.items():
    ids=c['ids']; assert par2[ids[0]]==PARENT
    for k in range(1,len(ids)): assert par2[ids[k]]==ids[k-1], (key,k,par2[ids[k]],ids[k-1])
# 蒙皮权重：m6 p0
pr=js['meshes'][6]['primitives'][0]
P=acc(pr['attributes']['POSITION']); I=acc(pr['indices']).ravel().reshape(-1,3)
parr=np.arange(len(P))
def find(x):
    while parr[x]!=x: parr[x]=parr[parr[x]]; x=parr[x]
    return x
for a,bb,cc in I:
    ra,rb,rc=find(a),find(bb),find(cc); parr[rb]=ra; parr[find(rc)]=ra
roots=np.array([find(i) for i in range(len(P))])
aJ=pr['attributes']['JOINTS_0']; aW=pr['attributes']['WEIGHTS_0']
J=acc(aJ); W=acc(aW); assert J.dtype==np.uint8 and W.dtype==np.float32 and slot[PARENT]==1
def assign_mask(idx, s, anchors, ks):
    for vi,ss in zip(idx,s):
        assert J[vi,0]==1 and abs(float(W[vi,0])-1)<1e-3, (vi,J[vi],W[vi])
        k=0
        while k<len(ks)-2 and ss>ks[k+1]: k+=1
        f=(ss-ks[k])/(ks[k+1]-ks[k])
        J[vi]=[anchors[k],anchors[k+1],0,0]; W[vi]=[1-f,f,0.0,0.0]
# 结环
for comp,key in [(15856,'Lloop'),(15857,'Rloop')]:
    ids=np.where(roots==comp)[0]; assert len(ids)==144
    s=np.clip(np.abs(P[ids,0])/0.1665,0,1)
    assign_mask(ids,s,CH[key]['slots'],[0.0,0.33,0.64,1.0])
    print(key,'n',len(ids),'s',round(float(s.min()),3),round(float(s.max()),3))
# 垂带
for comp,key in [(6991,'Ltail'),(6989,'Rtail')]:
    ids=np.where(roots==comp)[0]; assert len(ids)==35
    s=np.clip((1.025-P[ids,1])/(1.025-0.905),0,1)
    assign_mask(ids,s,CH[key]['slots'],[0.0,0.45,1.0])
    print(key,'n',len(ids),'s',round(float(s.min()),3),round(float(s.max()),3))
assert np.allclose(W.sum(1),1.0,atol=1e-5)
back(aJ,J); back(aW,W)
# IBM 同步
ibm_acc=js['skins'][0]['inverseBindMatrices']; IBM=acc(ibm_acc).reshape(188,16).copy()
for key,c in CH.items():
    p=[np.array(x) for x in c['pts']]
    for k,nid in enumerate(c['ids']):
        Wn=np.eye(4); Wn[:3,:3]=RP; Wn[:3,3]=p[k]
        IBM[slot[nid]]=np.linalg.inv(Wn).T.reshape(-1)
back(ibm_acc,IBM.reshape(-1)); js['skins'][0]['inverseBindMatrices']=ibm_acc
js['buffers'][0]['byteLength']=len(bn)
b32=bytes(bn)
js2=json.dumps(js,ensure_ascii=False,separators=(',',':')).encode('utf-8'); js2+=b' '*((4-len(js2)%4)%4)
tot=12+8+len(js2)+8+len(b32)
out=struct.pack('<4sII',b'glTF',2,tot)+struct.pack('<I4s',len(js2),b'JSON')+js2+struct.pack('<I4s',len(b32),b'BIN\x00')+b32
open(DST,'wb').write(out)
print('wrote',len(out),'bin',len(b32))