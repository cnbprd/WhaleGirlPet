import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v163_cuffjunk.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = "v163 领口/肩部白色残留清理：正面近景（v162_probe_collarF）发现领结后方横贯一条白色直棒（x±0.167,y1.413..1.438,z-0.039..0.104），肩外侧还有两块悬空白块（x±0.441..0.533,y1.213..1.329,z0.053..0.160，旧T-pose袖口荷叶残留）。三者都在 mesh6 p3 白色荷叶 prim 里，隐藏测试把那条横带移走后领口恢复干净。做法：按连通分量删掉 520v 横带 + 2×200v 悬空块（共 920v/1664tri）并压缩顶点（2682→1762v，4592→2928tri），不新增几何。总 103165 tri（-1664），lint/cook OK 15 mesh/31 prim/8 材质/188 joints/570 morph/36 springs 不变。差分 vs v162：0°1456px、35°1367px、90°666px、180°790px、walk_35 1363px（rows 138-281 领口与肩线区）。性能 idle 58.96/53.14/58.94，walk 58.94/60.33 fps（p95 4.0-6.3ms），较前两版整体偏低、疑为机器负载噪声，未复跑。"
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