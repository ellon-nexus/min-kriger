const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(1500);
await p.evaluate(()=>__E('newGame("Ellonson","m1");G.lvl=48;G=migrate(G);G.notesV=NOTES_V;var it=mkLegend(48,"bers_elmo");G.eq.elmo=it;var it2=mkLegend(48,"bers_elmo");giveItem(it2,1);TAB="kriger";render();'));
await p.waitForTimeout(2500);await p.evaluate(()=>__E('render()'));await p.waitForTimeout(800);
await p.screenshot({path:'/tmp/bk_kriger.jpg',quality:70});
const id=await p.evaluate(()=>__E('G.bag.filter(function(i){return i&&i.u==="bers_elmo";})[0].id'));
await p.evaluate((id)=>__E('openItem('+JSON.stringify(id)+')'),id).catch(e=>console.log('oi',e.message));await p.waitForTimeout(800);
await p.screenshot({path:'/tmp/bk_item.jpg',quality:70});console.log(errs);await b.close();})();
