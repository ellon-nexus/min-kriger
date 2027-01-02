// Hora do servidor no arranque (02-01-2027). Uso: cd simulador && NODE_PATH=$(npm root -g) node hora.js
// Abre o jogo com uma missão a decorrer e o relógio do aparelho desviado, com e sem rede: a missão, a energia e o dia da Loja não podem avançar.
const fs=require('fs'),http=require('http'),path=require('path'),R=path.join(__dirname,'..');const {chromium}=require('playwright');
let src=fs.readFileSync(R+'/index.html','utf8').replace('/* ============ arranque ============ */','window.__E=function(e){return eval(e)};\n/* ============ arranque ============ */').replace(/<script[^>]*supabase[^>]*><\/script>/g,'').replace(/<script src="sb\.js[^"]*"><\/script>/,'<script>'+`
(function(){var S=JSON.parse(sessionStorage.t||"{}");function off(){return window.__off}
var real=Date.now;window.__real=function(){return window.__base+performance.now()};
window.__mk=function(c){var DB={doc:d,collection:function(k){return {doc:function(i){return d(k+"/"+i)},orderBy:function(){return this},limit:function(){return this},get:function(){return Promise.resolve({docs:[]})}}}};
function d(p){return {id:p,get:function(){if(c.off)return Promise.reject(new Error("rede"));var v=localStorage["nuvem:"+p];return Promise.resolve({exists:!!v,data:function(){return v?JSON.parse(v):null}})},set:function(x){if(c.off)return Promise.reject(new Error("rede"));localStorage["nuvem:"+p]=JSON.stringify(x);return Promise.resolve()},delete:function(){return Promise.resolve()}}}
var s=c.sem?null:{user:{id:"u1",email:"a"}},rd=new Promise(function(o){setTimeout(function(){o({user:{id:"u1"}})},50)});
window.MKSB={on:true,ready:rd,use:function(n){return Promise.resolve(!s?null:n==="db"?DB:{id:function(){return Promise.resolve("u1")}})},session:function(){return s},openLogin:function(){},mk:{rpc:function(f){if(f==="hora"){if(c.hora==="rede")return Promise.reject({message:"Failed to fetch",code:""});if(c.hora)return Promise.reject({code:c.hora});return new Promise(function(o){setTimeout(function(){o(window.__srv())},80)})}return Promise.reject(new Error("x"))},ativos:function(){return Promise.resolve([])},meus:function(){return Promise.resolve([])},hgProt:function(){return Promise.resolve([])},hgMine:function(){return Promise.resolve([])}}}};
window.__mk(window.__cfg);})()`+'</script>');
const srv=http.createServer((q,r)=>{let f=q.url.split('?')[0];if(f==='/'){r.writeHead(200,{'content-type':'text/html'});return r.end(src)}fs.readFile(path.join(R,f),(e,d)=>{r.writeHead(e?404:200);r.end(d)})}).listen(0);
(async()=>{const b=await chromium.launch();let mau=0;
for(const [nome,cfg,off] of [["relógio certo",{},0],["relógio certo, missão já acabada",{fim:1},0],["relógio +8 h, missão já acabada",{fim:1},8],["relógio +24 h",{},24],["+24 h, sem rede",{off:1,hora:"rede"},24],["relógio +8 h, com rede",{},8],["relógio +8 h, sem rede",{off:1,hora:"rede"},8],["+8 h, sessão vazia",{sem:1},8],["+8 h, servidor responde erro",{hora:"PGRST301"},8],["relógio -8 h",{},-8]]){
 const c=await b.newContext();await c.addInitScript(([cfg,off])=>{const D=Date.now.bind(Date),O=Date;const sh=off*3600000;window.__srv=()=>D();window.__cfg=cfg;
  window.Date=class extends O{constructor(...a){a.length?super(...a):super(D()+sh)}static now(){return D()+sh}};},[cfg,off]);
 let p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('http://localhost:'+srv.address().port+'/?x');await p.waitForTimeout(300);
 await p.evaluate(fim=>{const n=window.__srv()-(fim?900000:0);window.__E(`newGame("Teste","m1");G.lvl=30;G=migrate(G);G.own="u1";G.notesV=NOTES_V;G.hpT=${n};G.en=60;G.enT=${n};G.act={k:"mis",m:mkMission(3),start:${n},end:${n}+600000};G.pt=${n};G.t=${n};G.lj={d:new Date(${n}).getFullYear()+"-"+(new Date(${n}).getMonth()+1)+"-"+new Date(${n}).getDate(),embr:5};window.__s=JSON.stringify(G);window.__L=LS;save=function(){};cloudSave=function(){};G=null`);
  localStorage[window.__L]=window.__s;localStorage["nuvem:data/users/u1/min-kriger"]=JSON.stringify({g:window.__s,t:n,pt:n});},cfg.fim?1:0);
 await p.close();p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('http://localhost:'+srv.address().port+'/?y');await p.waitForTimeout(3500);
 const r=await p.evaluate(()=>window.__E('JSON.stringify({missao:G&&G.act?"a decorrer":"ACABOU",energia:G&&G.en,rel:G&&(G.bats||[])[0]&&G.bats[0].ti,loja:ljLeft("embr"),TOK:TOK,TM:!!TM,s:SYNCED})'));
 const x=JSON.parse(r),ok=(cfg.fim?x.missao==="ACABOU"&&x.energia>=64&&x.energia<=66:x.missao==="a decorrer"&&x.energia<=61)&&x.loja===0;if(!ok)mau++;console.log(ok?'ok ':'MAU',nome,r);await c.close();}
console.log(mau?mau+' falha(s)':'Tudo bem');await b.close();srv.close()})()
