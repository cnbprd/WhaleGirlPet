"""生成 tomie 睡觉闭眼差分（1x 267x512 + 2x 534x1024）。

源图 `assets/_matting/tomie-blink-raw.png` 是同构图的闭眼版本；处理管线与
`build_tomie_2d.py` 一致：透明边距裁剪 + 2px padding、去外部近白 halo、
premultiplied-alpha Lanczos 缩放。身体/服装/发型沿用主图，只把眼睛换成闭眼。

用法：python tools/build_tomie_sleep.py
"""
from PIL import Image
import numpy as np
from scipy import ndimage
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'assets', '_matting', 'tomie-blink-raw.png')


def decontaminate_white(im):
    """与 build_tomie_2d 同款：删外部连通近白 halo，边缘像素去白底污染。"""
    arr = np.asarray(im).astype(np.float32)
    a = arr[..., 3:4].copy()
    rgb = arr[..., :3].copy()
    alpha255 = a[..., 0]

    candidate = alpha255 < 96
    labels, _ = ndimage.label(candidate, structure=np.ones((3, 3), dtype=np.uint8))
    border = np.concatenate([labels[0, :], labels[-1, :], labels[:, 0], labels[:, -1]])
    outside_labels = np.unique(border[border > 0])
    outside = np.isin(labels, outside_labels)
    halo = outside & (rgb.min(axis=2) > 170) & (alpha255 < 180)
    alpha255[halo] = 0
    a[..., 0] = alpha255

    a01 = a / 255.0
    edge = (a01 > 0.01) & (a01 < 0.99)
    fg = (rgb - (1.0 - a01) * 255.0) / np.maximum(a01, 1e-6)
    rgb = np.where(edge, np.clip(fg, 0, 255), rgb)
    arr[..., :3] = rgb
    arr[..., 3:4] = a
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')


def resize_rgba(im, size):
    """Premultiplied-alpha resize；straight RGBA Lanczos 会留白边。"""
    arr = np.asarray(im.convert('RGBA')).astype(np.float32)
    a = arr[..., 3:4] / 255.0
    pre = np.concatenate([arr[..., :3] * a, arr[..., 3:4]], axis=-1)
    pre_img = Image.fromarray(np.clip(pre, 0, 255).astype(np.uint8), 'RGBA')
    out = np.asarray(pre_img.resize(size, Image.LANCZOS)).astype(np.float32)
    oa = out[..., 3:4] / 255.0
    orgb = out[..., :3] / np.maximum(oa, 1e-6)
    out[..., :3] = np.clip(orgb, 0, 255)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')


def main():
    im = Image.open(SRC).convert('RGBA')
    bbox = im.getchannel('A').getbbox()
    print('src', im.size, 'bbox', bbox)
    pad = 2
    box = (max(0, bbox[0] - pad), max(0, bbox[1] - pad),
           min(im.width, bbox[2] + pad), min(im.height, bbox[3] + pad))
    im = im.crop(box)
    print('crop', im.size)
    im = decontaminate_white(im)

    for suffix, size in [('', (267, 512)), ('@2x', (534, 1024))]:
        out = resize_rgba(im, size)
        dst = os.path.join(ROOT, 'assets', 'skins', 'tomie_sleep' + suffix + '.png')
        out.save(dst)
        print(dst, out.size)


if __name__ == '__main__':
    main()
