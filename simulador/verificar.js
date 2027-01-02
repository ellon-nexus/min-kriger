// Verificação antes de publicar (19-12-2026).
// Uso: cd simulador && NODE_PATH=$(npm root -g) node verificar.js [gravacoes.json]
// gravacoes.json = lista com o campo "g" das gravações reais (select json_agg(data->>'g') from docs where col like 'data/users/%').
// Sem ficheiro, usa krigers novos nos níveis 5, 20, 40 e 60.
// Verifica: 1) nomes em maiúsculas usados mas nunca definidos; 2) o fim de cada atividade (missões D..SS, masmorra,
// Árvore, Yule, saque, treino, grutas) a ganhar e a perder; 3) todas as páginas e separadores, no PC e no telemóvel.
const fs = require('fs'), path = require('path'), http = require('http');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..');
let src = fs.readFileSync(process.env.HTML || path.join(ROOT, 'index.html'), 'utf8');
let falhas = 0;
function mal(t) { falhas++; console.log('✗ ' + t); }

// 1) constantes por definir
{
  const js = src.slice(src.lastIndexOf('<script>')).replace(/"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*'|\/\*[\s\S]*?\*\//g, m => m[0] === '/' ? '' : '""');
  const ids = new Set(js.match(/\b[A-Z][A-Z0-9_]{2,}\b/g));
  const ign = new Set(['JSON', 'MKSB', 'TODO', 'HEAD', 'JPEG']);
  for (const k of ids) {
    if (ign.has(k)) continue;
    const def = new RegExp('(?:var|let|const|function)\\s[^;]*?\\b' + k + '\\s*[=(,;]|[,{]\\s*' + k + '\\s*=|\\b' + k + '\\s*=[^=]').test(js);
    const usado = new RegExp('[^A-Za-z0-9_.]' + k + '[^A-Za-z0-9_:]').test(js);
    if (!def && usado) mal('constante usada mas não definida: ' + k);
  }
}

// 1b) perguntas de confirmação: ask(título, texto, botão, função[, perigo]). Sem o botão, aparece código no ecrã (frasco de proteção, 28-12-2026)
for (const m of src.matchAll(/(?<![\w.])(?<!function )ask\(/g)) {
  const args = []; let k = m.index + m[0].length, st = k, d = 0, q = null;
  for (; k < src.length; k++) {
    const c = src[k];
    if (q) { if (c === '\\') k++; else if (c === q) q = null; }
    else if (c === '"' || c === "'") q = c;
    else if ('([{'.includes(c)) d++;
    else if (')]}'.includes(c)) { if (!d) { args.push(src.slice(st, k)); break; } d--; }
    else if (c === ',' && !d) { args.push(src.slice(st, k)); st = k + 1; }
  }
  if (args.length < 4 || /^\s*function\b/.test(args[2])) mal('pergunta sem texto no botão, linha ' + src.slice(0, m.index).split('\n').length + ': ' + (args[0] || '').slice(0, 50));
}

src = src.replace('/* ============ arranque ============ */', 'window.__E=function(e){return eval(e)};\n/* ============ arranque ============ */')
  .replace('else gate(true)', 'else boot()')
  .replace('else if(window.MKSB&&MKSB.on)MKSB.ready.then(function(s){if(s)boot();else gate();});', 'else if(0){}');
const srv = http.createServer((q, r) => {
  let f = decodeURIComponent(q.url.split('?')[0]); if (f === '/') f = '/index.html';
  if (f === '/index.html') { r.writeHead(200, { 'content-type': 'text/html' }); return r.end(src); }
  fs.readFile(path.join(ROOT, f), (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200); r.end(d); } });
}).listen(0);

(async () => {
  const port = srv.address().port, b = await chromium.launch();
  const saves = process.argv[2] ? JSON.parse(fs.readFileSync(process.argv[2])) : null;
  for (const [w, h, mob] of [[1280, 900, 0], [390, 844, 1]]) {
    const p = await b.newPage({ viewport: { width: w, height: h }, isMobile: !!mob, hasTouch: !!mob });
    const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.goto('http://localhost:' + port + '/'); await p.waitForTimeout(1200);
    const lista = saves || [5, 20, 40, 60];
    for (const s of lista) {
      const r = await p.evaluate(([s, mob]) => __E(`(function(){var out=[],nm;
        function load(){if(typeof S==="number"){newGame("Teste","m1");G.lvl=S;G=migrate(G);}else G=migrate(JSON.parse(S));nm=G.nome;}
        var S=${JSON.stringify(s)};
        var acts=[]; [0,1,2,3,4,5].forEach(function(g){acts.push(["missão "+g,function(){var m=mkMission(g);if(g===5)m.sh=1;return {k:"mis",m:m};}]);});
        acts.push(["masmorra",function(){return {k:"dg",d:0,f:0,i:0};}],["masmorra chefe",function(){return {k:"dg",d:0,f:19,i:null};}],["Bastião",function(){return {k:"dg",d:6,f:0,i:0};}],["Bastião piso 49",function(){return {k:"dg",d:6,f:48,i:48};}],["Bastião chefe",function(){return {k:"dg",d:6,f:49,i:null};}],
          ["Hel",function(){return {k:"dg",d:7,f:0,i:0};}],["Hel chefe",function(){return {k:"dg",d:7,f:49,i:null};}],
          ["Árvore",function(){G.ygg=G.ygg||{r:1};return {k:"ygg",n:G.ygg.r||1};}],["Yule",function(){return {k:"yule",i:0};}],
          ["saque 8h",function(){return {k:"saq",h:8,v:0};}],["treino",function(){return {k:"train",attr:"for",n:1};}],
          ["gruta",function(){return {k:"raid",r:0,i:0,l:G.lvl};}]);
        var lr0=LR_W;if(hgFim("x")&&wkId(now())<52)out.push("regras das ligas cedo demais");LR_W=0;/* testa já as regras novas */
        var F0=fight;
        acts.forEach(function(a){[1,0].forEach(function(ganha){try{load();var nb=JSON.stringify((G.bats||[])[0]||0),nm_=JSON.stringify((G.msgs||[])[0]||0);
          fight=function(A,B,o){var r=F0(A,B,o);for(var i=0;i<60&&!!r.win!==!!ganha;i++)r=F0(A,B,o);return r;};
          var x=a[1]();x.start=now()-1e7;x.end=now()-1;G.act=x;finishAct();
          if(G.act)out.push(a[0]+(ganha?" ganha":" perde")+": a atividade não acabou");
          else if(JSON.stringify((G.bats||[])[0]||0)===nb&&JSON.stringify((G.msgs||[])[0]||0)===nm_)out.push(a[0]+(ganha?" ganha":" perde")+": sem relatório nem mensagem");
        }catch(e){out.push(a[0]+(ganha?" ganha":" perde")+": "+e.message);}});});
        fight=F0;
        load();var subs={tumulos:["DGSUB",["dg","ygg"]],cla:["CLSUB",["ini","chat","drak"]],mensagens:["MSUB",["msg","rep"]],forja:["FSUB",["forja","oficina"]]};
        ["aldeia","kriger","saques","tumulos","holmgang","porto","mensagens","cla","ranking","sagas","forja","eremita","mercador","loja","negro","saque","tita","sombras","estaleiro"].forEach(function(t){
          var vs=subs[t]?subs[t][1]:[null];vs.forEach(function(v){try{TAB=t;if(v)eval(subs[t][0]+"=v");render();}catch(e){out.push("página "+t+(v?"/"+v:"")+": "+e.message);}});});
        (function(){var a=NY_START,b=NY_END;NY_START=0;NY_END=9e15;[1,0].forEach(function(ganha){for(var i=0;i<12;i++){try{load();G.ny26={f:i,cd:0,n:0};PENDB=null;fight=function(A,B,o){var r=F0(A,B,o);r.win=!!ganha;return r;};var nk=nyK;nyK=function(){return .8;};var id=((G.bats||[])[0]||{}).id;nyFight();nyK=nk;fight=F0;
          if(((G.bats||[])[0]||{}).id===id)out.push("sombra "+(i+1)+": sem relatório");if(G.ny26.f!==i+(ganha?1:0))out.push("sombra "+(i+1)+": mês errado");TAB="sombras";render();}catch(e){fight=F0;out.push("sombra "+(i+1)+(ganha?" ganha":" perde")+": "+e.message);}}});NY_START=a;NY_END=b;PENDB=null;})();
        ["lvl","honra","hw","ligas","clas"].forEach(function(k){try{load();var lo=LIG.m,lw=LIG.wk,rr=RANK.rows;LIG.m={a:4,b:2,c:0};LIG.lo=0;LIG.s={4:{up:0,dn:1},2:{up:1,dn:1},0:{up:1,dn:0}};LIG.wk=wkId(now());RANK.rows=["a","b","c"].map(function(u,i){return {id:u,nm:u,lvl:9,xp:0,hw:i,honra:1000,tt:[],eq:[]};});TAB="ranking";RKMODE=k;var h=vRank();if(k==="ligas"&&RANK.db&&h.split('class="rklg"').length!==4)out.push("ranking das ligas: faltam ligas");render();LIG.m=lo;LIG.wk=lw;RANK.rows=rr;RKMODE="lvl";}catch(e){out.push("ranking "+k+": "+e.message);}});
        /* prémios do clã (28-12-2026): iguais para todos, peça só na 1.ª vitória, na melhor raridade do nível, nada se perde com o armazém cheio */
        [0,1].forEach(function(cheio){try{load();var jaTem=!!G.clcV;/* já a recebeu: dar-lha outra vez pode esgotar as peças que não tem */delete G.clcV;G.ygq=[];if(typeof S==="number"){G.clw={};CLCOMP.forEach(function(w){G.clw[w[0]]=1;});}var W=CLCOMP.filter(function(w){return (G.clw||{})[w[0]];}),z;if(cheio)while(freeSpot(z={t:"seal",k:"zz",n:1}))bagAdd(z);
          var ant={},n0=G.msgs.length,m0=(G.msgs[0]||{}).id,ob=G.bag.concat(SLOTS.map(function(k){return G.eq[k];})).filter(Boolean);ob.forEach(function(i){ant[i.id]=1;});var us=ob.map(function(i){return i.u;});var p0=G.ouro;clComp();clComp();
          var nv=G.bag.filter(function(i){return i.t==="eq"&&!ant[i.id];}).concat(G.ygq.filter(function(e){return e.it;}).map(function(e){return e.it;})),fw=W.filter(function(w){return w[2];}).length;
          if(nv.length!==fw)out.push("compensação do clã: "+nv.length+" peças em vez de "+fw);nv.forEach(function(i,a){if(!canUse(i)||i.l!==G.lvl)out.push("compensação do clã: peça que não se pode usar");if(!jaTem&&i.u&&(us.indexOf(i.u)>=0||nv.some(function(j,b){return b!==a&&j.u===i.u;})))out.push("compensação do clã: peça repetida "+i.u);});
          if(((G.msgs[0]||{}).id!==m0)!==!!W.length)out.push("compensação do clã: mensagem a mais ou a menos");if(G.ouro-p0!==W.reduce(function(a,w){return a+CLPRATA[w[1]]*(w[2]?1:.5);},0))out.push("compensação do clã: prata errada");
        }catch(e){out.push("compensação do clã: "+e.message);}});
        try{load();var vis={};CLGOD.forEach(function(x,g){var i=clPiece(g),c=(i.u||i.st)+i.s;if(!i.s||(i.u&&!UNIQ[i.u]))out.push("clã "+g+": peça desconhecida");if(vis[c])out.push("clã "+g+": peça repetida");vis[c]=1;});}catch(e){out.push("peças do clã: "+e.message);}
        (function(){for(var g=0;g<CLGOD.length;g++)[1,0].forEach(function(fw){try{load();var cheio=g%2,velhas={};G.bag.forEach(function(i){velhas[i.id]=1;});if(cheio){var z;while(freeSpot(z={t:"seal",k:"zz",n:1}))bagAdd(z);}else G.bag=[];G.ygq=[];
          var p0=G.ouro,s0=G.sol||0,rw=clPay(g,!!fw),k=fw?2:1,q=function(t_){return countOf(t_[0],t_[1])-(q0[t_[0]]||0)+G.ygq.reduce(function(a,e){return a+(e.st&&e.st[0]===t_[0]?e.st[2]:0);},0);},q0={},its=G.bag.filter(function(i){return i.t==="eq";}).concat(G.ygq.filter(function(e){return e.it;}).map(function(e){return e.it;}));if(cheio)its=its.filter(function(i){return !velhas[i.id];});
          if(cheio)q0={};var sl=q(["seal","s"]),em=q(["embr","e"]);
          if(G.ouro-p0!==CLPRATA[g]*k||G.sol-s0!==(fw?Math.max(10,CLSOL[g]*2):5))out.push("clã "+g+": prata ou Pedras do Sol erradas");
          if(!cheio&&(sl!==CLSELO[g]*k||em!==CLEMB[g]*k)||cheio&&(sl<CLSELO[g]*k||em<CLEMB[g]*k))out.push("clã "+g+": materiais errados "+sl+"/"+em);
          if(its.length!==(fw?1:0))out.push("clã "+g+": peças a mais ou a menos");
          if(fw){var x=its[0],y=clPiece(g);["s","d","a","b","q","l","u","st"].forEach(function(f){if(JSON.stringify(x[f])!==JSON.stringify(y[f]))out.push("clã "+g+": peça com sorte em "+f);});if(x.l!==G.lvl||!canUse(x)||x.q!==Math.min(g>5?5:4,qMax(G.lvl)))out.push("clã "+g+": peça que não se pode usar");}
        }catch(e){out.push("prémio do clã "+g+": "+e.message);}});})();
        /* Loja (02-01-2027): 5 de cada por dia, paga o certo, só épico para cima, e os três itens fora do mercado negro */
        try{load();TAB="loja";render();G.lj=null;G.bag=[];G.sol=100;LJQ={};["embr","seal","chis"].forEach(function(k){var o=LJ[k],s0=G.sol,c0=countOf(k,o.k);LJQ[k]=3;ljBuy(k,true);if(countOf(k,o.k)-c0!==3||s0-G.sol!==(BETA?0:3*o.p))out.push("loja "+k+": compra errada");LJQ[k]=9;ljBuy(k,true);ljBuy(k,true);if(countOf(k,o.k)-c0!==5||s0-G.sol!==(BETA?0:5*o.p)||ljLeft(k)!==0)out.push("loja "+k+": passou o limite do dia");if(mkOk({t:k,k:o.k,n:1}))out.push("loja "+k+": ainda se vende no mercado negro");});
          G.shop=null;solShop();if(ljLeft("embr")!==0)out.push("loja: renovar devolveu o limite");G.lj.d="x";if(ljLeft("embr")!==5)out.push("loja: o limite não volta no dia seguinte");
          for(var i=0;i<30;i++){G.shop=null;var sp=solShop();if(sp.length<(qMax(G.lvl)>=3?2:0))out.push("loja: peças a menos");sp.forEach(function(x){if(x.q<3||!canUse(x))out.push("loja: peça errada q"+x.q);});}
          load();G.lj=null;G.sol=100;LJQ={};G.bag=G.bag.filter(function(i){return i.t!=="seal";});var z;while(freeSpot(z={t:"seal",k:"zz",n:1}))bagAdd(z);ljBuy("seal",true);if(G.sol!==100||ljLeft("seal")!==5)out.push("loja: cobrou com o armazém cheio");}catch(e){out.push("loja: "+e.message);}
        /* duelos (29-12-2026): vida igual à da ficha nos dois lados, 10 rondas no máximo, e os números da ficha sempre sem poções */
        try{load();if(G.lvl>=4){var bo=bufOn;[0,1].forEach(function(pot){bufOn=function(k){return pot&&!NOBUF?true:false;};var po=potOn;potOn=function(){return !!pot;};HGCUR=null;G.act=null;G.hgT=0;G.hgv=2;var me=hgMe(),o=hgCards()[0],oh=o.hp,rr=stRows();
          if(rr[0][1].indexOf(F(me.hp))!==0||rr[2][1].indexOf(F(me.arm))!==0||rr[3][1].indexOf(F(power(me)))!==0)out.push("ficha: números diferentes dos do Holmgang");if(!!pot!==rr[0][1].indexOf("potv")>=0)out.push("ficha: parte das poções errada");
          TAB="kriger";render();TAB="holmgang";render();doHolm(0);var bt=G.bats[0]&&G.bats[0].bt,lg=G.bats[0].log.filter(function(x){return /^[0-9]+[.]/.test(x.x||"");}),R=parseInt(lg[lg.length-1].x,10);
          if(!bt||bt.ma!==me.hp||bt.mb!==oh)out.push("duelo: vida diferente da ficha");if(R>10)out.push("duelo: "+R+" rondas");potOn=po;});bufOn=bo;}}catch(e){out.push("duelo: "+e.message);}
        /* honra pelo lugar na liga (29-12-2026): quem vence tira ao outro o mesmo que ganha; guerreiros da aldeia com valores fixos */
        try{load();if(G.lvl>=4){var lm=LIG.m,lk_=LIG.wk,rr_=RANK.rows,F1=fight,ids=[1,2,3,4,5,6,7].map(function(i){return "0000000"+i+"-0000-4000-8000-000000000000";});LIG.m={};ids.forEach(function(u){LIG.m[u]=2;});LIG.lo=0;LIG.wk=wkId(now());var sn=hgMe();sn.v=VG_V;
          RANK.rows=ids.map(function(u,i){return {id:u,nm:"K"+i,av:G.av,g:null,lvl:G.lvl,xp:0,hw:i===6?0:60-i,honra:1000,tt:[],eq:[],snap:sn};});HGP.m={};
          var q=ids.map(function(u){var x=hgStake(hgRival(u));return x.w+"/"+x.l;}).join(" ");if(q!=="12/6 10/5 8/4 6/3 6/3 2/1 2/1")out.push("honra pelo lugar errada: "+q);
          [1,0].forEach(function(g){fight=function(A,B,o){var r=F1(A,B,o);r.win=!!g;return r;};
            G.hgv=2;G.act=null;G.hgT=0;G.hgS=0;G.honra=1000;G.hw=50;var o=hgRival(ids[0]);doHolm0(o);if(G.honra!==(g?1012:994)||G.bats[0].hgp!==(g?12:6))out.push("honra contra o 1.º errada: "+G.honra);
            [0,1,2].forEach(function(k){G.hgT=0;G.hgS=0;G.honra=1000;var b=hgGhost(k,hgMe());b.k=k;b.p=HG_P[k];doHolm0(b);var e=1000+(g?[2,4,8][k]:-[1,2,2][k]);if(G.honra!==e)out.push("honra do guerreiro da aldeia "+k+": "+G.honra+" em vez de "+e);});});
          fight=F1;TAB="holmgang";render();LIG.m=lm;LIG.wk=lk_;RANK.rows=rr_;HGCUR=null;}}catch(e){out.push("honra: "+e.message);}
        /* recompensas de 29-12-2026: refinados, prémio da Árvore de 7 em 7, 3 lotes de recursos no Mercador, nada se perde com o armazém cheio */
        (function(){var F2=fight,win=function(A,B,o){var r=F2(A,B,o);r.win=true;return r;},rfn=function(){return REFK.reduce(function(a,k){return a+countOf("mat",k);},0)+(G.ygq||[]).reduce(function(a,e){return a+(e.st&&REFK.indexOf(e.st[1])>=0?e.st[2]:0);},0);},tem=function(t_,k){return countOf(t_,k)+(G.ygq||[]).reduce(function(a,e){return a+(e.st&&e.st[0]===t_?e.st[2]:0);},0);};
         [0,1].forEach(function(cheio){try{var enche=function(){if(cheio){var z;while(freeSpot(z={t:"seal",k:"zz",n:1}))bagAdd(z);}},go=function(a,nm,mn,mx){load();G.ygq=[];enche();var r0=rfn(),s0=tem("seal","s"),e0=tem("embr","e");fight=win;a.start=now()-1e7;a.end=now()-1;G.act=a;finishAct();fight=F2;var d=rfn()-r0;if(d<mn||d>mx)out.push(nm+": "+d+" refinados");return [tem("seal","s")-s0,tem("embr","e")-e0];};
          go({k:"dg",d:0,f:3,i:0},"piso de masmorra",1,1);var bs=go({k:"dg",d:0,f:19,i:null},"chefe de masmorra",3,3);if(bs[0]!==1||bs[1]!==1)out.push("chefe de masmorra: Selo "+bs[0]+" e Pedra do Ferreiro "+bs[1]);
          [[0,0,0],[2,0,0],[3,0,1],[4,1,1],[5,2,2]].forEach(function(x){load();var m=mkMission(x[0]);go({k:"mis",m:m},"missão "+GR[x[0]],x[1],x[2]);});
          [[1,0],[2,0],[4,1],[8,1]].forEach(function(x){go({k:"saq",h:x[0],v:0},"saque "+x[0]+"h",x[1],x[1]);});}catch(e){fight=F2;out.push("refinados: "+e.message);}});
         var rn_=render;try{load();render=function(){};/* sem render: as prendas em espera da conta davam prata a meio do teste */G.bag=[];G.ouro=3*(LING_V+LING_F)+7;lingMake(9);if(countOf("ling","p")!==3||G.ouro!==7)out.push("lingote: fundir errado");lingTrade(9);if(countOf("ling","p")!==0||G.ouro!==7+3*LING_V)out.push("lingote: trocar errado");closeModal();}catch(e){out.push("lingote: "+e.message);}render=rn_;
        try{load();render=function(){};var mk_=mesaKeys();if(mk_.length<23||mk_.some(function(k){return UNIQ[k].my||UNIQ[k].ev;}))out.push("mesa: lista errada");if(G.lvl>=36){mk_.forEach(function(k){var s_=UNIQ[k].s;G.bag=[];addStack("mat",RSLOT[s_],MESA_R);addStack("mat","ambar",MESA_A);addStack("ling","p",1);mesaMake(k);var e_=G.bag.filter(function(x){return x.t==="eq";});if(e_.length!==1||e_[0].u!==k||e_[0].q!==4||countOf("ling","p")||countOf("mat",RSLOT[s_]))out.push("mesa: "+k);});}render=rn_;TAB="forja";FSUB="mesa";render();FSUB="forja";closeModal();}catch(e){out.push("mesa: "+e.message);}render=rn_;
         try{load();var pa=0;for(var n=YG_N;n<=YG_T;n++){var f=ygFoe(n),q=power(f.E);if(!(q>pa)||!f.E.nm||(n>YG_N&&!ATK_S[atkB({img:f.img})]))out.push("Árvore: combate "+n+" mal feito");pa=q;}for(n=YG_N+1;n<=YG_T;n++){load();G.bag=[];G.ygq=[];var ty=G.titles?G.titles.length:0;ygPrize(n);var ny_=G.bag.filter(function(x){return x.t==="eq"&&x.q===5;}).length;if(ny_!==1||countOf("seal","y")!==(n===YG_T?3:1)||ownN("topo_arma")!==(n===YG_T?1:0)||(G.titles||[]).length-ty!==(n===YG_T?1:0))out.push("Árvore: prémio "+n+" errado");}
          load();G.bag=[];var fi=mkMythic(80,"valq_anel",0);fi.f=5;bagAdd(fi);sealSet("");USEEMB=false;var f0=failP(fi);addStack("seal","y",9);sealSet("y");if(Math.abs(failP(fi)-f0/2)>.001)out.push("selo da Árvore não corta a falha");var sy=G.bag.filter(function(x){return x.k==="y";})[0];sell(sy.id,true);if(countOf("seal","y")!==9||mkOk(sy))out.push("selo da Árvore vendeu-se");var mr=Math.random;try{Math.random=function(){return 0;};G.ouro=1e9;BMATS.concat(["aco","couro","teixo","marfim"]).forEach(function(m){addStack("mat",m,900);});doForge(fi.id);}finally{Math.random=mr;}if(!findItem(fi.id)||countOf("seal","y")!==8)out.push("selo da Árvore não protegeu");sealSet("");closeModal();ANVIL=null;FRES=null;}catch(e){out.push("Árvore (fim): "+e.message);}
         try{load();var pz=[];for(var n=1;n<=111;n++){var f=ygFoe(n);if(f.p&&!f.g)pz.push(n);}if(pz.join()!=="7,14,21,28,35,42,49,50,56,63,70,77,84,91,98,100,105")out.push("Árvore: prémios em "+pz.join());
          [[50,0],[100,0],[105,0],[106,1],[110,1],[111,0],[217,1]].forEach(function(x){load();G.yg7V=0;G.ygcV=1;G.ygg={r:x[0],max:x[0]-1,cd:0};var q0=G.msgs.length?G.msgs[0].id:0,so=G.sol||0;ygSete();ygSete();var got=(G.msgs.length?G.msgs[0].id:0)!==q0;if(got!==!!x[1])out.push("Árvore: acerto no combate "+x[0]);});
          [[49,0],[50,1],[99,0],[100,1]].forEach(function(x){load();G.sol=0;ygPrize(x[0]);if(G.sol!==x[1])out.push("Árvore: Pedra do Sol errada no combate "+x[0]);});
          [[1,7],[7,7],[8,14],[49,49],[50,50],[51,56],[99,100],[101,105],[106,111]].forEach(function(x){if(ygNextP(x[0])!==x[1])out.push("Árvore: próximo prémio depois do "+x[0]);});
          load();G.shop=null;for(var i=0;i<20;i++){G.shop=null;var l=matShop().filter(function(o){return BMATS.indexOf(o.k)>=0;}),u={};l.forEach(function(o){u[o.k]=1;});if(l.length!==3||Object.keys(u).length!==3){out.push("Mercador: "+l.length+" lotes de recursos");break;}}
          if(ligPr().length<5||wkPrz(4).indexOf("5 · 3 · 2")<0||wkPrz(2).indexOf("refin")>=0)out.push("prémio de Valhalla");}catch(e){out.push("Árvore e Mercador: "+e.message);}})();
        /* Contrato do Rei e compensação das masmorras (29-12-2026) */
        var kw2=KC_W2;KC_W2=1e9;/* regras antigas */
        [0,1].forEach(function(cheio){try{load();G.lvl=Math.max(6,G.lvl);G.act=null;/* a gravação pode ter uma missão já acabada, que contaria também */G.kc=null;G.ygq=[];if(cheio){var z;while(freeSpot(z={t:"seal",k:"zz",n:1}))bagAdd(z);}var i;for(i=0;i<5;i++)kcHit("dg");for(i=0;i<10;i++)kcHit("hg");for(i=0;i<14;i++)kcHit("mis");TAB="aldeia";render();if(G.kc.a)out.push("contrato: arca antes do tempo");
          G.act={k:"mis",m:mkMission(0),start:now()-9e6,end:now()-1};finishAct();kcHit("mis");if(G.kc.a!==1||!G.kc.d)out.push("contrato: não ficou cumprido");render();G.kc.w--;kc();if(G.kc.a!==1||G.kc.d||Object.keys(G.kc.n).length)out.push("contrato: a arca perdeu-se na mudança de semana");
          G.kc.a=3;var so=G.sol||0,tot_=function(f){return G.bag.concat((G.ygq||[]).map(function(e){return e.st?{t:e.st[0],k:e.st[1],n:e.st[2],l:e.st[3]}:{};})).filter(f).reduce(function(a,x){return a+(x.n||0);},0);},fr=function(x){return REFK.indexOf(x.k)>=0;},fu=function(x){return x.t==="rune";},fs=function(x){return x.t==="seal"&&x.k==="s";},a0=tot_(fr),b0=tot_(fu),c0=tot_(fs);
          KC_ARC.forEach(function(A){kcOpen(A[0]);});kcOpen("sol");if(G.kc.a!==0||(G.sol||0)-so!==5||tot_(fr)-a0!==5||tot_(fu)-b0!==3||tot_(fs)-c0!==1)out.push("contrato: arcas erradas "+[G.kc.a,(G.sol||0)-so,tot_(fr)-a0,tot_(fu)-b0,tot_(fs)-c0].join("/"));
          G.dgc29=0;var nw=DG().won.filter(Boolean).length;a0=tot_(fr);c0=tot_(fs);dgComp29();dgComp29();if(tot_(fr)-a0!==5*nw||tot_(fs)-c0!==nw)out.push("compensação das masmorras errada");TAB="mensagens";render();}catch(e){out.push("contrato: "+e.message);}});
        KC_W2=0;/* contrato mais longo (31-12-2026): arcas novas, sem Pedras do Sol; as antigas abrem-se primeiro */
        [0,1].forEach(function(cheio){try{load();G.lvl=Math.max(6,G.lvl);G.act=null;G.ygq=[];G.kc={w:wkId(now()),n:{},d:0,a:1};if(cheio){var z;while(freeSpot(z={t:"seal",k:"zz",n:1}))bagAdd(z);}
          Object.keys(KC_N2).forEach(function(k){for(var i=0;i<KC_N2[k];i++){if(k==="mis"&&i===KC_N2[k]-1&&G.kc.d)out.push("contrato novo: cumprido cedo demais");kcHit(k);}});if(G.kc.b!==1||G.kc.a!==1||!G.kc.d)out.push("contrato novo: não ficou cumprido");TAB="aldeia";render();
          var so=G.sol||0;kcOpen("ferr");if(G.kc.a!==1||G.kc.b!==1)out.push("contrato novo: arca antiga trocada");kcOpen("sol");if((G.sol||0)-so!==5||G.kc.a!==0)out.push("contrato novo: arca antiga perdida");kcOpen("sol");if((G.sol||0)-so!==5||G.kc.b!==1)out.push("contrato novo: deu Pedras do Sol");
          G.kc.b=3;var T_=function(t,k,l){return G.bag.concat((G.ygq||[]).map(function(e){return e.st?{t:e.st[0],k:e.st[1],n:e.st[2],l:e.st[3]}:{};})).filter(function(x){return x.t===t&&(!k||x.k===k)&&(!l||x.l===l);}).reduce(function(a,x){return a+(x.n||0);},0);},R_=function(){return REFK.reduce(function(a,k){return a+T_("mat",k);},0);},
           q0=[R_(),T_("seal","s"),T_("rune",null,3),T_("embr","e"),T_("chis","c")];KC_ARC2.forEach(function(A){kcOpen(A[0]);});var q1=[R_(),T_("seal","s"),T_("rune",null,3),T_("embr","e"),T_("chis","c")].map(function(x,i){return x-q0[i];}).join("/");if(q1!=="10/1/3/3/2"||G.kc.b!==0)out.push("contrato novo: arcas erradas "+q1);render();}catch(e){out.push("contrato novo: "+e.message);}});KC_W2=kw2;
        /* páginas do armazém à venda (31-12-2026): 10, 20 e 50 Pedras do Sol, 50 espaços cada, nada se perde */
        try{load();KY().v=1;G.act=null;TAB="kriger";G.bpx=0;var nb=G.bag.length,ids0=G.bag.map(function(x){return x.id+":"+x.x+","+x.y;}).join(),z,ench=function(){var n=0;while(freeSpot(z={t:"seal",k:"zz",n:1})){bagAdd(z);z.id=G.nid++;n++;}return n;};ench();
          G.sol=9;closeModal();CONF=null;bagBuy();if(CONF||$("modal"))out.push("armazém: deixou comprar sem Pedras");[10,20,50].forEach(function(c,i){G.sol=c+3;render();if(!document.querySelector('[data-a="bagadd"]'))out.push("armazém: falta o +");CONF=null;bagBuy();var f=CONF;CONF=null;closeModal();f();f();if(G.sol!==3||bagPages()!==3+i)out.push("armazém: compra errada "+[c,G.sol,bagPages()].join("/"));if(ench()!==50)out.push("armazém: a página nova não tem 50 espaços");
            for(var q=0;q<bagPages();q++){BPG=q;render();}});
          CONF=null;bagBuy();if(CONF||bagPages()!==5||document.querySelector('[data-a="bagadd"]'))out.push("armazém: vende páginas a mais");if(G.bag.slice(0,nb).map(function(x){return x.id+":"+x.x+","+x.y;}).join()!==ids0)out.push("armazém: mexeu nos itens");
          var u={};G.bag.forEach(function(x){var t_=size(x);for(var a=0;a<t_[1];a++){var k=x.x+","+(x.y+a);if(u[k])out.push("armazém: dois itens na mesma casa");u[k]=1;}});G=migrate(JSON.parse(JSON.stringify(G)));if(bagPages()!==5)out.push("armazém: as páginas perdem-se ao gravar");BPG=0;}catch(e){out.push("armazém: "+e.message);}
        /* Jötunn às 6h de Lisboa e honra dos últimos da liga (31-12-2026) */
        try{[["2027-01-06T05:59:00Z",""],["2027-01-06T06:00:00Z","2027-01-06"],["2027-01-06T23:59:00Z","2027-01-06"],["2027-01-07T12:00:00Z",""],["2027-07-07T04:59:00Z",""],["2027-07-07T05:00:00Z","2027-07-07"]].forEach(function(x){var g=titaDk(Date.parse(x[0]));if(g!==x[1])out.push("Jötunn às "+x[0]+": «"+g+"»");});if(titaDia(Date.parse("2027-01-06T01:00:00Z"))!=="2027-01-06")out.push("Jötunn: titaDia");
          load();var l0=[LIG.m,LIG.wk,LIG.lo,RANK.rows,RANK.uid];RANK.uid="eu";LIG.wk=wkId(now());LIG.lo=4;LIG.m={eu:4};RANK.rows=[];var rid=function(i){return "0000000"+i+"-0000-0000-0000-000000000000";};for(var i=0;i<8;i++){LIG.m[rid(i)]=4;RANK.rows.push({id:rid(i),nm:"r"+i,lvl:9,hw:900-i*100,honra:1000});}G.hw=1e4;
          var hv=[0,1,2,3,5,6,7].map(function(i){var z=hgStake({id:rid(i),p:.5});return z.w+"/"+z.l;}).join(" ");if(hv!=="10/5 8/4 6/3 6/3 4/2 2/1 2/1")out.push("honra por lugar: "+hv);LIG.m=l0[0];LIG.wk=l0[1];LIG.lo=l0[2];RANK.rows=l0[3];RANK.uid=l0[4];}catch(e){out.push("Jötunn/últimos: "+e.message);}
        /* treino amigável no clã: nada pode mudar na gravação */
        try{load();var cd0=CLAN.doc,rr0=RANK.rows,ru0=RANK.uid,H_=hgMe();RANK.uid="eu";RANK.rows=[{id:"ele",nm:"Rival",lvl:G.lvl,av:"m1",honra:1000,hw:5,tt:[],eq:[],snap:Object.assign({},H_)}];CLAN.doc={id:"x",nm:"C",jarl:"eu",mem:{eu:{nm:G.nome,lvl:1},ele:{nm:"Rival",lvl:1}}};
          var st0=JSON.stringify([G.honra,G.hw,G.hgW,G.hgL,G.hgS,G.hgT,G.ouro,G.xp,G.kc,G.dq,(G.bats||[]).length,G.msgs.length,G.nid,G.act]);clTreino("ele");if(!TRB||!$("battle"))out.push("treino: não abriu a luta");btSkip();closeBattle();clTreino("eu");clTreino("fora");
          if(TRN.ele.n!==1)out.push("treino: contas erradas");if(JSON.stringify([G.honra,G.hw,G.hgW,G.hgL,G.hgS,G.hgT,G.ouro,G.xp,G.kc,G.dq,(G.bats||[]).length,G.msgs.length,G.nid,G.act])!==st0)out.push("treino: mexeu na gravação");TRN={};CLAN.doc=cd0;RANK.rows=rr0;RANK.uid=ru0;}catch(e){out.push("treino no clã: "+e.message);}
        /* guerra de clãs (31-12-2026): página em todos os estados, desafio, prémio igual para todos e uma só vez, nada se perde com o armazém cheio */
        (function(){var g0=[GW.d,GW.sel,GW.lado,GW.t,GW.busy,CLAN.doc,CLAN.t,CLSUB,RANK.uid,window.MKSB,RANK.db,clanLoad,chatLoad];try{load();G.act=null;G.lvl=Math.max(20,G.lvl);var nd_=function(){return {then:function(){return this;},"catch":function(){return this;}};},dc_={get:nd_,set:nd_,limit:function(){return dc_;},orderBy:function(){return dc_;},where:function(){return dc_;},doc:function(){return dc_;}};RANK.db={doc:function(){return dc_;},collection:function(){return dc_;}};clanLoad=function(){};chatLoad=function(){};RANK.uid="eu";GW.t=9e15;GW.tt=9e15;GW.busy=0;G.cla="x";CLAN.t=9e15;CLAN.doc={id:"x",nm:"C",tag:"C",jarl:"eu",off:{},mem:{eu:{nm:G.nome,lvl:G.lvl,pw:1}},seen:{},t0:1,cap:30};
          var H=hgMe(),av=["m1","m2","m3","m4","m5","m6","m7","m8","f1","f2","f3","f4","f5","f6","f7"],fila=function(q,n,mul){var r=[];for(var i=0;i<n;i++){var s=JSON.parse(JSON.stringify(H));s.hp=Math.round(s.hp*mul);if(mul<1&&s.d)s.d=s.d.map(function(x){return x*.05;});r.push({k:i===0&&q==="a"?"eu":q+i,nm:q+i,av:av[i%15],g:null,l:G.lvl,f:1,v:i<n/3?3:i<n*2/3?2:1,s:s});}return r;};
          av.forEach(function(a){["s","a","h","d"].forEach(function(p){if(!GWE[a+"_"+p])out.push("guerra: falta a figura "+a+"_"+p);});});
          var mk=function(na,nb,ini,x,res,insc){var n=now();return {agora:n,dif:0,insc:insc||null,pronta:19,fim:[],g:ini==null?null:{id:1,l:"a",pri:"a",ini:n-ini*36e5,meio:n-ini*36e5+864e5,fim:n-ini*36e5+1728e5,res:res||null,na:na,nb:nb,ia:{nm:"C",look:{}},ib:{nm:"R",look:{},bot:1},fa:fila("a",na,1),fb:fila("b",nb,.05),x:x||[]}};},ver=function(d,o){GW.d=d;GW.sel=o||null;GW.lado=null;TAB="cla";CLSUB="guerra";render();var el=document.querySelector(".gwfd");if(d.g&&(!el||el.querySelectorAll(".gwk").length!==d.g.na+d.g.nb))out.push("guerra: faltam figuras no campo");if(document.documentElement.scrollWidth>innerWidth+1)out.push("guerra: página larga demais");if(d.g){var gl_=document.querySelectorAll(".gwl");if(gl_.length!==2||gl_[0].children.length!==d.g.na||gl_[1].children.length!==d.g.nb||gl_[0].querySelectorAll("i").length!==3*d.g.na)out.push("guerra: lista dos membros errada");if(gl_[0].querySelectorAll("i.w").length!==d.g.x.length)out.push("guerra: bolinhas erradas");}};
          [[10,10],[19,19],[30,30],[30,15]].forEach(function(z){ver(mk(z[0],z[1],5));ver(mk(z[0],z[1],5,[["a","eu","b1",1,3,0,now()]]),"b2");ver(mk(z[0],z[1],30));ver(mk(z[0],z[1],50));ver(mk(z[0],z[1],50,[],{w:"a",pa:9,pb:3}));});ver(mk(0,0,null));ver(mk(0,0,null,null,null,now()+36e5));EN=!EN;ver(mk(19,19,5),"b2");EN=!EN;
          /* aceitar de segunda a sexta (31-12-2026): só vai quem aceita */
          [["eu",[],1],["ele",[],1],["ele",["eu"],0],["ele",["eu","b"],0]].forEach(function(z,q){CLAN.doc.jarl=z[0];CLAN.doc.mem.ele={nm:"Ele",lvl:9,pw:1};var D_=mk(0,0,null,null,null,now()+36e6);D_.vai=z[1];["ini","guerra"].forEach(function(x){GW.d=D_;TAB="cla";CLSUB=x;render();var bt=document.querySelector('[data-a="gwvai"]');if(!bt||bt.dataset.k!==String(z[2]))out.push("guerra: falta o botão de aceitar em "+x);if(document.documentElement.scrollWidth>innerWidth+1)out.push("guerra: página larga demais ao aceitar");});
            if(gwBadge()!==z[2])out.push("guerra: aviso no menu errado");delete G.gcw;var sy=SYNCED,m1=G.msgs.length?G.msgs[0].id:0;SYNCED=true;gwAviso();gwAviso();SYNCED=sy;if(((G.msgs.length?G.msgs[0].id:0)!==m1)!==!!z[2])out.push("guerra: mensagem da declaração errada");});
          CLAN.doc.jarl="eu";
          GW.d=mk(0,0,null);["ini","guerra"].forEach(function(x){CLSUB=x;render();if(document.querySelector('[data-a="gwvai"]'))out.push("guerra: pede para aceitar ao fim de semana");});CLSUB="ini";GW.d=mk(19,19,5);render();if(!document.querySelector('.clwar [data-k="guerra"]')||gwBadge()!==1)out.push("guerra: o início do clã não lembra os desafios");
          var ch=null,ph={then:function(){return ph;},"catch":function(){return ph;}};window.MKSB={mk:{rpc:function(f,a){if(f==="guerra_atacar")ch=a;return ph;}}};ver(mk(19,19,5),"b2");var st0=JSON.stringify([G.ouro,G.xp,G.honra,G.nid,G.bag.length]);gwAtk("b2");if(!ch||ch.alvo!=="b2"||ch.r.filter(Boolean).length!==2)out.push("guerra: o desafio não seguiu para o servidor");if(JSON.stringify([G.ouro,G.xp,G.honra,G.nid,G.bag.length])!==st0)out.push("guerra: o desafio mexeu na gravação");/* a força fica fechada no início: conta a ficha da guerra, não a do momento */
          GW.busy=0;ch=null;GW.d=mk(19,19,5);GW.d.g.fa[0].s.hp=1;GW.d.g.fa[0].s.d=[1,1];GW.d.g.fb[2].s=JSON.parse(JSON.stringify(H));gwAtk("b2");if(!ch||ch.r.filter(Boolean).length)out.push("guerra: o ataque não usou a força fechada no início");
          GW.busy=0;ch=null;GW.d=mk(19,19,30);gwAtk("b2");if(ch)out.push("guerra: atacou fora da vez");
          var rf=function(){return GW_MATS.reduce(function(a,k){return a+countOf("mat",k)+(G.ygq||[]).reduce(function(b,e){return b+(e.st&&e.st[1]===k?e.st[2]:0);},0);},0);};
          [0,1].forEach(function(cheio){[["a",3,6000,8],["e",3,6000,8],["b",3,2500,4],["a",2,0,0],["a",0,0,0]].forEach(function(z){load();G.ygq=[];delete G.gcv;if(cheio){var q;while(freeSpot(q={t:"seal",k:"zz",n:1}))bagAdd(q);}var o0=G.ouro,r0=rf(),m0=G.msgs.length?G.msgs[0].id:0,sy=SYNCED;SYNCED=true;GW.d={fim:[{id:7,l:"a",eu:1,n:z[1],na:19,nb:15,nm:"R",res:{w:z[0],pa:40,pb:30}},{id:8,l:"a",eu:0,n:0,na:19,nb:19,nm:"R",res:{w:"a",pa:1,pb:0}}]};gwClaim();gwClaim();SYNCED=sy;if(G.ouro-o0!==z[2]||rf()-r0!==z[3])out.push("guerra: prémio errado "+[cheio,z.join("/"),G.ouro-o0,rf()-r0].join(" "));if(!G.msgs.length||G.msgs[0].id===m0)out.push("guerra: falta o relatório");TAB="mensagens";render();});});
         }catch(e){out.push("guerra de clãs: "+e.message);}GW.d=g0[0];GW.sel=g0[1];GW.lado=g0[2];GW.t=g0[3];GW.busy=g0[4];CLAN.doc=g0[5];CLAN.t=g0[6];CLSUB=g0[7];RANK.uid=g0[8];window.MKSB=g0[9];RANK.db=g0[10];clanLoad=g0[11];chatLoad=g0[12];})();
        /* Doze Sombras: arca final e tentar de novo com Pedras do Sol (31-12-2026) */
        (function(){var a=NY_START,b=NY_END,nk=nyK,F3=fight,as=ask,g0=0;NY_START=0;NY_END=9e15;nyK=function(){return 1;};ask=function(t_,x,l_,f){f();};
         var set=function(w){fight=function(A,B,o){var r=F3(A,B,o);r.win=!!w;return r;};},cnt=function(t_){return G.bag.concat((G.ygq||[]).map(function(e){return e.st?{t:e.st[0],k:e.st[1],n:e.st[2]}:{};})).filter(function(x){return t_==="ref"?REFK.indexOf(x.k)>=0:x.t===t_;}).reduce(function(p,x){return p+(x.n||0);},0);};
         [0,1].forEach(function(cheio){try{load();tick();G.act=null;PENDB=null;G.ygq=[];G.sol=20;if(cheio){var z;while(freeSpot(z={t:"mat",k:"zz",n:1}))bagAdd(z);}
          G.ny26={f:11,cd:0,n:11};set(0);nyFight();if(G.sol!==20||!nyLost()||G.ny26.f!==11)out.push("sombras: derrota errada");TAB="sombras";render();if(!document.querySelector('[data-a="nyre"]'))out.push("sombras: falta o botão de tentar de novo");
          nyRetry();if(G.sol!==20-NY_RT)out.push("sombras: tentar de novo cobrou "+(20-G.sol));G.sol=NY_RT-1;var n=G.ny26.n;nyRetry();if(G.ny26.n!==n||G.sol!==NY_RT-1)out.push("sombras: lutou sem pedras");
          G.sol=20;set(1);var s0=cnt("seal"),e0=cnt("embr"),r0=cnt("ref");nyRetry();if(G.sol!==20-NY_RT+11||cnt("seal")-s0!==2||cnt("embr")-e0!==1||cnt("ref")-r0!==5)out.push("arca do Ano Novo errada: "+[G.sol,cnt("seal")-s0,cnt("embr")-e0,cnt("ref")-r0].join("/"));
          var so=G.sol;nyArca();nyRetry();if(G.sol!==so)out.push("arca do Ano Novo repetida");delete G.ny26.arca;nyArca();nyArca();if(G.sol!==so+10)out.push("arca do Ano Novo por entregar");render();
          load();tick();G.act=null;PENDB=null;G.sol=20;G.ny26={f:3,cd:0,n:3};set(1);nyFight();so=G.sol;TAB="sombras";render();if(nyLost()||document.querySelector('[data-a="nyre"]'))out.push("sombras: tentar de novo depois de vencer");nyRetry();if(G.sol!==so||G.ny26.f!==4)out.push("sombras: saltou a espera depois de vencer");
         }catch(e){out.push("arca: "+e.message);}});fight=F3;nyK=nk;ask=as;NY_START=a;NY_END=b;PENDB=null;})();
        /* O Drakkar do Rei (1-1-2027): carvalho das missões, entrega, prendas das fases, fogueira e fecho, com e sem espaço */
        (function(){var o=[DK_SHOW,DK_START,DK_END,DK_OFF,RANK.uid,RANK.db,window.MKSB,SYNCED,dkLoad],H_=36e5;dkLoad=function(){};
         var tem=function(t_,k){return G.bag.concat((G.ygq||[]).map(function(e){return e.st?{t:e.st[0],k:e.st[1],n:e.st[2]}:{};})).filter(function(x){return x.t===t_&&(!k||x.k===k);}).reduce(function(p,x){return p+(x.n||0);},0);},pecas=function(){return G.bag.filter(function(x){return x.t==="eq";}).length+(G.ygq||[]).filter(function(e){return e.it;}).length;};
         [0,1].forEach(function(cheio){try{load();tick();G.act=null;PENDB=null;G.ygq=[];delete G.dk27;RANK.uid="eu";var nd={then:function(){return nd;},"catch":function(){return nd;}},dc={get:function(){return nd;},set:function(){return nd;},update:function(){return nd;}};RANK.db={doc:function(){return dc;},collection:function(){return {get:function(){return nd;},doc:function(){return dc;},orderBy:function(){return this;},limit:function(){return this;},where:function(){return this;}};}};SYNCED=true;if(cheio){var z;while(freeSpot(z={t:"seal",k:"zz",n:1}))bagAdd(z),z.id=G.nid++;}
          DK_SHOW=0;DK_START=now()-H_*50;DK_END=now()+H_*50;DK_OFF=9e15;var so=0;
          for(var g=0;g<6;g++){var a_={k:"mis",m:{g:g},end:now()-5};dkMis(a_);so+=DKW[g];}if(dkHave()!==so||so!==31)out.push("drakkar: carvalho errado "+dkHave());
          if(dkMis({m:{g:3},end:DK_START-1}).length||dkMis({m:{g:3},end:DK_END}).length)out.push("drakkar: missão fora do evento deu carvalho");
          var mk=function(d,f,tot,ft){return {f:[660,420,240,180],tot:tot,ft:ft,k:{eu:{nm:"Eu",d:d,f:f,t:5},b:{nm:"B",d:tot-d,f:[1,1,1,1,1],t:4}}};},pd=null;
          window.MKSB={mk:{ativos:function(){return nd;},meus:function(){return nd;},rpc:function(fn,x){if(fn!=="drakkar_doar")return nd;pd=[fn,x];return {then:function(f_){f_(mk(x.p_tot,[x.p_tot,0,0,0,0],700,[1]));return {"catch":function(){}};}};}}};
          var s0=G.sol,m0=tem("mat","madeira"),nm_=G.msgs.length;dkGo();if(!pd||pd[0]!=="drakkar_doar"||pd[1].p_tot!==31||dkHave()!==0)out.push("drakkar: entrega errada");if(G.sol-s0!==1||tem("mat","madeira")-m0!==30)out.push("drakkar: prenda do casco errada "+[G.sol-s0,tem("mat","madeira")-m0]);
          s0=G.sol;dkPrizes();if(G.sol!==s0)out.push("drakkar: prenda repetida");TAB="estaleiro";render();if(!document.querySelector('[data-a="dkgo"][disabled]'))out.push("drakkar: botão ativo sem carvalho");
          /* fecho: barco pronto e muita lenha, 1.º lugar, e carvalho por entregar */
          G.dk27.e+=7;var D=mk(2000,[31,20,20,20,1909],3000,[1,2,3,4]);dkSet(D);if(dkHave()!==0&&dkHave()!==7)out.push("drakkar: sobra "+dkHave());G.dk27.e=2007;
          DK_START=now()-H_*99;DK_END=now()-H_;DK.at=now();s0=G.sol;m0=tem("mat","madeira");var e0=pecas(),l0=tem("seal","s"),tt=(G.titles||[]).length;dkPrizes();
          if(G.sol-s0!==17||tem("mat","madeira")-m0!==357||pecas()-e0!==2||tem("seal","s")-l0!==4||(G.titles||[]).length!==tt+1||dkHave()!==0||!G.dk27.x)out.push("drakkar: fecho errado "+[G.sol-s0,tem("mat","madeira")-m0,pecas()-e0,tem("seal","s")-l0,dkHave()].join("/"));
          s0=G.sol;dkPrizes();dkPrizes();if(G.sol!==s0)out.push("drakkar: fecho repetido");render();TAB="mensagens";render();
          [[49,0],[50,1]].forEach(function(q){load();tick();G.act=null;G.ygq=[];G.dk27={e:q[0],d:q[0],c:15};DK.doc=mk(q[0],[q[0],0,0,0,0],3000,[1,2,3,4]);var s1=G.sol,m1=G.msgs[0]&&G.msgs[0].id;dkPrizes();if((G.sol>s1?1:0)!==q[1]||!G.msgs[0]||G.msgs[0].id===m1)out.push("drakkar: mínimo de 50 errado com "+q[0]);});
          /* lugares: quem doou mais nunca recebe menos */
          var v=[1,2,3,4,10,11,20].map(function(p_){var s1=G.sol;dkRank(p_-1);return G.sol-s1;});for(var i=1;i<v.length;i++)if(v[i]>v[i-1])out.push("drakkar: lugar abaixo recebe mais");
          /* quem não doou e páginas em cada fase */
          load();delete G.dk27;DK.doc=mk(0,[0,0,0,0,0],900,[1]);delete DK.doc.k.eu;s0=G.sol;dkPrizes();if(G.sol!==s0)out.push("drakkar: prémio a quem não doou");
          [0,1,2,3,4].forEach(function(n){DK_START=now()-H_;DK_END=now()+H_;DK.doc=mk(50,[50,0,0,0,0],[100,700,1100,1400,4000][n],[1,2,3,4].slice(0,n));TAB="estaleiro";render();});DK.doc=null;render();DK_START=now()+H_;render();
         }catch(e){out.push("drakkar: "+e.message);}});
         DK_SHOW=o[0];DK_START=o[1];DK_END=o[2];DK_OFF=o[3];RANK.uid=o[4];RANK.db=o[5];window.MKSB=o[6];SYNCED=o[7];dkLoad=o[8];DK={doc:null,at:0,busy:false,ok:false};PENDB=null;})();
        /* peças que esta versão não conhece e páginas velhas (30-12-2026, escudo do HURGAN) */
        try{load();G.bag.concat(Object.keys(G.eq).map(function(k){return G.eq[k];})).forEach(function(it){if(it&&it.t==="eq"&&it.u&&!UNIQ[it.u])out.push("peça sem definição: "+it.u);});
          var pf={t:"eq",s:"escudo",q:5,l:G.lvl,f:8,u:"peca_do_futuro",r:[null],b:{}};if(!canUse(pf)||tierCap(pf)!==pf||pf.u!=="peca_do_futuro")out.push("peça de versão mais nova bloqueada ou trocada");
          if(BUILD.indexOf("__")!==0&&(!verOld({bv:"99990101000000"})||verOld({bv:BUILD})||verOld({})))out.push("verOld errado");}catch(e){out.push("versão: "+e.message);}
        /* fusão de runas: nada se perde com o armazém cheio e fica registada (31-12-2026) */
        (function(){var fc=fuseChance;[0,1].forEach(function(cheio){[1,0].forEach(function(ok){try{load();tick();G.act=null;PENDB=null;G.ygq=[];G.ouro=1e5;G.msgs=G.msgs.filter(function(m){return !m.fus;});G.bag=G.bag.filter(function(x){return x.t!=="rune";});addStack("rune","fehu",4,1);if(runeHave("fehu",1)<4){G.bag=[];addStack("rune","fehu",4,1);}
          if(cheio){var z;while(freeSpot(z={t:"seal",k:"zz",n:1}))bagAdd(z);}fuseChance=function(){return ok?1:0;};TABLE={k:"fehu",l:1,n:3};doFuse();
          var g=(G.ygq||[]).filter(function(e){return e.st&&e.st[0]==="rune"&&e.st[1]==="fehu"&&e.st[3]===2;}).length,tn=runeHave("fehu",2)+g;if(runeHave("fehu",1)!==(ok?1:3)||tn!==(ok?1:0)||(cheio&&ok&&g!==1))out.push("fusão errada ("+[cheio,ok,runeHave("fehu",1),tn,g].join("/")+")");
          RRES=null;TABLE={k:"fehu",l:1,n:3};if(!ok)doFuse();var fm=G.msgs.filter(function(m){return m.fus;});if(fm.length!==1||fm[0].rw.length!==(ok?1:2)||!fm[0].read)out.push("fusão sem registo");TAB="mensagens";render();
          if(cheio&&ok){G.bag=G.bag.filter(function(x){return x.k!=="zz";});ygqTick();if(runeHave("fehu",2)!==1)out.push("runa guardada não chegou");}}catch(e){out.push("fusão: "+e.message);}});});fuseChance=fc;TABLE=null;RRES=null;})();
        /* chaves das masmorras e da Árvore (01-01-2027) */
        (function(){var pt=Math.random;var lim=function(){load();tick();G.act=null;PENDB=null;G.ygq=[];G.lvl=Math.max(40,G.lvl);G.bag=G.bag.filter(function(x){return x.t!=="key";});delete G.kyo;G.msgs=G.msgs.filter(function(m){return !/cadeado|locked/.test(m.ti);});},
          nk=function(k){return countOf("key",k)+(G.ygq||[]).filter(function(e){return e.st&&e.st[1]===k;}).length;};
         try{/* arranque: nada do que estava aberto fecha; oferta só a quem passou metade */
          lim();var g=DG(),c0=dgCur(),r0=YG().r;keyStart();if(g.won.every(Boolean)===false&&!dgOpen(c0))out.push("chaves: fechou a masmorra atual");if(keyDoor("d")||keyDoor("y"))out.push("chaves: porta fechada a quem já lá estava");
          var qd=c0<NDG-1&&g.f[c0]>=NF(c0)/2?1:0,kd="d"+(c0+1);if(c0<NDG-1&&nk(kd)!==qd)out.push("chaves: oferta errada "+kd+" "+nk(kd)+"/"+qd);var b0=G.bag.length;keyStart();if(G.bag.length!==b0)out.push("chaves: oferta repetida");
          /* ciclo completo em todas as portas, com e sem espaço */
          [0,1].forEach(function(cheio){lim();G.dg={f:[0,0,0,0,0,0,0,0],cd:[],nx:[],won:[]};G.ygg={r:1,cd:0,max:0};G.kyo={d:0,y:0,nd:0,ny:0,v:1};if(cheio){var z;while(freeSpot(z={t:"seal",k:"zz",n:1}))bagAdd(z),z.id=G.nid++;}
           for(var i=1;i<=8;i++)["d","y"].forEach(function(t_){if(t_==="d"&&i>7){if(keyNext("d"))out.push("chaves: masmorra a mais");return;}var k=t_+i;if(keyNext(t_)!==k)out.push("chaves: seguinte errada "+k);var ou=t_==="d"?"y":"d",sv=KY()[ou];KY()[ou]=9;
             Math.random=function(){return .999;};var n=0;while(!nk(k)&&n<200){keyDrop(KEY_PM);n++;}Math.random=pt;if(n>KEY_MAX)out.push("chaves: sem garantia "+n);
             Math.random=function(){return 0;};for(var q=0;q<5;q++)keyDrop(KEY_PD);Math.random=pt;if(nk(k)!==1)out.push("chaves: saiu repetida "+k);KY()[ou]=sv;
             if(keyDoor(t_))out.push("chaves: porta antes do chefe");keyUse(t_);if(KY()[t_]!==i-1)out.push("chaves: abriu sem chefe");
             if(t_==="d")DG().won[i-1]=1;else YG().r=i*YG_W+1;if(keyDoor(t_)!==k)out.push("chaves: sem porta "+k);
             TAB="tumulos";YV=false;DGSUB=t_==="d"?"dg":"ygg";YGIN=true;render();var bt=document.querySelector('[data-a="keyuse"]');
             if(t_==="d"){if(dgOpen(i))out.push("chaves: masmorra aberta sem chave");startDg(i);}else startYgg();if(G.act)out.push("chaves: entrou com a porta fechada "+k);
             if(cheio){if(bt)out.push("chaves: botão sem chave no armazém");keyUse(t_);if(KY()[t_]!==i-1)out.push("chaves: abriu com a chave na fila");G.bag.splice(G.bag.findIndex(function(x){return x.k==="zz";}),1);ygqTick();render();bt=document.querySelector('[data-a="keyuse"]');}
             if(!bt)out.push("chaves: falta o botão "+k);keyUse(t_);if(KY()[t_]!==i||nk(k)!==0||keyDoor(t_))out.push("chaves: não abriu "+k);if(!$("kporta")||/undefined|NaN/.test($("kporta").innerHTML))out.push("chaves: sem animação da porta");if($("kporta"))$("kporta").remove();keyUse(t_);if(KY()[t_]!==i)out.push("chaves: abriu duas vezes");
             if(t_==="d"&&!dgOpen(i))out.push("chaves: masmorra fechada depois de aberta");render();if(cheio){z={t:"seal",k:"zz",n:1};if(bagAdd(z))z.id=G.nid++;}});
           if(keyNext("y")||keyDrop(1).length)out.push("chaves: saem chaves depois da última porta");});
          /* vender e apanhar outra; item em todo o lado */
          lim();G.dg={f:[0,0,0,0,0,0,0,0],cd:[],nx:[],won:[]};G.kyo={d:0,y:8,nd:0,ny:0,v:1};G.bag.splice(0,5);addStack("key","d1",1);var it=G.bag.filter(function(x){return x.t==="key";})[0],o0=G.ouro;
          if(!mkOk(it)||!noSell(it)||mkCat("key")!=="pedras"||size(it).join()!=="1,1")out.push("chaves: regras de venda erradas");sell(it.id);SELM={};SELM[it.id]=1;if(selItems().length)out.push("chaves: vende-se ao Mercador");SELM=null;if(G.ouro!==o0||countOf("key","d1")!==1)out.push("chaves: o Mercador comprou-a");
          openItem(it.id);if(!$("modal")||/undefined|NaN/.test($("modal").textContent)||document.querySelector('#modal [data-a="sell"]'))out.push("chaves: janela do item");closeModal();
          take("key","d1",1);if(keyHas("d1")||keyDrop(1).length!==1)out.push("chaves: não volta a sair depois de vendida");
          Object.keys(KEYS).forEach(function(k){if(/undefined/.test(iname({t:"key",k:k,n:1})+idesc({t:"key",k:k,n:1}).join()+keyPl(k)))out.push("chaves: texto em falta "+k);});
         }catch(e){out.push("chaves: "+e.message);}Math.random=pt;PENDB=null;YGIN=false;DGSUB="dg";})();
        /* teto do preço dos atributos (01-01-2027) */
        try{load();tick();G.act=null;PENDB=null;G.pts=0;for(var k_=1;k_<600;k_++)if(trPt(k_)>TR_MAX||trPt(k_+1)<trPt(k_))out.push("atributos: preço errado no ponto "+k_);if(trPt(214)>=TR_MAX||trPt(215)!==TR_MAX||trPt(150)!==5275)out.push("atributos: teto no sítio errado "+[trPt(214),trPt(215)]);
          G.tr={for:400,des:0,vig:0,sab:0};G.ouro=TR_MAX*2+5;PTW=0;atrUp("for");atrUp("for");atrUp("for");if(G.tr.for!==402||G.ouro!==5)out.push("atributos: compra no teto errada "+[G.tr.for,G.ouro]);}catch(e){out.push("teto dos atributos: "+e.message);}
        /* hora do servidor (01-01-2027) */
        try{load();var n_=now(),tk=TOK,tm=TM;G.act={k:"mis",m:{},start:n_-1000,end:n_-1};TOK=false;if(tick()||!G.act)out.push("hora: a missão acabou com a hora por acertar");TOK=tk;
          TM={s:1.8e12,p:performance.now(),d:Date.now()};if(Math.abs(now()-1.8e12)>500)out.push("hora: não usa a do servidor");G.act={k:"mis",m:{},start:1.8e12+9e6,end:1.8e12+9.6e6};horaFix();if(G.act.end-now()>6.1e5||G.act.end-now()<5.9e5)out.push("hora: atividade do futuro mal corrigida");
          if(wins({pt:1.8e12+9e6,lvl:1},{pt:1.8e12-5,lvl:2}))out.push("hora: gravação do futuro ganhou");TM=tm;}catch(e){out.push("hora: "+e.message);}
        /* gravação de outra conta e nome repetido (01-01-2027) */
        try{load();var A_={own:"a",created:5},B_={created:5};if(alheia(null,null,"a")||alheia(A_,null,"a")||!alheia(A_,A_,"b")||alheia(B_,{created:5},"b")||!alheia(B_,null,"b")||!alheia(B_,{created:6},"b"))out.push("conta: dono da gravação errado");
          closeModal();nameForce();if($("modal"))out.push("nome: janela sem razão");["ocupado","proibido","deus"].forEach(function(w){NMDUP=w;nameForce();if(!$("rnf")||/undefined/.test($("modal").innerHTML)||/não é permitido/.test($("modal").innerHTML)!==(w==="proibido"&&!EN))out.push("nome: janela errada "+w);NMDUP=false;closeModal();});}catch(e){out.push("nome repetido: "+e.message);}
        /* Leis de Hrafnvik no Guia (01-01-2027) */
        try{load();var oe=EN;[false,true].forEach(function(e){EN=e;FAQOPEN=-2;var h=vSagas();if(/undefined|NaN/.test(h)||(h.match(/class="note"/g)||[]).length<LEIS.length||h.indexOf("registo.html#"+(e?"terms":"termos"))<0)out.push("leis: página errada "+(e?"EN":"PT"));});EN=oe;FAQOPEN=0;}catch(e){out.push("leis: "+e.message);}
        /* preço mínimo do mercado negro (01-01-2027) */
        try{load();var its=G.bag.filter(mkOk).concat([{t:"rune",k:"uruz",l:1,n:1},{t:"rune",k:"uruz",l:5,n:1},{t:"seal",k:"s",n:1},{t:"embr",k:"e",n:1},{t:"chis",k:"c",n:1},{t:"key",k:"d3",n:1}],Object.keys(MATS).map(function(k){return {t:"mat",k:k,n:1};}));
          its.forEach(function(it){var b=mkMin(it);if(!(b>=1)||b%1)out.push("mercado: mínimo errado "+iname(it)+" "+b);if(/undefined|NaN/.test(mkMinTxt(it)))out.push("mercado: texto do mínimo "+iname(it));});
          if(mkMin({t:"eq",q:4,l:58,f:0})!==2086||mkMin({t:"embr",k:"e"})!==1500||mkMin({t:"seal",k:"s"})!==1500||mkMin({t:"chis",k:"c"})!==850)out.push("mercado: mínimo mudou");}catch(e){out.push("mínimo do mercado: "+e.message);}
        /* nível do que cai (01-01-2027): -5/+5; do 100, -4/+4; do 200, -2/+2; nunca acima do sítio */
        try{load();var lr0=G.lvl;[[1,5],[3,5],[59,5],[99,5],[100,4],[199,4],[200,2],[350,2]].forEach(function(c){G.lvl=c[0];var mi=1e9,ma=0;for(var n=0;n<400;n++){var d=dropL(c[0]+20),e=dropL(c[0]-1);mi=Math.min(mi,d);ma=Math.max(ma,d);if(e>Math.max(1,c[0]-1)||e<Math.max(1,c[0]-c[1]))out.push("nível do que cai: passou o do sítio a nível "+c[0]+" ("+e+")");}
          if(mi!==Math.max(1,c[0]-c[1])||ma!==c[0]+c[1])out.push("nível do que cai errado a nível "+c[0]+": "+mi+" a "+ma);});G.lvl=lr0;}catch(e){out.push("nível do que cai: "+e.message);}
        /* raridade do que cai pelo nível do kriger (01-01-2027) */
        try{load();var lv0=G.lvl,mn={20:0,35:0,36:1,70:1,71:2,90:2};Object.keys(mn).forEach(function(L_){L_=+L_;G.lvl=L_;var ws=[0,1,2,3,4,5].map(function(g){return misW(g);}).concat([qW([30,35,24,11,0,0]),qW([45,32,16,7,0,0]),qW([50,32,14,4,0,0]),TTW[qBand()]]);
            ws.forEach(function(w,i){if(w.length!==6||w.some(function(x){return !(x>=0);})||!w.some(function(x){return x>0;})||w.slice(0,mn[L_]).some(function(x){return x>0;}))out.push("raridade: pesos errados no nível "+L_+" ("+i+")");
              for(var n=0;n<60;n++){var it=lootItem(L_+(n%5)-2,w),q0=it.q;if(it.q<mn[L_]||(it.q===4&&(!it.u||it.l<36||L_<36)))out.push("raridade: peça errada no nível "+L_+" q"+it.q+" n"+it.l);tierCap(it);if(it.q<mn[L_])out.push("raridade: tierCap baixou demais no nível "+L_+" q"+q0);}});
            G.shop=null;shop().items.forEach(function(it){if(it.q<mn[L_])out.push("Mercador: raridade baixa no nível "+L_);});});
          G.lvl=71;var m7=mythP();G.lvl=70;if(m7!==2*mythP())out.push("mítico das missões errado");G.lvl=lv0;}catch(e){out.push("raridade: "+e.message);}
        try{openRec();closeModal();}catch(e){out.push("janela do evento dos recrutas: "+e.message);}
        return {nm:nm,out:out};})()`), [s, mob]);
      r.out.forEach(t => mal((mob ? '[telemóvel] ' : '[PC] ') + r.nm + ' — ' + t));
    }
    [...new Set(errs)].forEach(e => mal((mob ? '[telemóvel] ' : '[PC] ') + 'erro na página: ' + e));
    await p.close();
  }
  await b.close(); srv.close();
  console.log(falhas ? '\n' + falhas + ' problema(s). NÃO publicar.' : '\nTudo bem: pode publicar-se.');
  process.exit(falhas ? 1 : 0);
})();
