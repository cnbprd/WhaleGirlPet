import json, struct, numpy as np, sys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v162_bowredo.vrm"
b = open(SRC, 'rb').read()
jl = struct.unpack_from('<I', b, 12)[0]
j = json.loads(b[20:20 + jl])
bo = 20 + jl + 8
bl = struct.unpack_from('<I', b, 20 + jl)[0]
bn = b[bo:bo + bl]
CT = {5126: '<f4', 5123: '<u2'}; NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}
def acc(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]; n = NC[a['type']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bn, dtype=CT[a['componentType']], count=a['count'] * n, offset=o).reshape(a['count'], n)
def comps(mi, pi, label):
    pr = j['meshes'][mi]['primitives'][pi]
    P = acc(pr['attributes']['POSITION']).astype(float); U = acc(pr['attributes']['TEXCOORD_0']).astype(float)
    I = acc(pr['indices']).ravel().reshape(-1, 3).astype(int)
    g = coo_matrix((np.ones(len(I) * 3), (np.concatenate([I[:, 0], I[:, 1], I[:, 2]]), np.concatenate([I[:, 1], I[:, 2], I[:, 0]]))), shape=(len(P), len(P)))
    nc, lab = connected_components(g, directed=False)
    print(label, 'verts', len(P), 'tris', len(I), 'comps', nc)
    for c in range(nc):
        q = np.where(lab == c)[0]; Q = P[q]; u = np.median(U[q], 0)
        print('  c%d v=%d bbox %s %s u=(%.5f,%.5f)' % (c, len(q), Q.min(0).round(3), Q.max(0).round(3), u[0], u[1]))
for mi, pi in [(6, 0), (6, 1), (6, 3), (7, 0)]:
    comps(mi, pi, 'mesh%d p%d' % (mi, pi))