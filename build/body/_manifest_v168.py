import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v168_stocking.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new), [os.path.basename(f) for f in new][:3])
prov = ("v168 白色长袜重建：v167 及以前 mesh12 StockingsMesh 是 476v/896tri（左右各 238v/14 列）的光滑锥管，"
        "半径从踝 0.046 单调增到大腿 0.096，既无小腿肚/脚踝转折，局部又小于真实腿围，idle 摆姿后腿部皮肤"
        "从袜筒穿出成粉块。用调试材质把皮肤染品红、其余染绿重渲染，粉块处实测 (156,18,148) 品红，确认是皮肤穿出"
        "（不是贴图/材质）。做法（_patch_v168_stocking.py）：以 mesh0 p0 的左右腿连通分量（c5/c7，只取腿不含脚掌，"
        "脚掌会把踝部截面拉宽）为参考，按 y 0.100..0.955 分 30 层、每层 ±35mm y 窗口取椭圆包络"
        "（cx/cz 取中位数、rx/rz 取窗口内最大偏离），两轮 3 点平滑后半径取 max(平滑值, 原始包络)+20mm，"
        "生成左右各 30 层 × 24 列椭圆筒（法线按解析椭圆法线），UV 统一取 MaidPalette 白色块 u0.09375/v0.5，"
        "JOINTS/WEIGHTS 由最近 4 个腿部皮肤顶点反距离混合继承（单点直抄会在膝踝跳变）。旧 476v/896tri 整体替换。"
        "试过并否掉的方案：旧袜顶点用最近皮肤点收拢（_patch_v168_legwrap.py，出皱褶/薄鳍）；重建筒+4~14mm 小余量"
        "（仍连片穿皮，因腿皮肤单层包络比袜筒最大宽约 20mm）；把被袜遮住的腿皮肤径向缩 14% 再按原腿围 +4mm"
        "（侧/背视仍漏皮且袜筒与腿错位，已回退）。代价是腿型略粗。面数 103644 -> 105532 tri，"
        "15 mesh/31 prim/8 材质/188 joints/570 morph/36 springs 不变。"
        "差分 vs v167：0°3562px、35°5123px、90°4660px、180°3495px、walk_35 5352px（rows 288-547 全在腿部，"
        "头身/裙摆/围裙无像素变化）。UDP 48085 happy/surprised/sad/neutral 全收。性能：本轮测时系统 CPU 负载 100%，"
        "idle 19.28/32.25/57.63 fps、walk 27.78/49.04 fps，p50 2.00..6.35ms，判为机器争用噪声，需静置重测。")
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