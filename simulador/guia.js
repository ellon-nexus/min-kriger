const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();for(const W of [390,1280]){const p=await b.newPage({viewport:{width:W,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(1500);
await p.evaluate(()=>__E('newGame("Teste","m1");G.lvl=20;G=migrate(G);G.notesV=NOTES_V;TAB="sagas";FAQOPEN=-1;render();'));await p.waitForTimeout(500);
const n=await p.evaluate(()=>document.querySelectorAll('details.faq').length);console.log(W,'fichas',n,errs);
await p.evaluate(()=>{var r=[...document.querySelectorAll('.regs button')].pop();r.scrollIntoView({block:'start'});window.scrollBy(0,-80);});await p.screenshot({path:'/tmp/g'+W+'.jpg',quality:60});
await p.evaluate(()=>__E('notesTick()'));await p.waitForTimeout(300);const t=await p.evaluate(()=>document.querySelector('#modal')&&document.querySelector('#modal').innerText.slice(0,80));console.log(t);}
await b.close();})();
