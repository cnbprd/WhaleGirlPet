import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v172_skin.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = ("v172 蒙皮补齐（skin）：v171 的 7 个后加网格节点（Headdress/Ahoge/LongHair/CollarBow/WhaleBadge/Stockings/ApronFrill）"
        "带完整 JOINTS_0/WEIGHTS_0 但节点上没有 skin 字段，引擎 model.cpp 判 skinned=(node.skin>=0) 直接按静止姿态画，"
        "不跟骨骼/SpringBone -> 白袜停在 rest 姿态、idle 里腿一摆就整条 +x 侧露肉（绿色调试帧实测袜只盖左侧约 60% 宽度），"
        "脚上黑色原袜 comp10..13 也露出。本版 _patch_v172_skin.py 只改 JSON：给这 7 个节点补 \"skin\": 0，顶点/索引/权重不动。"
        "结果：15 mesh/31 prim/8 材质/188 joints/570 morph/36 springs，114668 tri 不变；腿绘全白袜、黑脚不再露出、头饰/长发/围裙荷叶边随骨骼动。"
        "lint OK；cook 114668 tri/188 joints/570 morph；差分 vs v171：0°12810px、35°13599px、90°7136px、180°10668px、walk_35 10628px"
        "（rows 12–549 cols 104–311，腿+裙摆+头饰）；UDP 48089 happy/surprised/sad/neutral 全收；"
        "性能 idle 40.98/33.29/34.97 fps、walk 31.67/47.60 fps，p50 2.41–3.19ms，p95 6.75–9.13ms，rss 173.7–194.6MB。")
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