import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v201_bowspr.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v201 bowspr：处理台账 214 遗留⑰的可挂物理刚性附件——后腰白蝴蝶结 4 片原 100% 绑在 slot1 Spine(node116) 上：结环 m6 p0 comp15856(+x)/15857(−x) 各 144v（uv 0.0942 白，x 0.0055..0.1665 / 镜像，y 1.0065..1.0855，z −0.201..−0.171）、垂带 comp6991(+x)/6989(−x) 各 35v（y 0.909..1.030，z −0.211..−0.185）。"
        "做法：继续复用零权重 CoatSkirt 死链中的 4 条（36 springs/188 joints 不变）：spring 4 [135,134,133,132] → 左结环(4 节)、spring 7 [168,167,166,165] → 右结环(4 节)、spring 3 [131,130,129] → 左垂带(3 节)、spring 6 [164,163,162] → 右垂带(3 节)；根节点从 LowerLeg(148/181) 改挂 Spine(116)，节点改名 J_Sec_L/R_BowLoop_01..04 与 J_Sec_L/R_BowTail_01..03，链世界点：结环 (±0.012,1.046,−0.186)→(±0.052,1.043,−0.186)→(±0.104,1.047,−0.186)→(±0.158,1.052,−0.186)，垂带 (±0.004,1.022,−0.188)→(±0.026,0.974,−0.200)→(±0.050,0.914,−0.207)；14 个关节 IBM=inv(W_new)；结环 288v 按 s=|x|/0.1665 四锚点(0/0.33/0.64/1.0)权重、垂带 70v 按 s=(1.025−y)/0.120 三锚点(0/0.45/1.0)权重，原 slot1 改为链 slots(151–154/171–174/148–150/168–170)；spring 参数 name BowLoop/BowTail、stiffness 0.4、dragForce 0.25、gravityPower 0。不碰顶点/面数/UV/材质/morph。"
        "结果：15 mesh/31 prim/119661 tris/188 joints/95 morph/36 springs/551 acc/398 bv/BIN 12,628,320 B 全不变；vrm 12,817,708→12,816,232 B(−1,476)；wgm 3,764,221→3,763,955 B(−266)。"
        "验收：lint meshes=15 prims=31 tris=119661 joints=188 morphs=95 OK；cook 119661 triangles/188 joints/570 morph targets，Springs mapped 36/36 chains(noRoot=0,noSelf=0)、31 prim/30 batches；16 机位差分 vs v200 共 858 px（180 766 / 90 51 / 35 39 / walk_35 2，180 bbox x158–261 y245–302 全在后腰白蝴蝶结），其余 12 机位 0；观感 180 结环外缘略垂、环口更松，后腰不再完全硬板。"
        "vrm SHA256 DA6E84271E2557F331ED24A2D5FBDC8421B7B5124AD5BD3F627E1BF279BAB95E；wgm SHA256 69C076B3380E5734ECE9260FB25B7CC43D41E81D24904EE0633C7DD2E3D248B0。"
        "UDP 48118 happy/surprised/sad/neutral 全收；性能(Load 70/83/68/94/87%) idle 43.48/53.42/40.96 fps、walk 45.67/64.94 fps，p50 1.57–2.29ms，p95 2.71–5.50ms，p99 5.42–8.77ms，hitch 1，rss 194.6–198.7MB。")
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