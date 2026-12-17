import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
print(type(m), list(m.keys())[:6] if isinstance(m, dict) else len(m))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v112_hem_beads.*")))
# exclude any stray vgm? include vrm, wgm, tex ms
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v112 裙摆金边中线加金珠：prim0 裙摆金边双细线之间 y=0.7628 中线，按相邻 14 枚菱形中点角差每 15° 放 1 颗金珠，共 23 颗 10 段圆片半径 6mm（沿裙面法线外偏 4mm，UV cell2 金 0.15625，权重复制最近裙摆金边顶点），253v/230tri，prim0 16452v/26122tri；cook 89301 tri"
existing = {it["path"] for it in items}
for f in new:
    bn = os.path.basename(f)
    if bn.endswith(".tex0.msz") or bn.endswith(".vrm") or bn.endswith(".wgm"):
        pass
    p = "models/" + bn
    if p in existing:
        continue
    h = hashlib.sha256(open(f, "rb").read()).hexdigest()
    items.append({"path": p, "sha256": h, "license": "self", "provenance": prov})
json.dump(m, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("after", len(items))














