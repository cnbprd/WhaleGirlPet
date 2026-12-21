import struct, json, numpy as np

src = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v95_hair_wave.vrm"
dst = r"F:\WhaleGirlPet\build\route_b\whale_girl_b1_maid_v96_hair_curl.vrm"

b = open(src, "rb").read()
off = 12
jl, jt = struct.unpack_from("<I4s", b, off)
j = json.loads(b[off + 8:off + 8 + jl])
bo = off + 8 + jl
bl, bt = struct.unpack_from("<I4s", b, bo)
bn = bytearray(b[bo + 8:bo + 8 + bl])

def acc_info(ai):
    a = j["accessors"][ai]; bv = j["bufferViews"][a["bufferView"]]
    n = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}[a["type"]]
    dt = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}[a["componentType"]]
    o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bn, dtype=dt, count=a["count"] * n, offset=o).reshape(a["count"], n), a, bv, dt

A = 0.024
lam = 0.18
k = 2 * np.pi / lam

def wave(y, x, z):
    # 1.42 以上不动，1.22 以下全幅，中间平滑过渡；主波+二次谐波叠出卷度，下摆略外扩
    t = np.clip((1.42 - y) / 0.20, 0, 1)
    w = t * t * (3 - 2 * t)
    sgn = np.where(x >= 0, 1.0, -1.0)
    ph = k * y + 1.5 * sgn
    low = np.clip((1.30 - y) / 0.25, 0, 1)
    dx = A * w * (np.sin(ph) + 0.32 * np.sin(2 * ph + 0.7)) * sgn * (0.7 + 0.3 * low) + 0.014 * w * sgn
    dz = 0.55 * A * w * np.cos(ph) + 0.30 * A * w * np.cos(2 * ph + 0.7)
    return dx, dz

total = 0
for mi in [5, 14]:
    assert any(n.get("mesh") == mi for n in j["nodes"]), f"mesh {mi} not in scene"
    node = [n for n in j["nodes"] if n.get("mesh") == mi][0]
    ty = node.get("translation", [0, 0, 0])[1]
    for pr in j["meshes"][mi]["primitives"]:
        pos, a, bv, dt = acc_info(pr["attributes"]["POSITION"])
        assert a["componentType"] == 5126 and a["type"] == "VEC3" and bv.get("byteStride", 12) == 12
        P = pos.astype(float).copy()
        x = P[:, 0]; y = P[:, 1] + ty; z = P[:, 2]
        dx, dz = wave(y, x, z)
        # 只动肩以下的发丝，头部/刘海/头饰不动
        P[:, 0] += dx; P[:, 2] += dz
        o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        bn[o:o + P.astype(dt).nbytes] = P.astype(dt).tobytes()
        a["min"] = P.min(0).tolist(); a["max"] = P.max(0).tolist()
        total += len(P)
        print(f"mesh{mi} {j['meshes'][mi]['name']} v={len(P)} max|dx|={np.abs(dx).max():.3f} max|dz|={np.abs(dz).max():.3f}")

out = bytearray()
out += struct.pack("<4sII", b"glTF", 2, 0)
jb = json.dumps(j, separators=(",", ":")).encode("utf-8"); jb += b" " * ((4 - len(jb) % 4) % 4)
out += struct.pack("<I4s", len(jb), b"JSON") + jb
out += struct.pack("<I4s", len(bn), b"BIN\x00") + bn
struct.pack_into("<I", out, 8, len(out))
open(dst, "wb").write(out)
print("v96 written", len(out), "verts", total)