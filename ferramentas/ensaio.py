#!/usr/bin/env python3
"""Faz ensaio.html a partir do index.html: mesma página, com a conta de quem entra, mas NADA fica gravado.
Bloqueia na rede todos os pedidos de escrita ao Supabase e guarda o armazenamento local só em memória."""
import sys
s = open('index.html', encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
TRAVA = '''<script>/* ENSAIO: nada é gravado */
/* só abre com ?abrir (ou ao recarregar): a app da Dock/ecrã principal guarda a última página e ficava presa aqui */
(function(){var q=/[?&]abrir\\b/.test(location.search),n=(performance.getEntriesByType&&performance.getEntriesByType("navigation")[0]||{}).type,f=null;try{f=sessionStorage.getItem("mk_ens");}catch(e){}
 if(q||(n==="reload"&&f)){try{sessionStorage.setItem("mk_ens","1");}catch(e){}if(q)history.replaceState(null,"",location.pathname);}else{window.stop&&window.stop();location.replace("./");}})();
(function(){var F=window.fetch.bind(window),J=function(x){return Promise.resolve(new Response(JSON.stringify(x),{status:200,headers:{"content-type":"application/json"}}));};window.__bloq=0;
 window.fetch=function(u,o){var url=String(u&&u.url||u),m=String(o&&o.method||u&&u.method||"GET").toUpperCase();
  if(/supabase\\.co\\/(rest|functions|storage|graphql)\\//.test(url)&&m!=="GET"&&m!=="HEAD"){window.__bloq++;if(/\\/rpc\\/hg_frasco/.test(url))return J({ok:true,ate:Date.now()+14400000});if(/\\/rpc\\/hg_atacar/.test(url))return J({ok:true});return J(/\\/rpc\\//.test(url)?null:[]);}
  return F(u,o);};
 var P=Storage.prototype,g=P.getItem,st=P.setItem,rm=P.removeItem,mem={};
 P.getItem=function(k){return this===window.localStorage&&k in mem?mem[k]:g.call(this,k);};
 P.setItem=function(k,v){if(this===window.localStorage&&!/^sb-/.test(k)){mem[k]=String(v);return;}st.call(this,k,v);};
 P.removeItem=function(k){if(this===window.localStorage&&!/^sb-/.test(k)){mem[k]=null;return;}rm.call(this,k);};
 P.clear=function(){};
 try{navigator.serviceWorker.register=function(){return new Promise(function(){});};}catch(e){}
 if(navigator.sendBeacon)navigator.sendBeacon=function(){return true;};
 addEventListener("DOMContentLoaded",function(){var d=document.createElement("div");d.innerHTML='ENSAIO · nada fica gravado · <a href="./" style="color:#fff;pointer-events:auto;text-decoration:underline">Voltar ao jogo</a>';d.style.cssText="position:fixed;left:0;right:0;top:0;z-index:99999;background:#9e2f24;color:#fff;text-align:center;font:600 13px sans-serif;padding:3px;pointer-events:none";document.body.appendChild(d);});
})();</script>'''
i = s.index('<head>') + 6
s = s[:i] + '<meta name="robots" content="noindex">' + TRAVA + s[i:]
import re
s = re.sub(r'var BUILD="[^"]*"', 'var BUILD="__ensaio"', s, count=1)
rep('HG_CD=10*60000;', 'HG_CD=10000;')
i = s.index('function verTick('); s = s[:i] + 'function verTick(){}\nfunction verTick_(' + s[i + len('function verTick('):]
rep('honra:x.hv===2&&x.hs===', 'h0:+x.honra||1000,honra:x.hv===2&&x.hs===')
i = s.index('function ligTick(f){'); j = s.index('\nfunction ligOf(', i)
s = s[:i] + '''function ligTick(){if(LIG.m||!RANK.rows)return;var a=RANK.rows.filter(function(r){return !r.bot&&r.lvl>=4;}).sort(function(a,b){return b.h0-a.h0;}),n=a.length;if(!n)return;LIG.m={};a.forEach(function(r,i){LIG.m[r.id]=i<Math.round(n/3)?4:i<Math.round(2*n/3)?2:0;});LIG.lo=0;LIG.wk=wkId(now());G.lgK=ligOf(RANK.uid);softRender();}''' + s[j:]
open('ensaio.html', 'w', encoding='utf-8').write(s); print('ensaio.html', len(s))
