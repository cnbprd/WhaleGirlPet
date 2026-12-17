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
used=np.unique(I)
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
sv,U=np.linalg.svd(X,full_matrices=False)[1:]; u,w,n=U
a=X@u; bb=X@w; cc=X@n
front=[i for i in range(76) if cc[i]>0]; R=np.array([0.291,1.088,-0.369])-c
print("R local a=%.3f b=%.3f c=%.3f"%(R@u,R@w,R@n))
o=np.argsort(bb[front])
for i in o:
    k=front[i]; print("  a=%.3f b=%.3f c=%+.3f"%(a[k],bb[k],cc[k]))
