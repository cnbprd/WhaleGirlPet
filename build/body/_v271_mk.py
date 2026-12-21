import io
p = r"F:\WhaleGirlPet\build\route_b\shellsrc_fallbackh\main.cpp"
s = io.open(p, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in s else "\n"
def rep(a,b):
    global s
    a=a.replace("\n",nl); b=b.replace("\n",nl)
    assert a in s, a[:50]
    s=s.replace(a,b,1)
rep("            static const double clickY = std::getenv(\"WHALE3D_CLICK_Y\") ? std::atof(std::getenv(\"WHALE3D_CLICK_Y\")) : 150.0;",
    "            static const double clickY = std::getenv(\"WHALE3D_CLICK_Y\") ? std::atof(std::getenv(\"WHALE3D_CLICK_Y\")) : 150.0;\n            static const double clickX = std::getenv(\"WHALE3D_CLICK_X\") ? std::atof(std::getenv(\"WHALE3D_CLICK_X\")) : 210.0;")
rep("ce.button.x = 210.0f;", "ce.button.x = static_cast<float>(clickX);")
rep("ce.button.x = 210.0f;", "ce.button.x = static_cast<float>(clickX);")
rep("SDL_Log(\"HARNESS click down at t=%.3f x=210 y=%.0f\", nowT, clickY);",
    "SDL_Log(\"HARNESS click down at t=%.3f x=%.0f y=%.0f\", nowT, clickX, clickY);")
io.open(p, "w", encoding="utf-8", newline="").write(s)
print("x configurable")
