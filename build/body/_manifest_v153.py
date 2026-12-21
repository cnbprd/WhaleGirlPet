import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v153_cuffruffle.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v153 袖口白色星形 frill 改为规则荷叶边：mesh6 prim3 中两颗 192v 混沌白团（右 +x joint50、左 -x joint69，共 384v/640tri，各向同性 std≈0.028m 渲染成尖角星）整体删去（边界混合三角形一并丢弃 640tri），改按袖轴 a=(0.905,-0.249,0.345)（袖心→frill 质心）追加扇贝荷叶环 2×200v/320tri：贴环 R0=0.032 → 下摆 R1=0.056+0.011·cos(10θ)，轴向 t −0.030→+0.030+0.009·cos(10θ+0.6)，nu40×nv5，cell3 白，joint50/69 权重1；104327 tri / 188 joints / 570 morph / 8 材质 / 31 prim；差分 0° 1419px、35° 1451px、90° 811px、180° 898px（row239-288 两腕袖口区）、walk_35 1323px"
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



















