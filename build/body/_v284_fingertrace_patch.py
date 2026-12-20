import io
p=r"F:\WhaleGirlPet\build\route_b\shellsrc_fallbackh\main.cpp"
s=io.open(p,encoding="utf-8").read()
needle='''        if (std::getenv("WHALE3D_WAVE_TRACE")) {
            static int traceFrame = 0;
            if (traceFrame++ % 30 == 0) {
                float hx = 0.0f, hy = 0.0f;
                const bool hand = model.projectJoint("J_Bip_R_Hand", hx, hy);
                float px = 0.0f, py = 0.0f, pz = 0.0f;
                float ex = 0.0f, ey = 0.0f, ez = 0.0f;
                const bool handPos = model.jointPosition("J_Bip_R_Hand", px, py, pz);
                const bool elbowPos = model.jointPosition("RightForeArm", ex, ey, ez);
                float aX = 0.0f, aZ = 0.0f, vX = 0.0f, vZ = 0.0f;
                const bool spring = model.springState(0, aX, aZ, vX, vZ);
                SDL_Log("trace: wave_left=%.2f hand=%d (%.3f,%.3f) pos=%d "
                        "(%.3f,%.3f,%.3f) elbow=(%.3f,%.3f,%.3f) spring0=%d "
                        "(%.3f,%.3f)", waveUntil - t, hand, hx, hy, handPos,
                        px, py, pz, ex, ey, ez, spring, aX, aZ);
            }
        }'''
assert needle in s
add=needle+'''
        if (std::getenv("WHALE3D_FINGER_TRACE") && aimModel) {
            static int ftraceFrame = 0;
            if (ftraceFrame++ % 15 == 0) {
                for (const char* f : {"Index", "Middle", "Ring", "Little"}) {
                    const std::string n1 = std::string("J_Bip_R_") + f + "1";
                    const std::string n3 = std::string("J_Bip_R_") + f + "3";
                    float k[3] = {0,0,0}, tip[3] = {0,0,0};
                    const bool okk = aimModel->jointPosition(n1.c_str(), k[0], k[1], k[2]);
                    const bool okt = aimModel->jointPosition(n3.c_str(), tip[0], tip[1], tip[2]);
                    SDL_Log("fingertrace: t=%.2f wave_left=%.2f %s k=%d(%.4f,%.4f,%.4f) tip=%d(%.4f,%.4f,%.4f)",
                            t, waveUntil - t, f, okk, k[0], k[1], k[2], okt, tip[0], tip[1], tip[2]);
                }
            }
        }'''
s=s.replace(needle,add,1)
io.open(p,"w",encoding="utf-8",newline="\n").write(s)
print("patched harness")
