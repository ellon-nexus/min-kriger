#!/usr/bin/env python3
"""conjunto.py prefixo a.jpg b.jpg c.jpg   (correr na raiz do jogo)
Conjunto novo a partir de 3 imagens de fundo escuro liso: a = 2x2 (elmo, escudo, luvas, botas), b = 1x2 (armadura, arma),
c = 1x3 (colar, anel, pulseira). Faz img/it/st_<prefixo>_*.webp (256x256; armadura e arma 160x320) centradas em fundo liso,
e img/fx/cut/ da arma e do escudo (transparentes, para as lutas)."""
import sys, numpy as np, cv2
from PIL import Image
P, A, B, C = (sys.argv[1:5] + [None] * 3)[:4]
PLANO = [(A, 2, 2, ['elmo', 'escudo', 'luvas', 'botas']), (B, 1, 2, ['armadura_t', 'arma_t']), (C, 1, 3, ['colar', 'anel', 'pulseira'])]
if not C: PLANO = [(A, 1, 2, B.split(','))]   # refazer só duas peças: conjunto.py aur d.jpg escudo,armadura_t
for f, nl, nc, nomes in PLANO:
    im = cv2.imread(f); H, W = im.shape[:2]
    bg = np.median(np.concatenate([im[:12].reshape(-1, 3), im[-12:].reshape(-1, 3)]), 0)
    d = np.abs(im.astype(np.float32) - bg).max(2)
    m = cv2.morphologyEx((d > 16).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, ce = cv2.connectedComponentsWithStats(m)
    grandes = [i for i in range(1, n) if st[i, 4] > 250]
    for q, nome in enumerate(nomes):
        l, c = divmod(q, nc)
        ids = [i for i in grandes if int(ce[i][1] * nl / H) == l and int(ce[i][0] * nc / W) == c]
        k = np.isin(lab, ids).astype(np.uint8)
        ys, xs = np.where(k); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        # buracos escuros dentro da peça ficam opacos só se forem pequenos (o meio do anel e da pulseira fica fundo)
        inv = 1 - k; ni, li, si, _ = cv2.connectedComponentsWithStats(inv, connectivity=4)
        for i in range(1, ni):
            if si[i, 4] < 2500 or (nome == 'escudo' and li[0, 0] != i): k[li == i] = 1   # o escudo nunca tem buracos
        a = cv2.GaussianBlur(k.astype(np.float32), (0, 0), .8)
        pc = im[y0:y1, x0:x1].astype(np.float32); al = a[y0:y1, x0:x1]
        print(nome, x1 - x0, y1 - y0, 'fundo', bg[::-1])
        TW, TH = (160, 320) if nome.endswith('_t') else (256, 256)
        mg = 4 if nome.endswith('_t') else 7
        z = min((TW - 2*mg) / (x1 - x0), (TH - 2*mg) / (y1 - y0))
        w, h = round((x1 - x0) * z), round((y1 - y0) * z)
        r = cv2.resize(pc, (w, h), interpolation=cv2.INTER_AREA); ra = cv2.resize(al, (w, h), interpolation=cv2.INTER_AREA)[..., None]
        t = np.empty((TH, TW, 3), np.float32); t[:] = (24, 6, 13)
        X, Y = (TW - w) // 2, (0 if nome == 'colar' else (TH - h) // 2)   # o colar pende da borda de cima, como os outros
        t[Y:Y+h, X:X+w] = r * ra + t[Y:Y+h, X:X+w] * (1 - ra)
        cv2.imwrite(f'img/it/st_{P}_{nome}.webp', np.clip(t, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 88])
        if nome in ('arma_t', 'escudo'):
            kc = min(1, (315 if nome == 'arma_t' else 240) / (y1 - y0)); wh = (round((x1-x0)*kc), round((y1-y0)*kc))
            o = np.dstack([cv2.resize(pc, wh, interpolation=cv2.INTER_AREA), cv2.resize(al * 255, wh, interpolation=cv2.INTER_AREA)])
            cv2.imwrite(f'img/fx/cut/st_{P}_{nome}.webp', np.clip(o, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 90])
