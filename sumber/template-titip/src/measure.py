"""measure.py name [lang]: grid lines (y rows, x cols) of a crop, for video coordinates."""
import sys
from PIL import Image
import numpy as np
name = sys.argv[1]; lang = sys.argv[2] if len(sys.argv) > 2 else "ID"
im = np.asarray(Image.open(f"/home/claude/titip/assets/crops/{lang}/{name}.png").convert("L")).astype(int)
H, W = im.shape
def lines(prof, n, thr):
    out = []; i = 0
    while i < n:
        if prof[i] > thr:
            j = i
            while j < n and prof[j] > thr: j += 1
            out.append((i + j - 1) // 2); i = j
        else: i += 1
    return out
lin = (im > 195) & (im < 236)
ys = lines(lin.sum(1) / W, H, 0.45)
xs = lines(lin.sum(0) / H, W, 0.45)
print(name, W, H); print("Y", ys); print("X", xs)
