const { chromium } = require('playwright'); const path=require('path');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('PAGEERR',e.message));p.on('console',m=>console.log('CONSOLE',m.text()));
await p.goto('file://'+path.join(__dirname,'scene.html'));await p.evaluate(()=>window.ready);
console.log(await p.evaluate(()=>{try{render(0.5);return 'ok'}catch(e){return String(e)+' '+(e&&e.stack)}}));await b.close();})();
