import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))

base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v176_sock.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = ("v176 白袜下延（sock）：袜 mesh12 (4992v = 2 侧 x 52 环 x 48 列, 底环 y=0.100, 中心 (0.0922,-0.0286), 列角 phi_k) 底环停在 y=0.100, "
        "而鞋壳 mesh6 p5 开口环到 y~0.0855..0.0936 截止, 鞋口与袜底之间露出 6mm 段黑脚(body mesh0 p0 脚踝/脚背), 侧面鞋喉缝里也能看到黑脚。"
        "本版 _patch_v176_sock.py 只向 mesh12 p0 追加 2 侧 x 6 环 x 48 列 = 576v / 1152 tri (不改原 4992v/9792tri/UV/骨骼): "
        "对同侧脚 body 三角 (506 tri) 在 y=0.100(参考)/0.093/0.085/0.076/0.065/0.053/0.041 切水平面, 截面点按 phi 5° 桶取 max r 后圆周插值得每列精确轮廓半径, "
        "网格 (行 x 48 列) 上以 dphi x dy 切向叉积定外法向, 新顶点 = 脚轮廓 + 4mm 法向偏置 (与鞋壳=脚+7mm 同路, 留 3mm 间隙); "
        "三角沿用底环模式 [L,U(k+1),L(k+1)][L,U(k),U(k+1)], UV cell1 白 (0.09375,0.5), 关节/权重逐列复制底环 (脚踝 96/97 与 109/110 混合权重)。"
        "全模 116088 tri, 15 mesh/31 prim/8 材质/188 joints/570 morph/36 springs。lint OK；cook 116088 tri/188 joints/570 morph。"
        "差分 vs v175：0°/35°/90°/180° 仅 323/446/497/717px (rows 532-566 脚踝带), legs 2152px、legSide 1062px、walk_35 447px；"
        "zF 4958px、z35 11974px、zSide 12563px、zSideR 12336px、zBack 20284px、sh0 6029px、sh35 7492px、sh90 11569px、sh270 11587px。"
        "UDP 48093 happy/surprised/sad/neutral 全收；性能（主机 CPU 64-97%）idle 41.99/29.64/46.64 fps、walk 44.15/37.44 fps, "
        "p50 1.91-3.00ms, p95 4.70-13.83ms, p99 6.58-233.48ms(load 尖峰), rss 170-195MB。")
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