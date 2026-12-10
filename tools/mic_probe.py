r"""现场麦克风诊断：列设备、测电平、看频段、跑一遍 ASR。

用法（项目根目录）::

    $py tools\mic_probe.py list
    $py tools\mic_probe.py meter --device 27 --seconds 5
    $py tools\mic_probe.py test  --device 27 --seconds 6
    $py tools\mic_probe.py pick

判读重点不是总 RMS，而是 ``speech%`` 与 ``hum%``：
- 只有 50 Hz 工频、``hum%`` 很高、``speech%`` 接近 0：麦克风没接到声音，
  或者只插了一个没有咪头的 USB 声卡。
- 正常说话时 ``speech%`` 会明显升高，``speech_rms`` 也会跟着动。
"""
from __future__ import annotations

import argparse
import json
import sys
import wave
from pathlib import Path

import numpy as np
import sounddevice as sd

SR = 16000
OUT_DIR = Path(r"F:\WhaleGirlPet\build")


def _api_name(dev: dict) -> str:
    try:
        return str(sd.query_hostapis(dev["hostapi"])["name"])
    except Exception:  # noqa: BLE001
        return "?"


def _inputs() -> list[tuple[int, dict]]:
    return [(i, d) for i, d in enumerate(sd.query_devices())
            if int(d["max_input_channels"]) > 0]


def _default_input() -> int | None:
    try:
        return int(sd.default.device[0])
    except Exception:  # noqa: BLE001
        return None


def cmd_list(_args) -> int:
    default = _default_input()
    print(f"默认输入: {default}")
    for i, d in _inputs():
        mark = "*" if i == default else " "
        print(f"{mark} #{i:02d} {d['name'][:42]:42s} "
              f"in={d['max_input_channels']} sr={int(d['default_samplerate'])} "
              f"[{_api_name(d)}]")
    return 0


def _record(device: int | None, seconds: float) -> tuple[np.ndarray, int]:
    """Record mono float32; try the device's native rate first."""
    candidates: list[int] = []
    if device is not None:
        try:
            native = int(round(float(sd.query_devices(device)["default_samplerate"])))
            candidates.append(native)
        except Exception:  # noqa: BLE001
            pass
    candidates += [48000, 44100, 32000, 16000]
    seen: set[int] = set()
    last = ""
    for rate in candidates:
        if rate in seen:
            continue
        seen.add(rate)
        try:
            rec = sd.rec(int(rate * seconds), samplerate=rate, channels=1,
                         dtype="float32", device=device)
            sd.wait()
            return (rec[:, 0] if rec.ndim > 1 else rec), rate
        except Exception as e:  # noqa: BLE001
            last = f"{type(e).__name__}: {e}"
    raise RuntimeError(last or "no supported sample rate")


def _band_power(x: np.ndarray, rate: int, lo: float, hi: float) -> float:
    if len(x) < 32:
        return 0.0
    x = x.astype(np.float64)
    x = x - float(np.mean(x))
    spec = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
    freqs = np.fft.rfftfreq(len(x), 1.0 / rate)
    return float(spec[(freqs >= lo) & (freqs <= hi)].sum())


def _stats(x: np.ndarray, rate: int) -> dict:
    x = x.astype(np.float32)
    rms = float(np.sqrt(np.mean(np.square(x, dtype=np.float64))))
    peak = float(np.max(np.abs(x))) if len(x) else 0.0
    total = _band_power(x, rate, 1.0, rate / 2.0)
    hum = _band_power(x, rate, 45.0, 55.0)
    speech = _band_power(x, rate, 300.0, 3400.0)
    hum_pct = 100.0 * hum / total if total > 0 else 0.0
    speech_pct = 100.0 * speech / total if total > 0 else 0.0
    speech_rms = rms * float(np.sqrt(max(0.0, speech / total))) if total > 0 else 0.0
    score = speech_pct * (1.0 - min(1.0, hum_pct / 100.0))
    return {"rms": rms, "peak": peak, "hum_pct": hum_pct,
            "speech_pct": speech_pct, "speech_rms": speech_rms,
            "score": score}


def _resample(x: np.ndarray, rate: int, target: int = SR) -> np.ndarray:
    if rate == target:
        return x.astype(np.float32)
    n = int(len(x) * target / rate)
    return np.interp(np.linspace(0, len(x) - 1, n),
                     np.arange(len(x)), x).astype(np.float32)


def _save(x: np.ndarray, rate: int, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    y = _resample(x, rate)
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((np.clip(y, -1.0, 1.0) * 32767).astype(np.int16).tobytes())
    return path


def _print_stats(label: str, st: dict) -> None:
    print(f"{label:16s} rms={st['rms']:.6f} peak={st['peak']:.4f} "
          f"hum={st['hum_pct']:5.1f}% speech={st['speech_pct']:5.1f}% "
          f"speech_rms={st['speech_rms']:.5f} score={st['score']:.1f}")


def cmd_meter(args) -> int:
    x, rate = _record(args.device, args.seconds)
    print(f"device={args.device if args.device is not None else 'default'} "
          f"rate={rate} seconds={len(x)/rate:.2f}")
    block = max(1, rate // 2)
    for i in range(0, len(x), block):
        seg = x[i:i + block]
        rms = float(np.sqrt(np.mean(np.square(seg, dtype=np.float64))))
        bar = "#" * min(50, int(rms * 300))
        print(f"{i/rate:5.1f}s rms={rms:.6f} {bar}")
    st = _stats(x, rate)
    _print_stats("SUMMARY", st)
    out = _save(x, rate, OUT_DIR / "mic_probe.wav")
    print(f"saved {out}")
    if args.asr:
        _asr(out)
    return 0


def _asr(path: Path) -> dict:
    sys.path.insert(0, r"F:\WhaleGirlPet\app")
    import asr_whisper
    result = asr_whisper.transcribe_wav(str(path))
    print(json.dumps(result, ensure_ascii=False))
    return result


def cmd_test(args) -> int:
    x, rate = _record(args.device, args.seconds)
    st = _stats(x, rate)
    _print_stats("RECORDED", st)
    out = _save(x, rate, OUT_DIR / "mic_probe.wav")
    print(f"saved {out}")
    _asr(out)
    return 0


def cmd_pick(args) -> int:
    rows: list[tuple[float, int, dict, dict]] = []
    for i, d in _inputs():
        try:
            x, rate = _record(i, args.seconds)
            st = _stats(x, rate)
            rows.append((st["score"], i, d, st))
            _print_stats(f"#{i:02d} {d['name'][:22]}", st)
        except Exception as e:  # noqa: BLE001
            print(f"#{i:02d} {d['name'][:22]:22s} FAIL {type(e).__name__}: {e}")
    if not rows:
        print("没有可用输入设备。")
        return 1
    rows.sort(reverse=True, key=lambda r: r[0])
    best_score, best_i, best_d, best_st = rows[0]
    print("\n排序：")
    for score, i, d, st in rows:
        print(f"  {score:6.1f}  #{i:02d} {d['name']} [{_api_name(d)}]")
    usable = (best_score >= 8.0 and best_st["speech_pct"] >= 15.0
              and best_st["hum_pct"] <= 70.0)
    print("\n建议：")
    if usable:
        print(f"  set WHALE_ASR_DEVICE_INDEX={best_i}")
        print(f"  # {best_d['name']} [{_api_name(best_d)}]")
    else:
        print("  没有检测到像人声的输入：最高分的通道仍以 50 Hz 工频/底噪为主。")
        print("  先检查麦克风是否真的插在 USB 声卡的 Mic 口、是否有硬件静音开关；")
        print("  不要用总 RMS 判断，恒定 0.03 左右通常就是电流哼声。")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="现场麦克风诊断")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("list", help="列出输入设备")
    sp.set_defaults(func=cmd_list)

    sp = sub.add_parser("meter", help="录音并打印电平/频段")
    sp.add_argument("--device", type=int, default=None)
    sp.add_argument("--seconds", type=float, default=5.0)
    sp.add_argument("--asr", action="store_true")
    sp.set_defaults(func=cmd_meter)

    sp = sub.add_parser("test", help="录音后直接跑 ASR")
    sp.add_argument("--device", type=int, default=None)
    sp.add_argument("--seconds", type=float, default=6.0)
    sp.set_defaults(func=cmd_test)

    sp = sub.add_parser("pick", help="逐个输入设备打分")
    sp.add_argument("--seconds", type=float, default=1.5)
    sp.set_defaults(func=cmd_pick)

    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
