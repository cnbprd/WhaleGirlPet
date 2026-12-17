# -*- coding: utf-8 -*-
"""v131: recolor FaceBrow atlas (image 23, 1024x512): brown brows -> blue-grey, lashes -> darker plum,
and semi-transparent under-lash shadow -> rosy pink eye shadow like the reference."""
import io, json, struct
import numpy as np
from PIL import Image

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v130_face.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v131_brow.vrm"
IMG = 23


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def main():
    b = open(SRC, "rb").read(); off = 12
    jl = struct.unpack_from("<I", b, off)[0]; j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
    bl = struct.unpack_from("<I", b, bo)[0]; bn = bytearray(b[bo + 8: bo + 8 + bl])
    v = j["bufferViews"][j["images"][IMG]["bufferView"]]
    o0 = v.get("byteOffset", 0); png = bytes(bn[o0:o0 + v["byteLength"]])
    im = Image.open(io.BytesIO(png)).convert("RGBA")
    arr = np.asarray(im).astype(np.float32)
    h, w = arr.shape[:2]
    rgb = arr[..., :3].copy(); alpha = arr[..., 3]
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)

    # --- region masks ---
    top = ys < 260
    bot = ~top
    opaque = alpha > 150
    semi = (alpha > 0) & (alpha <= 150)

    # 1) brows: remap luminance onto blue-grey ramp
    lum = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2])
    t = np.clip(lum / 142.0, 0, 1.15)[..., None]
    dark = np.array([44, 44, 58], np.float32)
    mid = np.array([84, 88, 112], np.float32)
    brow_new = dark + (mid - dark) * np.clip(t, 0, 1)
    m = (top & (alpha > 0))[..., None]
    rgb = np.where(m, brow_new, rgb)

    # 2) lashes: opaque part -> slightly deeper plum-brown (dark core stays near black)
    lash_new = rgb * 0.62 + np.array([56, 40, 54], np.float32) * 0.38
    m2 = (bot & opaque)[..., None]
    rgb = np.where(m2, lash_new, rgb)

    # 3) under-lash semi-transparent shadow -> rosy pink eye shadow; stronger at outer corners
    corner = np.exp(-(((xs - 120.0) / 110.0) ** 2)) + np.exp(-(((xs - 900.0) / 110.0) ** 2))
    strength = np.clip(0.50 + 0.28 * corner, 0, 0.92)[..., None]
    rose = np.array([236, 144, 160], np.float32)
    sh_new = rgb * (1 - strength) + rose * strength
    m3 = (bot & semi)[..., None]
    rgb = np.where(m3, sh_new, rgb)

    arr[..., :3] = np.clip(rgb, 0, 255)
    new_img = Image.fromarray(arr.astype(np.uint8), "RGBA")
    buf = io.BytesIO(); new_img.save(buf, format="PNG", optimize=True); new_png = buf.getvalue()
    print("brow png %d -> %d bytes" % (len(png), len(new_png)))
    while len(bn) % 4: bn.append(0)
    o = len(bn); bn.extend(new_png)
    j["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(new_png)})
    j["images"][IMG]["bufferView"] = len(j["bufferViews"]) - 1
    j["buffers"][0]["byteLength"] = len(bn)
    js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
    tot = 12 + 8 + len(js) + 8 + len(bn)
    open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
    new_img.save(r"F:\WhaleGirlPet\build\route_b\v131_brow_new.png")
    print("wrote", DST)


if __name__ == "__main__":
    main()