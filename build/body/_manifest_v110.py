import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
print(type(m), list(m.keys())[:6] if isinstance(m, dict) else len(m))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v110_headdress_tier.*")))
# exclude any stray vgm? include vrm, wgm, tex ms
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v110 女仆头饰加下层白荷叶衬边：mesh7 HeaddressMesh prim0(650v/1024tri) 追加 48 段×4 环 16 瓣 cos 波纹的下层蕾丝边，沿现有帽檐椭圆(AX0.143/BZ0.047/CZ−0.012)从 y1.667 收到 y1.632，scale 1.000→1.076 + 波幅 5.8% / y±9mm，192v/288tri，J dtype uint16(5123) 与原件一致，UV cell1 白 0.09375，joint9=1；cook 88967 tri"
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












