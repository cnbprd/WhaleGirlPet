import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v138_fluketips.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v138 尾鳍叶尖精修：与 v137 同源（以 v136 为基座重建整个 FinTail 鳍片，删旧 148 tri、新增 226v/448tri 程序化鳍片），仅换轮廓与厚度——右半轮廓 11 点改为 14 点：外肩 (0.194,0.250)→(0.190,0.318) 后外甩至叶尖 (0.212,0.428) 再内收 (0.182,0.406)/(0.150,0.372) 形成尖翘叶尖与深缺口，缺口底仍 (0,0.215)，整轮廓 ×1.10；双面壳厚度边 4mm→2.5mm、腹 10→10.5mm（t=TE+(TB-TE)(1-r^2)）；包围盒 x[0.200,0.478] y[1.165,1.630] z[-0.506,-0.138]（v137 y max 1.598）；cook 104039 tri / 188 joints / 570 morph / 36 springs"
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








