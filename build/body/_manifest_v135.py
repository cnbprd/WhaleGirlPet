import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v135_earpal.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v135 耳鳍调色：仅改 MaidPalette 16x1 贴图（material 6 baseColorTexture，129B→128B 新 PNG 追加 bufferView 重指）两个格——cell10 深蓝(30,86,170)→深靛蓝(40,56,116)、cell11 近白(240,246,252)→冷白(252,252,255)；这两格仅被 EarFinL/R prim0(cell10 上鳍) 与 prim1(cell11 下缘白腹) 使用，其余件不受影响；几何/UV/骨骼/morph/弹簧不变，cook 103739 tri / 188 joints / 570 morph / 36 springs"
existing = {it["path"] for it in items}
for f in new:
    bn = os.path.basename(f)
    p = "models/" + bn
    if p in existing:
        continue
    h = hashlib.sha256(open(f, "rb").read()).hexdigest()
    items.append({"path": p, "sha256": h, "license": "self", "provenance": prov})
json.dump(m, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("after", len(items))





