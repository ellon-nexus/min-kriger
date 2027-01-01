#!/usr/bin/env python3
"""folha.py folha.jpg linha(0..) colunas linhas saida.webp altura [cor]
Recorta uma linha de uma folha de animação com fundo verde (#00FF00) e junta os quadros lado a lado, alinhados como na folha."""
import sys, numpy as np
from PIL import Image
f, li, nc, nl, out, H = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], int(sys.argv[6])
im = np.asarray(Image.open(f).convert('RGB')).astype(np.float32); h, w = im.shape[:2]
im = im[h*li//nl:h*(li+1)//nl]
r, g, b = im[..., 0], im[..., 1], im[..., 2]
m = np.maximum(r, b); ex = g - m                       # excesso de verde
a = 1 - np.clip((ex - 18) / 110, 0, 1)
g2 = np.minimum(g, m * .955)                            # tira o reflexo verde
rgb = np.stack([r, g2, b], -1)
# a cor das margens vem misturada com o verde: recupera-se
al = np.clip(a, .25, 1)[..., None]; rgb = np.clip((rgb - (1 - al) * np.array([0, 0, 0])) / 1, 0, 255)
q = np.dstack([rgb, a * 255]).astype(np.uint8)
cw = w / nc; cel = [q[:, round(cw*i):round(cw*(i+1))] for i in range(nc)]
ys = np.where(np.max([c[..., 3].max(1) for c in cel], 0) > 40)[0]; xs = np.where(np.max([c[..., 3].max(0) for c in cel], 0) > 40)[0]
y0, y1, x0, x1 = max(0, ys[0]-2), ys[-1]+3, max(0, xs[0]-2), xs[-1]+3
cel = [c[y0:y1, x0:x1] for c in cel]; s = H / cel[0].shape[0]; W = round(cel[0].shape[1] * s)
o = Image.new('RGBA', (W*nc, H))
for i, c in enumerate(cel): o.paste(Image.fromarray(c).resize((W, H), Image.LANCZOS), (W*i, 0))
o.save(out, quality=86, method=6); print(out, 'quadro', W, H)
