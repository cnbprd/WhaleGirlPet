import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v205_ribbonspring.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v205 ribbonspring：把最后 2 条零权重死链（CoatSkirtFront_02 L/R，各 3 节）给领口蝴蝶结两条飘带挂 SpringBone —— 至此 36 条 spring 全部有顶点权重，死链 0。"
        "对象：m10 p0 领口蝴蝶结飘带 comp 101/174（藏青带 20v，uv u0.781）+ comp 26/99（金边尾 12v，uv u0.156），各侧 32v，原 100% UpperChest(slot3)。"
        "spring 9 节点 [141,140,139] 从 LowerLeg(148) 改挂 UpperChest(114)、spring 12 [174,173,172] 从 LowerLeg(181) 改挂 UpperChest(114)，改名 J_Sec_L/R_CollarRibbon_01..03，局部旋转归零；"
        "链世界点 (±0.022,1.417,0.128)→(±0.031,1.374,0.158)→(±0.042,1.324,0.192)（沿飘带垂挂路径到金边尾尖），6 关节 IBM 重算。"
        "权重：s=clamp((1.417−y)/0.093)，原 UpperChest 权重×(1−s)，s 按 [0,1/3,2/3,1] 线性分给 3 节链；每侧 30v 改动（顶部 2v s=0 留 UpperChest）。spring name CollarRibbon、stiffness 0.55、dragForce 0.3、gravityPower 0。"
        "不碰顶点/面数/UV/材质/骨骼数(188)/节点数/spring 数(36)。"
        "验收：lint meshes=15 prims=31 tris=119661 joints=188 morphs=95 OK；cook 119661 triangles/188 joints/570 morph targets、Springs mapped 36/36 (noRoot=0,noSelf=0)、31 prim/30 batches；"
        "16 机位差分 vs v204 共 431 px（0 78 x191–222 y149–176 / 35 128 x159–186 y149–178 / 90 101 x147–165 y154–183 / walk_35 124 x162–190 y155–182，其余 12 机位 0），全部落在领口飘带区域，无撕裂；closeup dbg_v205_collar_cmp.png 可见飘带微摆、金边尾完整。"
        "权重扫描：36/36 springs 总权重 >0.5，死链 0（spring 9/12 各 27.06，spring 10/13 各 67.30/66.17）。"
        "vrm 12,814,060 B SHA256 A98053166863454E1C1E7B760932A48EBD79E71999AE7BA600EC36593C9182E1；wgm 3,763,915 B SHA256 CA7B98636F81CF79153E51B326875A01BF0C55A2E24F3E05F694AC74A638B00B。"
        "UDP 48122 happy/surprised/sad/neutral 全收；性能(Load 81/73/68/62/71%) idle 45.21/50.80/55.39 fps、walk 54.88/49.39 fps，p50 2.25–4.21ms，p95 4.82–10.40ms，p99 6.17–12.65ms，hitch 1，rss 194.7–199.3MB。")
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