const { chromium } = require('playwright'); const path=require('path');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+path.join(__dirname,'scene.html'));await p.evaluate(()=>window.ready);
const errs=await p.evaluate(()=>{const out=[];for(let f=0;f<=TL.duration*30;f++){try{render(f/30);}catch(e){out.push((f/30).toFixed(2)+" "+String(e)+" "+(e&&e.stack));}}return out;});
console.log(errs.length?errs.slice(0,10).join('\n'):'no errors');await b.close();})();
