import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v177_collar.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v177 鞋口重排（collar）：旧鞋壳 mesh6 p5 的 ring1..7 被 rim 截断时把 36 列重新均分到剩余弧(ring1 k0 131.6°/ring2 136.3°/ring3 137.8°…ring7 127.5°，"
        "而 ring0/ring8 起为整圈 k0=270°底)，列号在 ring0->ring1 与 ring7->ring8 整圈错位 ~138° → 带面扭成踝侧「两翼」+ 后跟结/暗点，且鞋口高(rim 0.086/0.094)像短靴。"
        "本版 _patch_v177_collar.py 只重写 p5 前 1300v 的 POSITION/NORMAL 并删 60 tri(每侧 30)：全环共用绝对角度栅格 α_k=270°+10°k；"
        "每站仍按脚截面(body 连通域 10..13, 15 站, OFF 7mm, 同平滑) 求 c/r；圆顶超 rim 时求圆与 y=rim 左右交点把间隙内列夹到 rim 点(退化=零面积)，rim 降为后跟 0.072/其余 0.066"
        "（立绘 ref_legs 低口玛丽珍；v172 前鞋口高是为遮黑脚，v176 白袜已下延到 y=0.041 不再需要）；ring8..14(整圈，已同栅格)、圆顶与封口沿用原值；"
        "band ring7->ring8 的 cells 11..25(每侧 30 tri) 是封住鞋喉的扇面，删掉 → 鞋喉开口露白袜，vamp 顶缘=ring8 上弧，横带/金扣(1300..1491)不动。"
        "全模 116028 tri(−60)，15 mesh/31 prim/8 材质/188 joints/570 morph/36 springs。lint OK；cook 116028 tri/188 joints/570 morph。"
        "差分 vs v176：0°/35°/90°/180° 仅 200/330/333/166px(rows 533-573)，legs 1508、legSide 711、walk_35 329；"
        "zF 3106、z35 10640、zSide 13511、zSideR 10991、zBack 3894、sh0 3855、sh35 5150、sh90 12502、sh270 9672。"
        "观感：z35/zSide 呈低口玛丽珍(vamp+横带+金扣跨脚背、后跟低口、白袜从喉口入鞋)，zBack 两翼消失只见低口后跟与两小侧耳，无后跟暗点。"
        "UDP 48094 happy/surprised/sad/neutral 全收；性能（主机 CPU 37-100%）idle 32.79/45.46/49.78 fps、walk 53.35/53.95 fps, "
        "p50 1.62-3.06ms, p95 4.54-8.30ms, p99 6.04-12.48ms, hitch=1, rss 173.7-194.9MB。")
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
