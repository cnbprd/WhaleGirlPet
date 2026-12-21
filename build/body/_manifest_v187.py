import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v187_pack.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v187 顶点压缩/GC（pack）：承接 v186，沿用 v181 的逐属性逐字节焊接+去孤立+accessor/bufferView GC 流程。"
        "m0 p0 去孤立 194 顶点（v186 删连指圆顶留下的未引用顶点），4132→3938v，焊接 0；其余 24 个无 morph 的 prim 顶点 68063→67869。"
        "GC：accessors 711→529，bufferViews 736→554，BIN 22,308,872→14,199,928 B；vrm 18,323,900→14,396,116 B（−3,927,784 B，−21.4%）。"
        "m3 Face 6 prim（各 95 targets）保持不动；三角 116631 不变；lint OK 15/31/188 joints/95 morphs；cook 116631 triangles/188 joints/570 morph/36 springs。"
        "差分 vs v186：16 机位（含 walk_35）全部 0 px（像素级一致）。UDP 48104 happy/surprised/sad/neutral 全收；"
        "性能(CPU LoadPercentage 72%) idle 43.69/47.79/27.17 fps、walk 46.14/42.88 fps，p50 1.92-2.57ms, p95 4.08-6.53ms, p99 6.16-13.15ms, hitch=1, rss 173.4-194.5MB。")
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
