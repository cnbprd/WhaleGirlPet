# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
import os
rb = r"F:\WhaleGirlPet\build\route_b"
F = lambda s: ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", s)
W = 1800; title_h = 66; pad = 8; row1_h = 620; row2_h = 640
board = Image.new("RGB", (W, title_h + row1_h + row2_h + pad * 3), (18, 18, 22))
d = ImageDraw.Draw(board)
d.text((24, 16), "大肥鱼 · 女仆线 v126 阶段验收板（四视图 / 对照立绘 / 四特写）  commit 75a3b65", font=F(28), fill=(240, 240, 245))

# Row 1: four views 420x620
y1 = title_h + pad
for i, (n, lab) in enumerate([("0", "正面 0°"), ("35", "35°（发型 v125/v126 卷曲）"), ("90", "侧面 90°"), ("180", "背面 180°")]):
    im = Image.open(os.path.join(rb, "v126_%s.ppm" % n)).convert("RGB")
    x = i * 420 + (W - 1680) // 2 + (420 - im.width) // 2 - i * 0
    board.paste(im, (i * 420 + 60, y1))
    d.text((i * 420 + 60 + 10, y1 + 8), lab, font=F(22), fill=(255, 230, 140))

# Row 2: reference 900x502 centered in left 1000 px cell; right: 2x2 closeups
y2 = y1 + row1_h + pad
ref = Image.open(os.path.join(rb, "ref_adult_small.png")).convert("RGB")
board.paste(ref, (50, y2 + (row2_h - ref.height) // 2))
d.text((54, y2 + 6), "参考立绘《大肥鱼成人形态》", font=F(22), fill=(255, 230, 140))

v0 = Image.open(os.path.join(rb, "v126_0.ppm")).convert("RGB")
v90 = Image.open(os.path.join(rb, "v126_90.ppm")).convert("RGB")
v35 = Image.open(os.path.join(rb, "v126_35.ppm")).convert("RGB")
crops = [
    ("女仆头饰（v122 加宽荷叶檐）/ 呆毛 / 前发", v0.crop((95, 0, 325, 190))),
    ("围裙鲸鱼标 + 双金线金珠", v0.crop((118, 250, 302, 368))),
    ("鲸尾（侧面，v123 加粗 + v124 尾鳍充气）", v90.crop((196, 140, 410, 380))),
    ("裙摆金纹 / 白衬裙荷叶", v35.crop((110, 300, 330, 400))),
]
cw, ch = 400, 300; gx = 1000; gy = y2 + 34
for k, (lab, cim) in enumerate(crops):
    cx = gx + (k % 2) * (cw + 10); cy = gy + (k // 2) * (ch + 36)
    # fit crop preserving aspect into cw x ch
    s = min(cw / cim.width, ch / cim.height); nw, nh = int(cim.width * s), int(cim.height * s)
    board.paste(cim.resize((nw, nh), Image.LANCZOS), (cx + (cw - nw) // 2, cy + (ch - nh) // 2))
    d.text((cx + 4, cy - 26), lab, font=F(20), fill=(160, 220, 255))
out = os.path.join(rb, "v126_stage_board.png")
board.save(out); print(out, board.size)




