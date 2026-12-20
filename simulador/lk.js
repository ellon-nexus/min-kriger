const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();for(const W of [390,1280]){const p=await b.newPage({viewport:{width:W,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(1500);
await p.evaluate(()=>__E('newGame("Teste","m1");G.lvl=20;G=migrate(G);G.notesV=NOTES_V;for(var i=0;i<4;i++)giveItem(mkItem(pick(SLOTS),40,4,0),1);TAB="kriger";render();'));await p.waitForTimeout(600);
const el=await p.$('.lkb');if(el){await el.scrollIntoViewIfNeeded();const bb=await el.boundingBox();console.log(W,bb,errs);await p.screenshot({path:'/tmp/lk'+W+'.jpg',clip:{x:Math.max(0,bb.x-150),y:Math.max(0,bb.y-120),width:320,height:200}});}else console.log('sem lkb',errs);}
await b.close();})();
