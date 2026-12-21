import struct, json, sys, numpy as np

src = r"F:\WhaleGirlPet\build\route_b\whale_girl_b1_maid_v89_bib_wide.vrm"
dst = r"F:\WhaleGirlPet\build\route_b\whale_girl_b1_maid_v90_stock_white.vrm"

b = open(src, "rb").read()
off = 12
jl, jt = struct.unpack_from("<I4s", b, off)
j = json.loads(b[off + 8:off + 8 + jl])
bo = off + 8 + jl
bl, bt = struct.unpack_from("<I4s", b, bo)
bn = bytearray(b[bo + 8:bo + 8 + bl])

def acc_info(ai):
    a = j["accessors"][ai]
    bv = j["bufferViews"][a["bufferView"]]
    n = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}[a["type"]]
    dt = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}[a["componentType"]]
    o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bn, dtype=dt, count=a["count"] * n, offset=o).reshape(a["count"], n), a, bv, dt

mi = 12
assert "Stockings" in j["meshes"][mi]["name"]
pr = j["meshes"][mi]["primitives"][0]
nr, a, bv, dt = acc_info(pr["attributes"]["NORMAL"])
assert a["componentType"] == 5126 and a["type"] == "VEC3" and bv.get("byteStride", 12) == 12
old = nr.copy()
# 压低横向分量 nx 的权重，让袜子正面法线更朝 +z，Toon 侧向阴影变浅，白丝袜更亮更均匀
nx = old[:, 0:1] * 0.25
nz = old[:, 2:3]
nn = np.concatenate([nx, np.zeros_like(nx), nz], axis=1)
nn /= np.linalg.norm(nn, axis=1, keepdims=True)
o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
bn[o:o + nn.nbytes] = nn.astype(dt).tobytes()

out = bytearray()
out += struct.pack("<4sII", b"glTF", 2, 0)
jb = json.dumps(j, separators=(",", ":")).encode("utf-8")
jb += b" " * ((4 - len(jb) % 4) % 4)
out += struct.pack("<I4s", len(jb), b"JSON") + jb
out += struct.pack("<I4s", len(bn), b"BIN\x00") + bn
struct.pack_into("<I", out, 8, len(out))
open(dst, "wb").write(out)
print("v90 written", len(out), "normal z mean", nn[:, 2].mean(), "min nz", nn[:, 2].min())