import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v166_apronfrill.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v166 围裙两侧荷叶边：对照立绘（ref_front_torso.png）围裙两竖边有连续荷叶褶边，模型里 p1 围裙裙片只是裸白面（右边缘实测 y0.774 x0.1688 z0.2052 → y1.072 x0.1330 z0.0700）。做法（_patch_v166_apronfrill.py）：沿左右两条边缘各生成 42 行 × 3 列褶皱带（内/中/外），宽 24mm，按 62mm 周期做 7.5mm 手风琴褶皱（中排 +褶、外排 -褶，外缘再沿 y 抖 4.5mm），法线由新增三角面积加权并统一朝离轴向外，UV 白 0.09425，JOINTS/WEIGHTS 取最近围裙顶点。新增 252v/328tri，p1 1322→1574v；总 103644 tri（+328），15 mesh/31 prim/8 材质/188 joints/570 morph/36 springs 不变。差分 vs v165：0°786px、35°663px、90°225px、180°0px、walk_35 660px（rows 255-349 围裙两侧）。性能 idle 58.70/52.46/64.92/67.87，walk 67.39/61.22 fps（首测 idle1 40.94 为机器负载噪声，静置 3 秒复测 58.70）。"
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