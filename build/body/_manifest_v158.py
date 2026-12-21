import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v158_shoeclip.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v158 鞋侧金屑清除：MaidOutfitMesh prim2（金色饰边）里在 x±0.125..0.130、y0.100..0.108、z0.093..0.099 有两颗 5mm 金方块（各 24v/12tri，绑定鞋同一对骨），距鞋面 2.5cm 悬空，渲染成鞋外侧的小金点；整删 48v/24tri（prim2 391→343v、600→576tri），其余不动。104687 tri / 188 joints / 570 morph / 8 材质 / 31 prim；差分 0° 13px、35° 18px、90° 18px、180° 5px、walk_35 18px，全部落在 rows 526-555 鞋区"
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



















