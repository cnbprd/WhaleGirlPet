# v218 relaxedhands: 在 v215 指骨/权重基础上，把双手四指（L/R × Index/Middle/Ring/Little 共 8 链 24 根）rest 姿态
# 沿掌心方向（世界 v=(0,-0.90,+0.435)）预卷：骨1 6° / 骨2 20° / 骨3 14°（累计 40°，约对应 v217 d≈0.95 的自然微卷）。
# 只改 24 个指骨节点 rotation（局部四元数），translation 不变，IBM 不变；顶点/面/UV/材质/权重/节点数/188 joints/36 springs/570 morph 全部不变。
import json, struct, numpy as np
SRC=r'F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v215_fingerrig.vrm'
DST=r'F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v218_relaxedhands.vrm'
b=open(SRC,'rb').read(); jl=struct.unpack_from('<I',b,12)[0]; js=json.loads(b[20:20+jl]); bo=20+jl+8; bn=bytearray(b[bo:])
nodes=js['nodes']; jn=js['skins'][0]['joints']; slot={int(n):i for i,n in enumerate(jn)}
assert len(jn)==188 and len(js['extensions']['VRMC_springBone']['springs'])==36 and len(js['meshes'])==15
def q2R(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def R2q(R):
    t=R[0,0]+R[1,1]+R[2,2]
    if t>0:
        s=np.sqrt(t+1)*2; w=0.25*s; x=(R[2,1]-R[1,2])/s; y=(R[0,2]-R[2,0])/s; z=(R[1,0]-R[0,1])/s
    else:
        i=int(np.argmax([R[0,0],R[1,1],R[2,2]]))
        if i==0:
            s=np.sqrt(1+R[0,0]-R[1,1]-R[2,2])*2; w=(R[2,1]-R[1,2])/s; x=0.25*s; y=(R[0,1]+R[1,0])/s; z=(R[0,2]+R[2,0])/s
        elif i==1:
            s=np.sqrt(1+R[1,1]-R[0,0]-R[2,2])*2; w=(R[0,2]-R[2,0])/s; x=(R[0,1]+R[1,0])/s; y=0.25*s; z=(R[1,2]+R[2,1])/s
        else:
            s=np.sqrt(1+R[2,2]-R[0,0]-R[1,1])*2; w=(R[1,0]-R[0,1])/s; x=(R[0,2]+R[2,0])/s; y=(R[1,2]+R[2,1])/s; z=0.25*s
    return np.array([x,y,z,w])/np.linalg.norm([x,y,z,w])
def qmul(a,b):
    x1,y1,z1,w1=a; x2,y2,z2,w2=b
    return np.array([w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2])
def axis_angle(axis,th):
    axis=axis/np.linalg.norm(axis); s=np.sin(th/2.0); return np.array([axis[0]*s,axis[1]*s,axis[2]*s,np.cos(th/2.0)])
def lm(n):
    M=np.eye(4); M[:3,:3]=q2R(n.get('rotation',[0,0,0,1]))*np.array(n.get('scale',[1,1,1])); M[:3,3]=n.get('translation',[0,0,0]); return M
par={}
for i,n in enumerate(nodes):
    for c in n.get('children',[]): par[c]=i
def world(i):
    M=lm(nodes[i])
    while i in par:
        i=par[i]; M=lm(nodes[i])@M
    return M
nb={n.get('name'):i for i,n in enumerate(nodes)}
snap={nm:np.array(nodes[nb[nm]].get('rotation',[0,0,0,1]),float) for s in 'LR' for f in ['Index','Middle','Ring','Little'] for nm in [f'J_Bip_{s}_{f}{k}' for k in (1,2,3)]}
# 读 m0 p0 顶点/权重/IBM 供蒙皮位移核算
CT={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}; NC={'VEC3':3,'VEC2':2,'SCALAR':1,'VEC4':4,'MAT4':16}
def acc(i):
    a=js['accessors'][i]; bv=js['bufferViews'][a['bufferView']]; off=bv.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(bytes(bn),dtype=CT[a['componentType']],count=a['count']*NC[a['type']],offset=off).reshape(a['count'],NC[a['type']]).copy()
pr=js['meshes'][0]['primitives'][0]; at=pr['attributes']; P=acc(at['POSITION']).astype(float)
W0=acc(at['WEIGHTS_0']).astype(float); J0=acc(at['JOINTS_0']).astype(int)
IBM=acc(js['skins'][0]['inverseBindMatrices']).reshape(188,16).astype(float).copy()
def skin_pos(P,W,J,IBM):
    out=np.zeros_like(P)
    for k in range(4):
        w=W[:,k]; m=w>1e-5
        if not m.any(): continue
        # 每个 joint slot 分别算矩阵；slot 最多 188，直接循环槽更简单
    for sl in np.unique(J[W>1e-4]):
        mask=(J==sl)&(W>1e-4); w=W[mask].reshape(mask.sum(),4); # not used
    # 逐顶点四权重
    Wm=np.zeros((len(P),4,4,4))
    for i in range(len(P)):
        for k in range(4):
            if W[i,k]<=1e-5: continue
            out[i]+=W[i,k]*(world(jn[int(J[i,k])])@IBM[int(J[i,k])].reshape(4,4))[:3,:3].dot(P[i])[:] if False else 0
    return out
# 更简洁的蒙皮：每槽预乘 M_s = W_s @ IBM_s（列主序 IBM 需 reshape(4,4).T）
def skin_all():
    Ms={}
    for sl in range(188):
        Ms[sl]=world(jn[sl])@IBM[sl].reshape(4,4).T
    out=np.zeros_like(P)
    for i in range(len(P)):
        ph=np.append(P[i],1.0)
        for k in range(4):
            w=W0[i,k]
            if w>1e-6:
                out[i]+=w*(Ms[int(J0[i,k])]@ph)[:3]
    return out
P_before=skin_all()
ang=np.deg2rad([6.0,20.0,14.0])
v_des=np.array([0.0,-0.90,0.435]); v_des/=np.linalg.norm(v_des)
changed=[]
for side,sign in (('L',1.0),('R',-1.0)):
    xdir=np.array([sign,0,0])
    a_w=np.cross(xdir,v_des); a_w/=np.linalg.norm(a_w)
    for fname in ['Index','Middle','Ring','Little']:
        for k in (1,2,3):
            nm=f'J_Bip_{side}_{fname}{k}'; nid=nb[nm]; pnid=par[nid]
            Rpar=world(pnid)[:3,:3]
            # 世界空间绕 a_w 转 ang[k-1]；转 parent 局部：Rpar^T R_w Rpar
            Rd=Rpar.T@q2R(axis_angle(a_w,ang[k-1]))@Rpar
            qold=snap[nm]
            qnew=qmul(R2q(Rd),qold); qnew/=np.linalg.norm(qnew)
            nodes[nid]['rotation']=[float(x) for x in qnew]
            changed.append((nm,float(np.degrees(ang[k-1]))))
# 核算：只有指管顶点位移
P_after=skin_all()
moved=np.linalg.norm(P_after-P_before,axis=1)
print('changed nodes',len(changed),'max moved verts',int((moved>1e-6).sum()),'max disp mm',float(moved.max()*1000))
# 逐指检查方向与位移
finger_slots={}
for side in 'LR':
    for fname in ['Index','Middle','Ring','Little']:
        names=[f'J_Bip_{side}_{fname}{k}' for k in (1,2,3)]; finger_slots[(side,fname)]=set(slot[nb[nm]] for nm in names)
for (side,fname),sls in finger_slots.items():
    sel=(np.isin(J0,list(sls))&(W0>1e-4)).any(1)
    d=P_after[sel]-P_before[sel]; m=moved[sel]
    top=np.argsort(m)[-7:]
    dd=d[top].mean(0)
    print(f'{side} {fname}: verts {int(sel.sum())} maxdisp {m.max()*1000:.1f}mm mean_tip_delta mm ({dd[0]*1000:+.1f},{dd[1]*1000:+.1f},{dd[2]*1000:+.1f})')
# 出文件
b32=bytes(bn); js2=json.dumps(js,ensure_ascii=False,separators=(',',':')).encode('utf-8'); js2+=b' '*((4-len(js2)%4)%4)
tot=12+8+len(js2)+8+len(b32)
out=struct.pack('<4sII',b'glTF',2,tot)+struct.pack('<I4s',len(js2),b'JSON')+js2+struct.pack('<I4s',len(b32),b'BIN\x00')+b32
open(DST,'wb').write(out)
print('wrote',len(out),'bytes')