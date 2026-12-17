# -*- coding: utf-8 -*-
"""v130: paint cheek blush + rosier lips into Face skin texture (image 12, 1024x1024)."""
import io, json, struct
import numpy as np
from PIL import Image

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v129_eyes.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v130_face.vrm"
IMG = 12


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
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    rgb = arr[..., :3].copy()

    def blend(mask, color, strength=1.0):
        nonlocal rgb
        a = np.clip(mask * strength, 0, 1)[..., None]
        rgb = rgb * (1 - a) + np.array(color, np.float32) * a

    # 1) cheek blush (soft pink ovals below eye sockets)
    for cx in (318.0, 706.0):
        cy = 655.0
        d = np.sqrt(((xs - cx) / 74.0) ** 2 + ((ys - cy) / 38.0) ** 2)
        m = (1 - smooth(0.15, 1.0, d)) ** 1.25
        blend(m, (255, 126, 146), 0.40)
    # 2) rosier lips (existing lip shape tinted, not reshaped)
    lip = np.exp(-(((xs - 512.0) / 86.0) ** 2 + ((ys - 737.0) / 20.0) ** 2) ** 1.4)
    blend(lip, (238, 112, 130), 0.26)
    # slightly deepen existing lip line pixels
    lum = rgb.mean(axis=2)
    line = smooth(170, 120, lum) * np.exp(-(((xs - 512.0) / 90.0) ** 2 + ((ys - 737.0) / 16.0) ** 2))
    blend(line, (176, 78, 92), 0.35)

    arr[..., :3] = np.clip(rgb, 0, 255)
    new_img = Image.fromarray(arr.astype(np.uint8), "RGBA")
    buf = io.BytesIO(); new_img.save(buf, format="PNG", optimize=True); new_png = buf.getvalue()
    print("face skin png %d -> %d bytes" % (len(png), len(new_png)))
    while len(bn) % 4: bn.append(0)
    o = len(bn); bn.extend(new_png)
    j["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(new_png)})
    j["images"][IMG]["bufferView"] = len(j["bufferViews"]) - 1
    j["buffers"][0]["byteLength"] = len(bn)
    js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8"); js += b" " * ((4 - len(js) % 4) % 4)
    tot = 12 + 8 + len(js) + 8 + len(bn)
    open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
    new_img.save(r"F:\WhaleGirlPet\build\route_b\v130_face_skin_new.png")
    print("wrote", DST)


if __name__ == "__main__":
    main()