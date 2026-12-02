# Q 版副形态验收（2026-12-03）

状态：第一版可玩 Q 版通过双形态视觉验收。成年形态仍是主形态；Q 版是第二节点，不替换、不降级。

## 结论

- 同一 `whale3d_dual.exe` 能同时加载成年与 Q 版两副身体，`Scene: 2 nodes`。
- `form=chibi` / `form=adult` 双向切换成功，Python `set_form` 返回 true。
- 成年→Q 版全图平均差 `5.276`；切回成年残差 `0.160`。
- 候选 `outline` pass 已随验收开启，人物保持彩色；成年单帧开/关描边的差异只落在轮廓边缘（1,475 个像素有变化，包围盒 106×371）。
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

表情候选单独输出，不覆盖基础 Q 资产：

```powershell
$env:CHIBI_OUT = "F:\WhaleGirlPet\build\qform\expr"
$env:CHIBI_EXPR = "1"   # 不加这个就是 0 morph 的基础 Q
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" `
  --background --factory-startup --python 3d\tools\build_chibi.py

$env:CHIBI_GLB = "$env:CHIBI_OUT\whale_girl_chibi.glb"
$env:CHIBI_VRM = "$env:CHIBI_OUT\whale_girl_chibi.vrm"
python 3d\tools\wrap_chibi_vrm.py

& 3d\engine\build\whale3d-cook.exe `
  "$env:CHIBI_VRM" "$env:CHIBI_OUT\whale_girl_chibi.wgm"

python 3d\tools\check_chibi_expr.py `
  "$env:CHIBI_OUT\whale_girl_chibi.glb" `
  --json-out docs\qform-accept\chibi_expr_check.json
```

宿主启动已经接上：`app/pet3d_host.py` 会在 `WHALE3D_FORM2`、exe 旁 `assets/models/whale_girl_chibi.wgm`、`build/qform/whale_girl_chibi.wgm`、`3d/assets/models/whale_girl_chibi.wgm` 中查找 Q 体；找到就带 `--form2` 参数，找不到就只拉成年单体。实测宿主拉起后 `status.form2` 指向 Q 体，日志出现 `Form: second body ready`、`Scene: 2 nodes`。

## 产物

- `chibi_form_accept.json`：布尔项、差值、资产字节与 SHA256、triangles / joints。
- `chibi_form_adult.png`：成年基线。
- `chibi_form_chibi.png`：Q 版捕获。
- `chibi_form_adult_back.png`：切回成年后的捕获。
- `qform_compare.png`：两形态并排对照。
- `outline_regression_compare.png`：旧静态候选黑壳 / 动态候选彩色的同条件回归对照。
- `qform_reference_board.png`：造型参考板，不作为资产贴图。
- `q_expr_compare.png`：Q 版 neutral / blink / happy / sad 四格对照，1740×698。
- `q_expr_outline_compare.png`：Q 版 happy 无描边 / happy 描边 / sad 描边 / blink 描边四格，1740×742；描边前后 silhouette 像素 +1.0%，平均亮度 -3.5%，蓝色主导像素保留 97.5%。
- `q_natural_blink.png`：Q 版自然眨眼四帧（open/entering/closed/exiting）。
- `chibi_expr_check.json`：GLB 层 11 个 target 的位移上限校验；当前 ok=true，最大位移 0.07568。对基础 0-morph Q 运行会报 15 个 primitive 各 0 targets 并 exit 1，这是预期的拒绝。
- `docs/dual-install-accept/installed_qexpr_compare.png`：隔离安装版 neutral / happy / sad 三格，1308×698。
- `chibi_form.log` / `chibi_form.err.log`：切换与渲染日志。

## 描边 pass

`build/perf/assets/passes.json` 的 inverted-hull 描边现在随验收开启，JSON 写 `capture_mode=outline-on (candidate passes.json)`。

旧候选 `whale3d_dual.exe` 是**静态链接引擎**的 1,411,072 B 构建，内嵌的旧引擎在 outline 开启时把整个人物铺成黑壳。当前 `3d/build.ps1` 产出的候选是动态链接 `wg3d.dll` 的 1,308,160 B 构建；同一份 `passes.json`、同一份 WGM、同一个 `wg3d.dll` 下，成年和 Q 版都保持彩色，描边只在边缘。根因是旧候选内嵌的静态旧引擎，不是 Q 版 `COLOR_0`、材质或顶点色，也不是 `wg3d.dll`。

重建候选：

```powershell
pwsh 3d/build.ps1 -OutFile build/perf/whale3d_dual.exe
```

验收脚本不再临时移走 `passes.json`。

## 已知限制

1. 基础 Q 版仍是 0 morph targets，脸部静态；表情候选 `build/qform/expr/whale_girl_chibi.wgm` 已带 11 个 ARKit 键、cook 成 165 morph targets（15 primitives × 11），但还没进生产。
2. Q 版头发仍是程序化低模，偏圆盖；白色头饰在引擎里更像小皇冠/蕾丝条，还没达到参考图的软女仆头饰。
3. 还没有侧面、背面、多角度对照；目前只验了正面。
4. Q 体已进 `3.3.0-dual-dev` 隔离测试安装器；仍没进生产包，也没进 `content.json` 的哈希层。
5. 切换仍是硬切，没有淡入/变身动画。
6. Q 版表情已进 `3.3.0-dual-expr-dev` 隔离测试安装器，blink/happy/sad 已实机抓帧；详见 `docs/dual-install-accept/README.md`。表情包本身没有 `passes.json`，Q 表情日常验收是 outline-off；另用测试 payload 临时放 `passes.json` 抓过 happy/blink outline-on 帧，描边与表情可共存，但还没有重打带描边的安装包。
7. 生产 `3d/whale3d.exe` 仍是静态链接旧引擎，`3d/assets` 也没有 `passes.json`，所以当前安装版不画描边。要在安装版启用 outline，必须把生产 exe 换成动态链接构建并随包带 `wg3d.dll`，同时改 payload 校验和安装器；本轮没有动生产。
