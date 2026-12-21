import io
p = r"F:\WhaleGirlPet\docs\b1-v22-audit-20261216\README.md"
sec = r"""## 259. v246 双手 8 链手指 IK 探针 — v218 上 8/8 链全部接受，左右对称屈曲可视化（2026-12-20）

**目的.** `setClipBlend` / `setLookAt` / 两骨挥手 IK 已在当前壳有调用点（节 258），剩余产品侧缺口是 8 链手指 IK/手势接入。本轮先用公开仓可用工具链在 v218 资产上验证双手 8 链（L/R × Index/Middle/Ring/Little）IK 的可用性与幅度，不改私有仓、不改资产。

**方法.** 新增 `build/body/finger_8chain_probe.cpp`（复用 v217 左手 `finger_curl_gallery.cpp` 思路扩到双手）：加载 `whale_girl_b1_maid_v218_relaxedhands.wgm`，对每链 `J_Bip_{L|R}_{Index|Middle|Ring|Little}{1,2,3}` 调 `setTwoBoneIK(id, 1,2,3, target=骨1 + u·d·reach，weight=1.0)`，掌心方向 `u=(0,-0.62,+0.30)/norm`；测试 d=0.689 与 d=0.500 两档，每档 12 帧后量骨2/骨3位移与骨1-骨3长度并左右各抓 420×420 近景；随后 `clearTwoBoneIK` 归位 20 帧再测下一档。编译模板同既有探针（g++ + SDL3 + vendor wg3d）。

**实测（`build/route_b/v246_finger8_report.txt`，glerr=0）.**

| 档位 | 链接受 | 左/右骨2位移（Index/Middle/Ring/Little） | 左/右骨3位移 | 骨1-骨3长度（rest reach≈29.6–36.1 mm） |
|---|---|---|---|---|
| d=0.689 | **8/8** | L 7.9 / 8.7 / 8.3 / 7.1 mm；R 8.3 / 9.1 / 8.6 / 7.4 mm | L 14.1 / 15.5 / 14.7 / 12.7；R 13.5 / 14.9 / 14.1 / 12.2 | L 22.6 / 24.9 / 23.6 / 20.4；R 22.6 / 24.9 / 23.6 / 20.4 |
| d=0.500 | **8/8** | L 13.8 / 15.1 / 14.3 / 12.4；R 14.0 / 15.4 / 14.6 / 12.6 | L 18.4 / 20.2 / 19.2 / 16.5；R 18.1 / 19.9 / 18.8 / 16.3 | L 16.4 / 18.1 / 17.1 / 14.8；R 16.4 / 18.1 / 17.1 / 14.8 |

**目视（`build/route_b/v246_finger8_sheet.png`；3 行 rest / d069 / d050 × 2 列 L/R）.** rest 为 v218 放松微卷手势；d=0.689 时四指明显向内屈曲，左右手形一致；d=0.500 时屈曲更紧，指尖收向掌心，无破面/无异常拉扯（420×420 近景，glerr=0）。拇指仍只有静态凸起，未参与本 8 链（与“拇指 6 骨零权重”现状一致）。

**结论.** 资产侧 8 链手指 IK 在 v218 上完全可用且左右对称；引擎/壳层只需在私有仓壳接入手指 IK 调用（如摸头/挥手/点击等手势触发，按权重包络淡入淡出）即可让手指动起来，不需要改 v218 模型。本轮仍未改私有仓；探针与证据已入公开仓。下一节号 260。
"""
s = io.open(p, encoding="utf-8").read()
if "## 259. v246 双手 8 链手指 IK 探针" not in s:
    s = s.rstrip("\n") + "\n\n" + sec
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended, lines", s.count("\n")+1)
else:
    print("already present")
