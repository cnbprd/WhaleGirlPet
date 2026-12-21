import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v137_flukeheart.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v137 尾鳍整片重做主平面：删掉 FinTail(mesh4 prim0) 旧 76v/148tri 双壳鳍片的 148 个三角（旧点留作未引用历史），新增 226v/448tri 程序化鲸尾心形鳍片——3D 平面法线 [0.80,0.05,-0.60]（侧视可正面看到双叶+V 形缺口）、平面基 P=[-0.04,0.999,0.03] Q=[-0.60,0,-0.80]、根点取尾干末端最近点 (0.356,1.177,-0.335) 内嵌 12mm、半轮廓 11 点周期三次样条 K=28 等弧长取边界、径向 4 环从 C=(0,0.155) 起扇出、厚度边缘 4mm→腹 10mm、蒙皮权重取最近旧鳍片点、UV 仍 MaidPalette cell12；cook 104039 tri / 188 joints / 570 morph / 36 springs"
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







