import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v192_pack.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v192 pack：v190 式顶点压缩+accessor/bufferView GC（承接 v191）。"
        "25 个无 morph targets 的 prim 去孤立/焊接：68891v→68891v（无孤立、0 焊接）；m3 Face 6 prim（各 95 targets）不动；"
        "accessors 685→529，bufferViews 710→554，BIN 19,529,732→14,264,832 B；vrm 15,476,184→14,461,020 B（−1,015,164，−6.6%）；wgm 3,723,933 B；三角/关节/morph/弹簧 118591/188/570/36 不变。"
        "差分 vs v191 16 机位全 0 px；UDP 48109 happy/surprised/sad/neutral 全收；性能(CPU 99%) idle 24.99/24.40/33.29 fps、walk 33.90/28.84 fps，p50 2.16-8.45ms, p95 3.13-31.59ms, p99 24.29-34.67ms, hitch 1, rss 169.6-174.2MB。")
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
