import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v191_rufflethick.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v191 rufflethick：肩部白色荷叶边由无厚度单面片改为有厚度双面壳（+524 tri）。"
        "定位：m6 p0 内 uv=(0.21875,0.5) cell3、x 同侧 0.05..0.19、y 1.30..1.50、z −0.09..0.12 的三角——每侧 104v/150tri、边界为 56 边单闭合环。"
        "每侧复制一层下表面（沿顶点法向 −2.5mm，法向取反、三角反绕序）+ 沿 56 条边界有向边各补 2 个侧壁三角（外法向由 (a'−a)×(b'−b) 给出，侧向朝外 0.946/0.955）；"
        "权重/UV/joint 原样拷贝（joint 3 UpperChest 100%）；两侧 +208v / +524tri；m6 p0 16046→16254v；三角 118067→118591；lint OK 15/31/188/95；cook 118591 triangles/188 joints/570 morph/36 springs。"
        "差分 vs v190：0 14px / 35 252 / 90 328 / walk_35 216（rows 132..168 肩部行），其余 12 机位 0。"
        "UDP 48108 happy/surprised/sad/neutral 全收；性能(CPU 94%) idle 24.68/38.89/31.17 fps、walk 40.67/57.62 fps，p50 2.04-9.09ms, p95 2.87-34.99ms, p99 7.69-50.24ms, hitch 1-2, rss 169.6-173.7MB。")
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
