import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 210. v196 pngopt — 25 张内嵌 PNG 无损重编码（图 6.93→4.82MB −30.5%，vrm 15.67→13.55MB −13.5%，0 视觉差）（2026-12-19）

**起点.** 台账 209 遗留⑩「PNG 贴图 6.9MB 未重编码」。

**改动（`build/body/_patch_v196_pngopt.py`，读 v195）.** 只动内嵌贴图字节与 bufferView 排布；几何/骨骼/权重/morph/accessor 数值全部不变。
- 25 张 PNG 逐张 PIL 重编码（optimize=True, compress_level=9）；解码后 `np.array_equal` 逐像素比对通过才采用，否则保留原字节。结果：19 张有收益、6 张保持原样（Shader_NoneBlack / MatcapWarp / _04 / maid_palette16 / face_brow_eyeline_atlas / v65_eye_atlas）。
- 单张最大收益：_11 2,958,851→2,015,388；Thumbnail 1,669,937→1,115,359；_10 728,717→422,718；_06 257,295→174,937；v65_eye_atlas 231,495 原样。
- 图片合计 6,934,649 → 4,819,560 B（−30.5%）；vrm 15,669,532 → 13,554,388 B（−13.5%，−2,115,144 B）；wgm 3,755,176…→3,754,835 B。
- 重建 BIN：按 bufferView 顺序 4 字节对齐拼接并重设 byteOffset/byteLength；顺带发现并修正 JSON `buffers[0].byteLength` 陈旧值 14,264,832 → 实际 BIN 13,356,080（v195 及以前 JSON 里这个值就小于实际 chunk 15,471,168，引擎与 cook 不读它所以一直未暴露）。

**验收.** lint `meshes=15 prims=31 tris=119341 joints=188 morphs=95 | OK`；cook `119341 triangles, 188 joints, 570 morph targets`，36/36 springs，31 prim/30 batches。十六机位 `v196_*.png` + `v196_four_views.png`；**差分 vs v195：16 机位 diff>0 合计 1912 px、最大通道差 sum≤3（1/255 量级）；同模型 v195 重渲基线噪声 272 px / max sum 3 → 判为渲染器 1-LSB 抖动，资源层已逐张像素相等**。UDP 48113 happy / surprised / sad / neutral 全收（`v196_udp.log`）。性能（LoadPercentage 88/79/49/65/57%）：idle 48.74 / 59.34 / 68.74 fps，walk 62.55 / 61.34 fps，p50 1.56–2.43 ms，p95 2.56–5.56 ms，p99 4.61–7.18 ms，hitch 1，rss 190.5–198.6 MB。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 3356 → 3383；vrm 13,554,388 B SHA256 `FD3645581CA69599C60670F04576238EA27F43101E8DC4DB09A992A46E13E6F3`，wgm 3,754,835 B SHA256 `CE2BB2787134F66E7BA26103FC555ED38C024C5A09746E0F8FB103FD1169B8DA`。

**遗留.** ③ 手指为刚体；④ 尾/裙动态穿模定量；⑤ 发布侧收尾（未签名包 SHA256 说明、B 类署名素材不入公开仓）；⑥ Toon 发布风格是否加描边待用户拍板；⑧ 手部 UV 恒定色；⑨ m3 Face 6 prim 属性未压；⑬ 肩荷叶边无物理；⑭ 鞋尖正前 7mm 端帽小舌（仅 zF 极端近景可见）；⑮ walk 贴脸近景荷叶齿缝少量露藏青（263→427 暗像素，标准机位不可见）。
"""
s = io.open(p, encoding="utf-8").read()
if "## 210. v196" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")