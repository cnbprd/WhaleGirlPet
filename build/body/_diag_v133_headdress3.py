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
nodes=[i for i,n in enumerate(j["nodes"]) if n.get("mesh")==7]; print("nodes w/ mesh7:",[(i,j["nodes"][i].get("name"),j["nodes"][i].get("skin")) for i in nodes])
def qrot(q,v):
    x,y,z,w=q; vx,vy,vz=v[...,0],v[...,1],v[...,2]
    # rotate vector by quaternion
    u=np.array([x,y,z]); s=np.array(w)
    return 2*np.dot(v,u)[...,None]*u + (s*s-np.dot(u,u))*v + 2*s*np.cross(u,v)
for ni in nodes:
    n=j["nodes"][ni]; t=np.array(n.get("translation",[0,0,0])); q=n.get("rotation",[0,0,0,1]); s=n.get("scale",[1,1,1])
    print("node",ni,"t",t,"q",q,"s",s)
    pr=j["meshes"][7]["primitives"][0]
    P=acc(pr["attributes"]["POSITION"]).astype(float); N=acc(pr["attributes"]["NORMAL"]).astype(float)
    I=acc(pr["indices"]).ravel().reshape(-1,3).astype(int)
    Pw=qrot(q,P*s)+t; Nw=qrot(q,N)
    par=list(range(len(P)))
    def find(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for tt in I:
        a,b_,c=find(tt[0]),find(tt[1]),find(tt[2]); par[b_]=a; par[c]=a
    comp=defaultdict(list)
    for i in range(len(P)): comp[find(i)].append(i)
    for ci,(k,v) in enumerate(sorted(comp.items(), key=lambda kv:-len(kv[1]))):
        Q=Pw[v]; nn=Nw[v]
        print("  comp%d n=%d world x[%.3f,%.3f] y[%.3f,%.3f] z[%.3f,%.3f] meanN=(%.2f,%.2f,%.2f)"%(ci,len(v),Q[:,0].min(),Q[:,0].max(),Q[:,1].min(),Q[:,1].max(),Q[:,2].min(),Q[:,2].max(),*nn.mean(0)))
