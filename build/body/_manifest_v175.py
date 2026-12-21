import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))

# --- 修正上轮 v174 27 条 provenance（上轮模板替换未命中，误写成 v173 frill 文本）---
prov174 = ("v174 围裙面板（apron）：v173 把裙摆最外圈荷叶边 (mesh13) 改绑裙骨链后，白色围裙面板 (mesh6 p1, 1574v, y 0.773..1.288) "
           "在 y<1.07 仍 100% J_Bip_C_Hips 刚性跟胯，walk 幅度大时与已摆动的荷叶边/褶边错层。本版 _patch_v174_apron.py 对 p1 中 "
           "y<1.00 的 704 个顶点做渐进混合：t=smoothstep((1.00-y)/(1.00-0.80))，w=(1-t)*原权重+t*裙骨转移权重"
           "（同 v173 的 kNN k=4 反距离转移，参考点云 mesh6 p0/p3 裙骨权重>0.3，kNN 距离 max 94mm / mean 50mm），y>=1.00 不动。"
           "结果：y[0.77,0.83) 裙骨约 74%、y[0.83,0.89) 约 47%、y[0.89,0.95) 约 9%、y>=0.95 仍 Hips 100%。拓扑不变 114668 tri，"
           "15 mesh/31 prim/8 材质/188 joints/570 morph/36 springs。lint OK；差分 vs v173 0°285px、35°284px、90°235px、180°0px、walk_35 284px；"
           "UDP 48091 全收；性能（主机 CPU 94-100%）idle 15.37/41.59/15.11 fps、walk 31.56/28.08 fps。")
fixed174 = 0
for it in items:
    if "v174_apron" in it["path"]:
        it["provenance"] = prov174
        fixed174 += 1
print("fixed v174 prov entries", fixed174)

base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v175_strap.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = ("v175 玛丽珍横带+金扣（strap）：鞋壳 mesh6 p5 (1300v/2520tri, 鞋面 cell5 深藏青, 鞋底沿 cell4) 原为纯藏青圆头壳，无横带。"
        "本版 _patch_v175_strap.py 只向 p5 追加几何（不改原 1300v/2520tri、不改图集/骨骼）：A. 沿 ring8->ring9 (z 0.0442..0.0612) "
        "鞋面规则曲面、列 k=8..27 (外侧 y≈0.038 跨过脚背到内侧 y≈0.038) 建 14.6mm 宽横带 (z 0.0458..0.0604)，截面 4 行 "
        "(沉入-0.6mm -> 外鼓 +2.4mm -> +2.4mm -> 沉入)，径向 = 环心 xy 方向，UV cell4，关节沿用鞋壳 97/110 权重 1；"
        "B. 横带外侧面建 1.0mm 高的 3x3 去中心格空心金框带扣 (bar 约 2.3mm，UV cell2 金 (221,181,77))，左右脚以 f -> 35-f 镜像均落外侧。"
        "每侧 +96v/+134tri，p5 1492v/2788tri；全模 114936 tri，15 mesh/31 prim/8 材质/188 joints/570 morph/36 springs。"
        "lint OK；cook 114936 tri/188 joints/570 morph；差分 vs v174：zF 775px、z35 467px、zSide 386px、sh0 156px、sh35 167px、sh90 316px、"
        "sh270 57px、zBack 0px，四视图 0°/35°/90°/180° 仅 12/8/8/2px，legs 34px、walk_35 12px。UDP 48092 happy/surprised/sad/neutral 全收；"
        "性能（主机 CPU 99-100%）idle 22.76/26.90/32.45 fps、walk 20.92/34.57 fps，p50 2.11-7.29ms，p95 2.68-16.77ms，hitch=1，rss 170-195MB。")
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