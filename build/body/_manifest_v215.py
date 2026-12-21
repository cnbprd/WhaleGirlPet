import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v215_fingerrig.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v215 fingerrig：手指骨架重定位 + 四指指管分段权重（静止外形不变，为遗留 ③ 手指可驱动打底；不新增骨骼/节点/spring）。"
        "对象：m0 p0 skin prim，每侧 4 根指管（各 71v，Little/Ring/Middle/Index），原 100% 绑 Hand（slot 51/70），指骨 30 根全零权重。"
        "① 指管→指骨按 z 最近对应 Little/Ring/Middle/Index；每根手指 3 节骨（L slots 52-54/55-57/58-60/61-63，R slots 71-73/74-76/77-79/80-82）重定位到指管内部："
        "骨1 t=0（管根 x±0.538）、骨2 t=0.18、骨3 t=0.595（对齐指管 4 环位），y/z 对齐指管中轴（y 1.3924；z 按管中心 -0.0482/-0.0323/-0.0173/-0.0014）；"
        "改 24 个节点 translation（局部 translation 用父世界矩阵逆求）并重算 24 个 IBM；IBM=inv(W_new)·M_res，M_res 为 v205 原 Hand 静止蒙皮矩阵（单位阵+(0,-0.001443,0) 平移残差），"
        "确保静止蒙皮矩阵与基线逐像素一致。拇指 6 根指骨（Thumb1-3 ×2）不动、仍零权重（无拇指管，仅 61v 凸起）。"
        "② 指管 8×71=568 顶点按 t=(|x|-x_root)/L 做 smoothstep 三段权重：骨1/骨2/骨3（过渡半宽 H0=0.09、H1=0.2075；管根环纯骨1，t≈0.18 环约 0.20/0.80 骨1:2，t≈0.595 环约 0.5:0.5 骨2:3，远端纯骨3）。"
        "不碰顶点/面数/UV/材质/节点数/骨骼数(188)/spring 36/morph 570。"
        "验收：lint meshes=15 prims=31 tris=119661 joints=188 morphs=95 OK；cook 119661 triangles/188 joints/570 morph targets，Springs mapped 36/36 (noRoot=0,noSelf=0)、31 prim/30 batches；"
        "16 机位差分 vs v205：diff>30 px 全 0（TOTAL 0；任意通道微差 1991 px、最大 RGB 差 3/765，为浮点舍入）；"
        "引擎 IK 实收：setTwoBoneIK(fingerL, J_Bip_L_Index1/2/3 → 掌心下方目标) 返回 1，Index2 位移 3.46 mm、Index3 位移 21.51 mm、TIP err 0.00 mm；近景抓帧 v215_fingershot_cmp.png 目视食指屈曲、其余三指保持伸直（v205 同 IK 指骨动 20.63/36.77 mm 但手几何 100% Hand 无可见变化，作对照）。"
        "UDP 48123 happy/surprised/sad/neutral 全收；性能 idle 67.08/71.23/62.97 fps、walk 66.21/60.89 fps，Load 66/56/65/57/59%，p50 1.14–1.95ms，p95 2.53–4.40ms，p99 3.38–7.33ms，hitch 1，rss 194.6–198.7MB。"
        "vrm 12,814,088 B SHA256 BBB60075B2313C4042CACB959A2EBEADA0A454A1E5A1BFE056A26D56656F47B9；wgm 3,763,840 B SHA256 C8828F80F6143299282EFB3A0B13CBAA623EF952880155C1DCCD4DE0BE0F236A。")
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