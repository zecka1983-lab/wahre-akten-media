// ================= RICH: top 5 photo-montage engine =================
const IMGS={};
(window.PHOTOS||[]).forEach(n=>{const im=new Image();im.src='photos/'+n+'.jpg';IMGS[n]=im;});
let SHOTS=null;
function sh(t,img,o={}){return Object.assign({t,img,z0:1.06,z1:1.18,px:0,py:0,blur:0},o);}
function buildShots(){const w=Wt;SHOTS=[
 sh(0,'stallone_0',{z0:1.25,z1:1.35}),sh(w('h1','einmal')-0.05,'dog',{z0:1.08,z1:1.22}),sh(w('h1','weil')-0.05,'money',{z0:1.1,z1:1.25,blur:10}),
 sh(S('h2')-0.05,'spotlight',{z0:1.05,z1:1.2}),sh(w('h2','platz')-0.05,'oprah_0',{z0:1.3,z1:1.45,blur:28}),
 sh(S('p5')-0.05,'pratt_0',{z0:1.0,z1:1.15}),sh(w('p5','hawaii')-0.05,'van'),sh(w('p5','kellner')-0.05,'diner'),sh(w('p5','heute')-0.05,'pratt_1',{z0:1.05,z1:1.2}),
 sh(S('p4')-0.05,'swank_0',{z0:1.0,z1:1.15}),sh(w('p4','los')-0.05,'hollywood'),sh(w('p4','anfang')-0.05,'car_night'),sh(w('p4','später')-0.05,'swank_0',{z0:1.2,z1:1.35}),
 sh(S('p3')-0.05,'carrey_0',{z0:1.0,z1:1.15}),sh(w('p3','vwbus')-0.05,'vwbus'),sh(w('p3','fünfzehn')-0.05,'factory'),sh(w('p3','fabrik')-0.05,'carrey_1',{z0:1.05,z1:1.2}),
 sh(S('p2')-0.05,'stallone_0',{z0:1.0,z1:1.15}),sh(w('p2','pleite')-0.05,'dog'),sh(w('p2','dann')-0.05,'script'),sh(w('p2','den')-0.05,'stallone_1',{z0:1.05,z1:1.2}),
 sh(S('p1')-0.05,'oprah_0',{z0:1.0,z1:1.15}),sh(w('p1','armut')-0.05,'sacks'),sh(w('p1','heute')-0.05,'oprah_0',{z0:1.25,z1:1.4}),
 sh(S('cta')-0.05,'spotlight',{z0:1.05,z1:1.2}),sh(TL.duration+1,'spotlight')];}
const FACES=window.FACESD||{};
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
  c.save();c.globalAlpha=a;c.translate(W/2,330);c.scale(s,s);c.font="400 230px Anton";c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';
  c.shadowColor='rgba(0,0,0,.6)';c.shadowBlur=40;c.lineWidth=14;c.strokeStyle='#000';c.strokeText('#'+n,0,0);c.shadowBlur=0;
  const g=c.createLinearGradient(0,-110,0,110);g.addColorStop(0,'#fff6c8');g.addColorStop(0.5,'#ffd23a');g.addColorStop(1,'#e08a00');c.fillStyle=g;c.fillText('#'+n,0,0);c.restore();}
function badge(n,t,t0,t1){const e=env(t,t0+1.0,t1,.25,.2);if(!e)return;withT(110,205,e.s,e.a,0,()=>{c.save();c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=16;const g=c.createLinearGradient(0,-70,0,70);g.addColorStop(0,'#ffe27a');g.addColorStop(1,'#e09400');c.fillStyle=g;c.beginPath();c.arc(0,0,72,0,7);c.fill();c.restore();
  c.font="400 96px Anton";c.fillStyle='#111';c.textAlign='center';c.textBaseline='middle';c.fillText(n,0,6);});}
function nameplate2(name,role,t,t0,t1){const e=env(t,t0,t1,.3,.25);if(!e)return;const x=W/2,y=1080;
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
  {const e=env(t,0.05,Wt('h1','weil')-0.1,.2,.2);if(e){mapLabel('TOP 5',W/2,330,150,e.a);c.save();c.globalAlpha=e.a;c.font="400 60px Anton";c.letterSpacing='3px';c.textAlign='center';c.fillStyle='#ffd23a';c.shadowColor='rgba(0,0,0,.8)';c.shadowBlur=12;c.fillText('STARS, DIE GANZ UNTEN WAREN',W/2,440);c.restore();}}
  {const e=env(t,Wt('h1','weil')-0.1,E('h1')+0.2,.2,.2);if(e)money(0,t,Wt('h1','weil')-0.1,E('h1')+0.2,'KONTOSTAND',()=>'$0');}
  {const e=env(t,S('h2'),E('h2')+0.3,.25,.25);if(e){serifTitle('?',W/2,H*0.42,420,null,e.a,e.s);mapLabel('WER IST PLATZ 1?',W/2,330,110,e.a);}}
  // persons
  const P=[['p5',5,'Chris Pratt','GUARDIANS OF THE GALAXY · JURASSIC WORLD'],['p4',4,'Hilary Swank','2 OSCARS'],['p3',3,'Jim Carrey','DIE MASKE · DER GRINCH'],['p2',2,'Sylvester Stallone','ROCKY · RAMBO'],['p1',1,'Oprah Winfrey','TV-LEGENDE · MILLIARDÄRIN']];
  P.forEach(([id,n,name,role])=>{const t0=S(id),t1=E(id);rankBig(n,t,t0-0.05);
    const tn=Wt(id,name.split(' ')[0].toLowerCase());const nx=(SHOTS.find(q=>q.t>tn+0.3)||{t:t1}).t;nameplate2(name,role,t,tn-0.1,Math.min(t1,tn+2.6,nx-0.05));});
  const L=(txt,t0,t1,y=380)=>{const e=env(t,t0,t1-0.18,.2,.12);if(e)mapLabel(txt,W/2,y,96,e.a);};
  L('MIT 19 · IM VAN',Wt('p5','hawaii')-0.05,Wt('p5','kellner')-0.1);L('KELLNER',Wt('p5','kellner')-0.05,Wt('p5','heute')-0.1);
  L('SCHLAFEN IM AUTO',Wt('p4','anfang')-0.05,Wt('p4','später')-0.1);L('2× OSCAR',Wt('p4','später')-0.05,E('p4')+0.2);
  L('LEBEN IM VW-BUS',Wt('p3','vwbus')-0.25,Wt('p3','fünfzehn')-0.1);L('MIT 15 · PUTZKRAFT',Wt('p3','fünfzehn')-0.05,E('p3')+0.2);
  {const e=env(t,Wt('p2','fünfzig')-0.1,Wt('p2','dann')-0.1,.2,.2);if(e)money(50,t,Wt('p2','fünfzig')-0.1,Wt('p2','dann')-0.1,'HUND VERKAUFT FÜR',(v)=>'$'+v);}
  L('„ROCKY“',Wt('p2','rocky')-0.1,Wt('p2','den')-0.1);
  {const e=env(t,Wt('p2','fünfzehntausend')-0.1,E('p2')+0.05,.2,.2);if(e)money(15000,t,Wt('p2','fünfzehntausend')-0.1,E('p2')+0.05,'ZURÜCKGEKAUFT FÜR',(v)=>'$'+v.toLocaleString('de-DE'));}
  L('KLEIDER AUS KARTOFFELSÄCKEN',Wt('p1','kleider')-0.1,Wt('p1','heute')-0.1);
  {const e=env(t,Wt('p1','milliardärin')-0.1,E('p1')+0.05,.2,.2);if(e)money(0,t,Wt('p1','milliardärin')-0.1,E('p1')+0.05,'HEUTE',()=>'MILLIARDÄRIN');}
  {const e=env(t,S('cta')-0.05,TL.duration,.3,.3);if(e){serifTitle('Überrascht?',W/2,380,100,null,e.a,e.s);mapLabel("SCHREIB'S IN DIE KOMMENTARE!",W/2,510,62,e.a*clamp(prog(t,Wt('cta','schreib')-0.1,0.4)));}}
  cinemaFx(t);captionsPro(t);
  c.font="500 17px Roboto";c.letterSpacing='0px';c.textAlign='left';c.textBaseline='alphabetic';c.fillStyle='rgba(255,255,255,.6)';c.fillText(window.CREDIT||'Fotos: Wikimedia Commons (CC BY / CC BY-SA / gemeinfrei) · Illustrationen: KI',22,H-24);}
window.prepare=async()=>{};
window.render=function(t){if(!CHUNKS){buildShots();buildChunks();FLASHES=[];
  SHAKES=['p5','p4','p3','p2','p1'].map(id=>[S(id)+0.05,12]).concat([[Wt('h1','weil'),8],[Wt('p2','fünfzehntausend'),8]]);}frame(t);applyShake(t);};
window.ready=Promise.all(Object.values(IMGS).map(im=>im.decode().catch(()=>0))).then(()=>document.fonts.ready).then(()=>Promise.all([document.fonts.load("700 40px 'Libre Baskerville'"),document.fonts.load("900 40px Roboto"),document.fonts.load("500 40px Roboto"),document.fonts.load("400 40px Anton")]));
</script></body></html>
