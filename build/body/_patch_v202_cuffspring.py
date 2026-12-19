# v202 cuffspring: 复用最后一批零权重死链中的 2 条（spring 8 / 11，各 3 节），给左右袖口三层环饰
# (m6 p0: 袖口带 comp1393/1421 364v + 白环 comp3924/3972 200v + 外白环 comp8836/8876 140v；原 100% 绑 Left/RightForeArm slot50/69)
# 链沿前臂轴(+x/−x)从袖口内缘到外缘；只改节点/权重/IBM/spring 8,11 参数；36 springs/188 joints 不变
import json, struct, numpy as np
SRC=r'F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v201_bowspr.vrm'
DST=r'F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v202_cuffspring.vrm'
b=open(SRC,'rb').read(); jl=struct.unpack_from('<I',b,12)[0]; js=json.loads(b[20:20+jl]); bo=20+jl+8; bn=bytearray(b[bo:])
CT={5126:'<f4',5123:'<u2',5121:'<u1',5125:'<u4'}; NC={'VEC3':3,'VEC2':2,'SCALAR':1,'VEC4':4,'MAT4':16}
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
AX=-0.0255
CH={
 'L':dict(ids=[138,137,136],par=92,old=[148],sgn=1,pts=[(0.408,1.3944,AX),(0.447,1.3944,AX),(0.478,1.3944,AX)],
          names=['J_Sec_L_CuffFrill_01','J_Sec_L_CuffFrill_02','J_Sec_L_CuffFrill_03'],si=8,comps=[1393,3924,8836],oslot=50),
 'R':dict(ids=[171,170,169],par=111,old=[181],sgn=-1,pts=[(-0.408,1.3944,AX),(-0.447,1.3944,AX),(-0.478,1.3944,AX)],
          names=['J_Sec_R_CuffFrill_01','J_Sec_R_CuffFrill_02','J_Sec_R_CuffFrill_03'],si=11,comps=[1421,3972,8876],oslot=69),
}
sb=js['extensions']['VRMC_springBone']
for key,c in CH.items():
    ids=c['ids']; p=[np.array(x) for x in c['pts']]; Pnode=c['par']
    WP=world(Pnode); RP=WP[:3,:3].copy(); PP=WP[:3,3].copy()
    print(key,'parent',nodes[Pnode]['name'],'pos',np.round(PP,4))
    assert sb['springs'][c['si']]['joints']==ids
    c['slots']=[slot[i] for i in ids]
    assert slot[Pnode]==c['oslot']
    for op in c['old']:
        if ids[0] in nodes[op].get('children',[]): nodes[op]['children'].remove(ids[0])
    nodes[Pnode].setdefault('children',[]).append(ids[0])
    for k,nid in enumerate(ids):
        n=nodes[nid]; n['name']=c['names'][k]; n['rotation']=[0.0,0.0,0.0,1.0]; n['scale']=[1.0,1.0,1.0]
        t = PP if k==0 else p[k-1]
        n['translation']=[float(x) for x in (RP.T @ (p[k]-t))]
    s=sb['springs'][c['si']]; s['name']='CuffFrill'; s['stiffness']=0.45; s['dragForce']=0.25; s['gravityPower']=0.0
    print(key,'slots',c['slots'],'locals',[np.round(nodes[i]['translation'],4).tolist() for i in ids])
par2={}
for i,n in enumerate(nodes):
    for cc in n.get('children',[]): par2[cc]=i
for key,c in CH.items():
    ids=c['ids']; assert par2[ids[0]]==c['par'] and par2[ids[1]]==ids[0] and par2[ids[2]]==ids[1]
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
J=acc(aJ); W=acc(aW); assert J.dtype==np.uint8 and W.dtype==np.float32
for key,c in CH.items():
    sl=c['slots']; os=c['oslot']; tot=0; ss_all=[]
    for comp in c['comps']:
        ids=np.where(roots==comp)[0]; tot+=len(ids)
        s=np.clip((np.abs(P[ids,0])-0.4057)/0.0771,0,1); ss_all.append(s)
        for vi,ss in zip(ids,s):
            assert J[vi,0]==os and abs(float(W[vi,0])-1)<1e-3, (vi,J[vi],W[vi])
            if ss<=0.45:
                f=ss/0.45; J[vi]=[sl[0],sl[1],0,0]; W[vi]=[1-f,f,0.0,0.0]
            else:
                f=(ss-0.45)/(1.0-0.45); J[vi]=[sl[1],sl[2],0,0]; W[vi]=[1-f,f,0.0,0.0]
    s=np.concatenate(ss_all)
    print(key,'verts',tot,'s',round(float(s.min()),3),round(float(s.max()),3))
assert np.allclose(W.sum(1),1.0,atol=1e-5)
back(aJ,J); back(aW,W)
ibm_acc=js['skins'][0]['inverseBindMatrices']; IBM=acc(ibm_acc).reshape(188,16).copy()
for key,c in CH.items():
    Pnode=c['par']; WP=world(Pnode); RP=WP[:3,:3].copy()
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