# -*- coding: utf-8 -*-
"""按预生成的回复做一次“只播放+发 UDP”的演示，供录屏使用。"""
from __future__ import annotations

import argparse
import json
import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cognitive_loop as c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=r"F:\WhaleGirlPet\build\demo_reply.json")
    ap.add_argument("--delay", type=float, default=2.0)
    ap.add_argument("--port", type=int, default=47832)
    args = ap.parse_args()
    meta = json.load(open(args.json, encoding="utf-8"))
    pcm = c.decode_mp3(meta["mp3"], rate=24000)
    print("duration", round(len(pcm) / 24000.0, 2), "s; delay", args.delay, flush=True)
    time.sleep(args.delay)
    bus = c.Bus(args.port)
    c.speak_with_levels(pcm, bus, meta["emotion"], float(meta["intensity"]))
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
