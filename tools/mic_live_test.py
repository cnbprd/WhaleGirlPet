r"""可见倒计时的现场麦克风测试，避免“工具已经开始录音、人还没开口”。

用法::

    $py tools\mic_live_test.py --device 31 --seconds 8

窗口会置顶显示 3 秒倒计时，然后录音；录完自动跑 small 识别并把文字/原因
显示在同一窗口。适合确认“麦克风到底有没有接到人声”。
"""
from __future__ import annotations

import argparse
import sys
import threading
from pathlib import Path

import tkinter as tk

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, r"F:\WhaleGirlPet\app")

import mic_probe  # noqa: E402
import asr_whisper  # noqa: E402


class App:
    def __init__(self, root: tk.Tk, device: int | None, seconds: float,
                 auto_close: float = 0.0):
        self.root = root
        self.device = device
        self.seconds = seconds
        self.auto_close = auto_close
        self.busy = False

        root.title("大肥鱼 · 麦克风现场测试")
        root.geometry("520x260+120+120")
        root.attributes("-topmost", True)
        root.configure(bg="#101820")

        self.title = tk.Label(root, text="麦克风现场测试", font=("Microsoft YaHei", 16, "bold"),
                              fg="#f2c14e", bg="#101820")
        self.title.pack(pady=(18, 6))

        self.hint = tk.Label(root, text="请说：大肥鱼，你觉得今天天气怎么样？",
                             font=("Microsoft YaHei", 11), fg="#e8eef3", bg="#101820")
        self.hint.pack()

        self.status = tk.Label(root, text="", font=("Microsoft YaHei", 12),
                               fg="#8fd3ff", bg="#101820", wraplength=470, justify="center")
        self.status.pack(pady=14, fill="x")

        bar = tk.Frame(root, bg="#101820")
        bar.pack()
        self.retry = tk.Button(bar, text="重测", command=self.start_countdown,
                               font=("Microsoft YaHei", 10), width=8)
        self.retry.pack(side="left", padx=8)
        tk.Button(bar, text="关闭", command=root.destroy,
                  font=("Microsoft YaHei", 10), width=8).pack(side="left", padx=8)

        self.start_countdown()

    def start_countdown(self):
        if self.busy:
            return
        self.busy = True
        self.retry.config(state="disabled")
        self._tick(3)

    def _tick(self, n: int):
        if n > 0:
            self.status.config(text=f"准备… {n}", fg="#f2c14e")
            self.root.after(1000, lambda: self._tick(n - 1))
        else:
            self.status.config(text=f"录音中（{self.seconds:.0f} 秒），请现在说话…", fg="#ff6b6b")
            threading.Thread(target=self._record, daemon=True).start()

    def _record(self):
        try:
            x, rate = mic_probe._record(self.device, self.seconds)
            st = mic_probe._stats(x, rate)
            path = mic_probe._save(x, rate, Path(r"F:\WhaleGirlPet\build\mic_live_test.wav"))
            result = asr_whisper.transcribe_wav(str(path))
            self.root.after(0, lambda: self._show(result, st))
        except Exception as e:  # noqa: BLE001
            self.root.after(0, lambda err=e: self._show_err(err))

    def _show(self, result: dict, st: dict):
        self.busy = False
        self.retry.config(state="normal")
        if result.get("ok"):
            text = result.get("text", "")
            self.status.config(text=f"识别：{text}", fg="#8affc1")
        else:
            self.status.config(
                text=(f"未识别：{result.get('reason')}\n"
                      f"rms={st['rms']:.5f}  hum={st['hum_pct']:.1f}%  "
                      f"speech={st['speech_pct']:.1f}%"),
                fg="#ff9f43")
        self.hint.config(text="可以点“重测”再说一次，或关闭窗口。")
        self._maybe_close()

    def _show_err(self, e: Exception):
        self.busy = False
        self.retry.config(state="normal")
        self.status.config(text=f"录音失败：{type(e).__name__}: {e}", fg="#ff6b6b")
        self._maybe_close()

    def _maybe_close(self):
        if self.auto_close > 0:
            self.root.after(int(self.auto_close * 1000), self.root.destroy)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--device", type=int, default=None)
    p.add_argument("--seconds", type=float, default=8.0)
    p.add_argument("--auto-close", type=float, default=0.0,
                   help="识别完成后 N 秒自动关窗；0 表示保持打开")
    args = p.parse_args()
    root = tk.Tk()
    App(root, args.device, args.seconds, args.auto_close)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
