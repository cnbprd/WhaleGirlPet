import io
p=r"F:\WhaleGirlPet\build\route_b\shellsrc_fallbackh\main.cpp"
s=io.open(p,encoding="utf-8").read()
old='''            const char* shotPrefix = std::getenv("WHALE3D_SHOT_PREFIX");
            if (shotPrefix && (harnessFrame == 1 || harnessFrame == 20 || harnessFrame == 58)) {'''
new='''            const char* shotPrefix = std::getenv("WHALE3D_SHOT_PREFIX");
            bool shotWanted = shotPrefix && (harnessFrame == 1 || harnessFrame == 20 || harnessFrame == 58);
            if (!shotWanted && shotPrefix) {
                if (const char* ex = std::getenv("WHALE3D_SHOT_EXTRA")) {
                    const char* p = ex;
                    while (*p) {
                        char* endp = nullptr;
                        const long v = std::strtol(p, &endp, 10);
                        if (endp == p) break;
                        if (v == harnessFrame) { shotWanted = true; break; }
                        p = (*endp == ',') ? endp + 1 : endp;
                    }
                }
            }
            if (shotWanted) {'''
assert old in s
io.open(p,"w",encoding="utf-8",newline="\n").write(s.replace(old,new,1))
print("shot extra patched")
