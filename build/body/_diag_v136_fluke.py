import json,struct,numpy as np
from collections import defaultdict
p=r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v135_earpal.vrm"
b=open(p,"rb").read(); jl=struct.unpack_from("<I",b,12)[0]; j=json.loads(b[20:20+jl]); bo=20+jl; bl=struct.unpack_from("<I",b,bo)[0]; bn=b[bo+8:bo+8+bl]
CT={5126:"<f4",5123:"<u2",5121:"u1",5125:"<u4"}; NC={"VEC3":3,"VEC2":2,"SCALAR":1,"VEC4":4}
def acc(ai):
    a=j["accessors"][ai]; bv=j["bufferViews"][a["bufferView"]]; n=NC[a["type"]]; o=bv.get("byteOffset",0)+a.get("byteOffset",0)
    return np.frombuffer(bn,dtype=CT[a["componentType"]],count=a["count"]*n,offset=o).reshape(a["count"],n)
tr=np.array([0.0,-0.0014426539521596544,0.0])
pr=j["meshes"][4]["primitives"][0]; P=acc(pr["attributes"]["POSITION"]).astype(float)+tr
I=acc(pr["indices"]).ravel().reshape(-1,3).astype(int)
used=np.unique(I); print("used verts",len(used))
# fluke = used verts with y>1.09 and x>0.03 ... use union-find
par=list(range(len(P)))
def find(x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
for t in I:
    a,b_,c=find(t[0]),find(t[1]),find(t[2]); par[b_]=a; par[c]=a
comp=defaultdict(list)
for i in used: comp[find(i)].append(i)
fl=[v for v in comp.values() if len(v)==76][0]
Q=P[fl]; c=Q.mean(0); X=Q-c
sv,U=np.linalg.svd(X,full_matrices=False)[1:]
u=U[0]; w=U[1]; n=U[2]
print("c",c.round(3),"sv",sv.round(3))
print("u",u.round(3),"w",w.round(3),"n",n.round(3))
a=X@u; bb=X@w; cc=X@n
print("a[%.3f,%.3f] b[%.3f,%.3f] c[%.3f,%.3f]"%(a.min(),a.max(),bb.min(),bb.max(),cc.min(),cc.max()))
# orient u from root to tip: root is where nearest stalk vertex is
st=[v for v in comp.values() if len(v)==361][0]; S=P[st]; d=np.linalg.norm(S[:,None,:]-Q[None,:,:],axis=2); i,jj=np.unravel_index(d.argmin(),d.shape); print("nearest stalk-fluke pair dist %.3f stalk %s fluke %s"%(d.min(),S[i].round(3),Q[jj].round(3)))
print("fluke u-coord of nearest-to-stalk vert: %.3f"%a[jj])
# boundary loop
ed=defaultdict(int)
for t in I:
    if t[0] in fl: 
        for x,y in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0])): ed[tuple(sorted((int(x),int(y))))]+=1
print("boundary edges", sum(1 for v in ed.values() if v==1), "total edges", len(ed))

