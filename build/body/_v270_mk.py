import io
p = r"F:\WhaleGirlPet\build\route_b\shellsrc_fallbackh\main.cpp"
s = io.open(p, encoding="utf-8", newline="").read()
old = """                    Model::JointHit hit;
                    if (fx.ready() && model.pickJoint(nx, ny, hit)) {
                        const std::string joint = hit.name ? hit.name : "";
                        const bool head = joint.find("Head") != std::string::npos ||
                                          joint.find("Neck") != std::string::npos ||
                                          joint.find("Hair") != std::string::npos ||
                                          joint.find("Face") != std::string::npos;
                        fx.spawnBurst(0.0f, head ? 1.47f : 1.18f, -0.06f,
                                      head ? FxSystem::Heart : FxSystem::Circle,
                                      head ? 9 : 5);
                        SDL_Log("pick: joint=%s dist=%.3f kind=%s", joint.c_str(),
                                hit.distance, head ? "head" : "body");
                        if (head && waveOn) {
                            waveUntil = static_cast<float>(SDL_GetTicks() - start) /
                                            1000.0f + 1.5f;
                            SDL_Log("Wave: triggered by head pat");
                        }
                    }"""
new = """                    Model::JointHit hit;
                    bool picked = fx.ready() && model.pickJoint(nx, ny, hit);
                    bool headHint = false;
                    if (!picked && fx.ready()) {
                        float headNdcX = 0.0f, headNdcY = 0.0f;
                        if (model.projectJoint("Head", headNdcX, headNdcY)) {
                            const float dx = (nx - headNdcX) / 0.30f;
                            const float dy = (ny - headNdcY) / 0.26f;
                            headHint = dx * dx + dy * dy <= 1.0f;
                        }
                    }
                    if (picked || headHint) {
                        const std::string joint = picked && hit.name ? hit.name
                                                                     : "Head(proximity)";
                        const bool head = headHint ||
                                          joint.find("Head") != std::string::npos ||
                                          joint.find("Neck") != std::string::npos ||
                                          joint.find("Hair") != std::string::npos ||
                                          joint.find("Face") != std::string::npos;
                        fx.spawnBurst(0.0f, head ? 1.47f : 1.18f, -0.06f,
                                      head ? FxSystem::Heart : FxSystem::Circle,
                                      head ? 9 : 5);
                        SDL_Log("pick: joint=%s dist=%.3f kind=%s", joint.c_str(),
                                picked ? hit.distance : 0.0f, head ? "head" : "body");
                        if (head && waveOn) {
                            waveUntil = static_cast<float>(SDL_GetTicks() - start) /
                                            1000.0f + 1.5f;
                            SDL_Log("Wave: triggered by head pat");
                        }
                    }"""
if "\r\n" in s:
    old = old.replace("\n", "\r\n"); new = new.replace("\n", "\r\n")
assert old in s, "old handler not found"
s = s.replace(old, new, 1)
iorig = """                    SDL_Log("HARNESS click down at t=%.3f x=210 y=%.0f", nowT, clickY);"""
irepl = """                    SDL_Log("HARNESS click down at t=%.3f x=210 y=%.0f", nowT, clickY);
                    { float hnx = 0.0f, hny = 0.0f; if (model.projectJoint("Head", hnx, hny)) SDL_Log("HARNESS head ndc=(%.3f,%.3f)", hnx, hny); }"""
if "\r\n" in s:
    iorig = iorig.replace("\n", "\r\n"); irepl = irepl.replace("\n", "\r\n")
assert iorig in s
s = s.replace(iorig, irepl, 1)
io.open(p, "w", encoding="utf-8", newline="").write(s)
print("patched fallback")
