#!/usr/bin/env python3
"""ataques.py folha nome1 nome2 ... : separa uma folha 3x3 de fundo magenta (#FF00FF) e grava img/fx/cut/<nome>.webp transparente ('-' salta a célula).
Cada peça vai para a célula onde tem o centro, por isso uma ponta que passe para a célula do lado não fica cortada."""
import sys, os
import numpy as np, cv2
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c = cv2.imread(sys.argv[1]).astype(np.float32); N = c.shape[0]
bg = np.median(np.concatenate([c[:6].reshape(-1, 3), c[-6:].reshape(-1, 3)]), 0)
m = np.minimum(c[..., 0], c[..., 2]) - c[..., 1]; M = min(bg[0], bg[2]) - bg[1]
a = 1 - np.clip((m - 12) / (M * .82 - 12), 0, 1); a3 = a[..., None]
f = np.clip((c - bg * (1 - a3)) / np.maximum(a3, .05), 0, 255)
sp = np.maximum(np.minimum(f[..., 0], f[..., 2]) - f[..., 1], 0); f[..., 0] -= sp; f[..., 2] -= sp   # tira o rosa das bordas
A = (a * 255).astype(np.uint8); n, lab, st, ce = cv2.connectedComponentsWithStats((A > 24).astype(np.uint8))
cel = [int(ce[k][1] * 3 // N) * 3 + int(ce[k][0] * 3 // N) for k in range(n)]
for i, nome in enumerate(sys.argv[2:]):
    if nome == '-': continue
    ks = [k for k in range(1, n) if cel[k] == i and st[k, 4] >= 10]; al = np.where(np.isin(lab, ks), A, 0)
    ys, xs = np.where(al > 24); o = np.dstack([f.astype(np.uint8), al])[max(0, ys.min() - 2):ys.max() + 3, max(0, xs.min() - 2):xs.max() + 3]
    cv2.imwrite(f'{RAIZ}/img/fx/cut/{nome}.webp', o, [cv2.IMWRITE_WEBP_QUALITY, 90]); print(nome, o.shape[:2], 'peças', len(ks), 'toca na borda da folha' if xs.min() < 3 or ys.min() < 3 or xs.max() > N - 4 or ys.max() > N - 4 else '')
