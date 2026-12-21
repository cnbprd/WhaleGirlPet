# 桌宠 30 fps 帧节流修复 — 2026-12-07

## 结论

`3d/main.cpp` 的帧循环把 `now` 取在 `SDL_GL_SwapWindow()` 之后，再用这个 `now` 计算 `elapsed`，导致 33 ms 睡眠叠加在已经包含交换等待的帧之后。桌宠因此长期停在 20–23 fps；把计时锚点移到循环开头后，同一资产实测回到 30 fps。

这是应用层帧循环修复，不改 `WhaleGirl3DEngine`，也不改渲染公共接口。

## 根因

修复前的循环形状：

```cpp
SDL_GL_SwapWindow(win);          // 通常阻塞到下一个 vsync，约 16.7 ms
...
Uint64 now = SDL_GetTicks();     // 交换之后才取
...
Uint64 target = 33;
Uint64 elapsed = SDL_GetTicks() - now;  // 只测到日志/inspect 的不到 1 ms
if (elapsed < target) SDL_Delay(target - elapsed);
```

每帧实际时间约为：

\[
16.7\text{ ms 交换} + 33\text{ ms 睡眠} \approx 50\text{ ms} \approx 20\text{ fps}
\]

## 修复

在循环开头取 `frameStart`，末尾用 `frameStart` 计算 `elapsed`：

```cpp
while (running && !ui.quitRequested()) {
    const Uint64 frameStart = SDL_GetTicks();
    ...
    Uint64 target = 33;
    Uint64 elapsed = SDL_GetTicks() - frameStart;
    if (elapsed < target) {
        SDL_Delay(static_cast<Uint32>(target - elapsed));
    }
}
```

交换等待被计入 33 ms 预算，不再额外叠加一整段睡眠。

## 实测

同一环境、同一资产 `whale_girl_maid_blackgreen.wgm`，前台窗口：

| 版本 | 15 秒稳态 | 说明 |
|---|---:|---|
| 修复前 `whale3d.exe` | 22.4–22.9 fps | `frame_last` 7.7–15.2 ms |
| 修复后 | 29.8–30.6 fps | 多数秒 30.0 |
| 修复后 30 秒 | 平均 30.03 fps | min 29.8 / max 30.5 |
| 生产进程 30 秒 | 平均 30.04 fps | PID 9584，min 29.9 / max 30.4 |

> 早期 PresentMon 修复前样本为 20.46 fps，使用 75,556 三角形的 christmas hair 资产；本次 A/B 使用 76,662 三角形的 maid blackgreen。两组资产不同，绝对值不互相换算；修复后 PresentMon 样本对应生产 exe。

### PresentMon 显示层

修复后生产进程 30 秒，896 行：

| 指标 | 结果 |
|---|---:|
| `MsBetweenPresents` p50 / p99 | 33.588 / 57.726 ms |
| 平均 present 帧率 | 29.96 fps |
| `MsBetweenDisplayChange` p50 / p99 | 33.354 / 58.433 ms |
| 平均显示帧率 | 29.83 fps |
| `MsUntilDisplayed` p50 | 16.707 ms |
| `MsGPUBusy` p99 | 1.524 ms |
| 显示间隔 >50 ms | 33 / 892 = 3.7% |
| `PresentMode` | `Composed: Copy with GPU GDI` |

修复前 20.46 fps 样本的 display p50 47.724 ms、p99 114.547 ms；修复后主曲线已从“每帧约 50 ms”降到“多数 33 ms，少量 50 ms”。3.7% 的 50 ms 晚帧仍在，属于后续可继续观察的残余，不影响“20 → 30 fps”的主结论。

## 边界

- 只改 `WhaleGirlPet` 的 `3d/main.cpp`，不改 `WhaleGirl3DEngine`。
- 本机生产 `install-test-v34-hair\whale3d.exe` 已替换并保留备份；仓库分支为 `fix/pet-frame-pacing-30fps`。
- 追加的 `absolute deadline + SDL_DelayPrecise` 实验 app log 约 30.0–30.8 fps，但 PresentMon 未取得有效 CSV，未采纳；生产保留已验证的锚点版。
- 该修复不改变模型、材质、SpringBone、协议或命中逻辑。
