# v199 hemslot: 在 m6 p7 追加「白色衬带」(41列×4行=164v / 240tri) 藏于褶边(p7 483v)内侧 r_rim+4.5mm
# 遮住褶边齿缝透出的藏青底(navy r~0.25)与金饰(gold r~0.25)，不碰任何原顶点/权重/材质
import json, struct, numpy as np, collections
SRC=r'F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v198_soletip.vrm'
DST=r'F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v199_hemslot.vrm'
b=open(SRC,'rb').read(); jl=struct.unpack_from('<I',b,12)[0]; js=json.loads(b[20:20+jl]); bo=20+jl+8; bn=bytearray(b[bo:])
CT={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}; NC={'VEC3':3,'VEC2':2,'SCALAR':1,'VEC4':4,'MAT4':16}
def acc(i):
    a=js['accessors'][i]; bv=js['bufferViews'][a['bufferView']]; off=bv.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(bytes(bn),dtype=CT[a['componentType']],count=a['count']*NC[a['type']],offset=off).reshape(a['count'],NC[a['type']]).copy()
m6=js['meshes'][6]; pr7=m6['primitives'][7]
P=acc(pr7['attributes']['POSITION']); Nrm=acc(pr7['attributes']['NORMAL']); U=acc(pr7['attributes']['TEXCOORD_0']); J=acc(pr7['attributes']['JOINTS_0']); W=acc(pr7['attributes']['WEIGHTS_0']); IDX=acc(pr7['indices']).reshape(-1).astype(np.int64)
def comps(P,I):
    par=list(range(len(P)))
    def f(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for a,bb,cc in I:
        ra,rb_,rc=f(a),f(bb),f(cc); par[rb_]=ra; par[f(rc)]=ra
    return np.array([f(i) for i in range(len(P))])
r=comps(P,IDX.reshape(-1,3)); rid=[rt for rt,c in collections.Counter(r.tolist()).items() if c==483][0]; ids=np.where(r==rid)[0]
rim=ids[np.abs(P[ids,1]-0.79144)<0.0008]; assert len(rim)==161
C=np.array([0.0,0.02])
ang_rim=np.degrees(np.arctan2(P[rim,0]-C[0],P[rim,2]-C[1])); rad_rim=np.hypot(P[rim,0]-C[0],P[rim,2]-C[1])
o=np.argsort(ang_rim); A=ang_rim[o]; R=rad_rim[o]
# 去重复角度取均值
ua=[];ur=[]
for a in np.unique(np.round(A,3)):
    m=np.abs(A-a)<0.002; ua.append(a); ur.append(R[m].mean())
ua=np.array(ua); ur=np.array(ur)
NC_=41; TH=np.linspace(-37.0,37.4,NC_); RR=np.interp(TH,ua,ur)+0.0045
YS=np.array([0.780,0.760,0.740,0.720,0.700]); NR=len(YS)
# 每列权重取最近 rim 顶点
cols=[]
for t in TH:
    k=rim[np.argmin(np.abs(ang_rim-t))]; cols.append(k)
verts=[]; norms=[]; uvs=[]; js_=[]; ws=[]
for i,t in enumerate(TH):
    th=np.radians(t); sv=np.sin(th); cv=np.cos(th); rr=RR[i]
    for j,y in enumerate(YS):
        verts.append([C[0]+rr*sv, y, C[1]+rr*cv]); norms.append([sv,0.0,cv]); uvs.append([0.09375,0.5]); js_.append(J[cols[i]]); ws.append(W[cols[i]])
verts=np.array(verts,np.float32); norms=np.array(norms,np.float32); uvs=np.array(uvs,np.float32); js_=np.array(js_,np.uint8); ws=np.array(ws,np.float32)
assert np.allclose(ws.sum(1),1,atol=1e-4)
NV=len(verts); n0=len(P); assert n0==1308
tris=[]
for i in range(NC_-1):
    for j in range(NR-1):
        a=i*NR+j; b=(i+1)*NR+j; c=(i+1)*NR+j+1; d=i*NR+j+1
        # winding check outward
        pa,pb,pd=verts[a],verts[b],verts[d]; fn=np.cross(pb-pa,pd-pa)
        if fn[2]<0: tris+= [(a,d,b),(b,d,c)]
        else: tris+=[(a,b,d),(b,c,d)]
tris=np.array(tris,np.int64)+n0
# check all outward (front-facing +z-ish)
out=0
for t in tris:
    fn=np.cross(verts[t[1]-n0]-verts[t[0]-n0],verts[t[2]-n0]-verts[t[0]-n0]); out+= fn[2]>0
print('verts',NV,'tris',len(tris),'outward',out)
# append BIN
def append_bv(data, target=None):
    while len(bn)%4: bn.append(0)
    off=len(bn); bn.extend(data); bv={'buffer':0,'byteOffset':off,'byteLength':len(data)}
    if target is not None: bv['target']=target
    js['bufferViews'].append(bv); return len(js['bufferViews'])-1
def add_acc(arr,ctype,atype,norm=False,minmax=False):
    bv=append_bv(arr.tobytes(),34962 if ctype==5126 or ctype==5121 else None)
    a={'bufferView':bv,'componentType':ctype,'count':int(arr.shape[0]),'type':atype}
    if norm: a['normalized']=True
    if minmax: a['min']=[float(x) for x in arr.min(0)]; a['max']=[float(x) for x in arr.max(0)]
    js['accessors'].append(a); return len(js['accessors'])-1
AV=np.concatenate([P,verts]); AN=np.concatenate([Nrm,norms]); AU=np.concatenate([U,uvs]); AJ=np.concatenate([J,js_]); AW=np.concatenate([W,ws])
assert len(AV)==1308+NV and np.allclose(AW.sum(1),1,atol=2e-3), (len(AV),AW.sum(1).min())
aP=add_acc(AV,5126,'VEC3',minmax=True); aN=add_acc(AN,5126,'VEC3'); aU=add_acc(AU,5126,'VEC2'); aJ=add_acc(AJ,5121,'VEC4'); aW=add_acc(AW,5126,'VEC4')
newidx=np.concatenate([IDX,tris.reshape(-1)]).astype('<u2')
aIL=add_acc(newidx,5123,'SCALAR') if False else None
# indices: bufferView target 34963
while len(bn)%4: bn.append(0)
off=len(bn); bn.extend(newidx.tobytes()); js['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(newidx)*2,'target':34963})
js['accessors'].append({'bufferView':len(js['bufferViews'])-1,'componentType':5123,'count':len(newidx),'type':'SCALAR'})
aI=len(js['accessors'])-1
pr7['attributes'].update({'POSITION':aP,'NORMAL':aN,'TEXCOORD_0':aU,'JOINTS_0':aJ,'WEIGHTS_0':aW}); pr7['indices']=aI
js['buffers'][0]['byteLength']=len(bn)
b32=bytes(bn)
js2=json.dumps(js,ensure_ascii=False,separators=(',',':')).encode('utf-8'); js2+=b' '*((4-len(js2)%4)%4)
tot=12+8+len(js2)+8+len(b32)
out=struct.pack('<4sII',b'glTF',2,tot)+struct.pack('<I4s',len(js2),b'JSON')+js2+struct.pack('<I4s',len(b32),b'BIN\x00')+b32
open(DST,'wb').write(out)
print('wrote',len(out),'bin',len(b32),'acc',len(js['accessors']),'bv',len(js['bufferViews']))
