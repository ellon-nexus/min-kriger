#!/usr/bin/env python3
"""escudos.py grelha.jpg grenze-700.woff2 pasta_saida
Escudos da dificuldade (dif0..dif5.webp, 192 px): recorta a grelha 3x2 de fundo branco e desenha a letra
(D C B A S SS) já dentro da imagem, centrada no umbo do meio. Assim não depende da letra do telemóvel."""
import sys, io, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTFont
src, fonte, out = sys.argv[1:4]
f = TTFont(fonte); f.flavor = None; b = io.BytesIO(); f.save(b); FT = b.getvalue()
im = cv2.imread(src); H, W = im.shape[:2]
g = im.min(axis=2)
m = np.zeros((H + 2, W + 2), np.uint8); w = (g > 215).astype(np.uint8) * 255
fundo = np.zeros((H, W), np.uint8)                      # branco ligado às bordas da imagem
n, lab = cv2.connectedComponents(w, connectivity=4)
bordas = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
fundo = np.isin(lab, list(bordas)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(1 - fundo, connectivity=8)
ids = sorted([i for i in range(1, n) if st[i, 4] > 40000], key=lambda i: (st[i, 1] > H * .4, st[i, 0]))
assert len(ids) == 6, len(ids)
N, K = 192, 4; S = N * K
for q, (i, t) in enumerate(zip(ids, ['D', 'C', 'B', 'A', 'S', 'SS'])):
    x, y, ww, hh = st[i, :4]
    cx0, cy0 = x + ww / 2, y + hh / 2
    r0 = max(ww, hh) / 2
    p = cv2.medianBlur(cv2.cvtColor(im[y:y+hh, x:x+ww], cv2.COLOR_BGR2GRAY), 5)
    c = cv2.HoughCircles(p, cv2.HOUGH_GRADIENT, 1.2, 400, param1=120, param2=30, minRadius=int(r0*.42), maxRadius=int(r0*.56))
    bx, by, br = c[0][0]; bx = (bx + x + cx0) / 2; by = (by + y + cy0) / 2
    print(t, 'caixa', ww, hh, 'umbo', round(bx - cx0, 1), round(by - cy0, 1), 'raio', round(br / r0, 2))
    a = (lab == i).astype(np.uint8) * 255
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8), iterations=2), (0, 0), 1.0)
    z = S / 2 * .97 / r0                                 # centra a caixa do escudo; a letra vai ao centro do umbo
    M = np.float32([[z, 0, S/2 - cx0*z], [0, z, S/2 - cy0*z]])
    rgb = cv2.warpAffine(im, M, (S, S), flags=cv2.INTER_CUBIC, borderValue=(255, 255, 255))
    al = cv2.warpAffine(a, M, (S, S), flags=cv2.INTER_LINEAR)
    e = Image.fromarray(np.dstack([rgb[:, :, ::-1], al]), 'RGBA')
    ux, uy, ur = S/2 + (bx-cx0)*z, S/2 + (by-cy0)*z, br*z
    alvoH, alvoW = ur * 1.22, ur * (1.50 if t == 'SS' else 1.3)
    F = ImageFont.truetype(io.BytesIO(FT), 400)
    def mascara(tam):
        F = ImageFont.truetype(io.BytesIO(FT), tam); L = Image.new('L', (S, S)); d = ImageDraw.Draw(L)
        d.text((S//4, S//4), t, font=F, fill=255); return L, L.getbbox()
    L, bb = mascara(400); k = min(alvoH/(bb[3]-bb[1]), alvoW/(bb[2]-bb[0]))
    L, bb = mascara(int(400*k))
    let = Image.new('L', (S, S)); let.paste(L.crop(bb), (round(ux-(bb[2]-bb[0])/2), round(uy-(bb[3]-bb[1])/2)))
    y0, y1 = let.getbbox()[1], let.getbbox()[3]
    somb = let.filter(ImageFilter.MaxFilter(25)); somb = Image.fromarray(cv2.GaussianBlur(np.array(somb), (0, 0), 3))
    e.alpha_composite(Image.merge('RGBA', [Image.new('L', (S, S), v) for v in (14, 8, 4)] + [somb]))
    gr = np.zeros((S, S, 3), np.float32); u = np.clip((np.arange(S) - y0) / (y1 - y0), 0, 1)[:, None]
    gr[:] = ((1-u)*np.array([255, 249, 228]) + u*np.array([240, 196, 104]))[:, None, :]
    la = np.array(let); luz = cv2.subtract(la, np.roll(la, 7, 0)); esc = cv2.subtract(la, np.roll(la, -7, 0))  # bisel
    gr += luz[..., None]/255.*40; gr -= esc[..., None]/255.*85
    e.alpha_composite(Image.fromarray(np.dstack([np.clip(gr, 0, 255).astype(np.uint8), la]), 'RGBA'))
    e.resize((N, N), Image.LANCZOS).save(f'{out}/dif{q}.webp', quality=90, method=6)
