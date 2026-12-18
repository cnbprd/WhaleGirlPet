# -*- coding: utf-8 -*-
"""v159 probe5: identify which primitive draws the teal patch at back-crown: hide one candidate prim at a time (mode=0)."""
import json, struct, sys
SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v158_shoeclip.vrm"
b = open(SRC, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]
j0 = json.loads(b[20:20 + jl]); bo = 20 + jl; bn = b[bo:]
for tag, mi, pi in [("hairback", 0, 1), ("hair001", 5, 0), ("long1", 9, 0), ("long2", 14, 0), ("head", 7, 0), ("headp1", 7, 1), ("ahoge", 8, 0)]:
    j = json.loads(json.dumps(j0)); j["meshes"][mi]["primitives"][pi]["mode"] = 0
    js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode(); js += b" " * ((4 - len(js) % 4) % 4)
    tot = 12 + 8 + len(js) + len(bn)
    open(rf"F:\WhaleGirlPet\build\route_b\_v159_hide_{tag}.vrm", "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + bn)
print("ok")