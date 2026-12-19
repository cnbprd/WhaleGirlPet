import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v218_relaxedhands.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v218 relaxedhands：在 v215 指骨/权重上把双手四指（L/R × Index/Middle/Ring/Little 共 8 链 24 根）rest 姿态沿掌心方向预卷 6°/20°/14°（累计 40°，对应 v217 d≈0.95 自然微卷）。"
        "只改 24 个指骨节点局部 rotation（世界轴 a=x_dir×v, v=(0,-0.90,+0.435)；R_local=R_parent^T·R_world·R_parent），translation/IBM/权重/顶点/UV/材质/节点/188 joints/36 springs/570 morph 全部不变；拇指不动。"
        "蒙皮核算：仅 568 个指管顶点移动（最大 29.6mm，指尖均值 L Index (-10.5,-22.3,+10.8)mm、Middle (-10.8,-24.8,+12.0)、Ring (-9.4,-23.7,+11.5)、Little (-7.7,-20.6,+10.0)，R 镜像）。"
        "验收：lint meshes=15 prims=31 tris=119661 joints=188 morphs=95 OK；cook 119661 triangles/188 joints/570 morph targets，Springs mapped 36/36，31 prim/30 batches；"
        "16 机位差分 vs v215：only full-body hands changed（0:253/35:311/90:269/180:100/walk_35:327 px，TOTAL 1260；legs/legSide/sh*/z* 全 0）；"
        "左手近景 v218_handL_cmp.png 目视指管连续、自然微屈；UDP 48124 happy/surprised/sad/neutral 全收；性能 idle 66.62/70.86/67.58 fps、walk 65.40/74.03 fps，p50 1.27–1.86ms，p95 2.56–4.15ms，p99 3.60–5.67ms，hitch 1，rss 194.7–198.7MB。"
        "vrm 12,814,212 B SHA256 2F3FE070FAB3565FCDB1BC02634E3047694F306722DD803A108176B458E9D394；wgm 3,763,915 B SHA256 7EC74A39D68A6B02F6BB13DB4F63061E8BD33DC95D67934A9C8594DFAD38BEEF。")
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