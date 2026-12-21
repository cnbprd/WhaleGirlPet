import json, struct, numpy as np
from collections import defaultdict
p=r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v132_tailfin.vrm"
b=open(p,"rb").read(); off=12
jl=struct.unpack_from("<I",b,off)[0]; j=json.loads(b[off+8:off+8+jl]); bo=off+8+jl
bl=struct.unpack_from("<I",b,bo)[0]; bn=bytes(b[bo+8:bo+8+bl])
CT={5126:"<f4",5123:"<u2",5121:"u1",5125:"<u4"}; NC={"VEC3":3,"VEC2":2,"SCALAR":1,"VEC4":4}
def acc(ai):
    a=j["accessors"][ai]; bv=j["bufferViews"][a["bufferView"]]; n=NC[a["type"]]; o=bv.get("byteOffset",0)+a.get("byteOffset",0)
    return np.frombuffer(bn,dtype=CT[a["componentType"]],count=a["count"]*n,offset=o).reshape(a["count"],n)
pr=j["meshes"][7]["primitives"][0]
P=acc(pr["attributes"]["POSITION"]).astype(float); N=acc(pr["attributes"]["NORMAL"]).astype(float)
I=acc(pr["indices"]).ravel().reshape(-1,3).astype(int)
par=list(range(len(P)))
def find(x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
for t in I:
    a,b_,c=find(t[0]),find(t[1]),find(t[2]); par[b_]=a; par[c]=a
comp=defaultdict(list)
for i in range(len(P)): comp[find(i)].append(i)
for ci,(k,v) in enumerate(sorted(comp.items(), key=lambda kv:-len(kv[1]))):
    Q=P[v]; nm=N[v]; c=Q.mean(0); sv=np.linalg.svd(Q-c,compute_uv=False)
    # boundary edges
    ed=defaultdict(int)
    for t in I:
        if find(t[0])!=k: continue
        for a,b_ in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0])): ed[tuple(sorted((int(a),int(b_))))]+=1
    be=[e for e,n in ed.items() if n==1]; ne=[e for e,n in ed.items() if n>2]
    el=np.array([np.linalg.norm(P[e[0]]-P[e[1]]) for e in be]) if be else np.array([0.])
    print("comp%d n=%d tri=%d center=(%.3f,%.3f,%.3f) sv=%s meanN=(%.2f,%.2f,%.2f) boundary=%d nonmanifold=%d edge_len med=%.4f"%(ci,len(v),sum(1 for t in I if find(t[0])==k),c[0],c[1],c[2],np.round(sv,3),*nm.mean(0),len(be),len(ne),np.median(el)))
    # sample points: y-slices profile along x
    idx=np.argsort(Q[:,0]); 
    print("   y by x-quantiles:", " ".join("%.3f"%Q[idx[int(q*(len(idx)-1))],1] for q in np.linspace(0,1,9)))
    print("   z by x-quantiles:", " ".join("%.3f"%Q[idx[int(q*(len(idx)-1))],2] for q in np.linspace(0,1,9)))
