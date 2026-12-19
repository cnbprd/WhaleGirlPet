import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v193_bowtrim.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v193 bowtrim：v189 两个围裙下摆藏青底金边小蝴蝶结「金边偏粗」→ 在每个环的内环(0.60 缩放,藏青)与外环(1.00 缩放,金)之间插入一圈 0.80 插值(整体 0.92 缩放)的藏青中环，原内→外环带 10 三角拆为 内→中(纯藏青)+中→外(藏青→金渐变)，金色只占环带外 20% 宽。"
        "定位：v192(打包后顶点已重排) m6 p0 中 |x| 0.06..0.16 / y 0.755..0.835 / z 0.268..0.328 且 uv 藏青(0.03125,0.5)或金(0.15625,0.5) 的顶点 = 86v/92tri，10 个连通块 [6,6,6,6,9,9,11,11,11,11]（每结 环×2 11v、垂尾×2 6v、结心 9v）；只在 4 个 11v 环块操作；配对 P_k 用外环点与内环点相对环心同向(cos>0.99)判定，与绕序/镜像无关；每 quad 4 个新三角朝向取原 row1 法向校正。"
        "每环 +5v/+10tri → 两侧 +20v/+40tri：m6 p0 16254→16274v，三角 118591→118631，m6 p0 30508→30548tri；朝向自检 80/80 与原环带同向；15 mesh / 31 prim / 8 材质 / 188 joints / 570 morph / 36 springs 不变。"
        "差分 vs v192：0° 255px(rows328..344 cols165..257) / 35° 202px(rows328..343 cols125..198) / 90° 56px(rows325..339 cols115..126) / walk_35 196px(rows333..350 cols124..197)，其余 12 机位 0；TOTAL 709。"
        "vrm 15,491,424 B SHA256 119777E9973089F5CA28B2E6A3BBA92AACEFF3A2DB28EE7471E02B761EB7E5A5；wgm 3,724,968 B SHA256 37EC59EEA78CA8FF75EF412DBE3C08404566063A7CD1CA5B1E08BBB81C6DAFAE；cook 输出 118631 tris / 188 joints / 570 morph；lint OK。"
        "UDP 48110 happy/surprised/sad/neutral 全收；性能(CPU 96%, 噪声大) idle 55.27/37.38/34.93 fps、walk 34.02/36.62 fps，p50 2.23-4.23ms, p95 3.83-14.68ms, p99 9.09-20.35ms, hitch 1, rss 169.6-194.6MB。")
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
