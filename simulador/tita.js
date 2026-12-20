const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(1500);
const saves=JSON.parse(fs.readFileSync('/tmp/saves.json'));
const r=await p.evaluate((saves)=>{var out=[];for(const tk of [0,1,1.1,1.2,1.3,1.4]){window.__TK=tk||undefined;var tot=0,n=0;for(const sv of saves){try{__E('G=migrate(JSON.parse('+JSON.stringify(sv)+'))');var d=__E(`(function(){var s=0;for(var i=0;i<60;i++){var H=heroStats(),T=titaFoe(5e6),res=fight(H,T);s+=T.hp-res.hb;}return s/60;})()`);if(!window.__B)window.__B={};var k=__E('G.nome');if(!tk)window.__B[k]=d;else{tot+=d/window.__B[k];n++;}}catch(e){window.__ER=String(e)}}out.push([tk,n?tot/n:1]);}return [out,window.__ER];},saves);
console.log(JSON.stringify(r));await b.close();})();
