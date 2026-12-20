const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();const errs=[];
for(const W of [390,1280]){const p=await b.newPage({viewport:{width:W,height:900}});p.on('pageerror',e=>errs.push(W+':'+e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(1200);
const saves=JSON.parse(fs.readFileSync('/tmp/saves.json'));
const r=await p.evaluate((saves)=>{var o=[];saves.slice(0,17).forEach(function(sv){try{__E('G=migrate(JSON.parse('+JSON.stringify(sv)+'))');o.push(__E(`(function(){var it=mkLegend(Math.max(36,G.lvl),"bers_elmo");var lk=lockMsgs(it).length;var ok=giveItem(it,1);var x=G.bag.filter(function(i){return i&&i.u==="bers_elmo";}).pop();if(!x)return G.nome+":armazem cheio";var can=canUse(x);if(can){equip(x.id);}var g=gearOf?gearOf():null;var src=avSrc(G.av,[gcode(G.eq.elmo),gcode(G.eq.armadura)]);TAB="kriger";render();openItem(G.eq.elmo&&G.eq.elmo.u==="bers_elmo"?G.eq.elmo.id:x.id);return G.nome+":"+G.lvl+":"+(can?"equipou":"bloqueado")+":"+src.slice(0,30)+":"+mkOk(x)+":"+ival(x);})()`));}catch(e){o.push('ERRO '+e.message);}});return o;},saves);
console.log(W,r.join(' | '));await p.close();}
console.log('erros',errs);await b.close();})();
