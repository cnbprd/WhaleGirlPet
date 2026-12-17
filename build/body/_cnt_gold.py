from PIL import Image
import numpy as np, os
rb = r"F:\WhaleGirlPet\build\route_b"
for n in ["v96_front.png", "v97_front.png", "v97_35.png"]:
    a = np.array(Image.open(os.path.join(rb, n)).convert("RGB")).astype(int)
    m = (a[:, :, 0] - a[:, :, 2] > 40) & (a[:, :, 0] > 120)
    ys, xs = np.nonzero(m)
    print(n, "goldish px", int(m.sum()), (int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())) if m.sum() else "")