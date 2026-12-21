import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v200_ruffspring.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v200 ruffspring：处理台账遗留⑬「肩荷叶边无 SpringBone（随 joint 3 UpperChest 刚性）」——先盘点 36 条 spring 权重：spring 2–13（12 条 CoatSkirt 链，node id 128..183）在 v199 权重全 0（12 条空转死链，joint slots 145..184），且原父节点挂在 LowerLeg(148/181) 下；肩部白荷叶边 = m6 p0 comp 9030(L)/9056(R) 各 208v（uv u0.2188 白，L bbox x0.060..0.171 y1.382..1.458 z−0.075..0.105），原 100% 权重在 joint 3 UpperChest。"
        "做法：不改 spring/joint 总数，复用其中 2 条死链（spring 2 [128,127,126] 给左肩、spring 5 [161,160,159] 给右肩）：① 两链根节点从 LowerLeg 摘除、改挂 UpperChest(114)，节点改名 J_Sec_L/R_ShoulderRuffle_01/02/03，局部旋转归零，链世界坐标 L (0.072,1.446,0.015)→(0.113,1.438,0.015)→(0.165,1.412,0.015)，R 镜像 x；② 同步重写这 6 个关节(slots 145–147/165–167)的 inverseBindMatrices = inv(W_new)，否则 skinning 会把绑定顶点甩飞；③ m6 p0 这 416 个顶点 JOINTS_0/WEIGHTS_0 由 (slot3,1.0) 改为按 s=|x|−0.060/0.111 分段权重 UpperChest→根(0.42)→中(0.72)→梢(1.0)，内缘仍 100% UpperChest 不脱离；④ spring 2/5 name 改 ShoulderRuffle、stiffness 0.6、dragForce 0.3、gravityPower 0，center 184 与无 colliderGroups 不变。不碰顶点数/面数/材质/UV/morph/其他骨骼。"
        "排错：首版漏改 inverseBindMatrices → 引擎里两肩被甩出两条垂到脚踝的白色长带（16 机位差分 66658 px）；补 IBM=inv(W_new) 后收敛为 1264 px。"
        "结果：15 mesh/31 prim/119661 tris/188 joints/95 morph/36 springs/551 acc/398 bv 全不变；BIN 12,628,320 B 不变；vrm 12,818,384→12,817,708 B(−676)；wgm 3,764,160→3,764,221 B(+61)。"
        "验收：lint meshes=15 prims=31 tris=119661 joints=188 morphs=95 OK；cook 119661 triangles/188 joints/570 morph targets，Springs mapped 36/36 chains(noRoot=0,noSelf=0)、3 spheres、31 prim/30 batches；16 机位差分 vs v199 共 1264 px（0 272 / 35 397 / 90 245 / walk_35 350，bbox 全在肩白荷叶 y131–168），其余 12 机位 0；观感斜俯视外缘更垂顺、walk 帧右片滞后下垂且无撕裂。"
        "vrm SHA256 CFF0B3577383738BC44BDCC32F114CDB975E4169B160EA852F4B6237A7A8F145；wgm SHA256 444CCEEC055DAA206E5131DC06A03C42472358B7D3730D3D4313352344C19753。"
        "UDP 48117 happy/surprised/sad/neutral 全收；性能(Load 100/100/100/97/96% 环境满载) idle 35.84/41.51/26.43 fps、walk 46.84/54.18 fps，p50 1.80–3.49ms，p95 3.89–9.77ms，p99 6.82–40.87ms，hitch 1，rss 173.8–194.7MB。")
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