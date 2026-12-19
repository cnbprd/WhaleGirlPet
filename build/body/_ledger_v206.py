import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 220. 诊断 v206 — Toon（发布默认）对 Standard 对比（不改资产、不动 manifest）（2026-12-19）

**目的.** 台账 219 遗留⑥「Toon 描边 / 发布默认风格待用户拍板」。资产仍为 v205 `whale_girl_b1_maid_v205_ribbonspring.wgm`，未改任何模型文件。

**做法.** 默认（Toon）与 `WHALE3D_TOON=0`（Standard）各拍 0/35/90/180 四视 + hd0/chest 近景，合成 `build/route_b/v206_toon_vs_standard.png`（上 Toon / 下 Standard）与 `v206_toon_vs_std_{hd0,chest}.png`（左 Toon / 右 Standard，2×）。

**实测.**
- 四视整图差（白底合成后 |ΔRGB|>30 像素）：0 51509 px（19.8%）/ 35 54740（21.0%）/ 90 49093（18.9%）/ 180 51257（19.7%）。
- 近景 hd0 下半脸带平均色：Toon RGB (181.4,166.0,165.8)、亮度 171.1（p10 122.0）；Standard RGB (138.1,127.4,128.9)、亮度 131.4（p10 87.7）——**Standard 下脸部亮度降 23%、整体发灰**；发带 Toon (65.6,103.3,174.9) vs Standard (54.0,86.0,147.3)，同样整体压暗。
- 结论：**Toon 明显优于 Standard**（肤色通透、藏青与白饰对比清楚），建议发布默认保持 Toon（现状即默认，无需改动）。Standard 发灰原因属引擎平滑光照分支，不是资产问题。
- 描边：引擎 0.99.0 起 `ToonStyle` 已有 `outlinePixels`（0..16 显示像素）与内置 outline pass、`rimColor/shadowTint`（见 `include/wg3d/model.h`、`API_CONTRACT.md`、`PLATFORM.md` 0.99.0 条），但桌宠壳当前只识别 `WHALE3D_TOON` 开关（默认 Toon、bands=2/shadow 0.10/rim 0.20/outline 0/outlinePixels 0/faceLift 0.95），**未暴露 outlinePixels 的环境变量或 UI 入口**；要试描边需在壳源码里接 `setToonStyle`，属壳改动，本轮未动私有仓。

**未决.** ⑥ 拆成两问：① 发布默认风格 —— 数据与观感均指向 Toon，等用户确认；② 是否加描边（outlinePixels 1–2 px）—— 需壳改动，等用户点头后再动。v205 遗留清单其余项不变（③④⑤⑧⑭⑱㉒㉔㉕㉘㉙）。
"""
s = io.open(p, encoding="utf-8").read()
if "## 220. 诊断 v206" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
