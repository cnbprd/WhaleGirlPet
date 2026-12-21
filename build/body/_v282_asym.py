import io
p = r"F:\WhaleGirlPet\build\route_b\patch270\hosts\win-shell\main.cpp"
s = io.open(p, encoding="utf-8", newline="").read()
old = "                            const float dx = (nx - headNdcX) / 0.30f;\n                            const float dy = (ny - headNdcY) / 0.26f;\n                            headHint = dx * dx + dy * dy <= 1.0f;"
new = "                            const float dx = (nx - headNdcX) / 0.30f;\n                            // Upward reaches the top headdress; downward stays tight so\n                            // a chest/apron click on a short chibi body is not a head pat.\n                            const float radiusY = ny >= headNdcY ? 0.26f : 0.10f;\n                            const float dy = (ny - headNdcY) / radiusY;\n                            headHint = dx * dx + dy * dy <= 1.0f;"
if "\r\n" in s:
    old = old.replace("\n", "\r\n"); new = new.replace("\n", "\r\n")
assert old in s, "symmetric block not found"
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="").write(s)
print("made fallback asymmetric")
