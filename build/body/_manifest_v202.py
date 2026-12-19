import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v202_cuffspring.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v202 cuffspring：继续复用零权重死链（v201 遗留⑲）给左右袖口三层环饰挂 SpringBone——左 3 comp：袖口带 comp1393(364v, uv0.0312) + 白环 comp3924(200v, uv0.1562) + 外白环 comp8836(140v)，右镜像 1421/3972/8876，合计 1408v，原 100% 绑 Left/RightForeArm slot50/69；腕部 x 范围 ±0.4057..±0.4828，y≈1.3944 z≈−0.0275。"
        "做法：复用 spring 8 [138,137,136]（左）与 spring 11 [171,170,169]（右）各 3 节；根节点从 LowerLeg 改挂 LeftForeArm(92)/RightForeArm(111)，改名 J_Sec_L/R_CuffFrill_01..03，链沿前臂轴 ±x：(±0.408,1.3944,−0.0255)→(±0.447,1.3944,−0.0255)→(±0.478,1.3944,−0.0255)，IBM=inv(W_new)；704v/侧 按 s=(|x|−0.4057)/0.0771 两段线性混合：s≤0.45 根→中 (1−s/0.45, s/0.45)，s>0.45 中→梢 (1−(s−0.45)/0.55, (s−0.45)/0.55)；spring name CuffFrill、stiffness 0.45、dragForce 0.25、gravityPower 0、center 184、无 colliderGroups。数量全不变（15/31/119661/188/95/36/551/398，BIN 12,628,320 B）；vrm 12,816,232→12,815,544 B(−688)；wgm 3,763,955→3,764,001 B(+46)。"
        "验收：lint meshes=15 prims=31 tris=119661 joints=188 morphs=95 OK；cook 119661 triangles/188 joints/570 morph targets、Springs mapped 36/36 chains(noRoot=0,noSelf=0)、31 prim/30 batches；16 机位差分 vs v201 共 2167 px（0 511 / 35 386 / 90 341 / 180 488 / walk_35 441；bbox 全在双腕 y208–256），其余 11 机位 0；观感 35 侧右腕三层环更松、外白环略外倾，walk 帧随前臂摆动无撕裂。"
        "vrm SHA256 DD2453A7242AF392B9AB4FD2A9C823D156D7BA0055D101A0F245CA0A74E7B08F；wgm SHA256 2A6E2EFD59639179BE4B4CD2728990CC47374EB7E1FED5DDA8E6F02A0B9E3C4B。"
        "UDP 48119 happy/surprised/sad/neutral 全收；性能(Load 76/62/77/56/63%) idle 50.26/60.07/68.28 fps、walk 58.22/60.85 fps，p50 1.31–1.91ms，p95 3.00–4.81ms，p99 3.97–9.84ms，hitch 1，rss 194.6–198.7MB。")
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