import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v196_pngopt.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v196 pngopt：处理台账遗留⑩「PNG 贴图 6.9MB 未重编码」——对 VRM 内 25 张 PNG 全部无损重编码(PIL optimize=True, compress_level=9)，逐张解码比对 np.array_equal 通过才替换(19 张有收益、6 张已最优保持原字节)；"
        "随后按 bufferView 顺序重建 BIN(4 字节对齐)并重写 GLB；几何/骨骼/权重/morph/每个 accessor 字节不变(119341 tris)。"
        "同时修正 JSON buffers[0].byteLength 陈旧值 14,264,832 → 实际 BIN 长度 13,356,080。"
        "图片合计 6,934,649 → 4,819,560 B(-30.5%)；vrm 15,669,532 → 13,554,388 B(-13.5%)；wgm 3,754,835 B(基本不变，贴图侧车另计)。"
        "验收：lint 15 mesh/31 prim/119341 tris/188 joints/95 morphs OK；cook 119341 tris/188 joints/570 morph/36 springs/31 prim 30 batches；"
        "16 机位差分 vs v195：全 16 机位 diff>0 共 1912 px、最大通道差 sum≤3(1/255 级)，同模型 v195 重渲基线噪声 272 px/max3 → 属渲染器 1-LSB 抖动，非资源差异(资源层已逐张像素相等)。"
        "vrm SHA256 FD3645581CA69599C60670F04576238EA27F43101E8DC4DB09A992A46E13E6F3；wgm SHA256 CE2BB2787134F66E7BA26103FC555ED38C024C5A09746E0F8FB103FD1169B8DA。"
        "UDP 48113 happy/surprised/sad/neutral 全收；性能(CPU 88/79/49/65/57%) idle 48.74/59.34/68.74 fps、walk 62.55/61.34 fps，p50 1.56-2.43ms, p95 2.56-5.56ms, p99 4.61-7.18ms, hitch 1, rss 190.5-198.6MB。")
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