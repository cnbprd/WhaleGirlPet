# -*- coding: utf-8 -*-
"""v138 diagnostic (on v137): static-pose triangle-triangle penetration check between key mesh groups (no asset change)."""
import json, struct, sys, time
import numpy as np
from collections import defaultdict

P0 = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v145_flukecompact.vrm"
FB = open(P0, "rb").read(); jl = struct.unpack_from("<I", FB, 12)[0]
j = json.loads(FB[20:20 + jl]); bo = 20 + jl; bl = struct.unpack_from("<I", FB, bo)[0]; bn = FB[bo + 8:bo + 8 + bl]
CT = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NC = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}
tr = np.array([0.0, -0.0014426539521596544, 0.0])

def acc(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]; n = NC[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bn, dtype=CT[a["componentType"]], count=a["count"] * n, offset=o).reshape(a["count"], n)

def mesh_tris(mi, prims=None):
    m = j["meshes"][mi]; out = []
    for pi, pr in enumerate(m["primitives"]):
        if prims is not None and pi not in prims: continue
        P = acc(pr["attributes"]["POSITION"]).astype(float) + tr
        I = acc(pr["indices"]).ravel().reshape(-1, 3).astype(int)
        out.append(P[I])
    return np.concatenate(out) if out else np.zeros((0, 3, 3))

def tri_tri(A_tri, B_tri, eps=1e-6):
    """A_tri (3,3), B_tri (3,3): true if they intersect (edges vs triangle both ways)."""
    def seg_tri(p, q, t):
        v0, v1, v2 = t; d = q - p; e1 = v1 - v0; e2 = v2 - v0
        h = np.cross(d, e2); a = np.dot(e1, h)
        if abs(a) < 1e-12: return False
        f = 1.0 / a; s = p - v0; u = f * np.dot(s, h)
        if u < eps or u > 1 - eps: return False
        qv = np.cross(s, e1); v = f * np.dot(d, qv)
        if v < eps or u + v > 1 - eps: return False
        tt = f * np.dot(e2, qv)
        return eps < tt < 1 - eps
    for i in range(3):
        if seg_tri(A_tri[i], A_tri[(i + 1) % 3], B_tri): return True
        if seg_tri(B_tri[i], B_tri[(i + 1) % 3], A_tri): return True
    return False

def check(nameA, A, nameB, B, cell=0.04):
    t0 = time.time()
    bmin = B.reshape(-1, 3).min(0); bmax = B.reshape(-1, 3).max(0)
    # grid
    grid = defaultdict(list)
    Bcen = B.mean(1); Bmin = B.min(1); Bmax = B.max(1)
    for i in range(len(B)):
        ix0, iy0, iz0 = np.floor((Bmin[i] - bmin) / cell).astype(int); ix1, iy1, iz1 = np.floor((Bmax[i] - bmin) / cell).astype(int)
        for x in range(ix0, ix1 + 1):
            for y in range(iy0, iy1 + 1):
                for z in range(iz0, iz1 + 1):
                    grid[(x, y, z)].append(i)
    Amin = A.min(1); Amax = A.max(1)
    hits = []; pairs = 0; tested = 0
    seen = set()
    for i in range(len(A)):
        if (Amax[i] < bmin).any() or (Amin[i] > bmax).any(): continue
        ix0, iy0, iz0 = np.floor((Amin[i] - bmin) / cell).astype(int); ix1, iy1, iz1 = np.floor((Amax[i] - bmin) / cell).astype(int)
        cand = set()
        for x in range(ix0, ix1 + 1):
            for y in range(iy0, iy1 + 1):
                for z in range(iz0, iz1 + 1):
                    cand.update(grid.get((x, y, z), ()))
        for k in cand:
            if ((Bmin[k] > Amax[i]).any() or (Bmax[k] < Amin[i]).any()): continue
            tested += 1
            if tri_tri(A[i], B[k]):
                hits.append((i, k)); seen.add(k)
    dur = time.time() - t0
    msg = "%-22s x %-22s trisA=%d trisB=%d tested=%d HIT_PAIRS=%d uniqueB=%d (%.1fs)" % (nameA, nameB, len(A), len(B), tested, len(hits), len(seen), dur)
    if hits:
        hs = np.array([A[a].mean(0) for a, _ in hits])
        msg += " | A-hit bbox x[%.3f,%.3f] y[%.3f,%.3f] z[%.3f,%.3f]" % (hs[:, 0].min(), hs[:, 0].max(), hs[:, 1].min(), hs[:, 1].max(), hs[:, 2].min(), hs[:, 2].max())
    print(msg, flush=True)
    return hits

tail = mesh_tris(4)
outfit = mesh_tris(6)
apron = mesh_tris(13)
skirt_prims = mesh_tris(6, prims={0})
hair = mesh_tris(5)
lh1 = mesh_tris(9); lh2 = mesh_tris(14)
body = mesh_tris(0, prims={0})

which = sys.argv[1] if len(sys.argv) > 1 else "tail"
if which == "tail":
    check("FinTail", tail, "MaidOutfit(all)", outfit)
    check("FinTail", tail, "ApronFrill", apron)
    check("FinTail", tail, "Hair001", hair)
    check("FinTail", tail, "LongHair1+2", np.concatenate([lh1, lh2]))
elif which == "hair":
    check("Hair001", hair, "MaidOutfit(all)", outfit)
    check("Hair001", hair, "Body", body)
elif which == "lh":
    check("LongHair1+2", np.concatenate([lh1, lh2]), "MaidOutfit(all)", outfit)
elif which == "head":
    head = mesh_tris(7)
    check("Headdress", head, "Hair001", hair)
    check("Headdress", head, "Body", body)
elif which == "ear":
    ear = np.concatenate([mesh_tris(1), mesh_tris(2)])
    check("EarFinL+R", ear, "Hair001", hair)
    check("EarFinL+R", ear, "Body", body)







