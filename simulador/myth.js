const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(1500);
console.log(await p.evaluate(()=>__E(`(function(){newGame("T","m1");G.lvl=35;G=migrate(G);var it=rndMythic(QLV[5]),r=giveItem(it);var x=G.bag.filter(function(i){return i&&i.q===5;})[0];return JSON.stringify({q:x&&x.q,l:x&&x.l,lock:lockMsgs(x),mk:mkOk(x)});})()`)),errs);await b.close();})();
