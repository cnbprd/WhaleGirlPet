import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v157_chestclean.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v157 胸口清理：①围裙（prim1）顶缘 168 个法线翻转的残片三角（y1.286..1.314，渲染成横贯胸口的灰色锯齿带）整段删除并压缩顶点 1388→1272；②新增 50v/48tri 白色接缝带（x±0.108、y1.270→1.300、z0.213..0.218、cell1 白、joint3 UpperChest 权重1）盖住围裙顶缘边界；③躯干 prim0 胸口前凸（|x|<0.14、y1.16..1.33、z>0.12）内收最多 0.014m（zmax 0.208→0.194），消除与围裙里层的相交；④领结 CollarBowMesh（mesh10）的两片巨大黑金椭圆结+结心共 226v 绕 (0,1.428,0.118) 等比缩至 (0.60,0.62,0.60)（半宽 0.106→0.064），垂带 64v 横向收 0.86；104711 tri / 188 joints / 570 morph / 8 材质 / 31 prim 不变；差分 0° 1404/35° 1187/90° 362/180° 0/walk_35 1238px，全部落在 rows134-200 胸口区"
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



















