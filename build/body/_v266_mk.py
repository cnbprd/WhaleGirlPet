import io
p = r"F:\WhaleGirlPet\build\route_b\shellsrc_clickh\main.cpp"
s = io.open(p, encoding="utf-8", newline="").read()
if "temp v266 harness" not in s:
    needle = "        SDL_Event ev;\n        while (SDL_PollEvent(&ev)) {"
    if needle not in s:
        needle = needle.replace("\n", "\r\n")
    assert needle in s
    ins = """        // temp v266 harness: synthesize a left click at a chosen time to exercise the real head-pat path.
        {
            static const double clickAt = std::getenv("WHALE3D_CLICK_HEAD_AT") ? std::atof(std::getenv("WHALE3D_CLICK_HEAD_AT")) : -1.0;
            static const double clickY = std::getenv("WHALE3D_CLICK_Y") ? std::atof(std::getenv("WHALE3D_CLICK_Y")) : 150.0;
            static int clickStage = 0;
            const double nowT = runtime.elapsed();
            if (clickAt >= 0.0) {
                if (clickStage == 0 && nowT >= clickAt) {
                    SDL_Event ce{};
                    ce.type = SDL_EVENT_MOUSE_BUTTON_DOWN;
                    ce.button.button = SDL_BUTTON_LEFT;
                    ce.button.down = true;
                    ce.button.clicks = 1;
                    ce.button.x = 210.0f;
                    ce.button.y = static_cast<float>(clickY);
                    SDL_PushEvent(&ce);
                    clickStage = 1;
                    SDL_Log("HARNESS click down at t=%.3f x=210 y=%.0f", nowT, clickY);
                } else if (clickStage == 1 && nowT >= clickAt + 0.08) {
                    SDL_Event ce{};
                    ce.type = SDL_EVENT_MOUSE_BUTTON_UP;
                    ce.button.button = SDL_BUTTON_LEFT;
                    ce.button.down = false;
                    ce.button.clicks = 1;
                    ce.button.x = 210.0f;
                    ce.button.y = static_cast<float>(clickY);
                    SDL_PushEvent(&ce);
                    clickStage = 2;
                }
            }
        }
        SDL_Event ev;
        while (SDL_PollEvent(&ev)) {""".replace("\n", "\r\n" if "\r\n" in needle else "\n")
    s = s.replace(needle, ins, 1)
    io.open(p, "w", encoding="utf-8", newline="").write(s)
    print("patched")
else: print("already")
