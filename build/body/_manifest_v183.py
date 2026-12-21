import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v183_collar.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v183 领口（collar）：对照立绘 ref_adult_small.png / ref_ear_crop2x.png 的「白色立领褶边 + 藏青蝴蝶结金线压边 + 金结」。"
        "① m10 p0 CollarBow（290v）里 140v 原为 cell4 (25,29,36) 近黑 → 改 cell12 (58,74,112) 藏青蓝（u 0.28125→0.78125），150v 金 cell2 压边保留；"
        "② m6 p6 领坠 50v cell6 (39,124,196) 亮蓝 → cell2 (221,181,77) 金；仅换 TEXCOORD_0 accessor。"
        "③ m6 p0 追加白色立领褶边：绕颈 4 环×64 列=256v/384tri，中心 (0,-0.026)，环 y/半轴 1.424/0.0360/0.0375 → 1.440/0.0400/0.0415 → 1.455/0.0465/0.0480 → 1.468/0.0530/0.0545，"
        "16 褶 p=|sin(8θ)|（每褶 4 列）径向调制 1+0.085*p*ramp(0.30/0.55/0.85/1.0)，顶环谷底 y 下沉 4mm；UV cell3 (250,248,241) u=0.21875；权重 100% joint3 UpperChest（与蝴蝶结同骨）。"
        "三角 114811→115195(+384)；lint OK 15 mesh/31 prim/188 joints/95 morphs；cook 115195 triangles/188 joints/570 morph/36 springs。"
        "差分 vs v182：仅领口行 rows 135..177 — 0 703 / 35 660 / 90 274 / walk_35 676 像素，180 背面及 legs/legSide/sh0/sh35/sh90/sh270/zF/z35/zSide/zSideR/zBack 全 0。"
        "UDP 48100 happy/surprised/sad/neutral 全收；性能(Win32_Processor.LoadPercentage 57-93%) idle 48.93/45.89/57.17 fps、walk 49.37/53.47 fps，"
        "p50 1.93-2.44ms, p95 4.79-7.42ms, p99 6.27-9.43ms, hitch=1, rss 173.3-196.5MB。")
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
