const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const W=1280,H=760;
const p=await b.newPage({viewport:{width:W,height:H}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(1500);
await p.evaluate(()=>__E('newGame("Ellonson","m1");G.lvl=40;G=migrate(G);render();'));
const foes=[['Campeã Berserker','h','img/ygg/m/90.webp'],['Saqueador Danês','h','img/ygg/m/44.webp'],['Elfo negro','h','img/en/r5_2.webp'],['Troll Caçador','m','img/ygg/m/71.webp']];
for(const [nm,et,im] of foes){
 await p.evaluate(([nm,et,im])=>__E(`(function(){var H=heroStats(),E=enemy(${JSON.stringify(nm)},40,1.2,null);E.nm=${JSON.stringify(nm)};bat({k:"tomb",ic:"ᛞ",ti:"t",win:true,log:[],rw:[],ups:[],vs:"x",bt:btInfo(E,"${im}","${et}",H)});showBattle(G.bats[0].id);clearTimeout(BT.t);})()`),[nm,et,im]);
 await p.waitForTimeout(400);console.log(nm,await p.evaluate(()=>__E('atkB(BT.m.bt)')));
 await p.evaluate(()=>__E(`btAnim("B",{d:120},BT.m.bt)`));
 for(let k=0;k<5;k++){await p.waitForTimeout(80);await p.screenshot({path:`/tmp/a3_${nm.split(' ')[0]}_${k}.jpg`,quality:55,clip:{x:240,y:60,width:800,height:440}});}
 await p.waitForTimeout(600);await p.evaluate(()=>__E('closeBattle()'));}
console.log('erros',errs);await b.close();})();
