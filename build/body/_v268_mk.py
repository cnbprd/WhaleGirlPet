import io
p = r"F:\WhaleGirlPet\build\route_b\shellsrc_clickrep\main.cpp"
s = io.open(p, encoding="utf-8", newline="").read()
s = s.replace("            static int clickStage = 0;\n            const double nowT = runtime.elapsed();", "            static int clickStage = 0;\n            static double clickDue = clickAt;\n            const double nowT = runtime.elapsed();", 1)
s = s.replace("if (clickStage == 0 && nowT >= clickAt) {", "if (clickStage == 0 && nowT >= clickDue) {", 1)
s = s.replace("} else if (clickStage == 1 && nowT >= clickAt + 0.08) {", "} else if (clickStage == 1 && nowT >= clickDue + 0.08) {", 1)
s = s.replace("                    clickStage = 2;\n                }", "                    if (const char* rep = std::getenv(\"WHALE3D_CLICK_REPEAT_INTERVAL\")) { clickDue += std::atof(rep); clickStage = 0; } else { clickStage = 2; }\n                }", 1)
assert "clickDue" in s and "CLICK_REPEAT_INTERVAL" in s
io.open(p, "w", encoding="utf-8", newline="").write(s)
print("patched repeat")
