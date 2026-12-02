# Q 版副形态验收（2026-12-03）

状态：第一版可玩 Q 版通过双形态视觉验收。成年形态仍是主形态；Q 版是第二节点，不替换、不降级。

## 结论

- 同一 `whale3d_dual.exe` 能同时加载成年与 Q 版两副身体，`Scene: 2 nodes`。
- `form=chibi` / `form=adult` 双向切换成功，Python `set_form` 返回 true。
- 成年→Q 版全图平均差 `5.955`；切回成年残差 `0.238`。
- 五个识别点都在：深蓝发、鳍耳、鲸尾、白围裙、鲸鱼刺绣。
- Q 版 28 joints，低于 30 的上限；成年 65 joints / 114 morphs 未被改动。

## 资产

| 文件 | 字节 | SHA256 |
| --- | ---: | --- |
| `build/qform/whale_girl_chibi.glb` | 2,318,976 | `2C91608C793D7C7F4D23252426297C28F11331909596761911B6C10E088141BB` |
| `build/qform/whale_girl_chibi.vrm` | 2,320,284 | `785CF786C839DD18F8CF035C3841FF986CF43A0814E30E6F9E30333D7A1F4B8C` |
| `build/qform/whale_girl_chibi.wgm` | 1,423,023 | `B8BDDCC06536A9E46ABE1BFA6A171AA14993D5D8566D1F5C70A56D790AE9B568` |

cook 统计：17,844 triangles、28 joints、0 morph targets、15 primitives、3 条 spring chain（tail / hair.L / hair.R）。

## 复现

```powershell
cd F:\WhaleGirlPet

# 1. Blender 生成 GLB 和预览
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" `
  --background --factory-startup --python 3d\tools\build_chibi.py

# 2. 补 VRM humanoid / spring
.venv\Scripts\python.exe 3d\tools\wrap_chibi_vrm.py

# 3. 私有引擎 cook
& 3d\engine\build\whale3d-cook.exe `
  F:\WhaleGirlPet\build\qform\whale_girl_chibi.vrm `
  F:\WhaleGirlPet\build\qform\whale_girl_chibi.wgm

# 4. 给双形态候选一份资产副本
Copy-Item build\qform\whale_girl_chibi.wgm `
  build\perf\assets\models\whale_girl_chibi.wgm -Force

# 5. 可见验收
.venv\Scripts\python.exe 3d\tools\chibi_form_accept.py
```

验收参数：端口 `47835`、`form2-scale=1.30`、`form2-y=-0.02`。模型路径必须用位置参数或绝对 `--form2=`；`--model=` 在这个构建里不会被解析。

宿主启动已经接上：`app/pet3d_host.py` 会在 `WHALE3D_FORM2`、exe 旁 `assets/models/whale_girl_chibi.wgm`、`build/qform/whale_girl_chibi.wgm`、`3d/assets/models/whale_girl_chibi.wgm` 中查找 Q 体；找到就带 `--form2` 参数，找不到就只拉成年单体。实测宿主拉起后 `status.form2` 指向 Q 体，日志出现 `Form: second body ready`、`Scene: 2 nodes`。

## 产物

- `chibi_form_accept.json`：布尔项、差值、资产字节与 SHA256、triangles / joints。
- `chibi_form_adult.png`：成年基线。
- `chibi_form_chibi.png`：Q 版捕获。
- `chibi_form_adult_back.png`：切回成年后的捕获。
- `qform_compare.png`：两形态并排对照。
- `qform_reference_board.png`：造型参考板，不作为资产贴图。
- `chibi_form.log` / `chibi_form.err.log`：切换与渲染日志。

## 捕获注意

候选 `build/perf/assets/passes.json` 的 inverted-hull 描边在这个构建里会把整个人物盖成近黑剪影。验收脚本启动前把它改名为 `passes.json.qform-bak`，退出时恢复，并在 JSON 里写 `capture_mode=no-outline`。

这是候选描边 pass 的问题，不是 Q 版 `COLOR_0`、材质或顶点色的问题：禁用 outline 后，成年和 Q 版都能正常彩色；生产 `3d/assets` 没有这个候选 pass。描边根因还没修，不能随 v3.3 生产提升。

## 已知限制

1. Q 版 0 morph targets，脸部静态；成年有 114 morphs，两边不共用表情。
2. Q 版头发仍是程序化低模，偏圆盖；白色头饰在引擎里更像小皇冠/蕾丝条，还没达到参考图的软女仆头饰。
3. 还没有侧面、背面、多角度对照；目前只验了正面。
4. 现有“萝莉形态”会发 `form=chibi`，宿主也已经能带 Q 体；但 Q 体还没进安装包和 `content.json`，安装版默认仍是单体。
5. 切换仍是硬切，没有淡入/变身动画。
6. Q 版 WGM 还没进 `content.json`、安装器和生产包。
