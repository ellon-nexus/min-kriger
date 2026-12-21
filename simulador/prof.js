const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();const errs=[];
const saves=JSON.parse(fs.readFileSync('/tmp/saves.json'));
for(const W of [390,1280]){const p=await b.newPage({viewport:{width:W,height:860}});p.on('pageerror',e=>errs.push(W+':'+e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(1200);
const r=await p.evaluate((saves)=>{var best=null;saves.forEach(function(sv){try{var g=JSON.parse(sv);if(!best||g.lvl>best.lvl)best=g;}catch(e){}});
 __E('G=migrate('+JSON.stringify(best)+')');
 return __E(`(function(){closeBattle(1);PENDB=null;G.tutQ=[];G.notesV=NOTES_V;var row={id:"tst",nm:G.nome,av:G.av,g:gearOf(),lvl:G.lvl,honra:1000,hw:0,hgW:3,tt:[],snap:{hp:100,d:[1,2],arm:1,des:1,sab:1,crit:0},eq:[],eqf:JSON.parse(JSON.stringify(SLOTS.map(function(k){return G.eq[k]?eqPub(G.eq[k]):null;}).filter(Boolean)))};window.__ROW=row;RANK.rows=(RANK.rows||[]).concat([row]);TAB="ranking";render();openProf("tst");return G.nome+" "+G.lvl+" pecas "+row.eqf.length+" json "+JSON.stringify(row.eqf).length;})()`);},saves);
console.log(W,r);
await p.waitForTimeout(2500);await p.evaluate(()=>{__E('closeBattle(1);PENDB=null;G.act=null;closeModal();RANK.rows=(RANK.rows||[]).filter(function(x){return x.id!=="tst"}).concat([window.__ROW]);openProf("tst")');});await p.waitForTimeout(500);await p.screenshot({path:`/tmp/prof_${W}.png`});
await p.click('#modal [data-a="pit"] >> nth=0');await p.waitForTimeout(400);await p.screenshot({path:`/tmp/pit_${W}.png`});
const sockArma=await p.evaluate(()=>{var b=document.querySelectorAll('#modal [data-a="pit"]');return b.length;});
await p.click('#modal [data-a="prof"]');await p.waitForTimeout(300);
const n=await p.evaluate(()=>document.querySelectorAll('#modal [data-a="pit"]').length);
await p.click('#modal .mx');await p.waitForTimeout(300);const closed=await p.evaluate(()=>!document.getElementById('modal'));
// outras janelas
await p.evaluate(()=>{__E('G.notesV="2000";notesTick()');});await p.waitForTimeout(300);await p.screenshot({path:`/tmp/notes_${W}.png`});
await p.click('#modal .mx');await p.waitForTimeout(300);const nv=await p.evaluate(()=>__E('G.notesV===NOTES_V')+" "+!document.getElementById('modal'));
// batalha
const bt=await p.evaluate(()=>__E('(function(){var m=(G.bats||[]).filter(function(x){return x.bt;})[0];if(!m)return "sem relatorio";showBattle(m.id);return "ok";})()'));await p.waitForTimeout(800);await p.screenshot({path:`/tmp/bat_${W}.png`});
if(bt==="ok"){await p.click('#battle .mx');await p.waitForTimeout(300);}
const bc=await p.evaluate(()=>!document.getElementById('battle'));
// janela comprida (guia natal / item)
await p.evaluate(()=>__E('(function(){var it=G.bag.filter(function(x){return x.t==="eq";})[0]||G.eq.arma;openItem(it.id);})()'));await p.waitForTimeout(300);await p.screenshot({path:`/tmp/item_${W}.png`});
console.log(W,'perfil pecas',n,'fechou',closed,'notas',nv,'batalha',bt,bc);await p.close();}
console.log('erros',errs);await b.close();})();
