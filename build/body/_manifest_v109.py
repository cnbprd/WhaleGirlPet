import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
print(type(m), list(m.keys())[:6] if isinstance(m, dict) else len(m))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v109_underscallop.*")))
# exclude any stray vgm? include vrm, wgm, tex ms
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v109 白衬裙下摆重做双层扇贝荷叶：mesh13 ApronFrill 原 87v/112tri 低模不规则白边整体替换为以 (0,0.030) 为心、±84° 弧、48 段 5 环 × 2 层(外/内层相位差 π)的规整荷叶边，11 瓣 cos(24θ) 波纹，外缘 R0.257→0.320 / y0.766→0.681（波幅 13.5mm/11.5mm）、内层 R0.251→0.310 / y0.764→0.671（波幅 14/12.5mm）露于下缘；490v/768tri，UV cell1 白 0.09375，joint0=1；cook 88679 tri"
existing = {it["path"] for it in items}
for f in new:
    bn = os.path.basename(f)
    if bn.endswith(".tex0.msz") or bn.endswith(".vrm") or bn.endswith(".wgm"):
        pass
    p = "models/" + bn
    if p in existing:
        continue
    h = hashlib.sha256(open(f, "rb").read()).hexdigest()
    items.append({"path": p, "sha256": h, "license": "self", "provenance": prov})
json.dump(m, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("after", len(items))











