// Testa a passagem do mercado negro para só prata (MKP_T). Uso: cd simulador && NODE_PATH=$(npm root -g) node mercado.js [pasta]
const fs=require('fs'),path=require('path'),http=require('http');const {chromium}=require('playwright');const ROOT=path.join(__dirname,'..');
let src=fs.readFileSync(path.join(ROOT,'index.html'),'utf8').replace('/* ============ arranque ============ */','window.__E=function(e){return eval(e)};\n/* ============ arranque ============ */').replace('else gate(true)','else boot()').replace('else if(window.MKSB&&MKSB.on)MKSB.ready.then(function(s){if(s)boot();else gate();});','else if(0){}');
const srv=http.createServer((q,r)=>{const f=decodeURIComponent(q.url.split('?')[0]);if(f==='/'){r.writeHead(200,{'content-type':'text/html'});return r.end(src);}fs.readFile(path.join(ROOT,f),(e,d)=>{r.writeHead(e?404:200);r.end(d);});}).listen(0);
(async()=>{const b=await chromium.launch();let bad=0;for(const [w,h] of [[1280,900],[390,844]]){const p=await b.newPage({locale:'pt-PT',viewport:{width:w,height:h}});const er=[];p.on('pageerror',e=>er.push(e.message));await p.goto('http://localhost:'+srv.address().port+'/');await p.waitForTimeout(900);
const r=await p.evaluate(()=>__E(`(async function(){var R=[],T=function(n,c){R.push([n,!!c]);},W=function(){return new Promise(function(z){setTimeout(z,80);});};
 newGame("Teste","m1");G=migrate(G);G.lvl=40;G.notesV=NOTES_V;G.mkNews=1;RANK.uid="u1";SYNCED=true;var H=now()+864e5,iso=function(t){return new Date(t).toISOString();},calls=[],mine=[],at=[];
 var it=function(n){var x=mkLegend(40);x.id=900+n;return x;};
 MKSB.mk=MKSB.mk||{};MKSB.mk.ativos=function(){return Promise.resolve(at);};MKSB.mk.meus=function(){return Promise.resolve(JSON.parse(JSON.stringify(mine)));};MKSB.mk.rpc=function(f,a){calls.push([f,a]);if(f==="mk_fechar"&&a.p_o==="recolhido")mine.forEach(function(x){if(x.id===a.p_id){x.estado="cancelado";x.recolhido=true;}});return Promise.resolve(true);};
 var L_=function(id,p,s,o){return Object.assign({id:id,vendedor:"u1",vnome:"Teste",item:it(id),tipo:"eq",n:1,preco_prata:p,preco_sol:s,estado:"ativo",expira:iso(H),pago:false,recolhido:false,entregue:false},o||{});};
 mine=[L_(1,0,5),L_(2,900,0),L_(3,500,2),L_(4,0,7,{estado:"vendido",cnome:"X"})];at=[L_(11,0,5,{vendedor:"u2"}),L_(12,900,0,{vendedor:"u2"})];
 var go=async function(){MK.busy=false;mkLoad(true);await W();};/* as prendas de boas-vindas entram primeiro */for(var z_=0;z_<3;z_++){giftTick();await W();}G.mkAnV=0;G.mkGot={};G.msgs=[];G.bag=[];G.sol=0;TAB="negro";MK.tab="vender";
 MKP_T=now()+864e5;await go();T("antes: nada volta ("+G.bag.map(function(x){return x.u||x.k;})+")",G.bag.length===0);T("antes: vê os dois anúncios",MK.list.length===2);T("venda em Pedras paga ("+G.sol+")",G.sol===7);
 var x=it(50);G.bag=[x];MK.sel=x.id;render();T("antes: campo das Pedras existe",!!document.getElementById("mks"));
 mkAnun();var A_=G.msgs.filter(function(m){return /vai mudar/.test(m.ti);});T("anúncio antes da data ("+A_.length+"/"+G.msgs.map(function(m){return m.ti;}).join("|")+")",A_[0]&&/A partir de <b>1 de janeiro/.test(A_[0].rw[0]));mkAnun();T("anúncio uma só vez",G.msgs.filter(function(m){return /vai mudar/.test(m.ti);}).length===1);
 MKP_T=now()-1000;await go();T("primeiros 5 min: ainda não devolve",G.bag.length===1);T("depois: só anúncios a prata",MK.list.length===1&&MK.list[0].id===12);render();T("depois: sem campo das Pedras",!document.getElementById("mks")&&!!document.getElementById("mkp"));
 calls=[];mkBuy(at[0]);T("não compra em Pedras",!calls.some(function(c){return c[0]==="mk_comprar";}));
 T("item já vendido: aviso certo",/já não está à venda/.test(mkErr("indisponivel"))&&/nível/.test(mkErr("nivel")));
 MKP_T=now()-400000;G.bag=[];for(var i=0;i<400;i++)if(!bagAdd({t:"mat",k:"ferro",n:STACK,id:G.nid++}))break;var n=G.bag.length;await go();T("armazém cheio: espera, não se perde",G.bag.length===n&&!G.mkGot.r1);
 G.bag=[];await go();T("voltam os 2 em Pedras",G.bag.length===2&&G.mkGot.r1&&G.mkGot.r3);T("o de prata fica à venda",!G.mkGot.r2);T("mensagem explica",G.msgs.filter(function(m){return /O teu item voltou/.test(m.ti);}).length===2);await go();T("não voltam duas vezes",G.bag.length===2);
 /* +3% de prata desde a mesma data */
 var med=function(){var s=0;for(var i=0;i<20000;i++)s+=goldFor(40,2);return s/20000;};MKP_T=now()+864e5;var b0=heroStats().ouro,g0=med(),q0=saqGold(8);MKP_T=now()-1000;var b1=heroStats().ouro,g1=med(),q1=saqGold(8);
 T("bónus sobe 0,03",Math.abs(b1-b0-.03)<1e-9);T("prata do combate sobe como o bónus ("+(g1/g0).toFixed(3)+")",Math.abs(g1/g0-(1+b1)/(1+b0))<.02);T("saque sobe ("+q0+" → "+q1+")",q1>q0);
 var dm=function(){G.dq=null;var q=dq().list[0];q.ouro=1000;q.done=true;var o=G.ouro;dqClaim(0);return G.ouro-o;};var dY=yuleOn()?100:0;T("missão do dia: +3%",dm()===1030+dY);MKP_T=now()+864e5;T("antes da data: igual",dm()===1000+dY);
 var an=G.msgs.filter(function(m){return m.nota;})[0];an.rw=an.rw.map(function(x){return x.replace("mais 3% de prata","mais 10% de prata");});G.mkAn3=0;mkAnun();T("anúncio antigo corrigido para 3%",an.rw.join().indexOf("mais 3% de prata")>0&&an.rw.join().indexOf("10%")<0);
 MKP_T=Date.UTC(2027,0,1);TAB="mensagens";G.msgs=G.msgs.filter(function(m){return /vai mudar/.test(m.ti);});render();return R;})()`));
r.forEach(x=>{if(!x[1])bad++;console.log(w,x[1]?'ok':'FALHA',x[0]);});if(er.length){bad++;console.log(er);}
if(process.argv[2]){await p.evaluate(()=>{const b=[...document.querySelectorAll('#app *')].filter(e=>e.children.length===0&&/vai mudar/.test(e.textContent))[0];if(b)b.click();});await p.waitForTimeout(500);await p.screenshot({path:process.argv[2]+'/mk'+w+'.png',fullPage:true});}await p.close();}
await b.close();srv.close();console.log(bad?'NÃO publicar':'Tudo bem');process.exit(bad?1:0);})();
