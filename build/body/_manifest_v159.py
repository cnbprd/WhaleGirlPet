import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v159_headpatch.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v159 后脑亮蓝残片清除：HeaddressMesh prim1（mesh7 p1，119v/138tri，全部 UV 落 palette cell6 亮蓝 (39,124,196)，joint9 Head）是位于头顶正后方的蝴蝶结状飘带件（x±0.134、y1.626..1.779、z−0.099..0.009），大部分埋在头发里，只有两片棱角碎片从发丝缝隙钻出，受 toon 上坡照亮渲染成刺眼的青色斑块。逐 prim 隐藏定位（hide test 7 候选中仅 p1 使青斑归零）后，将该 prim 顶点绕 (0,1.69,0) 收缩至 2.5%（约 3-6mm 退化细缝藏进颅内），prim/accessor/三角数结构不变（104687 tri）；先试过把 HairBack 头皮贴图对应区压暗 ×0.45，像素零变化，已证伪弃用。差分 0° 23px、35° 62px、90° 18px、180° 434px、walk_35 192px，全部落在 rows 41-67 头顶后方。性能 idle 69.20/69.62/71.13 fps，walk 70.60/68.82 fps"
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



















