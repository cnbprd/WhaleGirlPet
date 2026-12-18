import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v181_pack.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v181 顶点压缩+缓冲 GC（pack）：① 对无 morph targets 的 25 个 prim 做「去孤立顶点 + 属性字节全同焊接」：m0 p0 5166→3530(孤立 1636=旧手 818/侧等)、"
        "m1/m2 p0 62→61、m4 p0 尾巴 619→505(孤立 114)、m5 p0 头发 27214→26961(孤立 251,焊 2)、m6 p0 裙身 14444→14088(焊 356)、m6 p2 343→293(焊 50)、"
        "m6 p3 1762→1670(焊 92)、m6 p5 鞋壳 1492→1232(孤立 254,焊 6)、m6 p6 63→50(焊 13)、m8 p0 呆毛 46→45、m11 p0 鲸鱼标 202→198；"
        "25 prim 合计 69098→66317v(−2781)，全模(含 m3 Face 6 prim 95×targets 27000v 未动) 70426v；三角数不变 114091。"
        "② GC：重建 BIN，只保留被引用 accessor(1393→529)/bufferView(1279→554)，images 25 张 PNG(6,934,649B) 原样保留；JSON 298,584→196,160B，BIN 32,619,416→14,103,984B。"
        "文件：VRM 32,918,028 → 14,300,172 B(−18,617,856B, −56.5%)；WGM 3,704,410 → 3,604,269 B(−100,141)。"
        "lint OK(15 mesh/31 prim/114091 tri/188 joints/95 morphs)；cook 114091 triangles/188 joints/570 morph targets。"
        "差分 vs v180：十六机位 |Δ|>30 像素数全 0，通道和最大差 2–3（8bit 舍入级）→ 像素级零变化。"
        "排错：① 首版只追加新 accessor 不做 GC → 文件反涨到 37.0MB(累加旧 accessor 未回收)；② GC 首版把「所有 accessors」当根 → 只回收了 bufferView 没回收 accessor，BIN 仍 36.1MB；"
        "③ 改为先从 meshes.primitives(attributes/indices/targets)+skins.inverseBindMatrices 求可达 accessor 并重映射 id，再重建 BIN → 14.1MB。"
        "UDP 48098 happy/surprised/sad/neutral 全收；性能（Win32_Processor.LoadPercentage 实测 73%）idle 27.38/49.05/55.73 fps、walk 40.20/40.97 fps, "
        "p50 1.56-2.94ms, p95 3.86-23.22ms, p99 6.17-26.88ms, hitch=1, rss 173.4-192.5MB。")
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