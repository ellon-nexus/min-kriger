const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();const nav=[];p.on('framenavigated',f=>{if(f===p.mainFrame())nav.push(f.url())});
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(4000);console.log(nav);
console.log(await p.evaluate(()=>__E('newGame("T","m1");G=migrate(G);G.notesV="2026-12-30";notesTick();!!$("modal")')));
console.log(await p.evaluate(()=>__E('closeModal&&closeModal();G.notesV="2026-12-12d";notesTick();!!$("modal")')));
await b.close();})();
