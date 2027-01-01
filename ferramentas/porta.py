#!/usr/bin/env python3
"""porta.py — peças da animação «abrir o cadeado» (img/porta/). Originais do ChatGPT com fundo magenta.
  porta.py peças  cadeado.jpg portoes.jpg        -> corpo, arco, corrente, pe (folha esquerda), pd (folha direita)
  porta.py chaves folha.jpg d1 d2 d3 d4          -> k_<nome>.webp (4 chaves ao alto, uma por coluna)"""
import sys, numpy as np, cv2
from PIL import Image
O = 'img/porta/'
def rec(a):
    """magenta -> transparente, com as bordas sem o tom rosa"""
    a = a.astype(np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = np.minimum(r, b) - g                       # quanto há de magenta
    al = np.clip(1 - (m - 40) / 130, 0, 1)
    al = np.where(m > 170, 0, al); al = cv2.erode(al, np.ones((3, 3), np.uint8)); al = cv2.GaussianBlur(al, (0, 0), .7)
    ex = np.clip(m - 8, 0, None); near = cv2.dilate((al < .95).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    r2, b2 = np.where(near, r - ex, r), np.where(near, b - ex, b)
    return np.dstack([r2, g, b2, al * 255]).clip(0, 255).astype(np.uint8)
def corta(t, h=None, w=None):
    al = np.asarray(t)[..., 3]; ys, xs = np.where(al > 25); t = t.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    if h: w = round(t.width * h / t.height)
    else: h = round(t.height * w / t.width)
    return t.resize((w, h), Image.LANCZOS)
def grava(t, n, q=86): t.save(O + n + '.webp', quality=q, method=6); print(n, t.size)
if sys.argv[1].startswith('pe'):
    a = np.asarray(Image.open(sys.argv[2]).convert('RGB')); H, W = a.shape[:2]; R = Image.fromarray(rec(a), 'RGBA')
    s = .42
    for n, bx in (('corpo', (0, 0, W // 2 + 10, int(H * .7))), ('arco', (W // 2 + 10, 0, W, int(H * .7))), ('corrente', (0, int(H * .72), W, H))):
        t = R.crop(bx); al = np.asarray(t)[..., 3]; xs = np.where(al > 25)[1]; grava(corta(t, w=round((xs.max() - xs.min() + 1) * s)), n)
    d = Image.open(sys.argv[3]).convert('RGB'); m = d.width // 2
    for n, bx in (('pe', (0, 0, m, d.height)), ('pd', (m, 0, d.width, d.height))): grava(d.crop(bx).resize((480, 960), Image.LANCZOS), n, 76)
else:
    a = np.asarray(Image.open(sys.argv[2]).convert('RGB')); R = rec(a); al = (R[..., 3] > 60).astype(np.uint8)
    nl, lb, st, ce = cv2.connectedComponentsWithStats(cv2.dilate(al, np.ones((9, 9), np.uint8))); ns = sys.argv[3:7]; W = a.shape[1]
    for i, n in enumerate(ns):
        if n == '-': continue
        js = [j for j in range(1, nl) if int(ce[j][0] * 4 / W) == i and st[j, cv2.CC_STAT_AREA] > 300]
        c = R.copy(); c[~np.isin(lb, js)] = 0; t = corta(Image.fromarray(c, 'RGBA'), h=460); a2 = np.asarray(t)[..., 3] > 60
        # a haste fica ao centro da imagem, para a chave entrar direita e rodar sobre si
        xs = [np.where(a2[y])[0] for y in range(int(.34 * 460), int(.52 * 460))]; cx = float(np.median([(x.min() + x.max()) / 2 for x in xs if len(x)]))
        half = int(max(cx, t.width - cx)) + 1; z = Image.new('RGBA', (half * 2, 460), (0, 0, 0, 0)); z.paste(t, (round(half - cx), 0)); grava(z, 'k_' + n)
