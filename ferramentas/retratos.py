#!/usr/bin/env python3
"""retratos.py <código> <pasta com as grelhas {id}.jpg> [id ...]      (correr na raiz do jogo)
Grelha 2x2 por kriger: só armadura | armadura+elmo / só elmo | original. Faz em img/av/:
  {id}_A<c>.webp   armadura nova, cabeça descoberta (inteira)
  {id}_x<c><c>.webp conjunto completo (inteira) e {id}_x<c>0.webp elmo com a roupa base (inteira)
  {id}_x<c>{1,2,3,u,c,s,v,y,n}.webp elmo novo com cada armadura dos outros conjuntos, já montado:
     apaga-se o cabelo que o elmo tapa (só onde é cabelo, para não comer a armadura) e desenha-se só o elmo e a cara.
  {id}_x{1,2,3,u,c,s,v,y,n,b}<c>.webp elmos dos outros conjuntos sobre a armadura nova, sem pontas da pele base nem fios soltos.
  (o «x» evita nomes que só mudam na maiúscula, que se perdem no Mac)
Escreve matrizes.json com AVM[id].<c> (do {id}_00 para {id}_A<c>), para os elmos dos outros conjuntos sobre a armadura nova."""
import sys, re, json, cv2, numpy as np
from PIL import Image
C, D = sys.argv[1], sys.argv[2]
IDS = sys.argv[3:] or ['m%d' % i for i in range(1, 9)] + ['f%d' % i for i in range(1, 8)]
CARECAS = {'m5', 'm6', 'm7', 'f5'}; AV = 'img/av/'; N = 300; sift = cv2.SIFT_create(4000, contrastThreshold=.008)
s = open('index.html', encoding='utf8').read(); AVM, _ = json.JSONDecoder().raw_decode(s[s.index('var AVM=') + 8:])
EL = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
H3 = lambda M: np.vstack([M, [0, 0, 1]])
def alinha(a, b, r=None):
    m = np.full((N, N), 255, np.uint8)
    if r: m[:] = 0; m[r[0]:r[1]] = 255
    (ka, da), (kb, db) = [sift.detectAndCompute(cv2.cvtColor(x, cv2.COLOR_RGB2GRAY), k) for x, k in ((a, m), (b, None))]
    mt = [p for p, q in cv2.BFMatcher().knnMatch(da, db, k=2) if p.distance < .8 * q.distance]
    M, inl = cv2.estimateAffinePartial2D(np.float32([ka[p.queryIdx].pt for p in mt]), np.float32([kb[p.trainIdx].pt for p in mt]), method=cv2.RANSAC, ransacReprojThreshold=2.5, maxIters=20000, confidence=.999)
    return M, int(inl.sum())
def warp(im, M, bv=cv2.BORDER_REPLICATE, fl=cv2.INTER_CUBIC): return cv2.warpAffine(im, M[:2], (N, N), flags=fl, borderMode=bv)
def frente(im):
    """máscara do que não é fundo (o fundo é o liso ligado às bordas de cima e dos lados)"""
    f = im.astype(np.float32); bg = np.median(np.concatenate([f[:60, :6].reshape(-1, 3), f[:60, -6:].reshape(-1, 3)]), 0)
    liso = ((np.abs(f - bg).max(2) < 20) & (cv2.cvtColor(im, cv2.COLOR_RGB2GRAY) > 14)).astype(np.uint8)
    n, lab = cv2.connectedComponents(liso, connectivity=4)
    b = set(np.unique(np.concatenate([lab[0], lab[:170, 0], lab[:170, -1]]))) - {0}
    fg = (~np.isin(lab, list(b))).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
    return np.isin(lab, [i for i in range(1, n) if st[i, 4] > 60]).astype(np.uint8)
def fundo(im, fg):
    """fundo liso reconstruído por trás da cabeça"""
    w = (cv2.erode(1 - fg, EL(5))).astype(np.float32); f = im.astype(np.float32)
    num = cv2.GaussianBlur(f * w[..., None], (0, 0), 28); den = cv2.GaussianBlur(w, (0, 0), 28)[..., None]
    return num / np.maximum(den, 1e-4)
mats = {}
for k in IDS:
    g = np.array(Image.open(f'{D}/{k}.jpg').convert('RGB')); h = g.shape[0] // 2; e = 4
    arm, amb, elm, ori = [np.array(Image.fromarray(g[y+e:y+h-e, x+e:x+h-e]).resize((N, N), Image.LANCZOS)) for y in (0, h) for x in (0, h)]
    base = np.array(Image.open(AV + k + '_00.webp').convert('RGB'))
    Ma, na = alinha(base, arm, (0, 190))
    c1 = alinha(elm, base); c2 = alinha(elm, ori); co = alinha(ori, base)
    Me, ne = (c1 if c2[1] < 8 or c1[1] > c2[1] else (H3(co[0]) @ H3(c2[0]), c2[1]))
    Me = H3(Me[:2]); rot = np.degrees(np.arctan2(Me[1, 0], Me[0, 0])); print(k, 'arm', na, '| elmo', c1[1], c2[1], co[1], 'esc', round(float(np.hypot(Me[0, 0], Me[1, 0])), 3), 'rot', round(float(rot), 1), 't', Me[:2, 2].round(1).tolist())
    # roupa = o que muda entre «armadura+elmo» e «só elmo»
    Mb, nb = alinha(amb, elm, (0, 170)); al2 = warp(amb, H3(Mb))
    df = cv2.GaussianBlur(np.abs(al2.astype(np.float32) - elm).max(2), (0, 0), 1.6)
    roupa = cv2.morphologyEx((df > 34).astype(np.uint8), cv2.MORPH_CLOSE, EL(9)); roupa[:120] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(roupa); roupa = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 500]).astype(np.uint8)
    roupa = cv2.dilate(roupa, EL(3))
    fe = frente(elm); cab = fe & (1 - roupa)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cab); cab = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    cab = cv2.morphologyEx(cab, cv2.MORPH_OPEN, EL(3))
    n, lab, st, _ = cv2.connectedComponentsWithStats(1 - cab, connectivity=4); cab |= np.isin(lab, [i for i in range(1, n) if st[i, 4] < 500]).astype(np.uint8)   # buracos na malha
    cab[:165] = cv2.morphologyEx(cab, cv2.MORPH_CLOSE, EL(9))[:165] & fe[:165]
    fb = frente(base); al = warp(elm, Me); fal = warp(fe, Me, cv2.BORDER_CONSTANT, cv2.INTER_NEAREST)
    ombros = warp(roupa, Me, cv2.BORDER_CONSTANT, cv2.INTER_NEAREST)
    cabelo = fb & (1 - cv2.erode(fal, EL(3))) & (1 - cv2.erode(ombros, EL(3))); cabelo[205:] = 0      # havia cabeça, e com o elmo é fundo
    cabelo = cv2.morphologyEx(cabelo, cv2.MORPH_OPEN, EL(5))
    if k in CARECAS: cabelo[142:] = 0
    if k == 'm8': cabelo[110:, 170:] = 0                                       # o cabelo dele é só atrás; à direita é barba e pele
    n, lab, st, _ = cv2.connectedComponentsWithStats(cabelo); cabelo = np.isin(lab, [i for i in range(1, n) if st[i, 1] < 140 and st[i, 4] > 60]).astype(np.uint8)   # só o que vem da cabeça; bainhas dos ombros não
    perto = cv2.dilate(ombros, EL(25))                                         # junto aos ombros: só com a cor do cabelo
    pal = lambda px: cv2.kmeans(px.astype(np.float32), 8, None, (3, 20, 1.), 2, cv2.KMEANS_PP_CENTERS)[2] if len(px) > 60 else None
    cv2.setRNGSeed(1); ch = base[(cabelo & (1 - perto)) > 0]; ph = pal(ch) if len(ch) > 250 and k not in CARECAS else None
    S = lambda im, n, q=88: Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(AV + k + n + '.webp', 'WEBP', quality=q, method=6)
    S(arm, '_A' + C); S(amb, f'_x{C}{C}'); S(elm, f'_x{C}0')
    toca = frente(elm)[0:2].any()
    for ar in '123ucsvyn':
        A = np.array(Image.open(AV + (f'{k}_0{ar}' if ar in '123' else f'{k}_A{ar}') + '.webp').convert('RGB'))
        a_, b_, c_, d_, tx, ty = AVM[k][ar]; M = np.array([[a_, c_, tx], [b_, d_, ty], [0, 0, 1.]]); T = M @ Me
        y0 = (T @ [150, 0, 1])[1]
        if toca and y0 > 0:                                                    # as hastes tocam no topo do painel: estica até à borda
            q = T @ [150, 170, 1]; z = q[1] / (q[1] - y0)
            T = np.array([[z, 0, q[0]*(1-z)], [0, z, q[1]*(1-z)], [0, 0, 1.]]) @ T
        fA = frente(A); bg = fundo(A, fA); wb = warp(base, M)
        igual = np.zeros((N, N), bool)                                         # é o mesmo cabelo do retrato base, com folga de uns píxeis
        for dy in range(-6, 7, 2):
            for dx in range(-6, 7, 2):
                igual |= cv2.GaussianBlur(np.abs(np.roll(wb, (dy, dx), (0, 1)).astype(np.float32) - A).max(2), (0, 0), 1.5) < 46
        W0 = lambda q: warp(q, M, cv2.BORDER_CONSTANT, cv2.INTER_NEAREST)
        cb = W0(cabelo); cb = cv2.dilate(cb, EL(9)).astype(bool); pt = W0(perto).astype(bool)
        queixo = int((M @ [150, 150, 1])[1]); ap = cb & igual & ~pt; ap[:queixo - 45] |= (cb & ~pt)[:queixo - 45]
        if ph is not None:
            yy = np.arange(N)[:, None] > queixo + 30; dist = np.abs(np.arange(N) - (M @ [150, 0, 1])[0])[None] > 75
            pa = pal(A[(fA > 0) & yy & dist]); f = cv2.GaussianBlur(A, (0, 0), 1.2).reshape(-1, 1, 3).astype(np.float32)
            dh, da = [np.sqrt(((f - q[None]) ** 2).sum(2)).min(1).reshape(N, N) for q in (ph, pa)]
            lum = A.max(2) > 70
            cor = cv2.GaussianBlur(((dh + 8 < da) & lum).astype(np.float32), (0, 0), 1.2) > .4
            ap &= dh < da + 20                                                 # nunca apaga o que tem claramente a cor da armadura
            if ar == 'y' and k in ('f6', 'm8'): ap |= cb & ~pt & (np.arange(N)[:, None] < queixo - 8); cor[:] = False; dh = dh + 60   # cabelo branco sobre pele branca: junto aos ombros não se mexe
            ap[:queixo - 45] |= (cb & ~pt)[:queixo - 45]; ap |= cb & pt & cor
            r_ = np.where(ap, 0, fA).astype(np.uint8); fino = (r_ > 0) & (cv2.morphologyEx(r_, cv2.MORPH_OPEN, EL(7)) == 0)
            ap |= fino & (cv2.dilate(cb.astype(np.uint8), EL(11)) > 0) & (dh < da + 6)      # fios finos soltos
        ap = cv2.morphologyEx(ap.astype(np.uint8), cv2.MORPH_CLOSE, EL(7)); ap = cv2.dilate(cv2.morphologyEx(ap, cv2.MORPH_OPEN, EL(3)), EL(3))
        # não abre buracos na armadura: o que se apaga tem de estar ligado ao fundo
        n, lab = cv2.connectedComponents(((ap > 0) | (fA == 0)).astype(np.uint8)); ap &= np.isin(lab, list(set(np.unique(np.concatenate([lab[0], lab[:120, 0], lab[:120, -1]]))) - {0})).astype(np.uint8)
        out = A.astype(np.float32); m = cv2.GaussianBlur(ap.astype(np.float32), (0, 0), .8)[..., None]; out = out * (1 - m) + bg * m
        # elmo e cara, com esbatimento em baixo (o pescoço passa para o da armadura)
        lim = (np.linalg.inv(Me) @ [150, 176, 1])[1]; ca = cab.astype(np.float32) * np.clip((lim - np.arange(N)) / 7, 0, 1)[:, None]
        al_ = np.clip(cv2.GaussianBlur(warp(ca, T, cv2.BORDER_REPLICATE, cv2.INTER_LINEAR), (0, 0), .7), 0, 1)[..., None]
        out = out * (1 - al_) + warp(elm, T).astype(np.float32) * al_
        # pontas soltas: bocados pequenos separados do corpo voltam a fundo
        fo = frente(np.clip(out, 0, 255).astype(np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(fo)
        solto = np.isin(lab, [i for i in range(1, n) if st[i, 4] < 900]).astype(np.uint8)
        f8 = np.abs(out - bg).max(2) > 14; n, lab, st, _ = cv2.connectedComponentsWithStats(f8.astype(np.uint8))
        solto |= np.isin(lab, [i for i in range(1, n) if st[i, 4] < 260]).astype(np.uint8)
        so = cv2.GaussianBlur(cv2.dilate(solto, EL(5)).astype(np.float32), (0, 0), .8)[..., None]
        so = so * (cv2.dilate((lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8), EL(3)) == 0)[..., None]
        S(out * (1 - so) + bg * so, f'_x{C}{ar}')
    # elmos dos outros conjuntos sobre a armadura nova
    fA = frente(arm); bg = fundo(arm, fA); T = H3(Ma); bb = np.median(base[:60, :8].reshape(-1, 3), 0)
    omb = cv2.dilate(ombros, EL(7)).astype(np.float32)
    for hh in '123ucsvynb':
        H = np.array(Image.open(AV + f'{k}_H{hh}.webp').convert('RGBA')).astype(np.float32); al_ = H[..., 3] / 255; hr = H[..., :3]
        pele = (np.abs(hr - base).max(2) < 40) & (omb > 0) & (np.arange(N)[:, None] > 128)          # pele e roupa do retrato base: fora
        pele = cv2.GaussianBlur(cv2.dilate(cv2.morphologyEx(pele.astype(np.uint8), cv2.MORPH_CLOSE, EL(5)), EL(3)).astype(np.float32), (0, 0), .8)
        al_ = al_ * (1 - pele)
        if k in CARECAS or k in ('m8', 'f3'):                                  # sem cabelo claro: a pele bege dos ombros reconhece-se pela cor
            xx = np.arange(N)[None]; yy = np.arange(N)[:, None]; r_, g_, b_ = [cv2.GaussianBlur(hr[..., i], (0, 0), 1) for i in range(3)]
            zona = (yy > 126) & ((xx > 205) if k == 'm8' else (xx > 212) if k == 'f5' else (np.abs(xx - 150) > 30))
            if hh == 'y': zona &= (yy > 150) if k in ('m8', 'f5') else (xx < 200)   # não come a borla do gorro
            bege = (r_ > 88) & (r_ - b_ > 22) & (r_ - g_ < 48) & (g_ > b_) & zona & (al_ > .02)
            if hh in 'ub' and k != 'm8': bege &= (yy > 142) | (r_ > 150)
            m_ = cv2.dilate(cv2.morphologyEx(bege.astype(np.uint8), cv2.MORPH_CLOSE, EL(9)), EL(7)); m_[:122] = 0
            al_ = al_ * (1 - cv2.GaussianBlur(m_.astype(np.float32), (0, 0), .8))
        if (k, hh) == ('m7', 'b'): al_[122:, :100] = 0                         # pele base que sobra ao lado dos cornos do Berserker
        if (k, hh) == ('m8', 'b'): al_[137:, 236:] = 0
        lis = cv2.GaussianBlur(hr, (0, 0), .8); verde = (lis[..., 1] - lis[..., 0] > 9) & (lis[..., 2] - lis[..., 0] > 9)                # o fundo é azul-esverdeado; as malhas são cinzentas
        fu = ((np.abs(lis - bb).max(2) < 20) & verde & (al_ > .05)).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(fu, connectivity=4)
        fu = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 60]).astype(np.uint8)   # fundo velho: usa-se o da armadura nova
        P_ = cv2.copyMakeBorder(np.dstack([hr, al_ * 255, fu * 255.]), 40, 0, 0, 0, cv2.BORDER_REPLICATE).astype(np.float32); T4 = T @ np.array([[1, 0, 0], [0, 1, -40], [0, 0, 1.]])
        W_ = lambda q: cv2.warpAffine(q, T4[:2], (N, N), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)       # só se prolonga para cima, nunca para os lados
        aw = W_(P_[..., 3]) / 255; rgb = W_(P_[..., :3] * (P_[..., 3:4] / 255)) / np.maximum(aw, 1e-3)[..., None]; a2 = np.clip(aw, 0, 1)[..., None]
        f2 = np.clip(cv2.GaussianBlur(W_(P_[..., 4]) / 255, (0, 0), .6), 0, 1)[..., None]
        out = arm * (1 - a2) + (rgb * (1 - f2) + bg * f2) * a2
        q2 = int((T @ [150, 172, 1])[1]); fora = (fA == 0) | (a2[..., 0] > .02) | (warp(cabelo, T, cv2.BORDER_CONSTANT, cv2.INTER_NEAREST) > 0); fora[:int((T @ [150, 132, 1])[1])] = True; fora[q2:] = False
        # cabelo da armadura nova que o elmo devia tapar e fios soltos: só na zona da cabeça
        f8 = (np.abs(out - bg).max(2) > 16).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(f8, connectivity=4)
        big = lab[min(N - 1, q2 + 60), 150] or 1 + np.argmax(st[1:, 4]); so = (np.isin(lab, [i for i in range(1, n) if i != big and st[i, 4] < 600]) & fora).astype(np.uint8)
        so = cv2.dilate(so, EL(5)) & (1 - cv2.dilate((lab == big).astype(np.uint8), EL(3))); so = cv2.GaussianBlur(so.astype(np.float32), (0, 0), .7)[..., None]
        out = out * (1 - so) + bg * so
        toca = lambda c: ((al_[:165, c] > .5) & (fu[:165, c] == 0)).sum() > 6   # o elmo toca na borda do retrato base: aproxima-se até lá, para não ficar cortado a direito
        xl = max(0, (T @ [2, 60, 1])[0]) if toca(2) else 0; xr = min(N, (T @ [297, 60, 1])[0]) if toca(297) else N
        if xr - xl < N - 1:
            z = N / (xr - xl); out = cv2.warpAffine(out.astype(np.float32), np.float32([[z, 0, -xl * z], [0, z, 0]]), (N, N), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        S(out, f'_x{hh}{C}')
    mats[k] = [round(float(v), 4) for v in (Ma[0, 0], Ma[1, 0], Ma[0, 1], Ma[1, 1], Ma[0, 2], Ma[1, 2])]
json.dump(mats, open(D + '/matrizes.json', 'w'))
