const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(1500);
const r=await p.evaluate(()=>__E(`(function(){var o=[];function A(img,n,et){o.push([img,(n&&n[0])||n,et]);}
Object.keys(YGD).forEach(function(k){A("img/ygg/m/"+k+".webp",YGD[k],YGD[k][2]);});
YGM.forEach(function(w,wi){w.forEach(function(m,i){A("img/ygg/w"+(wi+1)+"_"+(i+1)+".webp",m,m[2]);});});
REGIONS.forEach(function(R,r){(R.t||[]).forEach(function(m,i){A(enSrc(r,i),m,m[2]);});A(bossSrc(r),R.boss.n,"h");});
YMON.forEach(function(m,i){A(yuleImg(i),m[0],m[2]);});CLGOD.forEach(function(g,i){A(clGodSrc(i),g,"m");});A("img/npc/tita_b.webp","Bergrisi","m");
return JSON.stringify(o);})()`));require('fs').writeFileSync('/tmp/enlist.json',r);console.log(JSON.parse(r).length);await b.close();})();
