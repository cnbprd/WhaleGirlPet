import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v190_pack.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v190 pack：v187 式顶点压缩+accessor/bufferView GC（承接 v189）。"
        "25 个无 morph targets 的 prim 逐字节比对去孤立/焊接：68683v→68683v（无孤立、0 焊接）；"
        "m3 Face 6 prim（各 95 targets）不动；accessors 691→529，bufferViews 716→554，BIN 20,460,140→14,250,872 B；"
        "vrm 16,421,420→14,447,060 B（−1,974,360，−12.0%）；wgm 3,713,301 B；三角/关节/morph/弹簧 118067/188/570/36 不变。"
        "差分 vs v189 16 机位全 0 px；UDP 48107 happy/surprised/sad/neutral 全收；性能(CPU 100%) idle 27.04/41.83/37.86 fps、walk 41.07/42.20 fps，p50 2.01-5.43ms, p95 2.93-16.50ms, p99 10.81-54.65ms, hitch 1-2, rss 170.1-194.5MB。")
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
