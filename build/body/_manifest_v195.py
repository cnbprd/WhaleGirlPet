import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v195_hemskin.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v195 hemskin：处理台账遗留⑫「围裙 p7 结随根骨(joint 0)不动」——围裙下摆白带 m6 p7(1308v/1690tri，全 joint 0，UV 白 0.09375/金 0.15625) 改为跟随围裙下摆裙摆骨。"
        "做法：p1 荷叶下摆 + p7 白带 双层联合平滑权重场 — 节点 p1(y<0.90 下摆区 358v)+p7(1308v)=1666；边=各自网格边 + p7 每顶点↔最近 2 个 p1 顶点跨层边；初值 p1 原权重、p7 拷最近 p1 顶点权重；联合 Laplacian 平滑 15 轮(0.5 自+0.5 邻均)；剪枝 top4(<0.02 清零)归一。"
        "结果：p7 主骨分布 105(右前裙) 412 / 92(左前裙) 422 / root 474；p1 下摆区 358 行同步改写；root 均权 p1hem 0.439 / p7 0.324。只改 p1/p7 的 JOINTS_0/WEIGHTS_0 accessor，位置/拓扑/数量不变（119341 tris）。"
        "排错：① 裸 p0+p1 最近 4 顶点逆距离迁移 → root 0.74 过重；② 仅 p1 最近邻直拷(K=1) → 荷叶齿间权重跳变；③ 高斯核 σ=0.03 平均 → 仍与 p1 相对滑动；④ p1 开放边界直拷 → 平均距 115mm 失配；⑤ F=0.6/0.8/1.0 试点：walk 近景暗像素 263→301/368/420 线性随振幅 → 判定为 p1/p7 权重场不一致 → 终版双层联合平滑。"
        "验收：lint 15 mesh/31 prim/119341 tris/188 joints/95 morphs OK；cook 119341 tris/188 joints/570 morph/36 springs/31 prim 30 batches；差分 vs v194：0 1040(rows303..357 cols157..269)/35 978/90 426/180 0/legs 720(rows0..32)/legSide 0/sh*/z* 全 0/walk_35 950；TOTAL 4114（全部落在围裙下摆带）。"
        "残留：walk 尾帧围裙贴脸近景(camera 0,0.86,0.95,0,0.80,0.18)荷叶齿缝露出藏青底裙像素 263→427（均为 cell0 藏青 (11,18,36)，非透明背景），判为百褶开合观感；标准 16 机位不可见。"
        "vrm 15,669,532 B SHA256 E014B531801E55968B2724F420DAC3B9812CD6B675499558C6DF18CE4F3ABE82；wgm 3,754,860 B SHA256 AB0E11A088B7ABFC119517779C61BF673B41A0493AB7DD9D652263B792CCBFD4。"
        "UDP 48112 happy/surprised/sad/neutral 全收；性能(CPU 100% 满载噪声大) idle 33.76/34.30/50.89 fps、walk 23.82/35.08 fps，p50 2.04-4.76ms, p95 2.77-16.39ms, p99 7.56-96.09ms, hitch 1-2, rss 169.7-174.5MB。")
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