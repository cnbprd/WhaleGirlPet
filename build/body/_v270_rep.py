import io
p = r"F:\WhaleGirlPet\build\route_b\shellsrc_fallbackrep\main.cpp"
s = io.open(p, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in s else "\n"
def rep(a,b):
    global s
    a=a.replace("\n",nl); b=b.replace("\n",nl)
    assert a in s, a[:40]
    s=s.replace(a,b,1)
rep("            static int clickStage = 0;\n            const double nowT = runtime.elapsed();",
    "            static int clickStage = 0;\n            static double clickDue = clickAt;\n            const double nowT = runtime.elapsed();")
rep("if (clickStage == 0 && nowT >= clickAt) {", "if (clickStage == 0 && nowT >= clickDue) {")
rep("} else if (clickStage == 1 && nowT >= clickAt + 0.08) {", "} else if (clickStage == 1 && nowT >= clickDue + 0.08) {")
rep("                    clickStage = 2;\n                }", "                    if (const char* rep = std::getenv(\"WHALE3D_CLICK_REPEAT_INTERVAL\")) { clickDue += std::atof(rep); clickStage = 0; } else { clickStage = 2; }\n                }")
io.open(p, "w", encoding="utf-8", newline="").write(s)
print("repeat patched")
