const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const W=+process.env.W||1280,H=W<500?820:760;
const c=await b.newContext({viewport:{width:W,height:H}});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(1500);
await p.evaluate(()=>__E('newGame("Ellonson","m1");G.lvl=40;G=migrate(G);render();'));
const foes='Draugr Guerreiro:h,Berserker Embriagado:h,Tritão do Fiorde:m,Troll das Pontes:m,Arqueira Renegada:h,Lobo Cinzento:a,Urso Pardo:a,Bruxa das Ervas:h,Javali Ancião:a,Cadáver Afogado:h'.split(',');
for(const f of foes){const [nm,et]=f.split(':');
 await p.evaluate(([nm,et])=>__E(`(function(){var H=heroStats(),E=enemy(${JSON.stringify(nm)},40,1.2,null);E.nm=${JSON.stringify(nm)};var res=fight(H,E);bat({k:"tomb",ic:"ᛞ",ti:${JSON.stringify(nm)},win:true,log:[],rw:[],ups:[],vs:"x",bt:btInfo(E,"img/en/r0_1.webp","${et}",H)});showBattle(G.bats[0].id);clearTimeout(BT.t);})()`),[nm,et]);
 await p.waitForTimeout(400);
 await p.evaluate(()=>__E(`btAnim("B",{d:120},BT.m.bt)`));
 for(let k=0;k<6;k++){await p.waitForTimeout(95);await p.screenshot({path:`/tmp/a2_${nm.split(' ')[0]}_${k}.jpg`,quality:55,clip:W<500?{x:0,y:0,width:W,height:H}:{x:240,y:60,width:800,height:440}});}
 await p.waitForTimeout(600);await p.evaluate(()=>__E('closeBattle()'));}
console.log('erros',errs);await c.close();await b.close();})();
