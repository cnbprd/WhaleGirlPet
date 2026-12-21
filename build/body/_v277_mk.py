import io
p = r"F:\WhaleGirlPet\build\route_b\shellsrc_fallbackrep\main.cpp"
s = io.open(p, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in s else "\n"
def rep(a,b):
    global s
    a=a.replace("\n",nl); b=b.replace("\n",nl)
    assert a in s, a[:60]
    s=s.replace(a,b,1)
if "CLICK_STOP_AT" not in s:
    rep("            static double clickDue = clickAt;",
        "            static double clickDue = clickAt;\n            static const double clickStopAt = std::getenv(\"WHALE3D_CLICK_STOP_AT\") ? std::atof(std::getenv(\"WHALE3D_CLICK_STOP_AT\")) : 1e9;")
    rep("if (const char* rep = std::getenv(\"WHALE3D_CLICK_REPEAT_INTERVAL\")) { clickDue += std::atof(rep); clickStage = 0; } else { clickStage = 2; }",
        "if (const char* rep = std::getenv(\"WHALE3D_CLICK_REPEAT_INTERVAL\")) { const double nextDue = clickDue + std::atof(rep); if (nextDue <= clickStopAt) { clickDue = nextDue; clickStage = 0; } else { clickStage = 2; } } else { clickStage = 2; }")
io.open(p, "w", encoding="utf-8", newline="").write(s)
print("stop env patched")
