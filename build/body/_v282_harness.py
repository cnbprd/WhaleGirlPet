import io
old = "                            const float dx = (nx - headNdcX) / 0.30f;\n                            const float dy = (ny - headNdcY) / 0.26f;\n                            headHint = dx * dx + dy * dy <= 1.0f;"
new = "                            const float dx = (nx - headNdcX) / 0.30f;\n                            // Upward reaches the top headdress; downward stays tight so\n                            // a chest/apron click on a short chibi body is not a head pat.\n                            const float radiusY = ny >= headNdcY ? 0.26f : 0.10f;\n                            const float dy = (ny - headNdcY) / radiusY;\n                            headHint = dx * dx + dy * dy <= 1.0f;"
for p in [r"F:\WhaleGirlPet\build\route_b\shellsrc_fallbackh\main.cpp", r"F:\WhaleGirlPet\build\route_b\shellsrc_fallbackrep\main.cpp"]:
    s = io.open(p, encoding="utf-8", newline="").read()
    o, n = old, new
    if "\r\n" in s:
        o = o.replace("\n", "\r\n"); n = n.replace("\n", "\r\n")
    if "const float radiusY = ny >= headNdcY" in s:
        print("already", p)
        continue
    assert o in s, p
    s = s.replace(o, n, 1)
    io.open(p, "w", encoding="utf-8", newline="").write(s)
    print("patched", p)
