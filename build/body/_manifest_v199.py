import json, hashlib, os, glob
mp = r"F:\WhaleGirlPet\3d\assets_manifest.json"
m = json.load(open(mp, encoding="utf-8"))
items = m["files"] if isinstance(m, dict) and "files" in m else m
print("before", len(items))
base = r"F:\WhaleGirlPet\3d\assets\models"
files = sorted(glob.glob(os.path.join(base, "whale_girl_b1_maid_v199_hemslot.*")))
new = [f for f in files if f.lower().endswith((".vrm", ".wgm", ".msz"))]
print(len(new))
prov = ("v199 hemslot：处理台账遗留⑮「walk 贴脸近景荷叶齿缝少量露藏青」——实测褶边(p7 483v 前弧 comp，y0.745..0.791)顶环(r 0.272..0.285)悬在围裙面板(p1)外侧 14.5-26.5mm，从上方近景看进褶裥齿缝可直接透见后方藏青底(p0 comp369 navy r≈0.25)与金饰(p0 comp82 gold r≈0.25)，在 apron 近景机位(0,0.86,0.95→0,0.80,0.18)形成 4 个深色三角缺口。"
        "做法：在 m6 p7 追加「白色衬带」几何（41 列×5 行=205v / 320tri，uv cell1 0.09375 与褶边同白，法向径向朝外朝前，JOINTS/WEIGHTS 逐列拷自最近 rim 顶点），半径=褶边顶环逐列半径 r_rim(θ)+4.5mm、角度 −37.0°..+37.4°、y 0.780→0.700 共 5 行，藏在褶边内侧、盖住齿缝透出的藏青/金；不碰任何原顶点/权重/材质/骨骼/spring。"
        "排错：① 初版尝试把 rim 顶环径向内缩 18.5-30.5mm 藏进围裙后（in-place 改 161 顶点）→ 齿缝暗像素 131/196 一点没变，只改了围裙下缘 106px 轮廓，弃；② 衬带 5 行 y0.770..0.730 时 dark 131→101 未清完，根因是斜俯视射线到达 r=0.288 柱面时已降到 y≈0.70-0.74，延到 0.700 后齿缝暗像素 walk 131→1、idle 196→0；③ 首次追加时误把新属性 accessor 只装 164 新顶点（lint: index max 1471 >= verts 164），改为「旧 1308+新 205=1513 全量重写 5 属性+indices」后通过。"
        "结果：m6 p7 1308→1513v、1690→2010tri；总 119341→119661 tris(+320)；vrm 12,726,704→12,818,384 B(+91,680)；wgm 3,754,860→3,764,160 B(+9,300)。"
        "验收：lint 15 mesh/31 prim/119661 tris/188 joints/95 morphs OK；cook 119661 tris/188 joints/570 morph/36 springs/31 prim 30 batches；16 机位差分 vs v198 共 1012 px（legs 736 仰视可见衬带挡住原先齿缝暗区 / 35 93 / walk_35 79 / 0 73 / 90 31，其余 11 机位 0），变化全在围裙下摆缝线；apron 近景 dark(藏青判定) walk 131→1、idle 196→0。"
        "vrm SHA256 F16532B7F26B0AA3521FA57181EA60B51DFFB282645D149C29FB92F0FF671A5D；wgm SHA256 EF8AF1E34BF7F94F1D70983ADD724DC5EE1DFB326166AD809844BA125B359C94。"
        "UDP 48116 happy/surprised/sad/neutral 全收；性能(CPU 60/71/48/71/59%) idle 61.27/61.53/65.96 fps、walk 64.30/64.50 fps，p50 1.32-1.92ms，p95 2.52-5.30ms，p99 4.44-7.98ms，hitch 1，rss 173.9-194.8MB。")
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