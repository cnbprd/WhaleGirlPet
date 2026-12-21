import io,re
src=io.open(r"F:\WhaleGirlPet\build\route_b\shellsrc_fallbackh\main.cpp",encoding="utf-8").read()
m=re.search(r"        if \(std::getenv\(\"WHALE3D_FINGER_TRACE\"\) && aimModel\) \{.*?\n        \}\n", src, re.S)
assert m
block=m.group(0)
p=r"F:\WhaleGirlPet\build\route_b\shellsrc_fallbackrep\main.cpp"
s=io.open(p,encoding="utf-8").read()
if 'WHALE3D_FINGER_TRACE' not in s:
    anchor='''                SDL_Log("trace: wave_left=%.2f hand=%d (%.3f,%.3f) pos=%d "
                        "(%.3f,%.3f,%.3f) elbow=(%.3f,%.3f,%.3f) spring0=%d "
                        "(%.3f,%.3f)", waveUntil - t, hand, hx, hy, handPos,
                        px, py, pz, ex, ey, ez, spring, aX, aZ);
            }
        }
'''
    assert anchor in s
    s=s.replace(anchor, anchor+block,1)
    io.open(p,"w",encoding="utf-8",newline="\n").write(s)
    print("patched fallbackrep")
else: print("already")
