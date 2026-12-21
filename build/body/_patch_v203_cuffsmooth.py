# v203 cuffsmooth: 两处微调
# 1) 遗留㉓：袖口 1408v 的 spring 权重由两段线性改为 smoothstep(t)=3t^2-2t^3，消外环硬边折线
# 2) 遗留⑳：后腰垂带 spring 3/6 stiffness 0.4→0.22、dragForce 0.25→0.20，让垂带摆动更明显
import json, struct, numpy as np
SRC=r'F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v202_cuffspring.vrm'
DST=r'F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v203_cuffsmooth.vrm'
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
def sm(t): return 3*t*t-2*t*t*t
nodes=js['nodes']; jn=js['skins'][0]['joints']
assert len(jn)==188 and len(js['extensions']['VRMC_springBone']['springs'])==36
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
# 槽位确认（与 v202 print 一致）
slots={'L':[155,156,157],'R':[175,176,177]}
assert jn[155]==138 and jn[156]==137 and jn[157]==136 and jn[175]==171 and jn[176]==170 and jn[177]==169
for side,comps in [('L',[1393,3924,8836]),('R',[1421,3972,8876])]:
    sl=slots[side]; n=0; fmax=0.0
    for comp in comps:
        ids=np.where(roots==comp)[0]; n+=len(ids)
        s=np.clip((np.abs(P[ids,0])-0.4057)/0.0771,0,1)
        for vi,ss in zip(ids,s):
            if ss<=0.45:
                f=float(sm(ss/0.45)); J[vi]=[sl[0],sl[1],0,0]; W[vi]=[1-f,f,0.0,0.0]
            else:
                f=float(sm((ss-0.45)/0.55)); J[vi]=[sl[1],sl[2],0,0]; W[vi]=[1-f,f,0.0,0.0]
            fmax=max(fmax,abs(f))
    print(side,'verts',n)
assert np.allclose(W.sum(1),1.0,atol=1e-5)
back(aJ,J); back(aW,W)
# 垂带 spring 3/6 调软
sb=js['extensions']['VRMC_springBone']
for si in (3,6):
    s=sb['springs'][si]; assert s['name']=='BowTail'
    print('spring',si,'before',{k:round(v,3) if isinstance(v,float) else v for k,v in s.items() if k in ('stiffness','dragForce','gravityPower')})
    s['stiffness']=0.22; s['dragForce']=0.20; s['gravityPower']=0.0
    print('spring',si,'after',{k:round(v,3) if isinstance(v,float) else v for k,v in s.items() if k in ('stiffness','dragForce','gravityPower')})
js['buffers'][0]['byteLength']=len(bn)
b32=bytes(bn)
js2=json.dumps(js,ensure_ascii=False,separators=(',',':')).encode('utf-8'); js2+=b' '*((4-len(js2)%4)%4)
tot=12+8+len(js2)+8+len(b32)
out=struct.pack('<4sII',b'glTF',2,tot)+struct.pack('<I4s',len(js2),b'JSON')+js2+struct.pack('<I4s',len(b32),b'BIN\x00')+b32
open(DST,'wb').write(out)
print('wrote',len(out),'bin',len(b32))