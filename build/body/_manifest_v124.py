import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
print(type(m), list(m.keys())[:6] if isinstance(m, dict) else len(m))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v124_flukethick.*")))
# exclude any stray vgm? include vrm, wgm, tex ms
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v124 尾鳍两瓣沿薄轴充气加厚：mesh4 FinTail 以 PCA 薄轴 A=(-0.20,-0.41,0.89)(x>0.38 侧瓣)/B=(-0.63,-0.75,0.21)(x<0.17 侧瓣) 各自中面为基准，对 w187 且 y>1.14 的顶点沿薄轴偏离量 ×(2.0-1) 放大（x 在 0.17..0.38 线性混合两瓣轴，y 在 1.14..1.22 渐入）；瓣厚 A 24mm→48mm、B 23mm→47mm，重算法线；bbox x0.056..0.538 y0.682..1.303 z-0.486..-0.034，cook 92443 tri"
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

























