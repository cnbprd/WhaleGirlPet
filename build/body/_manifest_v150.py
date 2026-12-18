import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v150_bibruffle.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v150 围裙胸兜（bib）立体化 + 荷叶边顶缘：MaidOutfitMesh prim1 的 336 个 y>1.16、|x|<0.13、z>0.10 的围裙顶点按权重 w=min(1,(y-1.16)/0.08) 前推到 z>=envelope(x,y)+0.008（envelope 取 bodice+bib 顶点 6cm×3.2cm 窗口 z 的 92 分位），消除 bodice 穿出围裙上缘形成的锯齿缺口（max dz 0.051）；prim4 纽扣列 y>1.16 的 56 个顶点同步前推 max(0,envelope+0.012-z)，使 6 颗纽扣重新浮在围裙面上；prim1 追加 4 行×29 列荷叶边条带 116v/168tri，y1.286..1.310，z=envelope(x,min(y,1.296))+0.013+0.0025*cos(2πi/6+0.25j) 约 4.5 折软褶皱，顶缘微波形，UV cell1 白、joint 从最近围裙顶点复制（主要 joint3 UpperChest）；104439 tri / 188 joints / 570 morph / 8 材质 / 31 prim；差分 0° 650px、35° 833px、90° 306px（全在 row178–233 胸口区）、180° 0px、walk_35 849px"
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


















