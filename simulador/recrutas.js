// Testa o evento «O Jarl chama guerreiros». Uso: cd simulador && NODE_PATH=$(npm root -g) node recrutas.js [pasta para imagens]
const fs=require('fs'),path=require('path'),http=require('http');const {chromium}=require('playwright');const ROOT=path.join(__dirname,'..');
let src=fs.readFileSync(path.join(ROOT,'index.html'),'utf8').replace('/* ============ arranque ============ */','window.__E=function(e){return eval(e)};\n/* ============ arranque ============ */').replace('else gate(true)','else boot()').replace('else if(window.MKSB&&MKSB.on)MKSB.ready.then(function(s){if(s)boot();else gate();});','else if(0){}');
const srv=http.createServer((q,r)=>{const f=decodeURIComponent(q.url.split('?')[0]);if(f==='/'){r.writeHead(200,{'content-type':'text/html'});return r.end(src);}fs.readFile(path.join(ROOT,f),(e,d)=>{r.writeHead(e?404:200);r.end(d);});}).listen(0);
(async()=>{const b=await chromium.launch();let bad=0;for(const [w,h] of [[1280,900],[390,844]]){const p=await b.newPage({viewport:{width:w,height:h}});const er=[];p.on('pageerror',e=>er.push(e.message));await p.goto('http://localhost:'+srv.address().port+'/?de=Ellonson');await p.waitForTimeout(1000);
const r=await p.evaluate(()=>__E(`(async function(){var R=[],T=function(n,c){R.push([n,!!c]);},W=function(){return new Promise(function(z){setTimeout(z,60);});};
 T("convite preenche o nome",CR.ref==="Ellonson");T("antes de 26/12 não há evento",!recIn(Date.UTC(2026,11,25,23,59))&&refSol(Date.UTC(2026,11,25))===5);T("26/12 a 9/1 há",recIn(Date.UTC(2026,11,26))&&recIn(Date.UTC(2027,0,9,23,59)));T("10/1 acabou",!recIn(Date.UTC(2027,0,10)));
 newGame("Teste","m1");G=migrate(G);G.lvl=12;G.notesV=NOTES_V;var docs=[],rn=9;RANK.uid="u1";SYNCED=true;MKSB.mk=MKSB.mk||{};MKSB.mk.rpc=function(f){return Promise.resolve(f==="recrutas_evento"?rn:null);};
 var none={get:function(){return Promise.resolve({docs:[],data:function(){return null;}});},set:function(){return Promise.resolve();},orderBy:function(){return this;},limit:function(){return this;},where:function(){return this;}};
 RANK.db={collection:function(c){return c==="refs"?{get:function(){return Promise.resolve({docs:docs.map(function(d){return {id:d.id,data:function(){return d;}};})});}}:none;},doc:function(){return none;}};
 var ant=Date.UTC(2026,11,10),ev=Date.UTC(2026,11,28);function run(){REFT=0;refTick();return W();}
 /* as prendas de boas-vindas entram primeiro */giftTick();await run();await W();G.sol=0;for(var i=0;i<4;i++)docs.push({id:"u1_a"+i,nm:"A"+i,t:ant+i});await run();T("antigas: 3 x 5, a 4.ª não conta",G.sol===15);
 for(i=0;i<5;i++)docs.push({id:"u1_e"+i,nm:"E"+i,t:ev+i});await run();T("no evento: 10 cada, até 6 no total",G.sol===45);await run();T("não paga duas vezes",G.sol===45);
 REC_START=now()-1000;REC_END=now()+864e5;G.ref={uid:"x",nm:"Ellonson"};G.refPaid=0;docs=[];var s0=G.sol;await run();T("recruta recebe 10",G.sol===s0+10);
 G.bag=[];recLoad(true);await W();T("9 recrutas: ainda sem Selo",!G.recSeal);rn=10;for(i=0;i<400;i++)if(!bagAdd({t:"mat",k:"ferro",n:STACK,id:G.nid++}))break;recLoad(true);await W();T("armazém cheio: o Selo espera",!G.recSeal);
 G.bag=[];recPrize();T("10 recrutas: 1 Selo",G.recSeal&&countOf("seal","s")===1);recPrize();T("só um Selo",countOf("seal","s")===1);
 /* testadores: +1 por dia */
 TST_START=now()-1000;TST_END=now()+864e5;function dia(){G.dq=null;dq().list.forEach(function(q){q.done=true;});}function acaba(){[0,1,2].forEach(dqClaim);}
 dia();G.sol=0;acaba();T("quem não é testador: 1 Pedra",G.sol===1);APPIN=true;tstTick();T("abriu a app depois: recebe a 2.ª",G.sol===2&&G.dq.tst===1);tstTick();tstTick();T("só uma por dia",G.sol===2);
 dia();APPIN=false;G.sol=0;acaba();T("abriu a app hoje e acabou noutro aparelho: 2",G.sol===2);G.appD="ontem";dia();G.sol=0;acaba();T("dia sem abrir a app: 1",G.sol===1);
 G.appD=dayKey(now());dia();TST_END=now()-1;G.sol=0;acaba();T("teste acabado: 1",G.sol===1);TST_END=now()+864e5;TAB="aldeia";
 rn=4;REC.n=4;closeModal();render();T("botão no topo",!!document.querySelector("[data-a=evrec]"));openRec();await W();T("link com o nome",document.getElementById("rectx").value.indexOf("?de=Teste")>0);$("toast")&&($("toast").hidden=true);return R;})()`));
r.forEach(x=>{if(!x[1])bad++;console.log(w,x[1]?'ok':'FALHA',x[0]);});if(er.length){bad++;console.log(er);}await p.waitForTimeout(3600);await p.evaluate(()=>{const x=document.querySelector('#modal .box');if(x){x.style.maxHeight='none';x.style.overflow='visible';}});if(process.argv[2])await p.locator('#modal .box').screenshot({path:process.argv[2]+'/rec'+w+'.png'});await p.close();}
await b.close();srv.close();console.log(bad?'NÃO publicar':'Tudo bem');process.exit(bad?1:0);})();
