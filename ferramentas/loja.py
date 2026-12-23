"""Gera teste-loja.html = index.html atual + a Loja (pasta loja/). Uso: python3 ferramentas/loja.py
Cada troca tem de bater certo uma só vez; se falhar, o jogo mudou nesse sítio e é preciso acertar aqui."""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
rd=lambda p:open(p,encoding='utf-8').read()
s=rd('index.html')
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
def antes(a,t): R(a,t+a)
R('<head>','<head><meta name="robots" content="noindex,nofollow"><style>html{visibility:hidden}</style>')
i=s.index('</style>',s.index('.kcard')); s=s[:i]+rd('loja/loja.css')+s[i:]
antes('<script>\n(function(){\n"use strict";',rd('loja/guarda.html'))
antes('/* carta no estilo do Ozryn */\nfunction card(o)',rd('loja/loja.js'))
antes(' drakkar:{img:"img/npc/drakkar.webp"',rd('loja/npc.txt'))
antes('case "tab":TAB=d.t;',rd('loja/acoes.txt'))
R('var T={aldeia:','var T={loja:["Loja","Shop","ᚠ"],aldeia:')
R('var TICO={','var TICO={loja:"🛒",')
R('"cla","ranking","sagas"],badge=','"cla","ranking","loja","sagas"],badge=')
R('{saque:vSaque,porto:vPorto,','{loja:vLoja,saque:vSaque,porto:vPorto,')
R('(yuleOn()?.1:0),xpb:.08*(sp.xp||0)','(yuleOn()?.1:0)+(bstOn("ouro")?BST_X:0),xpb:.08*(sp.xp||0)+(bstOn("xp")?BST_X:0)')
R('function mkOk(it){return it&&','function mkOk(it){return it&&!(it.u&&UNIQ[it.u]&&UNIQ[it.u].jarl)&&')
R('refTick();wkTick();','refTick();wkTick();buyTick();')
R("</button>'+bufChips()+","</button>'+bstChips()+")
R('<span class="chip sol" title="','<span class="chip sol" data-a="tab" data-t="loja" style="cursor:pointer" title="')
R('''<div class="hav"><img src="'+avSrc(G.av,gearOf())+'"''','''<div class="hav'+(G.fr==="jarl"?" fj":"")+'"><img src="'+(G.fr==="jarl"?jbg(avSrc(G.av,gearOf())):avSrc(G.av,gearOf()))+'"''')
R('''<div class="kbi"><img src="'+avSrc(G.av,gearOf())+'" alt="">''','''<div class="kbi'+(G.fr==="jarl"?" fj":"")+'"><img src="'+(G.fr==="jarl"?jbg(avSrc(G.av,gearOf())):avSrc(G.av,gearOf()))+'" alt="">'+(G.fr==="jarl"?FRJ:"")+\'''')
R('''<div class="kimg"><img src="'+o.img+'" alt="" loading="lazy">'+''','''<div class="kimg'+(o.fr==="jarl"?" fj":"")+'"><img src="'+(o.fr==="jarl"?jbg(o.img):o.img)+'" alt="" loading="lazy">'+(o.fr==="jarl"?FRJ:"")+''')
R('card({nm:G.nome,','card({fr:G.fr,nm:G.nome,'); R('card({nm:r.nm,','card({fr:r.fr,nm:r.nm,'); R('card({nm:o.nm,lvl:o.lvl,','card({fr:o.fr,nm:o.nm,lvl:o.lvl,')
R('hgW:G.hgW||0,gift:','hgW:G.hgW||0,fr:G.fr||"",gift:')
R('hgW:+x.hgW||0};}).concat(botRows())','hgW:+x.hgW||0,fr:x.fr==="jarl"?"jarl":""};}).concat(botRows())')
open('teste-loja.html','w',encoding='utf-8').write(s); print('teste-loja.html feito',len(s))
