import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v186_fingers.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v186 四指分指手（fingers）：把 v179 的连指手套手改成四指分指。删掉 m0 p0 中关节 51/70 且 |x|>0.5495 的连指圆顶（每手 97v/208tri，共 416tri），"
        "在手掌端面 x0.5490 补 16 列超椭圆封盖扇（16tri），再从掌端长出 4 根独立手指（食指/中指/无名指/小指）：沿 z 排列中心 z 偏 ±0.0219/±0.0073（间距 14.6mm），"
        "半径 R0=0.0056（根 0.0059），长 L=0.050/0.057/0.053/0.043，起点 x0.5380 嵌入掌内，指尖沿长度 splay 22% 且 y 微垂 2.5mm，圆顶 3 环半球；"
        "每指 10 列 71v/130tri，四指 284v/520tri（每手），两侧新增 602v；指缝中段约 5.7mm / 指尖约 7.7mm；权重 100% joint51（x>0）/70（x<0），UV 沿用 (0.86,0.55)，"
        "不挂旧指骨 52..66/71..85。三角 115975→116631(+656)；lint OK 15/31/188 joints/95 morphs；cook 116631 triangles/188 joints/570 morph/36 springs。"
        "差分 vs v185：仅手部行 rows 242..281（0 131 / 35 214 / 90 226 / 180 72 / walk_35 226 px），其余 11 机位全 0；90° 侧视放大图 90 处可见拇指+四指分离。"
        "UDP 48103 happy/surprised/sad/neutral 全收；性能(CPU LoadPercentage 96%) idle 34.31/43.93/49.10 fps、walk 43.14/40.07 fps，"
        "p50 1.72-3.94ms, p95 4.53-8.44ms, p99 6.80-10.98ms, hitch=1, rss 173.4-194.5MB。")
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
