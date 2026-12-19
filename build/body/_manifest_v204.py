import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v204_sleevespring.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v204 sleevespring：剩余 4 条零权重死链中用掉 2 条（CoatSkirtSide_02 L/R，各 4 节）给钟形袖腹挂 SpringBone。"
        "对象：m6 p0 袖腹 comp 519+1339(左 185v)/2905+3673(右 184v)，原绑 Left/RightArm+ForeArm 混合权重（单槽 49/50 或双槽 49+50 等）；"
        "spring 10 节点 [145,144,143,142] 从 LowerLeg(148) 改挂 LeftArm(93)、spring 13 [178,177,176,175] 从 LowerLeg(181) 改挂 RightArm(112)，改名 J_Sec_L/R_Sleeve_01..04，局部旋转归零；"
        "链世界点沿袖腹垂挂路径 (±0.385,1.360,0.035)→(±0.405,1.322,0.070)→(±0.428,1.286,0.098)→(±0.446,1.254,0.112)，8 关节 IBM 同步重算。"
        "权重：u=clamp((|x|−0.30)/0.16)、v=clamp((1.355−y)/0.105)、s=sqrt(u·v)；原臂权重乘 (1−s) 保留，s 按 [0,1/3,2/3,1] 线性分给 4 节链；左改 113v、右改 112v，最多 4 影响。"
        "spring name Sleeve、stiffness 0.5、dragForce 0.25、gravityPower 0；不碰顶点/面数/UV/材质/骨骼数/节点数。"
        "验收：lint meshes=15 prims=31 tris=119661 joints=188 morphs=95 OK；cook 119661 triangles/188 joints/570 morph targets、Springs mapped 36/36 (noRoot=0,noSelf=0)、31 prim/30 batches；"
        "16 机位差分 vs v203 共 2302 px（0 492 x135–282 y213–269 / 35 719 x129–271 y213–269 / 90 462 / 180 106 / walk_35 523 x104–296 y215–265，其余 11 机位 0），全部落在双袖钟形袖腹带内，无撕裂无甩飞。"
        "vrm 12,814,672 B SHA256 82F9FE48073CB4B32E15837290C4B24DC9771FB28C890152199D9B90D05F0D47；wgm 3,763,951 B SHA256 EF05B9D799DA4D02CB1FDA66EF8F9113D5A57BF0C07DC5973DD0911B04C79217。"
        "UDP 48121 happy/surprised/sad/neutral 全收；性能(Load 80/87/76/85/74%) idle 46.70/39.74/57.31 fps、walk 45.81/43.34 fps，p50 1.60–3.42ms，p95 3.51–10.47ms，p99 8.07–26.23ms，hitch 1，rss 174.0–194.7MB（本轮宿主机负载更高，fps 低于 v203 属环境波动）。")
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