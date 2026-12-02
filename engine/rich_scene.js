// ================= RICH: top 5 photo-montage engine =================
const IMGS={};const FOC={ // focus point (fx,fy) of the subject in the photo
 musk_0:[.38,.3],musk_1:[.45,.3],musk_2:[.65,.35],musk_4:[.4,.3],bezos_0:[.38,.3],bezos_1:[.45,.35],bezos_2:[.47,.35],
 page_0:[.42,.25],page_1:[.33,.25],page_2:[.54,.2],page_3:[.52,.35],brin_0:[.33,.38],brin_1:[.38,.3],brin_2:[.38,.5],
 zuck_0:[.45,.6],zuck_1:[.36,.25],zuck_2:[.37,.5],zuck_3:[.31,.3]};
['musk_0','musk_1','musk_2','musk_4','bezos_0','bezos_1','bezos_2','page_0','page_1','page_2','page_3','brin_0','brin_1','brin_2','zuck_0','zuck_1','zuck_2','zuck_3',
 'money','gold','garage','dorm','campus','server','rocket','ev','moscow','skyline'].forEach(n=>{const im=new Image();im.src='photos/'+n+'.jpg';IMGS[n]=im;});
let SHOTS=null;
function sh(t,img,o={}){return Object.assign({t,img,z0:1.06,z1:1.18,px:0,py:0,blur:0},o);}
function buildShots(){const w=Wt;SHOTS=[
 sh(0,'money',{z0:1.15,z1:1.3}),sh(w('h1','zusammen')-0.05,'gold',{z0:1.1,z1:1.25}),
 sh(w('h1','fast')-0.05,'zuck_3',{z0:1.25,z1:1.35}),sh(w('h1','fast')+0.22,'brin_0',{z0:1.25,z1:1.35}),sh(w('h1','zwei')-0.02,'page_0',{z0:1.25,z1:1.35}),
 sh(w('h1','billionen')-0.05,'bezos_0',{z0:1.25,z1:1.35}),sh(w('h1','dollar')-0.05,'musk_1',{z0:1.25,z1:1.35}),sh(w('h1','mehr')-0.05,'skyline',{z0:1.05,z1:1.25}),
 sh(S('h2')-0.05,'musk_1',{z0:1.3,z1:1.45,blur:28}),
 // #5 Zuckerberg
 sh(S('p5')-0.05,'zuck_2',{z0:1.0,z1:1.15}),sh(w('p5','neunzehn')-0.05,'dorm'),sh(w('p5','heute')-0.05,'zuck_1'),sh(w('p5','vermögen')-0.05,'zuck_3',{z0:1.08,z1:1.25}),
 // #4 Brin
 sh(S('p4')-0.05,'brin_0',{z0:1.02,z1:1.15}),sh(w('p4','als')-0.05,'moscow'),sh(w('p4','später')-0.05,'server'),sh(w('p4','rund')-0.05,'brin_1',{z0:1.1,z1:1.25}),
 // #3 Page
 sh(S('p3')-0.05,'page_0',{z0:1.02,z1:1.15}),sh(w('p3','google')-0.05,'campus'),sh(w('p3','name')-0.05,'server',{z0:1.1,z1:1.3}),sh(w('p3','heute')-0.05,'page_3',{z0:1.05,z1:1.22}),
 // #2 Bezos
 sh(S('p2')-0.05,'bezos_1',{z0:1.0,z1:1.15}),sh(w('p2','1994')-0.05,'garage'),sh(w('p2','am')-0.05,'bezos_2',{z0:1.05,z1:1.2}),sh(w('p2','rund')-0.05,'bezos_0',{z0:1.08,z1:1.25}),
 // #1 Musk
 sh(S('p1')-0.05,'musk_4',{z0:1.0,z1:1.18}),sh(w('p1','geboren')-0.05,'musk_2',{z0:1.05,z1:1.2}),sh(w('p1','tesla')-0.05,'ev',{z0:1.2,z1:1.3}),sh(w('p1','spacex')-0.05,'rocket',{z0:1.2,z1:1.32}),sh(w('p1','xai')-0.05,'server',{z0:1.25,z1:1.35}),
 sh(w('p1','laut')-0.05,'musk_1',{z0:1.0,z1:1.15}),
 sh(S('fact')-0.05,'money',{z0:1.1,z1:1.3}),sh(w('fact','über')-0.05,'musk_0'),
 sh(S('cta')-0.05,'skyline',{z0:1.05,z1:1.2}),sh(TL.duration+1,'skyline')];}
const FACES={"bezos_0": [0.417, 0.267, 0.224, 0.194], "bezos_1": [0.511, 0.357, 0.151, 0.227], "bezos_2": [0.563, 0.387, 0.121, 0.182], "brin_0": [0.547, 0.389, 0.364, 0.383], "brin_1": [0.509, 0.331, 0.294, 0.441], "brin_2": [0.492, 0.382, 0.065, 0.049], "musk_0": [0.455, 0.275, 0.162, 0.244], "musk_1": [0.515, 0.406, 0.627, 0.389], "musk_2": [0.792, 0.128, 0.07, 0.084], "musk_4": [0.489, 0.422, 0.205, 0.308], "page_0": [0.461, 0.189, 0.225, 0.169], "page_1": [0.396, 0.162, 0.079, 0.076], "page_2": [0.633, 0.29, 0.107, 0.143], "page_3": [0.628, 0.427, 0.311, 0.343], "zuck_1": [0.478, 0.148, 0.136, 0.182], "zuck_2": [0.455, 0.62, 0.087, 0.085], "zuck_3": [0.351, 0.322, 0.251, 0.377]};
const FACE_BOX={};
function drawImg(name,z,blur,a=1,t=0){const im=IMGS[name];if(!im||!im.naturalWidth)return;const F=FACES[name];
  const base=Math.max(W/im.naturalWidth,H/im.naturalHeight);
  if(F){const fwPx=F[2]*im.naturalWidth*base,fhPx=F[3]*im.naturalHeight*base;const zmax=Math.max(1,Math.min(0.62*W/fwPx,0.42*H/fhPx));z=Math.min(z,zmax);}
  const sc=base*z;const dw=im.naturalWidth*sc,dh=im.naturalHeight*sc;
  const f=F?[F[0],F[1]]:[.5,.45];let x=W/2-f[0]*dw,y=H*0.36-f[1]*dh;x=clamp(x,W-dw,0);
  const yMin=H-dh,yMax=F?Math.max(0,190-(F[1]-F[3]/2)*dh):0;y=clamp(y,yMin,yMax);
  if(y>0){const bs=Math.max(W/im.naturalWidth,H/im.naturalHeight)*1.25;c.save();c.filter='blur(36px) brightness(0.55)';c.drawImage(im,W/2-im.naturalWidth*bs/2,H/2-im.naturalHeight*bs/2,im.naturalWidth*bs,im.naturalHeight*bs);c.restore();
    const gr=c.createLinearGradient(0,y,0,y+80);gr.addColorStop(0,'rgba(0,0,0,0)');gr.addColorStop(1,'rgba(0,0,0,0)');}
  if(F){FACE_BOX[name]=[x+(F[0]-F[2]/2)*dw,y+(F[1]-F[3]/2)*dh,F[2]*dw,F[3]*dh];}
  c.save();c.globalAlpha=a;if(blur)c.filter=`blur(${blur}px) brightness(0.7)`;c.drawImage(im,x,y,dw,dh);c.restore();}
function leak(t,t0,a=1){const p=(t-t0)/0.55;if(p<0||p>1)return;c.save();c.globalCompositeOperation='lighter';const k=Math.sin(Math.PI*p);
  const x=lerp(-200,W+200,p);const g=c.createRadialGradient(x,H*0.35,30,x,H*0.4,H*0.75);g.addColorStop(0,`rgba(255,150,120,${0.75*k*a})`);g.addColorStop(0.5,`rgba(255,60,120,${0.35*k*a})`);g.addColorStop(1,'rgba(255,0,80,0)');c.fillStyle=g;c.fillRect(0,0,W,H);c.restore();}
function flashW(t,t0,a=0.8,d=0.18){const p=(t-t0)/d;if(p<0||p>1)return;c.save();c.globalAlpha=a*(1-p);c.fillStyle='#fff';c.fillRect(0,0,W,H);c.restore();}
function rankBig(n,t,t0){const p=prog(t,t0,0.55);if(p<=0||t>t0+1.25)return;const a=t<t0+0.95?1:1-prog(t,t0+0.95,0.3);const s=1.8-0.8*eback(clamp(p*1.3));
  c.save();c.globalAlpha=a;c.translate(W/2,H*0.42);c.scale(s,s);c.font="400 420px Anton";c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';
  c.shadowColor='rgba(0,0,0,.6)';c.shadowBlur=40;c.lineWidth=22;c.strokeStyle='#000';c.strokeText('#'+n,0,0);c.shadowBlur=0;
  const g=c.createLinearGradient(0,-200,0,200);g.addColorStop(0,'#fff6c8');g.addColorStop(0.5,'#ffd23a');g.addColorStop(1,'#e08a00');c.fillStyle=g;c.fillText('#'+n,0,0);c.restore();}
function badge(n,t,t0,t1){const e=env(t,t0+1.0,t1,.25,.2);if(!e)return;withT(110,205,e.s,e.a,0,()=>{c.save();c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=16;const g=c.createLinearGradient(0,-70,0,70);g.addColorStop(0,'#ffe27a');g.addColorStop(1,'#e09400');c.fillStyle=g;c.beginPath();c.arc(0,0,72,0,7);c.fill();c.restore();
  c.font="400 96px Anton";c.fillStyle='#111';c.textAlign='center';c.textBaseline='middle';c.fillText(n,0,6);});}
function nameplate2(name,role,t,t0,t1){const e=env(t,t0,t1,.3,.25);if(!e)return;const x=W/2,y=1230;
  c.save();c.globalAlpha=e.a;c.translate(0,(1-eo(clamp(e.p)))*40);mapLabel(name.toUpperCase(),x,y,104,1);c.font="900 34px Roboto";c.letterSpacing='4px';c.textAlign='center';c.fillStyle='#ffd84a';c.shadowColor='rgba(0,0,0,.8)';c.shadowBlur=10;c.fillText(role,x,y+82);c.restore();}
function money(val,t,t0,t1,label='VERMÖGEN',fmt=null){const e=env(t,t0,t1,.25,.25);if(!e)return;const p=eo(prog(t,t0,0.9));const v=Math.round(val*p);
  withT(W/2,1235,e.s,e.a,0,()=>{c.font="400 44px Anton";c.letterSpacing='4px';c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';c.lineWidth=10;c.strokeStyle='#000';c.strokeText(label,0,-112);c.fillStyle='#fff';c.fillText(label,0,-112);
    c.letterSpacing='2px';c.font="400 170px Anton";const txt=fmt?fmt(v,p):`$${v} MRD.`;c.lineWidth=20;c.shadowColor='rgba(0,0,0,.6)';c.shadowBlur=30;c.strokeText(txt,0,10);c.shadowBlur=0;
    const g=c.createLinearGradient(0,-80,0,90);g.addColorStop(0,'#fff6c8');g.addColorStop(0.5,'#ffd23a');g.addColorStop(1,'#e08a00');c.fillStyle=g;c.fillText(txt,0,10);c.letterSpacing='0px';});}
function pill(val,t,t0,t1){const e=env(t,t0,t1,.25,.25);if(!e)return;const v=Math.round(val*eo(prog(t,t0,0.7)));
  withT(W/2,1270,0.9+0.1*e.s,e.a,0,()=>{c.font="400 66px Anton";c.letterSpacing='2px';const txt=`$${v} MRD.`;const tw=c.measureText(txt).width;c.font="400 30px Anton";const lw=c.measureText('VERMÖGEN').width;const w=tw+lw+90;
    c.save();c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=18;c.fillStyle='rgba(10,12,18,.82)';c.beginPath();c.roundRect(-w/2,-50,w,100,50);c.fill();c.restore();
    c.textBaseline='middle';c.textAlign='left';c.font="400 30px Anton";c.fillStyle='rgba(255,255,255,.75)';c.fillText('VERMÖGEN',-w/2+34,2);
    c.font="400 66px Anton";c.fillStyle='#ffd23a';c.fillText(txt,-w/2+34+lw+22,2);c.letterSpacing='0px';});}
function topBar(t){const segs=[['p5',5],['p4',4],['p3',3],['p2',2],['p1',1]];if(t<S('p5')-0.1||t>S('cta'))return;c.save();
  segs.forEach(([id,n],i)=>{const x=W/2-2*120+i*120,on=t>=S(id)-0.05;c.globalAlpha=on?1:0.45;c.fillStyle=on?'#ffd23a':'rgba(255,255,255,.6)';c.beginPath();c.roundRect(x-48,96,96,12,6);c.fill();});c.restore();}
function frame(t){c.clearRect(0,0,W,H);c.fillStyle='#000';c.fillRect(0,0,W,H);
  let i=0;while(i<SHOTS.length-2&&t>=SHOTS[i+1].t)i++;const s=SHOTS[i],nx=SHOTS[i+1];const d=Math.max(0.3,nx.t-s.t);const p=clamp((t-s.t)/d);
  const punch=1+0.06*(1-eo(clamp((t-s.t)/0.25)));drawImg(s.img,lerp(s.z0,s.z1,p)*punch,s.blur,1,t);window.CUR_SHOT=s.img;
  // grade: vignette + bottom gradient for captions
  const vg=c.createRadialGradient(W/2,H*0.45,H*0.32,W/2,H*0.5,H*0.8);vg.addColorStop(0,'rgba(0,0,0,0)');vg.addColorStop(1,'rgba(0,0,0,.55)');c.fillStyle=vg;c.fillRect(0,0,W,H);
  const bg=c.createLinearGradient(0,H*0.6,0,H);bg.addColorStop(0,'rgba(0,0,0,0)');bg.addColorStop(1,'rgba(0,0,0,.55)');c.fillStyle=bg;c.fillRect(0,0,W,H);
  // transitions
  SHOTS.forEach((q,k)=>{if(k===0)return;if(['p5','p4','p3','p2','p1'].some(id=>Math.abs(q.t-(S(id)-0.05))<0.01))leak(t,q.t-0.25,1);else flashW(t,q.t,q.t<S('h2')?0.55:0.25,0.14);});
  // HOOK overlays
  {const e=env(t,0.05,E('h1')+0.1,.2,.2);if(e){mapLabel('TOP 5',W/2,330,150,e.a);c.save();c.globalAlpha=e.a;c.font="400 64px Anton";c.letterSpacing='3px';c.textAlign='center';c.fillStyle='#ffd23a';c.shadowColor='rgba(0,0,0,.8)';c.shadowBlur=12;c.fillText('DIE REICHSTEN MENSCHEN DER WELT',W/2,440);c.restore();}}
  {const e=env(t,Wt('h1','zwei')-0.1,Wt('h1','mehr')-0.15,.2,.2);if(e)money(1900,t,Wt('h1','zwei')-0.1,Wt('h1','mehr')-0.15,'ZUSAMMEN',(v,p)=>p>=1?'$1,9 BIO.':'$'+(v/1000).toFixed(1).replace('.',',')+' BIO.');}
  {const e=env(t,S('h2'),E('h2')+0.3,.25,.25);if(e){serifTitle('?',W/2,H*0.42,420,null,e.a,e.s);mapLabel('WER IST PLATZ 1?',W/2,330,110,e.a);
    const e2=env(t,Wt('h2','doppelt')-0.1,E('h2')+0.3,.25,.25);if(e2)mapLabel('×2',W/2,1150,200,e2.a);}}
  // persons
  const P=[['p5',5,'Mark Zuckerberg','META · FACEBOOK · INSTAGRAM',220,'vermögen'],['p4',4,'Sergey Brin','MITGRÜNDER VON GOOGLE',225,'rund'],['p3',3,'Larry Page','MITGRÜNDER VON GOOGLE',240,'rund'],['p2',2,'Jeff Bezos','GRÜNDER VON AMAZON',370,'rund'],['p1',1,'Elon Musk','TESLA · SPACEX · XAI',860,'rund']];
  P.forEach(([id,n,name,role,val,mw])=>{const t0=S(id),t1=E(id);rankBig(n,t,t0-0.05);badge(n,t,t0,t1+0.3);
    const tn=Wt(id,name.split(' ')[0].toLowerCase());nameplate2(name,role,t,tn-0.1,Math.min(t1,tn+2.6));
    const tm=Wt(id,mw);pill(val,t,tm-0.05,t1+0.35);});
  // story labels
  const L=(txt,t0,t1,y=380)=>{const e=env(t,t0,t1-0.18,.2,.12);if(e)mapLabel(txt,W/2,y,96,e.a);};
  L('MIT 19 · HARVARD',Wt('p5','neunzehn')-0.05,Wt('p5','heute')-0.1);L('GOOGOL = 1 + 100 NULLEN',Wt('p3','name')-0.05,Wt('p3','heute')-0.1);L('PAKETE SELBST GEPACKT',Wt('p2','am')-0.05,Wt('p2','rund')-0.1);
  L('SÜDAFRIKA',Wt('p1','geboren')-0.05,Wt('p1','tesla')-0.08);{const e=env(t,Wt('h1','mehr')-0.05,E('h1')+0.1,.25,.2);if(e){mapLabel('MEHR ALS DIE',W/2,1050,96,e.a);mapLabel('MEISTEN LÄNDER',W/2,1160,110,e.a);}}L('SOWJETUNION → USA',Wt('p4','als')-0.05,Wt('p4','später')-0.1);L('GOOGLE',Wt('p4','google')-0.1,Wt('p4','rund')-0.1);
  L('STANFORD',Wt('p3','stanford')-0.2,Wt('p3','name')-0.25);L('1994 · GARAGE',Wt('p2','1994')-0.05,Wt('p2','am')-0.25);
  L('TESLA',Wt('p1','tesla')-0.05,Wt('p1','spacex')-0.08,380);L('SPACEX',Wt('p1','spacex')-0.05,Wt('p1','xai')-0.08,380);L('XAI',Wt('p1','xai')-0.05,Wt('p1','laut')-0.1,380);
  {const e=env(t,S('fact'),E('fact')+0.3,.25,.25);if(e){c.save();c.globalAlpha=e.a;c.font="400 64px Anton";c.textAlign='center';c.fillStyle='#fff';c.shadowColor='rgba(0,0,0,.8)';c.shadowBlur=12;c.fillText('$1.000 PRO SEKUNDE',W/2,360);c.restore();
    const e2=env(t,Wt('fact','über')-0.1,E('fact')+0.3,.25,.25);if(e2){const y=Math.round(27*eo(prog(t,Wt('fact','über')-0.1,0.9)));c.save();c.globalAlpha=e2.a;c.font="400 230px Anton";c.textAlign='center';c.textBaseline='middle';c.lineWidth=20;c.strokeStyle='#000';c.lineJoin='round';c.strokeText(y+'+',W/2,1110);
      const g=c.createLinearGradient(0,1010,0,1210);g.addColorStop(0,'#fff6c8');g.addColorStop(1,'#e08a00');c.fillStyle=g;c.fillText(y+'+',W/2,1110);c.font="400 80px Anton";c.lineWidth=12;c.strokeText('JAHRE',W/2,1255);c.fillStyle='#fff';c.fillText('JAHRE',W/2,1255);c.restore();}}}
  {const e=env(t,S('cta')-0.05,TL.duration,.3,.3);if(e){serifTitle('Eine Milliarde?',W/2,380,92,'Milliarde',e.a,e.s);mapLabel("SCHREIB'S IN DIE KOMMENTARE!",W/2,510,62,e.a*clamp(prog(t,Wt('cta','schreib')-0.1,0.4)));}}
  topBar(t);
  cinemaFx(t);captionsPro(t);
  c.font="500 17px Roboto";c.letterSpacing='0px';c.textAlign='left';c.textBaseline='alphabetic';c.fillStyle='rgba(255,255,255,.6)';c.fillText('Quelle: Forbes Real-Time Billionaires, Stand 28.11.2026 · Fotos: Wikimedia Commons (CC BY / CC BY-SA / gemeinfrei)',22,H-24);}
window.prepare=async()=>{};
window.render=function(t){if(!CHUNKS){buildShots();buildChunks();FLASHES=[];
  SHAKES=['p5','p4','p3','p2','p1'].map(id=>[S(id)+0.05,12]).concat([[Wt('h2','doppelt'),8],[Wt('p1','laut'),6]]);}frame(t);applyShake(t);};
window.ready=Promise.all(Object.values(IMGS).map(im=>im.decode().catch(()=>0))).then(()=>document.fonts.ready).then(()=>Promise.all([document.fonts.load("700 40px 'Libre Baskerville'"),document.fonts.load("900 40px Roboto"),document.fonts.load("500 40px Roboto"),document.fonts.load("400 40px Anton")]));
</script></body></html>
