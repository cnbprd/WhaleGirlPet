# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
import os
rb = r"F:\WhaleGirlPet\build\route_b"
F = lambda s: ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", s)
W = 1800; title_h = 66; pad = 8; row1_h = 620; row2_h = 640
board = Image.new("RGB", (W, title_h + row1_h + row2_h + pad * 3), (18, 18, 22))
d = ImageDraw.Draw(board)
d.text((24, 16), "大肥鱼 · 女仆线 v128 阶段验收板（四绺螺旋卷发 / 四视图 / 对照立绘 / 四特写）", font=F(28), fill=(240, 240, 245))

y1 = title_h + pad
for i, (n, lab) in enumerate([("0", "正面 0°（v128 前侧螺旋卷 2 绺）"), ("35", "35°（四绺螺旋卷 + 弹簧链）"), ("90", "侧面 90°"), ("180", "背面 180°")]):
    im = Image.open(os.path.join(rb, "v128_%s.ppm" % n)).convert("RGB")
    board.paste(im, (i * 420 + 60, y1))
    tw = d.textlength(lab, font=F(22))
    d.rectangle([i * 420 + 60 + 6, y1 + 6, i * 420 + 60 + 16 + tw, y1 + 38], fill=(18, 18, 22))
    d.text((i * 420 + 60 + 10, y1 + 8), lab, font=F(22), fill=(255, 230, 140))

y2 = y1 + row1_h + pad
ref = Image.open(os.path.join(rb, "ref_adult_small.png")).convert("RGB")
board.paste(ref, (50, y2 + (row2_h - ref.height) // 2))
d.text((54, y2 + 6), "参考立绘《大肥鱼成人形态》", font=F(22), fill=(255, 230, 140))

v0 = Image.open(os.path.join(rb, "v128_0.ppm")).convert("RGB")
v90 = Image.open(os.path.join(rb, "v128_90.ppm")).convert("RGB")
v35 = Image.open(os.path.join(rb, "v128_35.ppm")).convert("RGB")
crops = [
    ("螺旋卷发（正面特写，v128）", v0.crop((90, 110, 330, 370))),
    ("女仆头饰（v122 荷叶檐）/ 呆毛 / 刘海", v0.crop((95, 0, 325, 190))),
    ("鲸尾（侧面，v123 加粗 + v124 尾鳍充气）", v90.crop((196, 140, 410, 380))),
    ("裙摆金纹 / 白衬裙荷叶 / 围裙鲸鱼标", v35.crop((110, 250, 330, 400))),
]
cw, ch = 400, 300; gx = 1000; gy = y2 + 34
for k, (lab, cim) in enumerate(crops):
    cx = gx + (k % 2) * (cw + 10); cy = gy + (k // 2) * (ch + 36)
    s = min(cw / cim.width, ch / cim.height); nw, nh = int(cim.width * s), int(cim.height * s)
    board.paste(cim.resize((nw, nh), Image.LANCZOS), (cx + (cw - nw) // 2, cy + (ch - nh) // 2))
    d.text((cx + 4, cy - 26), lab, font=F(20), fill=(160, 220, 255))
out = os.path.join(rb, "v128_stage_board.png")
board.save(out); print(out, board.size)