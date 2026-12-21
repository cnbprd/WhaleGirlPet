# 表演层 v0（候选）— 2026-12-03

## 结论

表演层 v0 已在**候选 exe**上跑通，生产 `3d/whale3d.exe` 未替换：

- Python 情绪桥现在会在每条情绪包里附带可选的 `performance` 对象。
- C++ 协议解析、`Model` 目标值、呼吸/摇摆、头颈倾斜、SpringBone 刚度/阻尼乘数都已接上。
- 旧客户端不发 `performance` 时，默认值精确复现原来的固定 3.2 s 呼吸 / 6.4 s 摇摆。
- 24 h 浸泡 `soak_24h_v15b_prod`（PID 35604）未受影响，候选验收使用独立端口 47833 和 `WHALE3D_MULTI_INSTANCE=1`。

这不是“再切一张卡”，而是把身体从**离散表情**推进到**连续状态**：同一个情绪可以同时改变呼吸节奏、身体摆动、头颈姿态和弹簧手感。

## 协议

```json
{
  "emotion": "curious",
  "intensity": 0.85,
  "source": "llm",
  "performance": {
    "breath_rate": 1.10,
    "breath_depth": 0.85,
    "sway_amp": 0.70,
    "head_tilt": 0.85,
    "spring_stiffness": 1.12,
    "spring_drag": 1.02
  }
}
```

`performance` 整体可省略；对象内字段也可省略。缺省值：

| 字段 | 范围 | 缺省 | 作用 |
|---|---:|---:|---|
| `breath_rate` | 0.25–2.5 | 1.0 | 呼吸周期乘数（基线 3.2 s） |
| `breath_depth` | 0–2.0 | 1.0 | spine/chest/head 俯仰幅度乘数 |
| `sway_amp` | 0–2.0 | 1.0 | 6.4 s 左右摇摆幅度乘数 |
| `head_tilt` | -1–1 | 0.0 | 头颈侧倾；±1 约 ±17°，neck 35% / head 65% |
| `spring_stiffness` | 0.5–1.6 | 1.0 | VRM SpringBone 刚度乘数 |
| `spring_drag` | 0.5–1.6 | 1.0 | VRM SpringBone 阻尼乘数 |

C++ 侧再次 clamp；所有目标值走 `180 ms` attack / `420 ms` release 包络，和 gaze/lean 一致。`head_tilt` 原先取 0.12 rad 时在 420×620 窗口里几乎不可见，v0 改为 0.30 rad；这是视觉验收后调大的，不是拍脑袋值。带 `performance` 的整包实测 327–336 B（7 种情绪），仍低于解析器 512 B 上限；旧引擎会忽略未知对象。

## 情绪映射

`app/emotion_bridge.py` 的 `PERFORMANCE_FOR_EMOTION`：

| 情绪 | breath_rate | breath_depth | sway_amp | head_tilt | spring k / d |
|---|---:|---:|---:|---:|---:|
| neutral | 1.00 | 1.00 | 1.00 | 0.00 | 1.00 / 1.00 |
| happy | 1.15 | 1.10 | 1.30 | 0.00 | 0.92 / 0.96 |
| curious | 1.10 | 0.85 | 0.70 | 0.85 | 1.12 / 1.02 |
| sad | 0.72 | 1.25 | 0.55 | -0.55 | 0.88 / 1.10 |
| angry | 1.25 | 1.15 | 1.05 | -0.35 | 1.10 / 0.95 |
| tired | 0.65 | 1.15 | 0.45 | -0.35 | 0.82 / 1.15 |
| shy | 1.05 | 0.85 | 0.75 | 0.65 | 1.05 / 1.05 |

`intensity` 会把偏离中立值的幅度按 `0.55 + 0.45 * intensity` 缩放；`intensity <= 0.01` 直接返回中立预设。`speaking` 时呼吸频率和深度各乘 0.95，避免说话时躯干过演。

## 实测

候选：`F:\WhaleGirlPet\build\perf\whale3d_perf.exe`，1,408,512 B，SHA256 `586619A29F082BD70AE2291973E9B6D79BD3D7D87B1D7A31B3C6444B78F3624D`。

Headless 60 帧：

- `fps=42.06`，`p50=5.06 ms`，`p95=22.02 ms`，`p99=28.61 ms`
- `work=8.02 ms`，`rss=85.8 MB`，`gl_error=0x0`
- 420×620，`center_alpha=255`
- 摘要：`build/perf/headless_perf.json`

头颈倾斜（冻结 idle，强制 open face，只改 `head_tilt`）：

- 头部区域 `neutral -> head_tilt=1.0`：`1.093`
- `head_tilt=1.0 -> release`：`1.103`
- `neutral -> release` 残差：`0.293`（约 27%，含姿态回正余量/抗锯齿差异）
- 对比图：`docs/performance-accept/performance_tilt_compare.png`

呼吸/摇摆运动能量（非冻结 idle，躯干裁剪，14 帧 × 60 ms）：

- `breath_rate=2.0/depth=1.6/sway=1.6`：`0.0821`
- `breath_rate=0.5/depth=0.5/sway=0.4`：`0.0084`
- 比值：`9.732`

这是一项**粗粒度运动能量**检查，不是物理标定；能证明参数确实改变了身体运动量，不能证明“好看”。

回归：

- `tools/test_emotion_bridge.py`：16/16 OK（含 2 条双形态 form）
- `tools/test_protocol_fuzz.py`：19 个畸形包 + 1 个带 performance 的合法包，`ok=True`
- `3d/tools/performance_accept.py`：两阶段可见验收，`performance_accept.json`
- 候选运行目录：`build/perf/`（含 v15b WGM/VRM、2d_bridge、shaders、content.json）

## 没有证明的部分

- **SpringBone 调参只有代码路径和协议证据，没有独立视觉量化**。4 条链的刚度/阻尼乘数确实进了 `applySpringBonesSelf()`，但这次没有做“拖窗后衰减曲线”的对照。
- **headless 不注入 performance**。60 帧烟测只证明候选能加载 v15b、不崩、无 GL 错误；表演参数是可见路径验的。
- **没有跑长稳**。候选只跑了十几秒的可见验收；生产 24 h 浸泡仍是旧引擎。
- **头颈倾斜是骨骼局部 Z 轴 roll**。在 v15b 骨架上视觉可读；如果换骨架，轴向需要重验。
- **没有替换生产**。`3d/whale3d.exe` 仍是 1,397,760 B、2026-11-30 15:14:12 的旧引擎；`installer/whale3d.iss`、`app/pet3d_host.py` 未改。

## 改了哪些文件

- `3d/emotion_bus.h` / `3d/emotion_bus.cpp`：`Frame::Performance` + `readPerformance()`
- `3d/engine/src/model.h` / `model_impl.h` / `model.cpp`：`applyPerformance()`、`updatePerformance()`、呼吸/摇摆/头倾/弹簧乘数
- `3d/engine/src/loader_gltf.cpp`：`WHALE3D_PERF_TRACE` 初始化

> `3d/engine` 是 Git 子模块，以上四个引擎文件在子模块内未提交；根仓库只会显示 `m 3d/engine`。
- `3d/main.cpp`：每帧把 `emotion.performance` 送进 `Model`，日志增加 `perf=...`
- `app/emotion_bridge.py`：`PERFORMANCE_FOR_EMOTION`、`performance_for()`、`payload_for()` 附带 `performance`
- `tools/test_emotion_bridge.py`：4 条 performance 单测
- `tools/test_protocol_fuzz.py` / `3d/tools/emotion_bus_probe.cpp`：3 条 performance 畸形包 + 合法包断言
- `3d/tools/performance_accept.py`：候选可见验收
- `docs/performance-accept/`：截图、日志、JSON

## 下一步

1. 等 v15b 24 h 浸泡收口后，再决定是否把候选引擎替换进生产 `3d/whale3d.exe`。
2. 生产替换前补一次“拖窗弹簧衰减”对照，确认 `spring_stiffness/drag` 不只是代码里生效。
3. 产品整合仍是 P0：3D 安装包目前只装 `whale3d.exe` + 资产，不含 Python ASR/LLM/TTS。表演层再真，用户双击安装包仍只得到一个“没有大脑的身体”。
4. 表演层 v1 再考虑：per-chain 弹簧、呼吸相位随机化、眨眼/视线与呼吸耦合、动作片段（wave/type）不再只换脸。
