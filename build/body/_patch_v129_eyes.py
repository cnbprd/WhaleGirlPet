# -*- coding: utf-8 -*-
"""v129: repaint iris discs in v65_eye_atlas (EyesMerged, image 24) with richer anime iris art
(radial gradient, limbal ring, lower aqua crescent, pupil, two highlights). Rest of atlas untouched."""
import io, json, struct
import numpy as np
from PIL import Image

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v128_hairringlet.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v129_eyes.vrm"
ATLAS_IMG = 24
DISCS = [(258.0, 286.0, 111.0), (730.0, 286.0, 111.0)]  # cx, cy, r in atlas pixels (PIL top-left origin)
SS = 3


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def make_disc(r_px):
    n = int(np.ceil(r_px + 2))
    m = n * 2
    ys, xs = np.mgrid[0:m * SS, 0:m * SS].astype(np.float64)
    X = (xs + 0.5) / SS - n
    Y = (ys + 0.5) / SS - n
    r = np.hypot(X, Y); rho = r / r_px
    ang = np.arctan2(Y, X)
    # base radial gradient
    stops = [(0.0, (122, 198, 249)), (0.35, (88, 166, 239)), (0.62, (58, 134, 227)),
             (0.85, (34, 98, 200)), (0.955, (20, 68, 162)), (1.05, (14, 46, 124))]
    cols = np.zeros((m * SS, m * SS, 3))
    for (t0, c0), (t1, c1) in zip(stops[:-1], stops[1:]):
        f = smooth(t0, t1, rho)
        mask = (rho >= t0) & (rho <= t1)
        seg = (np.array(c0) * (1 - f[..., None]) + np.array(c1) * f[..., None])
        cols[mask] = seg[mask]
    cols[rho > stops[-1][0]] = np.array(stops[-1][1], float)
    # vertical shading (top darker like ref close-up) + gentle bottom light
    ynorm = Y / r_px  # -1 top .. +1 bottom
    shade = (0.82 + 0.18 * smooth(-0.9, 0.7, ynorm))[..., None]
    cols *= shade
    # iris fiber streaks (subtle)
    streak = 0.045 * np.sin(ang * 34 + np.sin(ang * 7) * 2.0) + 0.025 * np.sin(ang * 61 + 1.3)
    cols *= (1 + streak * smooth(0.25, 0.6, rho) * (1 - smooth(0.9, 1.0, rho)))[..., None]
    # pupil (soft dark blue)
    rp = np.hypot(X, Y + 0.06 * r_px) / r_px
    pa = (1 - smooth(0.20, 0.33, rp)) * 0.55
    cols = cols * (1 - pa[..., None]) + np.array([26, 78, 186]) * pa[..., None]
    # inner bright core
    ca = (1 - smooth(0.02, 0.16, rp)) * 0.30
    cols = cols * (1 - ca[..., None]) + np.array([120, 212, 255]) * ca[..., None]
    # lower aqua crescent glow
    cg = smooth(0.38, 0.66, rho) * (1 - smooth(0.80, 0.96, rho)) * smooth(-0.25, 0.55, ynorm) * 0.62
    cols = cols * (1 - cg[..., None]) + np.array([128, 224, 255]) * cg[..., None]
    # limbal ring at outer edge
    lr = smooth(0.90, 0.985, rho) * (1 - smooth(1.0, 1.04, rho)) * 0.85
    cols = cols * (1 - lr[..., None]) + np.array([12, 40, 112]) * lr[..., None]
    # highlights: big upper-left ellipse, small lower-right dot
    def ell(cx, cy, rx, ry, rot_deg, soft):
        a = np.deg2rad(rot_deg); ca_, sa = np.cos(a), np.sin(a)
        dx = X / r_px - cx; dy = Y / r_px - cy
        u = (dx * ca_ + dy * sa) / rx; v = (-dx * sa + dy * ca_) / ry
        d = np.hypot(u, v)
        return 1 - smooth(1 - soft, 1 + soft, d)
    h1 = ell(-0.33, -0.36, 0.27, 0.17, -28, 0.16) * 0.96
    h2 = ell(0.31, 0.33, 0.10, 0.085, 0, 0.25) * 0.85
    h3 = ell(-0.55, 0.10, 0.045, 0.045, 0, 0.35) * 0.55
    ha = np.clip(h1 + h2 + h3, 0, 1)
    cols = cols * (1 - ha[..., None]) + np.array([255, 255, 255]) * ha[..., None]
    # alpha: antialiased circle
    alpha = (1 - smooth(r_px - 1.2, r_px + 0.2, r)) * 255.0
    out = np.dstack([np.clip(cols, 0, 255), alpha]).astype(np.uint8)
    im = Image.fromarray(out, "RGBA").resize((m, m), Image.LANCZOS)
    return np.asarray(im)


def main():
    b = open(SRC, "rb").read(); off = 12
    jl = struct.unpack_from("<I", b, off)[0]; j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
    bl = struct.unpack_from("<I", b, bo)[0]; bn = bytearray(b[bo + 8: bo + 8 + bl])
    v = j["bufferViews"][j["images"][ATLAS_IMG]["bufferView"]]
    o0 = v.get("byteOffset", 0); png = bytes(bn[o0:o0 + v["byteLength"]])
    atlas = Image.open(io.BytesIO(png)).convert("RGBA")
    arr = np.asarray(atlas).copy()
    for (cx, cy, r) in DISCS:
        disc = make_disc(r)
        m = disc.shape[0]; n = m // 2
        x0 = int(round(cx)) - n; y0 = int(round(cy)) - n
        reg = arr[y0:y0 + m, x0:x0 + m]
        # replace only inside the disc alpha; outside stays original
        inside = disc[..., 3] > 0
        reg[inside] = disc[inside]
    new_img = Image.fromarray(arr, "RGBA")
    buf = io.BytesIO(); new_img.save(buf, format="PNG", optimize=True); new_png = buf.getvalue()
    print("atlas png %d -> %d bytes" % (len(png), len(new_png)))
    while len(bn) % 4: bn.append(0)
    o = len(bn); bn.extend(new_png)
    j["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(new_png)})
    j["images"][ATLAS_IMG]["bufferView"] = len(j["bufferViews"]) - 1
    j["buffers"][0]["byteLength"] = len(bn)
    js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
    tot = 12 + 8 + len(js) + 8 + len(bn)
    open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
    new_img.save(r"F:\WhaleGirlPet\build\route_b\v129_eye_atlas_new.png")
    print("wrote", DST)


if __name__ == "__main__":
    main()