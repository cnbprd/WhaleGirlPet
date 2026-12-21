import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v203_cuffsmooth.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v203 cuffsmooth：两处微调收尾——① 遗留㉓ 袖口 1408v 权重由两段线性改为 smoothstep(t)=3t²−2t³（s≤0.45 段 t=s/0.45；s>0.45 段 t=(s−0.45)/0.55，槽位 155–157 / 175–177 不变），消外环硬边折线；② 遗留⑳ 后腰垂带 spring 3/6（BowTail）stiffness 0.4→0.22、dragForce 0.25→0.20、gravityPower 0，让垂带摆动更明显。"
        "不碰顶点/面数/UV/材质/骨骼/节点/IBM；数量全不变（15 mesh/31 prim/119661 tris/188 joints/95 morph/36 springs/551 acc/398 bv/BIN 12,628,320 B）；vrm 12,815,544 B、wgm 3,764,001 B 字节数与 v202 相同（仅权重与 spring 浮点值变、JSON 等长）。"
        "验收：lint meshes=15 prims=31 tris=119661 joints=188 morphs=95 OK；cook 119661 triangles/188 joints/570 morph targets、Springs mapped 36/36 chains(noRoot=0,noSelf=0)、31 prim/30 batches；16 机位差分 vs v202 共 206 px（0 56 / 35 26 / 90 18 / 180 69 y224–301 / walk_35 37，其余 11 机位 0）；观感 35 右腕环缘更圆顺、180 右垂带略内摆。"
        "vrm SHA256 57D7DF7B7915AFAAE84AF0B40094F3940AFDD53AA8DBBE8C638A8B07F57F103B；wgm SHA256 FCC76C3111103125172E74CB3D90C446379EB6669C7C75A241E16259F6B0AC06。"
        "UDP 48120 happy/surprised/sad/neutral 全收；性能(Load 91/69/48/87/57%) idle 58.35/60.47/60.31 fps、walk 58.93/66.66 fps，p50 1.58–2.03ms，p95 3.48–5.01ms，p99 4.24–6.47ms，hitch 1，rss 194.6–198.6MB。")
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