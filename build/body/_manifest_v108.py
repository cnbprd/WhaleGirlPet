import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
print(type(m), list(m.keys())[:6] if isinstance(m, dict) else len(m))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v108_cuffscallop.*")))
# exclude any stray vgm? include vrm, wgm, tex ms
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v108 白袖口由尖星改为圆扇贝荷叶：prim3 中 joint50/69 两个 160v×2(320v/512tri) 旧袖口整体移除，按腕帧 C0=(0.458,1.2735,0.102)/d=(0.958,0.159,-0.240) 重建 32 段、6 瓣 cos、6 环×2 层袖口（内层 l0→0.046 r0.026→0.050 rw 0→10.5mm、外层 l0→0.063 r0.027→0.056 rw 0→13mm，相位 0/π/3），左右对称 768v/1280tri，UV cell3 白，权重 joint50(+x)/69(−x)；cook 88023 tri"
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










