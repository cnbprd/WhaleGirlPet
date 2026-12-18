# -*- coding: utf-8 -*-
"""v156 clipcheck — static rest-pose triangle-triangle intersection scan with uniform grid prefilter."""
import json, struct
import numpy as np

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v155_earcolor.vrm"
b = open(SRC, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]
j = json.loads(b[20:20 + jl]); bo = 20 + jl + 8; bn = b[bo:]
CT = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}; NC = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}
def acc(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    n = NC[a['type']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bn, dtype=CT[a['componentType']], count=a['count'] * n, offset=o).reshape(a['count'], n)

def tris(mi, pi):
    p = j['meshes'][mi]['primitives'][pi]
    P = acc(p['attributes']['POSITION']).astype(float)
    I = acc(p['indices']).ravel().reshape(-1, 3).astype(int)
    return P[I]

def seg_tri(o, d, v0, v1, v2, eps=1e-9):
    e1 = v1 - v0; e2 = v2 - v0
    p = np.cross(d, e2); det = (e1 * p).sum(1)
    ok = np.abs(det) > eps
    inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
    tv = o - v0
    u = (tv * p).sum(1) * inv
    q = np.cross(tv, e1)
    v = (d * q).sum(1) * inv
    t = (e2 * q).sum(1) * inv
    hit = ok & (u >= -1e-7) & (v >= -1e-7) & (u + v <= 1 + 1e-7) & (t >= 1e-7) & (t <= 1 - 1e-7)
    return np.where(hit, t, np.nan)

def tri_tri_mask(A, B):
    hit = np.zeros(len(A), bool)
    for (E, T) in ((A, B), (B, A)):
        for k in range(3):
            o = E[:, k]; d = E[:, (k + 1) % 3] - o
            hit |= ~np.isnan(seg_tri(o, d, T[:, 0], T[:, 1], T[:, 2]))
    return hit

def scan(nameA, A, nameB, B, cell=0.02):
    abA = (A.min(1), A.max(1)); abB = (B.min(1), B.max(1))
    mn = np.minimum(abA[0].min(0), abB[0].min(0)); mx = np.maximum(abA[1].max(0), abB[1].max(0))
    dims = np.maximum(1, np.ceil((mx - mn) / cell).astype(int))
    def keys(lo, hi):
        k0 = np.floor((lo - mn) / cell).astype(int); k1 = np.floor((hi - mn) / cell).astype(int)
        out = []
        for t in range(len(lo)):
            r = []
            for ix in range(k0[t, 0], k1[t, 0] + 1):
                for iy in range(k0[t, 1], k1[t, 1] + 1):
                    for iz in range(k0[t, 2], k1[t, 2] + 1):
                        r.append((ix * dims[1] + iy) * dims[2] + iz)
            out.append(r)
        return out
    gB = {}
    for t, ks in enumerate(keys(*abB)):
        for k in ks: gB.setdefault(k, []).append(t)
    cand = []
    for a, ks in enumerate(keys(*abA)):
        s = set()
        for k in ks: s.update(gB.get(k, ()))
        for bidx in s:
            if all(abA[0][a] <= abB[1][bidx]) and all(abB[0][bidx] <= abA[1][a]):
                cand.append((a, bidx))
    if not cand:
        print(f"{nameA} vs {nameB}: candidates 0 -> 0 hits"); return
    cand = np.array(cand); ii = cand[:, 0]; jj = cand[:, 1]
    hit = tri_tri_mask(A[ii], B[jj])
    print(f"{nameA} vs {nameB}: aabb candidates {len(cand)} -> tri-tri hits {int(hit.sum())}")
    if hit.any():
        pts = A[ii[hit]].reshape(-1, 3)
        print("   hit pts bbox", pts.min(0).round(3), pts.max(0).round(3), "centroid", pts.mean(0).round(3))
    return int(hit.sum())

tail = tris(4, 0); p1 = tris(6, 1); p7 = tris(6, 7); p0 = tris(6, 0); m13 = tris(13, 0)
hair = tris(5, 0); lh9 = tris(9, 0); lh14 = tris(14, 0)
print("tris: tail", len(tail), "p1", len(p1), "p7", len(p7), "p0", len(p0), "m13", len(m13), "hair", len(hair), "lh9", len(lh9), "lh14", len(lh14))
print("tail bbox", tail.reshape(-1, 3).min(0).round(3), tail.reshape(-1, 3).max(0).round(3))
scan("tail", tail, "apron p1", p1)
scan("tail", tail, "hem frill p7", p7)
scan("tail", tail, "apron frill m13", m13)
scan("tail", tail, "bodice p0", p0)
scan("hair", hair, "p0", p0, cell=0.03)
scan("hair", lh9, "p0", p0)
scan("hair", lh14, "p0", p0)