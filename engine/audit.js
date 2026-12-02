const { chromium } = require('playwright'); const path=require('path');
(async()=>{const dir=process.argv[2];const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+path.join(dir,'scene.html'));await p.evaluate(()=>window.ready);
const r=await p.evaluate(()=>audit(4));
const g=new Map();for(const[t,k,m] of r){const key=k+' '+m;if(!g.has(key))g.set(key,[]);g.get(key).push(t);}
for(const[k,ts] of g){const rng=[];let s=ts[0],pv=ts[0];for(const x of ts.slice(1)){if(x-pv>0.3){rng.push([s,pv]);s=x;}pv=x;}rng.push([s,pv]);console.log(rng.map(([a,b])=>a.toFixed(1)+'-'+b.toFixed(1)).join(',').padEnd(26),k);}
console.log('total issues',g.size);await b.close();})();
