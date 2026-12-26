#!/usr/bin/env python3
"""arvore.py: monstros da Árvore de Yggdrasil, a partir de grelhas 3x3 do ChatGPT (cortadas no browser).
  arvore.py tirar pasta ficheiro...  -> img/ygg/m/<n>.webp, pasta/monstros.json e folhas para ver pasta/ver_<n>.jpg
  arvore.py juntar pasta             -> acrescenta a YGD e ATKI no index.html
"""
import sys, json, re, base64, os
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARMAS = {'kn', 'ax', 'sp', 'sw', 'cl', 'fi', 'ar', 'bi', 'cw', 'mg', 'ch', 'ma', 'to', 'pi', 're', 'rk', 'gp', 'co', 'te', 've', 'fo', 'fc', 'pa', 'mn', 'tc', 'al', 'ca', 'td', 'cc', 'rd'}

def tirar(p, fs):
    """junta os pedaços #S<seq>#...#E do browser; cada monstro vem como @n|pt|en|tipo|arma|<webp 360 em base64>@"""
    from PIL import Image
    ped = {}
    for f in fs:
        t = ''.join(x.get('text', '') for x in json.load(open(f)))
        for q, d in re.findall(r'#S(\d+)#(.*?)#E', t, re.S): ped[int(q)] = d
    falta = [i for i in range(min(ped), max(ped) + 1) if i not in ped]; assert not falta, falta
    fm = RAIZ + '/ferramentas/arvore.json'; M = json.load(open(fm)) if os.path.exists(fm) else {}; novos = []
    ult = {l.split('|')[0]: l for l in re.findall(r'@([^@]+)@', ''.join(ped[i] for i in sorted(ped)))}  # a última versão é que vale
    for n, l in ult.items():
        _, pt, en, t, w, d = l.split('|'); d = base64.b64decode(d); fi = f'{RAIZ}/img/ygg/m/{n}.webp'
        if n == '0': continue  # enchimento da grelha
        if n in M and os.path.exists(fi) and open(fi, 'rb').read() == d: continue
        M[n] = [pt, en, t, w]; novos.append(n); open(fi, 'wb').write(d)
    json.dump(M, open(fm, 'w'), ensure_ascii=False, indent=0)
    from PIL import ImageDraw
    for i in range(0, len(novos), 12):
        ver = Image.new('RGB', (1440, 1080)); dr = ImageDraw.Draw(ver)
        for j, n in enumerate(novos[i:i + 12]):
            x, y = j % 4 * 360, j // 4 * 360
            ver.paste(Image.open(f'{RAIZ}/img/ygg/m/{n}.webp').convert('RGB'), (x, y)); dr.text((x + 4, y + 2), n, fill='white', stroke_width=2, stroke_fill='black')
        ver.save(f'{p}/ver_{novos[i]}.jpg', quality=88)
    print(novos)

def bloco(s, k):
    i = s.index(k + '={') + len(k) + 1; o, fim = json.JSONDecoder().raw_decode(s[i:]); return i, i + fim, o

def juntar(p, de=1, ate=999):
    fi = RAIZ + '/index.html'; s = open(fi, encoding='utf8').read()
    i, j, D = bloco(s, 'YGD'); nomes = {v[0]: k for k, v in D.items()}; at = {}
    for n, (pt, en, t, w) in json.load(open(RAIZ + '/ferramentas/arvore.json')).items():
        if not de <= int(n) <= ate: continue
        assert t in 'ahm' and w in ARMAS, (n, t, w)
        assert nomes.get(pt, str(n)) == str(n), ('nome repetido', n, pt, nomes[pt])
        assert os.path.exists(f'{RAIZ}/img/ygg/m/{n}.webp'), n
        D[str(n)] = [pt, en, t]; nomes[pt] = str(n); at['ygg/m/%s' % n] = w
    D = dict(sorted(D.items(), key=lambda x: int(x[0])))
    dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
    s = s[:i] + dump(D) + s[j:]
    i, j, A = bloco(s, 'ATKI'); A.update(at); s = s[:i] + dump(A) + s[j:]
    open(fi, 'w', encoding='utf8').write(s); print(len(D), 'monstros')

if __name__ == '__main__':
    a = sys.argv; os.makedirs(a[2], exist_ok=True)
    {'tirar': lambda: tirar(a[2], a[3:]), 'juntar': lambda: juntar(a[2], *map(int, a[3:5]))}[a[1]]()
