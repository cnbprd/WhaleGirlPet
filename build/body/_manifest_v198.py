import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v198_soletip.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v198 soletip：处理台账遗留⑭「鞋尖正前 7mm 端帽小舌」——不改 zip 原鞋壳，在 m6 p5 鞋底台(soletab v194)基础上收窄 toe cap 椭圆参数："
        "B_CAP_T 0.0030→0.0022（鞋尖端帽短半轴，少 26.7%），rad_t 改为 max(0.5*(f(rmax_t,zt0)-f(rmin_t,zt0)) + WMM, 0.0018)（原为无下限公式值约 0.0035，现下限 0.0018 使端帽向鞋尖两侧收拢）。"
        "做法：以 v193 为源经链式管道 s1(soletip)→s2(hemskin)→s3(pngopt)→s4(morphzero) 重放 v194-v197 全部补丁，避免在 v197 上重复叠加 soletab；最终产物与 v197 仅差鞋尖端帽参数。"
        "验收：lint 15 mesh/31 prim/119341 tris/188 joints/95 morphs OK；cook 119341 tris/188 joints/570 morph/36 springs/31 prim 30 batches；16 机位差分 vs v197 共 547 px（zF 271 / sh35 100 / zSideR 57 / z35 56 / zSide 23 / sh0 19 / sh270 15 / walk_35 4 / 90 2，其余 7 机位 0），全部位于鞋区，其余部位 0 变化。"
        "端帽小舌宽度由 7mm 级收窄为约一半（dbg_soletip_cmp_zoom 左 v195 右 v198），极端近景下仍可辨一条细立边，标准 4 视/全身机位不可见。"
        "vrm 12,726,704 B SHA256 B32898868D485727F0C73977A2CA4DA0C5F0505723037F205C13AE0BFF936F6A；wgm 3,754,860 B SHA256 E3551A7C60725B46CAE27A9A93177416B028C35880A412D0784694828A18D389。"
        "UDP 48115 happy/surprised/sad/neutral 全收；性能(CPU 99/90/71/71/85%) idle 29.02/44.40/50.05 fps、walk 53.50/47.35 fps，p50 1.92-4.00ms，p95 5.67-15.44ms，p99 6.94-34.93ms，hitch 1，rss 170.5-194.7MB。")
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