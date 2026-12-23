#!/usr/bin/env python3
"""buildh.py <id> <imagem gerada> <código>
Faz a camada de elmo img/av/<id>_H<código>.webp a partir de um retrato gerado (o kriger <id> com o elmo novo).
1. Alinha a imagem gerada ao retrato base <id>_00 (ECC afim, só com a parte de baixo, que não muda).
2. Máscara = a máscara do elmo de Ferro Negro (<id>_Hn, já provada com todas as armaduras)
   unida às zonas da cabeça que mudaram (o elmo novo e os cornos), suavizada.
"""
import sys, cv2, numpy as np
from PIL import Image
AV = '/home/claude/min-kriger/img/av/'
kid, src, code = sys.argv[1], sys.argv[2], sys.argv[3]
base = np.array(Image.open(AV + kid + '_00.webp').convert('RGB'))
gen = np.array(Image.open(src).convert('RGB').resize((300, 300), Image.LANCZOS))
g1 = cv2.cvtColor(base, cv2.COLOR_RGB2GRAY).astype(np.float32)
g2 = cv2.cvtColor(gen, cv2.COLOR_RGB2GRAY).astype(np.float32)
m = np.zeros((300, 300), np.uint8); m[175:, :] = 255
W = np.eye(2, 3, dtype=np.float32)
try:
    _, W = cv2.findTransformECC(g1, g2, W, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), m, 5)
except cv2.error as e:
    print('ECC falhou, sem alinhar:', e)
al = cv2.warpAffine(gen, W, (300, 300), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
# zonas que mudaram na cabeça
d = np.abs(al.astype(int) - base.astype(int)).sum(2)
ch = (d > 60).astype(np.uint8) * 255
ch[172:, :] = 0
ch = cv2.morphologyEx(ch, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(ch)
keep = np.zeros_like(ch)
for i in range(1, n):
    if st[i, cv2.CC_STAT_AREA] > 150: keep[lab == i] = 255
keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
keep = cv2.dilate(keep, np.ones((5, 5), np.uint8))
# encher buracos
ff = keep.copy(); h, w = ff.shape; mm = np.zeros((h + 2, w + 2), np.uint8)
cv2.floodFill(ff, mm, (0, 299), 255); keep = keep | cv2.bitwise_not(ff)
keep = cv2.GaussianBlur(keep, (7, 7), 0)
old = np.array(Image.open(AV + kid + '_Hn.webp'))[..., 3]
alpha = np.maximum(old, keep)
alpha[172:, :] = 0
out = np.dstack([al, alpha]).astype(np.uint8)
Image.fromarray(out, 'RGBA').save(AV + kid + '_H' + code + '.webp', 'WEBP', quality=88)
print(kid, 'ok', np.round(W, 3).tolist())
