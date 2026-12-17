import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
print(type(m), list(m.keys())[:6] if isinstance(m, dict) else len(m))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v104_bow.*")))
# exclude any stray vgm? include vrm, wgm, tex ms
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v104 领结放大：CollarbowMesh(32v, mat6 cell2 金边+cell4 深灰) 绕 (0,1.392,0.105) 缩放 S=(1.60,1.38,1.25)，z +0.004 → x±0.090、y1.327–1.449、z0.093–0.202，法线按 1/S 缩放归一；金色镶边黑蝴蝶结在胸前清晰可见"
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






