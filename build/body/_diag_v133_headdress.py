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
m=j["meshes"][7]; print("mesh7 name",m.get("name"),"prims",len(m["primitives"]))
for pi,pr in enumerate(m["primitives"]):
    P=acc(pr["attributes"]["POSITION"]).astype(float); U=acc(pr["attributes"]["TEXCOORD_0"]).astype(float)
    I=acc(pr["indices"]).ravel().reshape(-1,3).astype(int)
    par=list(range(len(P)))
    def find(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for t in I:
        a,b_,c=find(t[0]),find(t[1]),find(t[2]); par[b_]=a; par[c]=a
    comp=defaultdict(list)
    for i in range(len(P)): comp[find(i)].append(i)
    tri=defaultdict(int)
    for t in I: tri[find(t[0])]+=1
    print("prim",pi,"verts",len(P),"tris",len(I),"comps",len(comp),"mat",pr.get("material"))
    for k,v in sorted(comp.items(), key=lambda kv:-len(kv[1])):
        Q=P[v]; uv=U[v]
        print("   comp n=%d tri=%d x[%.3f,%.3f] y[%.3f,%.3f] z[%.3f,%.3f] uv[%.2f..%.2f,%.2f..%.2f]"%(len(v),tri[k],Q[:,0].min(),Q[:,0].max(),Q[:,1].min(),Q[:,1].max(),Q[:,2].min(),Q[:,2].max(),uv[:,0].min(),uv[:,0].max(),uv[:,1].min(),uv[:,1].max()))
    if pi==0:
        print("   node7", j["nodes"][7].get("translation"), j["nodes"][7].get("rotation"), j["nodes"][7].get("scale"))
        for pi2 in (0,1): print("   mat",j["meshes"][7]["primitives"][pi2].get("material"), j["materials"][j["meshes"][7]["primitives"][pi2]["material"]].get("name"))
