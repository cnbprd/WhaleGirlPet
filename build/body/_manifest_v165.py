import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v165_whalewise.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v165 围裙鲸鱼徽标平滑重建：正面徽标特写（v164_probe_badgeZ）显示 mesh11 WhaleBadgeMesh 仅 123v/41tri，由 16 边扇面蓝身 + 10 边白腹 + 六边形白眼 + 六边形水滴 + 三角背鳍 + 两片单三角尖尾组成，近看棱角明显。做法（_patch_v165_whalewise.py，整块重建 mesh11 p0，接缝全用新顶点）：按原轮廓参数换平滑网格——蓝身椭圆(中心 -0.0084,1.01435；rx0.04435 ry0.02685) 64 段扇面 z0.2028；白腹椭圆(中心 -0.0127,1.0054；rx0.0258 ry0.0098，较原缩 1.7mm 防溢出轮廓) 40 段 z0.2038；白眼圆 r0.0042 20 段 z0.2038；蓝水滴圆 r0.0043 20 段 z0.2057；背鳍与上下尾叶改为 8 段二次贝塞尔曲线带（端点/尖端沿用原坐标），共 202v/192tri，法线全 +z，UV 蓝 0.40625 / 白 0.09375，joint1 weight1。总 103316 tri（+151），15 mesh/31 prim/8 材质/188 joints/570 morph/36 springs 不变。排错：①首版漏掉背鳍，补回曲线带；②白腹椭圆左下略超出蓝身轮廓造成缺口，白腹 rx/ry 各收小后轮廓完整。差分 vs v164：0°162px、35°121px、90°13px、180°0px、walk_35 123px（rows 254-279 徽标区）。性能 idle 68.26/74.08/64.49，walk 65.52/61.87 fps（p95 3.3-4.5ms）。"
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