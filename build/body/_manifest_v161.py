import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d_assets_manifest.json"
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v161_goldband.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v161 裙摆金饰带重建：近景发现裙摆金边是 mesh6 p0 里 1218 个金色 UV 三角/3189 顶点、677 个孤立碎片悬在褶裙锥面（navy 仅 y0.7081 与 y0.9086 两圈外环）上，径向深度无序与裙面互相穿插，背面看金条呈锯齿团块、圆点被吞成三角/月牙/方块。做法：删掉 p0 全部金色三角并压缩顶点（16662→13473v，26522→25304tri），再按裙面两圈外环半径（yA0.7081/yB0.9086，40 列角向线性插值）追加干净几何：①藏青底带 y0.7335..0.7945 40列×8行 +3.0mm；②上下两条金条 y0.7374..0.7509 与 0.7779..0.7913 +4.2mm；③24 颗金黄色圆点（y中心0.7642，半高5.7mm、半弧5.6mm，每15°一颗起0.5°）+4.4mm。色用 MaidPalette 纯色块 navy u0.03125 / gold u0.15625，法线按锥面数值微分朝向径向外，JOINTS/WEIGHTS 取最近裙面顶点。p0 14270v/26344tri，总 104509 tri（-178），31 prim/8 材质/188 joints/570 morph/36 springs 不变。差分 0° 234px、35° 496px、90° 1054px、180° 1134px、walk_35 289px，均在 rows 334-361 裙摆带区；近景金条平直、圆点 24 颗浑圆均匀。性能 idle 67.44/66.11/65.87，walk 70.52/71.95 fps"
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