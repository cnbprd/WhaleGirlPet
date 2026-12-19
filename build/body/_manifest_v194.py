import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v194_soletab.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v194 soletab：处理台账遗留⑦「鞋底仍是外扩斜裙」——v178 把鞋壳底缘沿 x 线性外扩成斜裙，不是真搁板。v194 不改原鞋壳，在 m6 p5 鞋壳外追加一圈独立「鞋底台」几何（每侧）："
        "周边轮廓 71 点 = +r 侧 26 段(z -0.0915→0.157, 19 个 z 站线性取 rmax/rmin 包络；z>=0.144 用 1.2mm 窄窗跟随鞋尖收窄，其余 3.0mm 窗) + 鞋尖端帽椭圆 NA=10（短半轴 B_CAP_T 3.0mm，半长轴 rad_t 3.5mm）+ -r 侧 26 段 + 鞋跟端帽椭圆 NA=10（B_CAP 6.0mm，rad_h 9.0mm）；"
        "ywt = min(Y_W(z), 站顶-0.0045) 下限 0.0185，Y_W: z<=-0.036→0.044 / z>=-0.020→0.038；每周边点 5 顶点 A(ledge内, 法向+y) / Bt(ledge外) / Bw(壁顶, 水平外法向) / Cw(壁底 y=0.015) / D(底内, y=0.0149, 内缩 BOT_IN 2.0mm)；外壁外扩 WMM 3.5mm、ledge 内缩 LEDGE_IN 1.5mm；底面 D 环→圆心 cv 三角扇封底；uv 全 cell4 (0.28125,0.5)，J=97 右 / 110 左 权重 1。"
        "数量：每侧 71x5+1=356v / 355tri → 两侧 +712v/+710tri；m6 p5 1232→1944v，2302→3012tri；总 118631→119341；new bbox x[-0.1497,0.1509] y[0.0149,0.0440] z[-0.0975,0.1600]；退化三角 0。"
        "差分 vs v193：0 470 / 35 526 / 90 374 / 180 496 / legs 68 / legSide 0 / sh0 10622 / sh35 11029 / sh90 7613 / sh270 10133 / zF 11609 / z35 13156 / zSide 9603 / zSideR 11587 / zBack 11310 / walk_35 538；TOTAL 99134（鞋特写近景几乎全鞋区属预期）。"
        "vrm 15,611,408 B SHA256 061CECCA1915C39DB133DBCFFAEFA83E81F184A5A2E67075BB643CD89F950C20；wgm 3,754,860 B SHA256 F0A63FBA8C6FB469AA6E01DD0255ABCF54B497EDF42FCC150198098F49C6CFB1；cook 输出 119341 tris / 188 joints / 570 morph；lint OK。"
        "UDP 48111 happy/surprised/sad/neutral 全收；性能(CPU 56/53/62/79/46%) idle 39.43/73.99/68.71 fps、walk 55.52/60.88 fps，p50 1.34-2.00ms, p95 2.47-3.73ms, p99 4.19-5.56ms, hitch 1, rss 194.6-194.8MB。")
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