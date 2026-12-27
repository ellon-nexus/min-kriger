#!/usr/bin/env python3
"""arvore_ordem.py : arruma os monstros de um mundo por zonas (para os vizinhos combinarem) e espelha uma parte ao acaso.
Uso: from arvore_ordem import arrumar, espelhar. O que já foi espelhado fica em ferramentas/arvore_espelho.json."""
import json, os, random, shutil
from PIL import Image, ImageOps
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = R + '/img/ygg/m/'
FA, FE = R + '/ferramentas/arvore.json', R + '/ferramentas/arvore_espelho.json'
le = lambda f, d: json.load(open(f)) if os.path.exists(f) else d
def grava(f, o): json.dump(o, open(f, 'w'), ensure_ascii=False, indent=0)
def arrumar(ordem):
    """ordem = números atuais pela ordem nova; ocupam os mesmos lugares, do mais baixo para o mais alto"""
    M, E = le(FA, {}), set(le(FE, [])); assert len(set(ordem)) == len(ordem); assert all(str(n) in M for n in ordem)
    lug = sorted(ordem); tmp = {}
    for n in ordem: shutil.move(f'{D}{n}.webp', f'/tmp/_{n}.webp'); tmp[n] = M.pop(str(n))
    E2 = {e for e in E if e not in ordem}
    for n, l in zip(ordem, lug):
        shutil.move(f'/tmp/_{n}.webp', f'{D}{l}.webp'); M[str(l)] = tmp[n]
        if n in E: E2.add(l)
    grava(FA, dict(sorted(M.items(), key=lambda x: int(x[0])))); grava(FE, sorted(E2))
def espelhar(nums, parte=.45, fora=(), semente=7):
    """espelha parte deles, sem deixar mais de 3 seguidos virados para o mesmo lado"""
    rd = random.Random(semente); E = set(le(FE, [])); seg = 0; ant = None; novos = []
    for n in sorted(nums):
        f = rd.random() < parte
        if f == ant and seg >= 3: f = not f
        if n in fora or n in E: f = n in E
        seg = seg + 1 if f == ant else 1; ant = f
        if f and n not in E: ImageOps.mirror(Image.open(f'{D}{n}.webp').convert('RGB')).save(f'{D}{n}.webp', quality=88, method=6); E.add(n); novos.append(n)
    grava(FE, sorted(E)); return novos
