import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v144_flukereal.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v144 修复尾鳍双叶索引偏移 bug：v137–v143 的补丁脚本把新增双叶的索引按 0 起算直接拼在旧索引后，没加 len(P)=475 偏移，导致引擎实际渲染的双叶索引指向旧尾干顶点 0..143（v137 起看到的楔形其实是这组错位三角面），新增的 144 个顶点成了不可见数据；v144 把 tris 加 +len(P)（索引最大 618、840 个索引引用新顶点）后，v143 的月牙双叶真正上线：前叶 cell12 深灰蓝、后叶 cell13 浅灰蓝，尖向内收 0.075m、中段外弓 0.035m；cook 103871 tri / 188 joints / 570 morph / 36 springs / 8 材质"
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












