#!/usr/bin/env python3
"""chaves.py grelha.jpg nome1 nome2 nome3 nome4 — corta uma grelha 2x2 de chaves do ChatGPT para img/it/key_<nome>.webp (256 px, fundo escuro como os outros ícones). "-" salta a célula."""
import sys
import numpy as np
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB'); W, H = im.size
for i, n in enumerate(sys.argv[2:6]):
    if n == '-': continue
    x0, y0 = (i % 2) * W // 2, (i // 2) * H // 2
    c = im.crop((x0, y0, x0 + W // 2, y0 + H // 2)); a = np.asarray(c).astype(int); w, h = c.size
    bg = np.median(a[:20, :20].reshape(-1, 3), axis=0); m = np.abs(a - bg).max(axis=2) > 45
    ys, xs = np.where(m); l, r, t, b = xs.min(), xs.max(), ys.min(), ys.max()
    s = int(max(r - l, b - t) * 1.06); cx, cy = (l + r) // 2, (t + b) // 2
    o = Image.new('RGB', (s, s), tuple(int(v) for v in bg)); o.paste(c, (s // 2 - cx, s // 2 - cy))
    o.resize((256, 256), Image.LANCZOS).save('img/it/key_' + n + '.webp', quality=90, method=6); print(n, s)
