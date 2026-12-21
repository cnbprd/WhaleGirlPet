# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

datas = [('assets/skins', 'assets/skins'), ('assets/expressions', 'assets/expressions'), ('assets/actions', 'assets/actions'), ('assets/loli', 'assets/loli'), ('assets/ui', 'assets/ui'), ('assets/2d_bridge', 'assets/2d_bridge'), ('data/shop', 'data/shop'), ('data/ownership', 'data/ownership')]
binaries = []
# v3.0.17 瘦身：v3.0.1 已删原生 Splash（Tk），这里去掉 tkinter —— 它会把整个
#   tcl90/tk90 数据目录拖进包（未压缩约 15MB）。app 下全项目 0 次 import tkinter。
hiddenimports = ['PySide6.QtMultimedia', 'edge_tts', 'skills', 'secscan', 'secscan_workers', 'local_llm', 'voice_cmd', 'tasks', 'hwinfo', 'sysvol', 'pycaw', 'comtypes', 'gpu_guard', 'psutil', 'ambient', 'awareness', 'voice_profile', 'theme',
                 # v3.0.21：这三个都在函数里局部 import（面板点击 / 托盘开关才用），
                 # 显式列进来，避免打包时被静态分析漏掉
                 'quarantine', 'realtime', 'perf',
                 'asyncio', 'unicodedata',
                 # v3.4 ASR：faster-whisper 在 asr_whisper 里是函数内 import，
                 # 不显式列出来会被打包漏掉，运行期回退 SAPI。
                 'asr_whisper', 'asr_service', 'numpy', 'sounddevice',
                 'faster_whisper', 'ctranslate2', 'tokenizers', 'opencc',
                 'onnxruntime', 'av']
tmp_ret = collect_all('edge_tts')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('aiohttp')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
# v3.0.17：tabulate 在 app 下 0 次被 import（实测），collect_all 纯属把它的
#   测试与 metadata 也塞进包，删掉。
tmp_ret = collect_all('certifi')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]

# v3.4 ASR：faster-whisper 的 Silero VAD 资源、ctranslate2 的 DLL 和
# tokenizers 的 pyd 都不在静态 import 图里，必须整包收进来。
for _pkg in ('faster_whisper', 'ctranslate2', 'tokenizers'):
    tmp_ret = collect_all(_pkg)
    datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]

# v3.0.17：venv 里装了但代码 0 次使用的重型库，显式排除。
# v3.4：numpy 已由 faster-whisper / ASR 使用，不能再排除。
EXCLUDES = ['tkinter', 'pandas', 'scipy', 'matplotlib', 'PIL',
            'pytest', '_pytest', 'IPython', 'notebook']


a = Analysis(
    ['app/main.py'],
    pathex=['app'],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=EXCLUDES,
    noarchive=False,
    optimize=2,          # v3.0.17：去掉 docstring（全项目 0 处用 __doc__）
)
pyz = PYZ(a.pure)

# v3.0.1：去掉 PyInstaller 原生启动图。
# 原生 Splash 是 Tk 窗口，只能显示一张不透明方块图，做不出「纯人物透明背景」；
# 用户要求启动画面 = 大肥鱼本人在动、没有任何背景板，所以冷启动那几个窗口空白
# 交给 app/splash.py 的透明浮层来表现（它一出来就是透明的人物动画）。
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,      # v3.0.18：onedir —— 二进制与数据不再塞进 exe
    name='WhaleGirlPet',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['assets/ui/pet.ico'],
)

# v3.0.18：onefile → onedir。
#   实测 onefile 每次冷启动都要把 64MB 解到 %TEMP%\ (2.1s)，还要多留一个引导进程；
#   onedir 直接就地加载，这段开销为零，常驻内存也少一个进程。
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='WhaleGirlPet',
)
