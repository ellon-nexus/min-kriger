const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(1500);
console.log(await p.evaluate(()=>__E(`(function(){newGame("T","m1");G.lvl=40;G=migrate(G);var o=[];[16,90,36,56].forEach(function(n){var f=ygFoe(n);o.push(N(ygMon(n).nm)+":"+(f.E.blk||0));});o.push("boss0:"+(dgFoe(0,NF(0)-1).E.blk||0));return o.join(" | ");})()`)),errs);await b.close();})();
