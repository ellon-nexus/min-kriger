#!/usr/bin/env python3
"""arvore_grelhas.py pasta de ate [n=grelha,casa,lado ...] : corta as grelhas pasta/g<k>.webp (1200 px) da fila arvore_fila.json
para img/ygg/m/<n>.webp e acrescenta a arvore.json. As exceções dizem de que grelha, casa e tamanho (3x3 ou 2x2) vem um monstro."""
import json, sys, os
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A, de, ate = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
X = {k: list(map(int, v.split(','))) for k, v in (a.split('=') for a in sys.argv[4:])}
q = json.load(open(R + '/ferramentas/arvore_fila.json')); F = R + '/ferramentas/arvore.json'; M = json.load(open(F)); feitos = []
for g in range(de, ate + 1):
    for i, l in enumerate(q[g - 1][1]):
        n, pt, en, t, w, _ = l.split('|')
        if n == '0': continue
        k, c, lado = X.get(n, [g, i, 3]); L = 1200 // lado; r, s = divmod(c, lado); m = 4 * 3 // lado
        im = Image.open(f'{A}/g{k}.webp').convert('RGB').crop((s * L + m, r * L + m, s * L + L - m, r * L + L - m)).resize((360, 360), Image.LANCZOS)
        im.save(f'{R}/img/ygg/m/{n}.webp', quality=86, method=6); M[n] = [pt, en, t, w]; feitos.append(int(n))
json.dump(dict(sorted(M.items(), key=lambda x: int(x[0]))), open(F, 'w'), ensure_ascii=False, indent=0)
print(len(feitos), 'monstros', min(feitos), max(feitos))
