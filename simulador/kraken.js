const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();const p=await b.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(1500);
const saves=JSON.parse(fs.readFileSync(process.env.SAVES||'/tmp/rgnk.json'));const g=+(process.env.GOD||1),N=+(process.env.N||300);
const r=await p.evaluate(([saves,g,N])=>{var acc={};saves.forEach(function(sv,i){__E('G=migrate(JSON.parse('+JSON.stringify(sv)+'))');acc["u"+i]=__E('({nm:G.nome,lvl:G.lvl,av:G.av,s:clSnap()})');});
 window.__ACC=acc;var E=__E('clBoss('+g+')'),w=0,left=[],dm={};
 for(var k=0;k<N;k++){var res=__E('clFight({id:"sim'+g+'_'+k+'",g:'+g+',acc:__ACC,test:1})');if(res.win)w++;var tot=0;(res.dmg||[]).forEach(function(x){dm[x.nm]=(dm[x.nm]||0)+x.d/N;tot+=x.d;});if(!res.win)left.push(1-tot/E.hp);}
 return {nm:E.nm,hp:E.hp,win:w/N,leftLoss:left.length?left.reduce(function(a,b){return a+b;},0)/left.length:0,dmg:Object.keys(dm).map(function(u){return [u,Math.round(dm[u])];}).sort(function(a,b){return b[1]-a[1];})};},[saves,g,N]);
console.log(JSON.stringify(r));console.log(errs);await b.close();})();
