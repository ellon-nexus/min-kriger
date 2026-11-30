const {carregar}=require('./carregar');const S=carregar(require('path').join(__dirname,'..','index.html'));S.setEN(false);
const RU={arma:['thurisaz','sowilo'],armadura:['algiz','uruz'],elmo:['uruz','algiz'],escudo:['algiz','uruz'],luvas:['thurisaz','sowilo'],botas:['uruz','algiz'],colar:['thurisaz','uruz'],anel:['thurisaz','sowilo'],pulseira:['thurisaz','uruz']};
const LV=[37,50,55,65,75,85,90,100,110,115,125,135,145,150,160];
function ref(g){const t=(LV[g]-37)/123;return {lvl:LV[g],my:Math.max(0,Math.round(9*(LV[g]-100)/60)),f:Math.round(5+5*t),r:Math.round(2+3*t)};}
function kr(o,i){S.newGame('K'+i,'m1');const G=S.getG();G.lvl=o.lvl;const pts=5+(o.lvl-1)*3;G.attr={for:5+Math.round(pts*.25),des:5+Math.round(pts*.25),vig:5+Math.round(pts*.25),sab:5+Math.round(pts*.25)};
 S.SLOTS.forEach((s,si)=>{const it=si>=(o.my!=null?o.my:(o.q==='m'?9:0))?(s==='arma'?S.mkLegend(o.lvl,'matador'):s==='pulseira'?S.mkItem('pulseira',o.lvl,3,0):S.mkLegend(o.lvl,'lobo_'+s)):S.mkMythic(o.lvl,'valq_'+s,o.f);it.f=o.f;it.r=it.r.map((x,j)=>({k:RU[s][j%2],l:o.r}));G.eq[s]=it;});
 const h=S.heroStats();return {nm:'K'+i,lvl:o.lvl,av:'',s:{hp:h.hp,d:h.d,arm:h.arm,des:h.des,sab:h.sab,crit:h.crit,blk:h.blk,vamp:h.vamp}};}
function rate(g,grp,n,T){let v=0;for(let t=0;t<T;t++){const acc={};for(let i=0;i<n;i++)acc['k'+i]=grp[i];if(S.clFight({id:'t'+g+'_'+n+'_'+t,g,acc,test:1}).win)v++;}return v/T;}
// fração da vida de um kriger que cada golpe do Odin atual tira a um kriger de nível 160 mítico +10
const odinGrp=[...Array(10)].map((_,i)=>kr({lvl:160,my:9,f:10,r:5},i));
function frac(g,grp){const E=S.clBoss(g),k=grp[0].s,eff=k.arm*(1-E.sab/(E.sab+60));const dm=((E.d[0]+E.d[1])/2)*100/(100+eff)-eff*.02;return dm/k.hp;}
const F0=frac(14,odinGrp);console.error('fração Odin atual',F0.toFixed(3));
const out=[];
for(let g=0;g<15;g++){const o=ref(g);S.CLGOD[g][2]=LV[g];const grp=[...Array(15)].map((_,i)=>kr(o,i));
 // dano: mesma fração por golpe que o Odin atual
 let lo=1,hi=1e5;for(let k=0;k<60;k++){const m=Math.sqrt(lo*hi);S.CLGK[g]=[1,m];if(frac(g,grp)<F0)lo=m;else hi=m;}const dmul=Math.sqrt(lo*hi);
 lo=1;hi=1e5;for(let k=0;k<40;k++){const m=Math.sqrt(lo*hi);S.CLGK[g]=[m,dmul];if(rate(g,grp,10,300)>0.78)lo=m;else hi=m;}
 S.CLGK[g]=[+Math.sqrt(lo*hi).toFixed(1),+dmul.toFixed(1)];
 const r=[8,9,10,11,12].map(n=>Math.round(rate(g,grp,n,400)*100));
 out.push(S.CLGK[g]);console.error(S.CLGOD[g][0],JSON.stringify(o),S.CLGK[g],'8..12k:',r.join(' '));}
console.log(JSON.stringify(out));
