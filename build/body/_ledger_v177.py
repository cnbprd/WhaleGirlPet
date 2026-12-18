import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 191. v177 collar — 鞋壳改统一角度栅格 + 鞋口降低（去踝侧两翼/后跟结，呈低口玛丽珍）（2026-12-18）

**起点（读 v176 vrm 实测）.** 鞋壳 mesh6 p5 前 1300v/2520tri：15 站 × 36 列（z −0.0915..0.1460 等距）+ 3 圆顶环 + 2 封口点（650v/侧）。旧生成（`_patch_v171_shoe2.py` build_side）在 section 顶部超过 rim 时把 36 列**重新均分到剩余弧**：实测 ring0 k0=270°(底)、ring1 k0 131.6°/k35 48.3°、ring2 136.3/43.2、ring3 137.8/41.3 … ring7 127.5/54.6，ring8 起整圈 linspace(270,630)（k0 又回底部）→ 列号在 ring0→ring1 与 ring7→ring8 跨 ~138° 错位，带状面被扭成踝侧「两翼」和后跟结/暗点；且 rim 0.086/0.094（当时为遮黑脚）使鞋口高达踝上，观感像短靴，与立绘 `ref_legs.png` 低口玛丽珍不符。

**本版改动（`build/body/_patch_v177_collar.py`，只改 mesh6 p5：重写前 1300v 的 POSITION/NORMAL，删 60 tri；顶点数/索引表（除删除外）/UV/关节/权重/横带+金扣（1300..1491）不动）.**
1. 全环共用绝对角度栅格 α_k = 270° + 10°·k（k0=底，k9=+x 侧，k18=顶，k27=−x 侧）；每站仍按脚截面（body 连通域 10..13，同 15 站、OFF 7mm、同 2 遍平滑）求 c 与 r(θ)。
2. 截断方式：若该站圆顶超 rim，沿 90° 向两侧找 y>rim 区间（含跨 0° 的情形，首版漏了从 θ=0 已超 rim 的站导致交点算成 −1.8° 把列拽到底部，已改为全圆扫描），求圆与 y=rim 的左右交点 φ_r/φ_l；栅格角落在间隙内的列**夹到较近端点**（重合→退化零面积四边形），其余列原位；不在间隙内的列不夹。顶部开口保持开放。
3. rim 降高：后跟（z<−0.045）0.094→**0.072**，其余（z<0.030）0.086→**0.066**（v176 白袜已下延到 y=0.041，不再需要用鞋口遮黑脚）。ring0 圆顶 0.0607<rim 不截断（后跟小圆与封口、ring8..14 整圈、3 圆顶环、鞋尖顶点均沿用原值，ring8..14 与旧版逐点差 ≤0.9mm 来自脚截面重算，未替换）。
4. 鞋喉：ring7 新列 k11..25 被夹(15 列)，band ring7→ring8 的 cells 11..25 是从 rim 扇到 ring8 上弧、会封住鞋喉的扇面 → 删掉（每侧 30 tri，共 60 tri），vamp 顶缘即 ring8 上弧，喉口露白袜；横带/金扣不动。
5. 规模：**116028 tri**（−60），15 mesh / 31 prim / 8 材质 / 188 joints / 570 morph / 36 springs。

**验收.** lint `meshes=15 prims=31 tris=116028 joints=188 morphs=95 | OK`；cook `116028 triangles, 188 joints, 570 morph targets`。抓帧同 v176 十六机位（`v177_four_views.png`、`v177_collar_sheet.png` 上排 v176/下排 v177（提亮 gamma0.55，列 zF|z35|zSide|zSideR|zBack|sh90）、`v177_legs_cmp.png`）。差分 vs v176：四视图 200/330/333/166 px（rows 533–573 脚踝带）、legs 1508、legSide 711、walk_35 329；zF 3106、z35 10640、zSide 13511、zSideR 10991、zBack 3894、sh0 3855、sh35 5150、sh90 12502、sh270 9672。观感：zSide/z35 低口玛丽珍——vamp 顶缘升到脚背、横带+金扣跨喉口、后跟低口、白袜从喉口入鞋；zBack 两翼消失（仅低口后跟与两小侧耳），后跟暗点不见。UDP 48094：happy / surprised / sad / neutral 全收（`v177_udp.log`）。性能（Win32_Processor.LoadPercentage 实测 37–100%）：idle 32.79 / 45.46 / 49.78 fps，walk 53.35 / 53.95 fps，p50 1.62–3.06ms，p95 4.54–8.30ms，p99 6.04–12.48ms，hitch 1，rss 173.7–194.9MB。

**尝试记录（未采用）.** ① 首版沿旧 rim(0.086/0.094) 仅统一栅格、保留 ring7→ring8 扇面 → 鞋喉被封死，呈「袜靴/短靴」观感（z35/zSide 整片藏青包到踝上），弃；② 首版 rim 降低但交点扫描只扫 0..180°，对 θ=0 已超 rim 的 ring2..5 算错交点把列拽向底部，已修。

**遗留.** ① 鞋底分层台阶（WELT_W=0，只靠 cell4/cell5 色带）；② 手部简化尖锥；③ 尾/裙动态穿模定量；④ 发布侧收尾（未签名安装包 SHA256 说明、B 类署名素材不入公开仓）；⑤ Toon 接壳定发布风格；⑥ 过渡列（夹到 rim 的 15~21 列/环）为零面积退化三角，仅冗余不影响渲染。

**入库.** 27 文件（vrm/wgm + tex0..24.msz），manifest 2843 → 2870，asset_guard 扫描 2868 文件 OK；vrm 32,330,432 B SHA256 `D8FBDCC41266856CB9723003625F2E36D7C06A3CB32F0B0062F6FC318FDBCEFD`，wgm 3,696,617 B SHA256 `6D4DA3DB828B74B5C440C74D2DD5232AD1AA85DB679240599B8220BA9AE63FC7`。
"""
s = io.open(p, encoding="utf-8").read()
if "## 191. v177" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
