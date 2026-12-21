import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v146_waistbow.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v146 腰后白蝴蝶结：程序化生成 150v/280tri 追加进 MaidOutfitMesh prim0（MaidPalette doubleSided，UV cell1 白，绑 Spine 关节权重1）：中央结 2 椭球环(±0.082,1.068,-0.170) 半径 0.072×0.046×0.016 绕 y 外撇 ±0.30rad + 结心 0.021×0.027×0.017 + 两条下垂飘带(宽 0.036→0.052、厚 10mm、垂到 y≈0.857、z 由 -0.176 到 -0.198 贴合裙背)；整体包围盒 x[-0.147,0.147] y[0.850,1.114] z[-0.203,-0.149]；在长发表面下方，背面/后3/4 视图露出双环与两条白带；cook 104151 tri / 188 joints / 570 morph / 36 springs / 8 材质 / 31 prim"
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














