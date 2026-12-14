"""用生成图做 tomie 眨眼补丁：只取“差异最大”的眼部区域，边缘羽化，并做轻度色匹配。

输入：
  assets/skins/tomie@2x.png            睁眼底图
  assets/_matting/tomie-blink-raw.png   生成的全图（闭眼）
输出：
  assets/expressions/patches/blink@2x.png / blink.png
  docs/tomie-2d/blink-composite-6x.png  目检图
"""
from PIL import Image, ImageFilter
import numpy as np
import os

ROOT = r'F:\WhaleGirlPet'
BASE = os.path.join(ROOT, 'assets', 'skins', 'tomie@2x.png')
GEN = os.path.join(ROOT, 'assets', '_matting', 'tomie-blink-raw.png')
PATCH_DIR = os.path.join(ROOT, 'assets', 'expressions', 'patches')
FACE = (160, 112, 300, 160)   # 允许改动的脸部窗口（只覆盖眼带）
DIFF_T = 18                   # 差异阈值（0-255）
BLUR = 5.0


def main():
    base = Image.open(BASE).convert('RGBA')
    gen = Image.open(GEN).convert('RGBA').resize(base.size, Image.LANCZOS)
    b = np.asarray(base).astype(np.float32)
    g = np.asarray(gen).astype(np.float32)

    x0, y0, x1, y1 = FACE
    diff = np.abs(b[y0:y1, x0:x1, :3] - g[y0:y1, x0:x1, :3]).mean(axis=2)
    m = (diff > DIFF_T).astype(np.uint8) * 255
    m_img = Image.fromarray(m, 'L')
    # 去孤立点 + 连通扩张，保证整只眼都被覆盖
    m_img = m_img.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.MinFilter(5))
    m_img = m_img.filter(ImageFilter.GaussianBlur(BLUR))
    m = np.asarray(m_img).astype(np.float32) / 255.0

    # 用掩膜外的脸部像素做逐通道中位匹配，减少色差
    ring = (m < 0.05)
    for c in range(3):
        bm = np.median(b[y0:y1, x0:x1, c][ring])
        gm = np.median(g[y0:y1, x0:x1, c][ring])
        if gm > 1:
            g[y0:y1, x0:x1, c] *= (bm / gm)
    g = np.clip(g, 0, 255)

    # 低频色差补偿：把 (底图 - 生成图) 的低频差加回去，抹平肤色/妆容偏移
    from scipy import ndimage
    bf = b[y0:y1, x0:x1, :3]
    gf = g[y0:y1, x0:x1, :3]
    bias = ndimage.gaussian_filter(bf - gf, sigma=(14, 14, 0))
    g[y0:y1, x0:x1, :3] = np.clip(gf + bias, 0, 255)

    patch = np.zeros_like(b)
    patch[y0:y1, x0:x1, :3] = g[y0:y1, x0:x1, :3]
    patch[y0:y1, x0:x1, 3] = m * 255

    os.makedirs(PATCH_DIR, exist_ok=True)
    p2 = Image.fromarray(patch.astype(np.uint8), 'RGBA')
    p2.save(os.path.join(PATCH_DIR, 'blink@2x.png'))
    p1 = p2.resize((267, 512), Image.LANCZOS)
    p1.save(os.path.join(PATCH_DIR, 'blink.png'))

    comp = Image.alpha_composite(base, p2)
    crop = (160, 105, 330, 175); s = 6
    c = comp.crop(crop); c = c.resize((c.width * s, c.height * s), Image.NEAREST)
    bg = Image.new('RGB', c.size, (20, 20, 24)); bg.paste(c, (0, 0), c)
    bg.save(os.path.join(ROOT, 'docs', 'tomie-2d', 'blink-composite-6x.png'))
    print('patch', os.path.join(PATCH_DIR, 'blink@2x.png'))
    print('preview saved')


if __name__ == '__main__':
    main()
