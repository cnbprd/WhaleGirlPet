# v200 ruffspring: 复用 12 条零权重死链中的 2 条 CoatSkirtBack_01（3 节）改挂左右肩白荷叶边(comp 9030/9056, 208v x2, 原 100% UpperChest)
# 只改节点父子/位移/命名 + spring 2/5 参数 + m6 p0 这 416 个顶点的 JOINTS_0/WEIGHTS_0；顶点数/材质/骨骼数/spring 数(36)/joints(188) 不变
import json, struct, numpy as np
SRC=r'F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v199_hemslot.vrm'
DST=r'F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v200_ruffspring.vrm'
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
W114=world(114); R114=W114[:3,:3].copy(); P114=W114[:3,3].copy()
# 目标世界点（左）
PD={'L':[(0.072,1.446,0.015),(0.113,1.438,0.015),(0.165,1.412,0.015)],
    'R':[(-0.072,1.446,0.015),(-0.113,1.438,0.015),(-0.165,1.412,0.015)]}
ID={'L':[128,127,126],'R':[161,160,159]}
NM={'L':['J_Sec_L_ShoulderRuffle_01','J_Sec_L_ShoulderRuffle_02','J_Sec_L_ShoulderRuffle_03'],
    'R':['J_Sec_R_ShoulderRuffle_01','J_Sec_R_ShoulderRuffle_02','J_Sec_R_ShoulderRuffle_03']}
OLD={'L':128,'R':161}; OLDP={'L':148,'R':181}
for side in ('L','R'):
    ids=ID[side]; p=[np.array(x) for x in PD[side]]
    # 摘旧父、挂 UpperChest(114)
    nodes[OLDP[side]]['children']=[c for c in nodes[OLDP[side]]['children'] if c!=OLD[side]]
    assert OLD[side] not in nodes[OLDP[side]]['children']
    nodes[114]['children'].append(OLD[side])
    for k,nid in enumerate(ids):
        n=nodes[nid]; n['name']=NM[side][k]; n['rotation']=[0.0,0.0,0.0,1.0]; n['scale']=[1.0,1.0,1.0]
        t = P114 if k==0 else p[k-1]
        loc = R114.T @ (p[k]-t)
        n['translation']=[float(x) for x in loc]
    print(side,'locals',[np.round(nodes[i]['translation'],4).tolist() for i in ids])
# 复查 parent 结构
par2={}
for i,n in enumerate(nodes):
    for c in n.get('children',[]): par2[c]=i
for side in ('L','R'):
    ids=ID[side]; assert par2[ids[0]]==114 and par2[ids[1]]==ids[0] and par2[ids[2]]==ids[1]
sb=js['extensions']['VRMC_springBone']
for si in (2,5):
    s=sb['springs'][si]; s['name']='ShoulderRuffle'; s['stiffness']=0.6; s['dragForce']=0.3; s['gravityPower']=0.0
# 定位肩荷叶边 comp
pr=js['meshes'][6]['primitives'][0]
P=acc(pr['attributes']['POSITION']); I=acc(pr['indices']).ravel().reshape(-1,3)
parr=np.arange(len(P))
def find(x):
    while parr[x]!=x: parr[x]=parr[parr[x]]; x=parr[x]
    return x
for a,bb,c in I:
    ra,rb,rc=find(a),find(bb),find(c); parr[rb]=ra; parr[find(rc)]=ra
roots=np.array([find(i) for i in range(len(P))])
COMP={'L':9030,'R':9056}
aJ=pr['attributes']['JOINTS_0']; aW=pr['attributes']['WEIGHTS_0']
J=acc(aJ); W=acc(aW)
assert J.dtype==np.uint8 and W.dtype==np.float32
slot={int(n):i for i,n in enumerate(jn)}
assert slot[114]==3 and slot[128]==145 and slot[127]==146 and slot[126]==147
assert slot[161]==165 and slot[160]==166 and slot[159]==167
for side in ('L','R'):
    ids=np.where(roots==COMP[side])[0]; assert len(ids)==208
    x=np.abs(P[ids,0]); s=np.clip((x-0.060)/(0.171-0.060),0,1)
    anchors=[3, slot[ID[side][0]], slot[ID[side][1]], slot[ID[side][2]]]
    ks=[0.0,0.42,0.72,1.0]
    for vi,ss in zip(ids,s):
        # 原权重确认
        assert J[vi,0]==3 and abs(float(W[vi,0])-1)<1e-3, (vi,J[vi],W[vi])
        k=0
        while k<2 and ss>ks[k+1]: k+=1
        f=(ss-ks[k])/(ks[k+1]-ks[k])
        J[vi]=[anchors[k],anchors[k+1],0,0]
        W[vi]=[1-f,f,0.0,0.0]
    print(side,'verts',len(ids),'s range',round(float(s.min()),3),round(float(s.max()),3))
assert np.allclose(W.sum(1),1.0,atol=1e-5)
# 回写 BIN（in-place）
def back(ai,arr):
    a=js['accessors'][ai]; bv=js['bufferViews'][a['bufferView']]; off=bv.get('byteOffset',0)+a.get('byteOffset',0)
    raw=arr.astype(CT[a['componentType']] if a['componentType']!=5121 else np.uint8).tobytes()
    assert len(raw)==a['count']*NC[a['type']]*(4 if a['componentType']==5126 else 1)
    bn[off:off+len(raw)]=raw
back(aJ,J); back(aW,W)
# 同步 inverseBindMatrices：被移动的 6 个关节 IBM = inv(W_new)，否则 skinning 用旧 bind 会把顶点甩飞
ibm_acc=js['skins'][0]['inverseBindMatrices']; IBM=acc(ibm_acc).reshape(188,16).copy()
Mi114=np.linalg.inv(W114)
print('IBM114 vs inv(W114) maxerr', float(np.abs(IBM[slot[114]].reshape(4,4).T-Mi114).max()))
assert np.allclose(IBM[slot[114]].reshape(4,4).T, Mi114, atol=2e-3)
for side in ('L','R'):
    p=[np.array(x) for x in PD[side]]
    for k,nid in enumerate(ID[side]):
        sl=slot[nid]; assert jn[sl]==nid
        Wn=np.eye(4); Wn[:3,:3]=R114; Wn[:3,3]=p[k]
        Mi=np.linalg.inv(Wn)
        IBM[sl]=Mi.T.reshape(-1)  # glTF column-major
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