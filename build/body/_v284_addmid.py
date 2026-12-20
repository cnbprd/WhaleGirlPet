import io
p=r"F:\WhaleGirlPet\build\route_b\shellsrc_fallbackh\main.cpp"
s=io.open(p,encoding="utf-8").read()
old='''                    const std::string n1 = std::string("J_Bip_R_") + f + "1";
                    const std::string n3 = std::string("J_Bip_R_") + f + "3";
                    float k[3] = {0,0,0}, tip[3] = {0,0,0};
                    const bool okk = aimModel->jointPosition(n1.c_str(), k[0], k[1], k[2]);
                    const bool okt = aimModel->jointPosition(n3.c_str(), tip[0], tip[1], tip[2]);
                    SDL_Log("fingertrace: t=%.2f wave_left=%.2f %s k=%d(%.4f,%.4f,%.4f) tip=%d(%.4f,%.4f,%.4f)",
                            t, waveUntil - t, f, okk, k[0], k[1], k[2], okt, tip[0], tip[1], tip[2]);'''
new='''                    const std::string n1 = std::string("J_Bip_R_") + f + "1";
                    const std::string n2 = std::string("J_Bip_R_") + f + "2";
                    const std::string n3 = std::string("J_Bip_R_") + f + "3";
                    float k[3] = {0,0,0}, mid[3] = {0,0,0}, tip[3] = {0,0,0};
                    const bool okk = aimModel->jointPosition(n1.c_str(), k[0], k[1], k[2]);
                    const bool okm = aimModel->jointPosition(n2.c_str(), mid[0], mid[1], mid[2]);
                    const bool okt = aimModel->jointPosition(n3.c_str(), tip[0], tip[1], tip[2]);
                    SDL_Log("fingertrace: t=%.2f wave_left=%.2f %s k=%d(%.4f,%.4f,%.4f) m=%d(%.4f,%.4f,%.4f) tip=%d(%.4f,%.4f,%.4f)",
                            t, waveUntil - t, f, okk, k[0], k[1], k[2], okm, mid[0], mid[1], mid[2], okt, tip[0], tip[1], tip[2]);'''
assert old in s
io.open(p,"w",encoding="utf-8",newline="\n").write(s.replace(old,new,1))
print("patched n2")
