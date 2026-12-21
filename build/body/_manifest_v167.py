import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v167_bibhem.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = ("v167 围裙胸片上缘折边归位 + 上角圆化：p1 comp2（50v，25 列 x±0.108，2 行 y1.270/1.294）是胸片上缘折边，"
        "其 z 恒为 0.2130..0.2152，而 bib 面在 |x|>0.09 处 z 仅 0.199..0.205，折边两角向前浮起约 1cm，"
        "正视/俯视表现为一道跨过布面的细亮线（v166_probe_bibTop 可见）。做法（_patch_v167_bibhem.py）："
        "(A) bib 角部以 (±0.0830,1.2570) 为圆心 r=0.0225 把 x>0.083 且 y>1.257 的 12 个顶点拉回圆弧，"
        "z 用 bib 曲面 LinearNDInterpolator 重采样（避免只改 xy 产生折痕）；"
        "(B) 折边 50 个顶点顶行 y 由 1.294 压到 1.288，两行 z 全部改为 bib 曲面 + 偏移（行内 1.5mm / 顶行 0.8mm），"
        "并做同一圆角裁剪，使折边沿布面走；(C) 法线只对 62 个位移顶点做局部重算并与原法线 1:1 混合——"
        "首版对 bib+hem 全量重算法线会在胸片中央出现灰斑（面法线绕顶点叠加正反相消），已回退为局部处理。"
        "面数不变 103644 tri，15 mesh/31 prim/8 材质/188 joints/570 morph/36 springs 不变。"
        "差分 vs v166：0°154px、35°143px、90°29px、180°11px、walk_35 137px（rows 50-232 胸片上缘）。"
        "UDP 48084 happy/surprised/sad/neutral 全收。性能：本轮测时系统 CPU 负载 94-100%（Doubao+浏览器占满），"
        "fps 波动大（idle 52.06/59.80/42.02，walk 29.05/38.61；复测 idle 39.47/31.10/20.24，walk 41.45/36.56），"
        "但 p50 帧耗时 1.48..3.58ms 与 v166 同量级（v166 p50 1.45ms），判为机器争用噪声，需静置重测。")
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