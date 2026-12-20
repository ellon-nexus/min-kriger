const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();const p=await b.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(1500);
const ids=(process.env.IDS||'m1').split(','),ars=(process.env.ARS||'0,1,3,u,c,y,n').split(',');
const r=await p.evaluate(async([ids,ars])=>{var out={};for(const id of ids)for(const ar of ars){var u=__E('avSrc("'+id+'",["b","'+ar+'"])');var k=id+'_b'+ar;for(let i=0;i<40&&!__E('AVC["'+k+'"]');i++)await new Promise(r=>setTimeout(r,100));out[k]=__E('AVC["'+k+'"]')||u;}return out;},[ids,ars]);
for(const k in r){if(r[k].startsWith('data:'))fs.writeFileSync('/tmp/avb_'+k+'.webp',Buffer.from(r[k].split(',')[1],'base64'));else console.log('sem',k,r[k]);}
console.log(errs);await b.close();})();
