from PIL import Image, ImageDraw

SRC = r"3d/assets/models/_whale_girl_atlas.png"
OUT = r"3d/assets/models/_whale_girl_face_neg.png"
SCALE = 4

atlas = Image.open(SRC).convert("RGB")
base = atlas.crop((0, 0, 512, 256))
frame3 = atlas.crop((1536, 0, 2048, 256))
skin = base.getpixel((250, 150))
brow = (45, 30, 42)
mouth = (112, 38, 55)


def scaled_base():
    return base.resize((512 * SCALE, 256 * SCALE), Image.Resampling.LANCZOS)


def box(x0, y0, x1, y1):
    return [int(x0 * SCALE), int(y0 * SCALE), int(x1 * SCALE), int(y1 * SCALE)]


def poly(draw, pts, fill):
    draw.polygon([(int(x * SCALE), int(y * SCALE)) for x, y in pts], fill=fill)


def line(draw, pts, fill, width):
    draw.line([(int(x * SCALE), int(y * SCALE)) for x, y in pts],
              fill=fill, width=int(width * SCALE), joint="curve")


# The old brow runs beyond the eye area; wipe the full horizontal band.
BROW_WIPE = (62, 55, 446, 74)
MOUTH_WIPE = (208, 172, 304, 209)


def clean_canvas():
    img = scaled_base()
    d = ImageDraw.Draw(img)
    d.rectangle(box(*BROW_WIPE), fill=skin)
    d.rectangle(box(*MOUTH_WIPE), fill=skin)
    return img, d


# Sad: inner brow raised, outer lowered; tapered strokes, tears, frown.
sad, d = clean_canvas()
poly(d, [(148, 71), (174, 66), (201, 62), (219, 60),
         (207, 65), (181, 69), (153, 74)], brow)
poly(d, [(293, 60), (311, 62), (338, 66), (364, 71),
         (359, 74), (331, 69), (305, 65)], brow)
line(d, [(231, 199), (245, 192), (260, 189), (275, 192), (289, 199)], mouth, 4)
line(d, [(150, 117), (178, 112), (206, 117)], (150, 96, 104), 2)
line(d, [(306, 117), (334, 112), (362, 117)], (150, 96, 104), 2)
poly(d, [(160, 130), (165, 125), (170, 130), (170, 143),
         (165, 149), (160, 143)], (120, 188, 225))
poly(d, [(162, 131), (165, 128), (168, 133), (165, 139)], (196, 225, 244))
poly(d, [(342, 130), (347, 125), (352, 130), (352, 143),
         (347, 149), (342, 143)], (120, 188, 225))
poly(d, [(344, 131), (347, 128), (350, 133), (347, 139)], (196, 225, 244))
sad = sad.resize((512, 256), Image.Resampling.LANCZOS)

# Angry: inner brow lowered, outer raised; shout mouth and red lids.
angry, d = clean_canvas()
poly(d, [(148, 62), (174, 66), (201, 70), (219, 72),
         (207, 67), (181, 64), (153, 60)], brow)
poly(d, [(293, 72), (311, 70), (338, 66), (364, 62),
         (359, 60), (331, 64), (305, 67)], brow)
poly(d, [(232, 187), (288, 187), (281, 202), (239, 202)], (92, 24, 38))
line(d, [(239, 193), (281, 193)], (238, 218, 214), 2)
line(d, [(150, 118), (178, 123), (206, 118)], (196, 78, 88), 2)
line(d, [(306, 118), (334, 123), (362, 118)], (196, 78, 88), 2)
line(d, [(136, 145), (158, 151), (180, 146)], (224, 122, 118), 2)
line(d, [(332, 146), (354, 151), (376, 145)], (224, 122, 118), 2)
angry = angry.resize((512, 256), Image.Resampling.LANCZOS)

# Speaking variants: keep the negative eyes/brows, but draw a wailing/shout
# mouth rather than reusing the base smile-open patch. The shader blends
# closed/open by the TTS envelope, so a sad or angry reply still moves its mouth.


def open_mouth(base_img, angry_style=False):
    img = base_img.resize((512 * SCALE, 256 * SCALE), Image.Resampling.LANCZOS)
    d = ImageDraw.Draw(img)
    d.rectangle(box(208, 172, 304, 214), fill=skin)
    if angry_style:
        d.ellipse(box(233, 183, 289, 211), fill=(88, 22, 36))
        d.ellipse(box(242, 190, 280, 208), fill=(177, 65, 78))
        line(d, [(241, 191), (279, 191)], (238, 218, 214), 2)
    else:
        d.ellipse(box(232, 183, 290, 214), fill=(106, 32, 52))
        d.ellipse(box(242, 192, 280, 210), fill=(196, 94, 106))
        line(d, [(243, 187), (279, 187)], (231, 200, 201), 1)
    return img.resize((512, 256), Image.Resampling.LANCZOS)


sad_open = open_mouth(sad)
angry_open = open_mouth(angry, angry_style=True)

out = Image.new("RGB", (2048, 256), skin)
out.paste(sad, (0, 0))
out.paste(angry, (512, 0))
out.paste(sad_open, (1024, 0))
out.paste(angry_open, (1536, 0))
out.save(OUT)
print("saved", OUT, out.size)
