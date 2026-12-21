# v227 发布候选 QA 复核（v218 资产 + 3.4.3-maid-v218-dev dev 安装包）：
# 逐项核对资产哈希、VRM lint 不变量、zip 内容与 canonical cook 一致性、安装包 SHA256 侧车、manifest 条数、guard。
import hashlib, json, os, subprocess, sys, zipfile
ROOT = r"F:\WhaleGirlPet"
RB = ROOT + r"\build\route_b"
OUT = RB + r"\v227_release_qa_report.txt"
L = []
def P(s=""):
    print(s); L.append(s)
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""): h.update(c)
    return h.hexdigest()
ok = True
def chk(name, cond, detail):
    global ok
    if not cond: ok = False
    P(f"[{'PASS' if cond else 'FAIL'}] {name}: {detail}")
P("== v227 发布候选 QA 复核（2026-12-19；v218 + 3.4.3-maid-v218-dev）==")
# 1 v218 asset files
mdir = ROOT + r"\3d\assets\models"
v218 = sorted(f for f in os.listdir(mdir) if f.startswith("whale_girl_b1_maid_v218_relaxedhands."))
chk("v218 资产文件数", len(v218) == 27, f"{len(v218)} 个（vrm + wgm + tex0..24.msz）")
vrm = mdir + r"\whale_girl_b1_maid_v218_relaxedhands.vrm"
wgm = mdir + r"\whale_girl_b1_maid_v218_relaxedhands.wgm"
vrm_h = sha_file(vrm); wgm_h = sha_file(wgm)
chk("VRM SHA256", vrm_h == "2f3fe070fab3565fcdb1bc02634e3047694f306722dd803a108176b458e9d394" and os.path.getsize(vrm) == 12814212, f"{vrm_h} ({os.path.getsize(vrm)} B)")
chk("WGM SHA256", wgm_h == "7ec74a39d68a6b02f6bb13db4f63061e8bd33dc95d67934a9c8594dfad38beef" and os.path.getsize(wgm) == 3763915, f"{wgm_h} ({os.path.getsize(wgm)} B)")
# 2 lint
r = subprocess.run([sys.executable, ROOT + r"\3d\tools\vrm_lint.py", vrm], capture_output=True, text=True, cwd=ROOT)
lint = (r.stdout + r.stderr).strip().splitlines()
last = lint[-1] if lint else ""
chk("VRM lint 不变量", r.returncode == 0 and "meshes=15 prims=31 tris=119661 joints=188 morphs=95 | OK" in last, last.strip())
# 3 manifest
man = json.load(open(ROOT + r"\3d\assets_manifest.json", encoding="utf-8"))
entries = man if isinstance(man, list) else man.get("files", man.get("entries", []))
nman = len(entries) if hasattr(entries, "__len__") else -1
if isinstance(entries, dict): nman = len(entries)
chk("manifest 条数", nman == 3680, f"{nman} 条（与 guard 3680 条一致）")
# 4 zip
zp = ROOT + r"\dist\3d\whale3d-maid-v218-dev.zip"
z = zipfile.ZipFile(zp); names = z.namelist()
model_names = [n for n in names if n.startswith("assets/models/")]
tex_names = [n for n in model_names if n.endswith(".msz")]
zwgm = z.read("assets/models/whale_girl.wgm")
chk("zip 条目数", len(names) == 32, f"{len(names)} 个文件")
chk("zip 模型文件", len(model_names) == 26 and len(tex_names) == 25, f"wgm 1 + msz 25 = {len(model_names)}")
chk("zip 内 WGM = canonical cook", sha_bytes(zwgm) == "0ef77d6a94819b37616c898c04433c5e0d5c8fbb55c33204804ae773d4e52975" and len(zwgm) == 3763265, f"{sha_bytes(zwgm)} ({len(zwgm)} B)")
zx = z.read("whale3d.exe")
chk("zip 内 whale3d.exe = win-shell-0130/0131", sha_bytes(zx) == "2e32c29f9ca8cf3fc710dfccc57ab28817bf3c17341530ee2bd86818cc5e219f", f"{sha_bytes(zx)} ({len(zx)} B)")
# 5 installer exe + sha256 sidecar
exe = ROOT + r"\dist\3d\WhaleGirlPet-Setup-3.4.3-maid-v218-dev.exe"
side = open(exe + ".sha256", encoding="utf-8").read().strip()
eh = sha_file(exe)
chk("安装包大小", os.path.getsize(exe) == 12093148, f"{os.path.getsize(exe)} B")
chk("安装包 SHA256 侧车一致", eh == "fce117b38ddf690a9d7f386f348d2cf4bdae3352536994d13dac59ea1ebe8439" and side.startswith(eh), f"{eh}；侧车: {side}")
# 6 guard
rg = subprocess.run([sys.executable, ROOT + r"\3d\tools\asset_guard.py"], capture_output=True, text=True, cwd=ROOT)
gl = (rg.stdout + rg.stderr).strip().splitlines()
chk("asset_guard", rg.returncode == 0 and any("OK" in x for x in gl[-3:]), " | ".join(x.strip() for x in gl[-2:]))
P(f"== 结论：{'全部 PASS' if ok else '存在 FAIL，不可作为发布候选'} ==")
open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
print("wrote", OUT)
sys.exit(0 if ok else 1)