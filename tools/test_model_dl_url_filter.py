# -*- coding: utf-8 -*-
"""本地回环服务注入测试：兜底从网页提取的 .gguf 直链必须过 url_is_safe 过滤。

不联网：所有页面由本机 http.server 托管在 127.0.0.1 随机端口。
- 内网非回环 / 云元数据 http 链接：必须被剔除，resolve 返回 ("", "")。
- 回环 http 链接：按白名单放行（本地调试源）。
- https 链接：放行。

    python tools/test_model_dl_url_filter.py
"""
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "app"))

import model_dl  # noqa: E402

P = F = 0


def ck(name, cond, extra=""):
    global P, F
    if cond:
        P += 1
        print(f"  ok   {name} {extra}")
    else:
        F += 1
        print(f"  FAIL {name} {extra}")


# 每条测试页面放一条 .gguf 链；键为路径，值为页面里出现的链接
PAGES = {}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = PAGES.get(self.path, "").encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):  # 静音访问日志
        pass


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        loopback = f"http://127.0.0.1:{port}/local.gguf"
        PAGES["/internal.html"] = '<a href="http://192.168.1.10/evil.gguf">evil</a>'
        PAGES["/meta.html"] = '<a href="http://169.254.169.254/latest/meta.gguf">meta</a>'
        PAGES["/loopback.html"] = f'<a href="{loopback}">local</a>'
        PAGES["/https.html"] = '<a href="https://hf-mirror.com/org/repo/model.Q4.gguf">hf</a>'

        def page(rel):
            return f"http://127.0.0.1:{port}{rel}"

        print("[1] 内网非回环 http 链接被剔除")
        url, name = model_dl.resolve_gguf_url(page("/internal.html"))
        ck("内网链不下发", url == "", f"url={url!r}")

        print("[2] 云元数据 http 链接被剔除")
        url, name = model_dl.resolve_gguf_url(page("/meta.html"))
        ck("元数据链不下发", url == "", f"url={url!r}")

        print("[3] 回环 http 链接按白名单放行")
        url, name = model_dl.resolve_gguf_url(page("/loopback.html"))
        ck("回环链放行", url == loopback, f"url={url!r}")

        print("[4] https 链接放行")
        url, name = model_dl.resolve_gguf_url(page("/https.html"))
        ck("https 链放行", url.startswith("https://"), f"url={url!r}")

        print("[5] url_is_safe 单例复核")
        ck("https 放行", model_dl.url_is_safe("https://x/y.gguf"))
        ck("内网拒绝", not model_dl.url_is_safe("http://192.168.1.10/y.gguf"))
        ck("元数据拒绝", not model_dl.url_is_safe("http://169.254.169.254/y.gguf"))
        ck("回环放行", model_dl.url_is_safe(loopback))
        ck("回环后缀域名拒绝", not model_dl.url_is_safe("http://127.0.0.1.evil.com/y.gguf"))
    finally:
        server.shutdown()
        server.server_close()

    print(f"\n{P} passed, {F} failed")
    return 1 if F else 0


if __name__ == "__main__":
    sys.exit(main())
