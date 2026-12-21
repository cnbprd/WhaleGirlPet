"""v148 lace — paint a lace/eyelet pattern onto the white maid headdress frill.

Idea: MaidPalette (material 6) texture is a 16x1 PNG (image 22) sampled NEAREST/LINEAR at the centre of each
cell: u=(cell+0.5)/16, v=0.5. We grow that image into a 512x512 atlas:
  * rows 240..271 hold the 16 palette cells (32x32 px each, same colours) so every existing UV still lands
    on an exact colour block (u=cell*32+16 -> boundary between two texels of the same colour -> solid).
  * rows 0..223 hold a procedural lace pattern (white eyelets + pale blue rings + gold beads).
HeaddressMesh prim0 white vertices (UV cell 1, 3430 verts, all joint 9 Head) are re-projected from the
constant cell-1 UV onto the lace region with a frontal planar projection of their rest positions:
  u = (x + 0.20) / 0.40                       (x in [-0.20, 0.20] -> cols 0..511)
  v = 1 - (1.862 - y) / 0.327 * 224 / 512     (engine flips V in the shader: uv = vec2(vUV.x, 1 - vUV.y),
                                               so we store the flipped value; y=1.862 -> v=1 -> row 0)
First attempt forgot the shader V flip and the pattern landed in the unused white part of the atlas
(render pixel-identical to v147, diff>30 = 0); with the flip the lace shows (diff>30 = 6161 on head close).
Geometry, vertex/index counts, materials, joints are untouched.

Usage: python _patch_v148_lace.py [DST_VRM] [--test]
"""
import io, json, struct, sys
import numpy as np
from PIL import Image as PI

SRC = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v147_earfin.vrm"
DST = r"F:\WhaleGirlPet\3d\assets\models\whale_girl_b1_maid_v148_lace.vrm"
if len(sys.argv) > 1 and not sys.argv[1].startswith("--"):
    DST = sys.argv[1]
TEST = "--test" in sys.argv

W = H = 512
BAND_Y = 256          # palette band centre row
PAT_ROWS = 224        # pattern region rows 0..223
X0, X1 = -0.20, 0.20
Y0, Y1 = 1.535, 1.862

# palette (from v147 maid_palette16)
PALETTE = {
    0: (11, 18, 36), 1: (243, 241, 234), 2: (221, 181, 77), 3: (250, 248, 241), 4: (25, 29, 36),
    5: (13, 16, 22), 6: (39, 124, 196), 7: (0, 0, 0), 8: (116, 148, 206), 9: (168, 206, 244),
    10: (90, 108, 172), 11: (232, 240, 255), 12: (58, 74, 112), 13: (150, 170, 208), 14: (0, 0, 0),
    15: (0, 0, 0),
}
WHITE = (243, 241, 234)
EYELET_RING = (163, 184, 222)   # pale periwinkle ring (reads as a lace eyelet in shadow)
EYELET_CORE = (252, 252, 252)
GOLD = (221, 181, 77)
PALE_BLUE = (168, 206, 244)


def px_x(x):
    return (x - X0) / (X1 - X0) * W


def px_y(y):
    return (Y1 - y) / (Y1 - Y0) * PAT_ROWS


def draw_disc(canvas, cx, cy, rx, ry, color, inner=0.0, alpha=1.0):
    y0, y1 = int(max(0, cy - ry - 1)), int(min(PAT_ROWS, cy + ry + 2))
    x0, x1 = int(max(0, cx - rx - 1)), int(min(W, cx + rx + 2))
    if y1 <= y0 or x1 <= x0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    r = np.sqrt(((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2)
    m = (r <= 1.0) & (r >= inner)
    sub = canvas[y0:y1, x0:x1]
    sub[m] = (*color, 255)


def draw_rot_square(canvas, cx, cy, rx, ry, color):
    y0, y1 = int(max(0, cy - ry - 1)), int(min(PAT_ROWS, cy + ry + 2))
    x0, x1 = int(max(0, cx - rx - 1)), int(min(W, cx + rx + 2))
    if y1 <= y0 or x1 <= x0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    d = np.abs(xx + 0.5 - cx) / rx + np.abs(yy + 0.5 - cy) / ry
    m = d <= 1.0
    sub = canvas[y0:y1, x0:x1]
    sub[m] = (*color, 255)


def build_atlas():
    canvas = np.zeros((H, W, 4), np.uint8)
    canvas[:, :] = (*WHITE, 255)

    # ---- lace pattern, rows 0..PAT_ROWS-1 ----
    # rows of eyelet rings (every 0.055 m in y), staggered in x (0.028 m pitch)
    ys = np.arange(1.555, Y1 + 1e-6, 0.052)
    for ri, y in enumerate(ys):
        xs = np.arange(X0 + 0.014 + (0.014 if ri % 2 else 0.0), X1, 0.028)
        for x in xs:
            cx, cy = px_x(x), px_y(y)
            # outer soft halo ring, pale blue ring, white eyelet core
            draw_disc(canvas, cx, cy, 0.0085 * 1280, 0.0085 * 685, EYELET_RING, inner=0.45)
            draw_disc(canvas, cx, cy, 3.2, 1.7, EYELET_CORE)
        # small gold beads between rings
        for x in np.arange(X0 + 0.028 + (0.014 if ri % 2 else 0.0), X1, 0.056):
            draw_rot_square(canvas, px_x(x), px_y(y), 3.6, 2.0, GOLD)

    if TEST:
        # orientation markers: gold bar along the very top of the texture (row 0..10),
        # pale-blue vertical bar at the far right (col 500..511) to read u direction.
        canvas[0:10, :, :3] = (255, 0, 0)
        canvas[:PAT_ROWS, 500:512, :3] = (0, 200, 0)

    # ---- palette band rows 240..271 (32 rows) ----
    y0, y1 = BAND_Y - 16, BAND_Y + 16
    for c in range(16):
        canvas[y0:y1, c * 32:(c + 1) * 32, :3] = PALETTE[c]
        canvas[y0:y1, c * 32:(c + 1) * 32, 3] = 0 if c in (7, 14, 15) else 255
    return canvas


def main():
    b = open(SRC, "rb").read(); off = 12
    jl = struct.unpack_from("<I", b, off)[0]; j = json.loads(b[off + 8: off + 8 + jl]); bo = off + 8 + jl
    bl = struct.unpack_from("<I", b, bo)[0]; bn = bytearray(b[bo + 8: bo + 8 + bl])

    # sanity: old palette matches our table
    img = j["images"][22]; bv = j["bufferViews"][img["bufferView"]]
    o0 = bv.get("byteOffset", 0); o1 = o0 + bv["byteLength"]
    old = np.array(PI.open(io.BytesIO(bytes(bn[o0:o1]))).convert("RGBA"))
    assert old.shape == (1, 16, 4)
    for c in range(16):
        print("old cell", c, tuple(int(v) for v in old[0, c]))

    atlas = build_atlas()
    out = io.BytesIO(); PI.fromarray(atlas, "RGBA").save(out, format="PNG", optimize=True); png = out.getvalue()
    while len(bn) % 4: bn += b"\x00"
    new_off = len(bn); bn += png
    while len(bn) % 4: bn += b"\x00"
    j["bufferViews"].append({"buffer": 0, "byteOffset": new_off, "byteLength": len(png)})
    img["bufferView"] = len(j["bufferViews"]) - 1
    print("atlas PNG", len(png), "bytes -> bufferView", img["bufferView"])

    # ---- remap HeaddressMesh prim0 cell-1 UVs onto the lace region ----
    pr = j["meshes"][7]["primitives"][0]
    pos_a = j["accessors"][pr["attributes"]["POSITION"]]; pvb = j["bufferViews"][pos_a["bufferView"]]
    po = pvb.get("byteOffset", 0) + pos_a.get("byteOffset", 0)
    P = np.frombuffer(bytes(bn[po:po + pos_a["count"] * 12]), dtype="<f4").reshape(-1, 3).astype(float)
    uv_a = j["accessors"][pr["attributes"]["TEXCOORD_0"]]; uvb = j["bufferViews"][uv_a["bufferView"]]
    uo = uvb.get("byteOffset", 0) + uv_a.get("byteOffset", 0)
    U = np.frombuffer(bytes(bn[uo:uo + uv_a["count"] * 8]), dtype="<f4").reshape(-1, 2).astype(float).copy()
    cell = np.floor(U[:, 0] * 16).astype(int)   # 0..15
    sel = cell == 1
    print("headdress white verts:", int(sel.sum()), "of", len(U))
    uu = np.clip((P[sel, 0] - X0) / (X1 - X0), 0.0, 1.0)
    # the engine flips V in the shader (uv = vec2(vUV.x, 1.0 - vUV.y)), so store the flipped value:
    vv = 1.0 - np.clip((Y1 - P[sel, 1]) / (Y1 - Y0), 0.0, 1.0) * (PAT_ROWS / H)
    if TEST:
        pass
    U[sel, 0] = uu; U[sel, 1] = vv
    bn[uo:uo + uv_a["count"] * 8] = U.astype("<f4").tobytes()
    if "min" in uv_a:
        uv_a["min"] = [float(U[:, 0].min()), float(U[:, 1].min())]
        uv_a["max"] = [float(U[:, 0].max()), float(U[:, 1].max())]
    j["buffers"][0]["byteLength"] = len(bn)

    js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    js += b" " * ((4 - len(js) % 4) % 4)
    tot = 12 + 8 + len(js) + 8 + len(bn)
    open(DST, "wb").write(struct.pack("<4sII", b"glTF", 2, tot) + struct.pack("<I4s", len(js), b"JSON") + js
                          + struct.pack("<I4s", len(bn), b"BIN\x00") + bytes(bn))
    print("wrote", DST, "total", tot)


if __name__ == "__main__":
    main()