import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v170_shoe.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = ("v170 鞋帮重建（shoe）：v169 的鞋是 c0/c1 两块沿 z 8 环的空心胶囊(82v/160tri)，正面看鞋面是深色椭圆洞，"
        "鞋底 y0.0474 高于脚底(y0.015) 32mm、脚皮肤(y 0.015..0.1419, z -0.092..0.149)露在鞋外。"
        "中间失败：A) 追加'白袜包脚'(脚皮肤+4mm 进 mesh12) 后发现 -x 侧袜脚即使壳离线放到 20mm 仍渲染在壳前"
        "（左右数据镜像对称：位置/绕序/JOINTS/法线逐项核对一致，判为引擎侧单侧遮挡问题），弃用；"
        "B) 玛丽珍横带 c2..c7 原坐标 y0.098..0.107 在新鞋口(y0.086)上方成'耳片'悬空，下移/平移后仍出耳，整体弃用。"
        "本版 _patch_v170_shoe.py：鞋壳替换 c0/c1 —— 沿 z 15 站(Z0 -0.0915..Z1 0.146)，每站对'脚皮肤三角形 ∩ 平面 z=z_i'"
        "求交得质心 c 与 360° 支撑 r(θ)+7mm，r 沿站 2 遍 [1,2,1] 平滑；鞋口 z<-0.045 裁 y<=0.094(后跟杯)、"
        "-0.045<=z<0.030 裁 y<=0.086(低口)、z>=0.030 不裁(包头)；每站沿含底(270°)允许弧采 36 列，底 y 夹到 0.015 平底；"
        "鞋头 Z1 后追加 3 个圆顶环(绕 (cx,0.015) 收缩 0.80/0.56/0.28，每环 +3mm z)+顶点扇形封口，后跟 Z0 质心扇形封口；"
        "鞋壳 1300v/2520tri，JOINTS=97(x>0)/110(x<0) 权重 1，UV (0.34375,0.5)。"
        "材质未动(mesh6 p5 仍 MaidPalette)，面数 112540 -> 114668 tri，15 mesh/31 prim/8 材质/188 joints/570 morph/36 springs 不变。"
        "差分 vs v169s：0°1369px、35°1593px、90°787px、180°409px、walk_35 1566px，全落 rows 527-582 cols 158-260（双足）。"
        "UDP 48087 happy/surprised/sad/neutral 全收。性能（实测时主机 CPU 负载 100%，噪声大）：idle 37.59/23.29/49.64 fps、"
        "walk 39.41/42.36 fps，p50 1.97..8.95ms，rss 173..194MB，相对 v169s 无资产侧退化证据（仅 +2128 tri）。")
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