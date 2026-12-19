import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v197_morphzero.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v197 morphzero：处理台账遗留⑨「m3 Face 6 prim 各带 95 targets 属性未压」——实测 m3 6 prim x 95 targets=570 morph 中 298 个 target 的 POSITION/NORMAL 全为 0（184 个孤儿 accessor / 184 个 bufferView / 867,804 B）。"
        "做法：全零 target 的 accessor 保留（索引/count/type 不变），仅把 bufferView 改指向「同 count 的共享全零 bufferView」(count 60/200/240/290/1053/2266 共 6 个 49,308 B，追加在末尾)；原孤儿 bufferView 从列表删除并重映射 bufferView 索引(images/accessors 同步)；按序重建 BIN。"
        "结果：bufferViews 570→392，accessors 545→545 不变，BIN 13,356,080→12,537,584 B(−818,496 B)，vrm 13,554,388→12,726,704 B(−827,684 B)，wgm 3,754,835→3,754,910 B(+75 B)。"
        "校验：逐 mesh/prim/target 对比 v196 与 v197 全部 attribute、indices、570 个 target 的每个通道 np.array_equal 全部相等(0 mismatch)；skins/nodes/materials/textures/samplers/extensions JSON 完全一致。"
        "验收：lint 15 mesh/31 prim/119341 tris/188 joints/95 morphs OK；cook 119341 tris/188 joints/570 morph/36 springs/31 prim 30 batches；16 机位差分 vs v196 共 1775 px、最大通道差 sum≤3(渲染器 1-LSB 抖动，v195 重渲基线 272px/view)。"
        "vrm SHA256 0A22E0C1F7BF70931ACD435F5CD1215EE7735E880D4FA69DC0442E0A97EEB649；wgm SHA256 124460D991D94679B510437A9FADDBF31C8877DDADF792CC81ABED18B7AA39B8。"
        "UDP 48114 happy/surprised/sad/neutral 全收；性能(CPU 83/99/65/77/65%) idle 39.05/30.72/52.52 fps、walk 41.07/46.79 fps，p50 1.48-3.88ms, p95 4.77-18.62ms, p99 6.31-23.94ms, hitch 1, rss 173.8-194.8MB。")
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