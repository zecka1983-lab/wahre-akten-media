// ================= HYBRID EXPLAINER STYLE =================
const BORDER_PATH=[[47.047,9.474],[47.056,9.486],[47.064,9.497],[47.072,9.512]];
const PHOTO={};['johann2','uniform'].forEach(n=>{const im=new Image();im.src='photos/'+n+'.jpg';PHOTO[n]=im;});
ALIAS.ch_soldier=['us_neutral','sepia(1) hue-rotate(38deg) saturate(1.5) brightness(1.25)'];
ALIAS.ch_captain=['us_angry','sepia(1) hue-rotate(38deg) saturate(1.5) brightness(1.2)'];
function colC(tt,i=4){return along(BORDER_PATH,clamp(0.25+prog(tt,0,E('s2')+0.5)*0.75-i*0.055));}
function buildCam(){CAM=[];
 for(let tt=0;tt<S('s1');tt+=0.5){const[la,lo]=colC(tt,4);CAM.push([tt,la+0.004,lo+0.004,lerp(13.2,13.5,tt/S('s1'))]);}
 const[a1,b1]=colC(S('s1')+0.3,7);CAM.push([S('s1')+0.3,a1+0.0003,b1+0.0012,15.4]);const[a2,b2]=colC(S('s2')+0.2,8);CAM.push([S('s2')+0.2,a2+0.0003,b2+0.0012,15.45]);CAM.push([E('s2'),a2+0.0003,b2+0.0012,15.5]);
 CAM.push([Wt('l1','liechtenstein')+0.4,47.10,9.52,10.9]);CAM.push([TL.duration,47.10,9.52,10.75]);}
// --- typography ---
function serifTitle(text,x,y,sz,accent,a=1,s=1){if(a<=0)return;c.save();c.globalAlpha*=a;c.translate(x,y);c.scale(s,s);c.font=`700 ${sz}px 'Libre Baskerville'`;c.textAlign='center';c.textBaseline='middle';
  const parts=accent?text.split(accent):[text];const full=text;const tw=c.measureText(full).width;let xx=-tw/2;
  const draw=(str,col)=>{for(let k=6;k>0;k--){c.fillStyle=`rgba(10,20,40,${0.12})`;c.fillText(str,xx+k*1.2+c.measureText(str).width/2,k*1.6);}c.save();c.shadowColor='rgba(0,0,0,.55)';c.shadowBlur=18;c.fillStyle=col;c.fillText(str,xx+c.measureText(str).width/2,0);c.restore();xx+=c.measureText(str).width;};
  if(accent){draw(parts[0],'#ffffff');draw(accent,'#ffd84a');if(parts[1])draw(parts[1],'#ffffff');}else draw(text,'#ffffff');c.restore();}
function hand(text,x,y,sz,rot,col='#fff',a=1,p=1){if(a<=0||p<=0)return;c.save();c.globalAlpha*=a;c.translate(x,y);c.rotate(rot);c.font=`700 ${sz}px Caveat`;c.textAlign='center';c.textBaseline='middle';
  const n=Math.ceil(text.length*clamp(p));const str=text.slice(0,n);c.shadowColor='rgba(0,0,0,.6)';c.shadowBlur=10;c.fillStyle=col;c.fillText(str,-(c.measureText(text).width-c.measureText(str).width)/2,0);c.restore();}
function scribbleEllipse(x,y,rx,ry,p,col='#ffd84a',w=6){if(p<=0)return;c.save();c.strokeStyle=col;c.lineWidth=w;c.lineCap='round';c.shadowColor='rgba(0,0,0,.45)';c.shadowBlur=8;c.beginPath();const N=80,tot=Math.PI*2.15*eo(clamp(p));for(let i=0;i<=N;i++){const a=-2.2+tot*i/N;const r=1+0.04*Math.sin(i*0.7);const xx=x+Math.cos(a)*rx*r,yy=y+Math.sin(a)*ry*r;i?c.lineTo(xx,yy):c.moveTo(xx,yy);}c.stroke();c.restore();}
function scribbleArrow(x0,y0,x1,y1,p,col='#fff',w=5){if(p<=0)return;const e=eo(clamp(p));const mx=(x0+x1)/2+(y1-y0)*0.25,my=(y0+y1)/2-(x1-x0)*0.25;const pt=u=>[(1-u)*(1-u)*x0+2*(1-u)*u*mx+u*u*x1,(1-u)*(1-u)*y0+2*(1-u)*u*my+u*u*y1];
  c.save();c.strokeStyle=col;c.lineWidth=w;c.lineCap='round';c.shadowColor='rgba(0,0,0,.45)';c.shadowBlur=8;c.beginPath();for(let i=0;i<=30;i++){const q=pt(e*i/30);i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]);}c.stroke();
  if(e>0.95){const q1=pt(1),q0=pt(0.92);const an=Math.atan2(q1[1]-q0[1],q1[0]-q0[0]);c.translate(q1[0],q1[1]);c.rotate(an);c.beginPath();c.moveTo(-22,-13);c.lineTo(0,0);c.lineTo(-22,13);c.stroke();}c.restore();}
function mapLabel(text,x,y,sz,a=1){if(a<=0)return;c.save();c.globalAlpha*=a;c.font=`900 ${sz}px Roboto`;c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';c.lineWidth=6;c.strokeStyle='rgba(10,18,30,.75)';c.strokeText(text,x,y);c.fillStyle='#fff';c.fillText(text,x,y);c.restore();}
// --- lifted glowing region ---
let STRIPE=null;function stripes(col){const p=document.createElement('canvas');p.width=p.height=24;const g=p.getContext('2d');g.strokeStyle='rgba(255,255,255,.16)';g.lineWidth=5;g.beginPath();g.moveTo(-6,30);g.lineTo(30,-6);g.stroke();return c.createPattern(p,'repeat');}
function region(rings,col,a,lift=1){if(a<=0)return;const paths=rings.map(r=>r.map(q=>G(q[0],q[1])));const path=()=>{c.beginPath();for(const r of paths){r.forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.closePath();}};
  c.save();c.globalAlpha*=a;
  c.save();c.translate(10*lift,16*lift);path();c.fillStyle='rgba(0,8,20,.45)';c.filter='blur(10px)';c.fill();c.restore();
  c.save();c.translate(-3*lift,-6*lift);path();c.fillStyle=col;c.globalAlpha*=0.78;c.fill();c.globalAlpha/=0.78;if(!STRIPE)STRIPE=stripes();c.fillStyle=STRIPE;c.fill();
  c.shadowColor=col;c.shadowBlur=22;c.strokeStyle=col;c.lineWidth=7;c.stroke();c.shadowBlur=0;c.strokeStyle='rgba(255,255,255,.95)';c.lineWidth=2.2;c.stroke();c.restore();c.restore();}
// --- white pictogram soldier with rifle ---
function picto(x,y,h,t,ph,a=1){if(a<=0)return;const bob=Math.abs(Math.sin(t*8+ph))*h*0.05;c.save();c.globalAlpha*=a;c.translate(x,y-bob);const u=h/100;c.shadowColor='rgba(0,0,0,.55)';c.shadowBlur=8*u;c.fillStyle='#fff';c.strokeStyle='#fff';
  c.beginPath();c.arc(0,-86*u,12*u,0,7);c.fill();c.beginPath();c.roundRect(-13*u,-70*u,26*u,40*u,8*u);c.fill();const sw=Math.sin(t*8+ph)*7*u;c.lineCap='round';c.lineWidth=9*u;c.beginPath();c.moveTo(-6*u,-32*u);c.lineTo(-8*u+sw,0);c.moveTo(6*u,-32*u);c.lineTo(8*u-sw,0);c.stroke();
  c.lineWidth=4*u;c.beginPath();c.moveTo(14*u,-28*u);c.lineTo(26*u,-104*u);c.stroke();c.lineWidth=7*u;c.beginPath();c.moveTo(12*u,-62*u);c.lineTo(18*u,-46*u);c.stroke();c.restore();}
function photoCard(img,x,y,w,label,t,t0,t1,rot=-0.05){const e=env(t,t0,t1,.3,.3);if(!e||!img.naturalWidth)return;const h=w*img.naturalHeight/img.naturalWidth;const zoom=1+0.06*prog(t,t0,t1-t0+0.3);
  withT(x,y,e.s,e.a,rot+(1-e.p)*0.15,()=>{c.save();c.shadowColor='rgba(0,10,30,.55)';c.shadowBlur=30;c.shadowOffsetY=12;c.fillStyle='#fbf8f1';c.fillRect(-w/2-14,-h/2-14,w+28,h+28);c.restore();
    c.save();c.beginPath();c.rect(-w/2,-h/2,w,h);c.clip();c.drawImage(img,-w/2*zoom,-h/2*zoom,w*zoom,h*zoom);c.restore();
    c.fillStyle='rgba(255,236,170,.8)';c.save();c.rotate(0.08);c.fillRect(-55,-h/2-30,110,30);c.restore();
    c.font="700 34px Caveat";c.textAlign='center';c.fillStyle='#fff';c.shadowColor='rgba(0,0,0,.7)';c.shadowBlur=10;c.fillText(label,0,h/2+52);});}
function shortSay(x,y,text,speaker,t,t0,t1){const e=env(t,t0,t1,.2,.2);if(!e)return;c.font="900 42px Roboto";const tw=c.measureText(text).width;const w=tw+44,h=70;x=clamp(x,w/2+60,W-w/2-60);y=Math.max(y,300);
  withT(x,y,e.s,e.a,0,()=>{c.save();c.shadowColor='rgba(0,10,30,.5)';c.shadowBlur=16;c.shadowOffsetY=5;c.fillStyle='rgba(14,22,40,.94)';c.beginPath();c.roundRect(-w/2,-h,w,h,14);c.fill();c.restore();c.fillStyle='rgba(14,22,40,.94)';c.beginPath();c.moveTo(-12,-1);c.lineTo(0,16);c.lineTo(12,-1);c.fill();
    c.font="900 42px Roboto";c.textAlign='center';c.textBaseline='middle';c.fillStyle='#ffd84a';c.fillText(text,0,-h/2+2);c.font="900 20px Roboto";c.fillStyle='#fff';c.textAlign='left';c.fillText(speaker,-w/2+14,-h-14);});}
function rain(t,a){if(a<=0)return;c.save();c.globalAlpha=a*0.45;c.strokeStyle='rgba(210,225,255,.8)';c.lineWidth=1.6;for(let i=0;i<120;i++){const x=(rnd(i)*W+t*120*rnd(i+3))%W;const y=((rnd(i*7)*H)+t*1600*(0.7+rnd(i+9)*0.6))%H;c.beginPath();c.moveTo(x,y);c.lineTo(x-7,y+30);c.stroke();}c.restore();}
// --- small explainer captions ---
captions=function(t){const ch=CHUNKS.find(k=>t>=k.t0&&t<k.t1);if(!ch)return;const txt=ch.words.map(w=>w[0]).join(' ');const p=prog(t,ch.t0,0.15);
  c.save();c.globalAlpha=clamp(p*2);c.font="500 46px Roboto";c.textAlign='center';c.textBaseline='middle';c.shadowColor='rgba(0,0,0,.85)';c.shadowBlur=14;c.shadowOffsetY=2;c.fillStyle='#fff';c.fillText(txt,W/2,1330);c.restore();};
function frame(t){
  setCam(t);drawMap();c.clearRect(0,0,W,H);
  const tL=Wt('l1','liechtenstein');const night=1-prog(t,tL-0.2,0.9);
  if(night>0){c.save();c.globalAlpha=0.5*night;c.fillStyle='#0b1630';c.fillRect(0,0,W,H);c.restore();}
  // regions
  const rA=clamp(prog(t,0.3,0.6));region(POLY.CH,'#e2343f',rA*(0.55+0.45*(1-night)),1);region(POLY.LI,'#ffcc33',rA,1.2);
  // marching pictogram army (wide) -> balls on close-up
  const close=clamp((C.z-14.6)/0.5);const k=clamp(Math.pow(2,C.z-13.3),0.4,2.5);
  const p0=prog(t,0,E('s2')+0.5);const units=[];
  for(let i=0;i<9;i++){const pp=clamp(0.25+p0*0.75-i*0.055);const[la,lo]=along(BORDER_PATH,pp);const[x,y]=G(la,lo);const off=(i%2?1:-1)*22*k;units.push([y,x+off,i]);}
  units.sort((a,b)=>a[0]-b[0]);
  if(t<tL+0.6){const fa=1-prog(t,tL,0.6);
    for(const[y,x,i] of units){c.save();c.globalAlpha=0.5*night*fa;const g=c.createLinearGradient(x,y-40*k,x+200*k,y-70*k);g.addColorStop(0,'rgba(255,248,200,.8)');g.addColorStop(1,'rgba(255,248,200,0)');c.fillStyle=g;c.beginPath();c.moveTo(x+10*k,y-48*k);c.lineTo(x+200*k,y-130*k);c.lineTo(x+210*k,y);c.closePath();c.fill();c.restore();}
    for(const[y,x,i] of units){picto(x,y,62*k,t,i,(1-close)*fa);const e={a:close*fa,s:1,p:1};actor(i===8?'ch_captain':'ch_soldier',x,y,48*k,e,t,{mode:'march',ph:i,bright:true});}
    const u7=units.find(u=>u[2]===7),u8=units.find(u=>u[2]===8);
    shortSay(u7[1],u7[0]-70*k,'WO SIND WIR?','SOLDAT',t,S('s1'),E('s1')+0.15);shortSay(u8[1],u8[0]-70*k,'KEINE AHNUNG!','HAUPTMANN',t,S('s2'),E('s2')+0.15);}
  // border annotation
  {const e=env(t,S('h2'),E('h2')+0.6,.2,.3);if(e){const[bx,by]=G(47.058,9.49);scribbleEllipse(bx,by,190,120,prog(t,S('h2'),0.6),'#ffd84a',6);hand('schon wieder?!',bx+40,by-180,64,-0.08,'#ffd84a',e.a,prog(t,S('h2')+0.3,0.6));}}
  rain(t,night);
  // reveal
  {const e=env(t,tL-0.1,TL.duration,.4,.3);if(e){serifTitle('Liechtenstein',W/2,300,86,null,e.a,e.s);
    const[sx,sy]=G(46.98,9.3);mapLabel('SCHWEIZ',sx,sy,36,e.a);const[ax,ay]=G(47.2,9.75);mapLabel('ÖSTERREICH',ax,ay,32,e.a);
    const[lx,ly]=G(47.15,9.555);scribbleEllipse(lx,ly,95,190,prog(t,Wt('l1','ohne')-0.1,0.6),'#ffd84a',6);
    hand('keine Armee!',lx+230,ly+120,62,-0.06,'#ffd84a',1,prog(t,Wt('l1','armee')-0.1,0.6));scribbleArrow(lx+170,ly+90,lx+70,ly+30,prog(t,Wt('l1','armee')+0.2,0.4),'#ffd84a',5);}}
  photoCard(PHOTO.johann2,240,640,270,'Fürst Johann II.',t,tL+0.15,Wt('l1','land')+0.2,-0.06);
  photoCard(PHOTO.uniform,830,640,250,'letzte Armee · bis 1868',t,Wt('l1','armee')-0.15,TL.duration,0.05);
  // breaking news
  {const e=env(t,0,E('h2')+0.2,.01,.3);if(e){const pulse=0.5+0.5*Math.sin(t*12);c.save();c.globalAlpha=e.a*(0.22+0.18*pulse);const g=c.createRadialGradient(W/2,H/2,H*0.25,W/2,H/2,H*0.7);g.addColorStop(0,'rgba(255,0,0,0)');g.addColorStop(1,'rgba(255,20,30,.9)');c.fillStyle=g;c.fillRect(0,0,W,H);c.restore();
    withT(W/2,300,e.s,e.a,0,()=>{c.save();c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=14;c.fillStyle='#d8202c';c.beginPath();c.roundRect(-150,-150,300,60,8);c.fill();c.restore();c.font="900 34px Roboto";c.fillStyle='#fff';c.textAlign='center';c.textBaseline='middle';c.fillText('EILMELDUNG',0,-119);});
    serifTitle('Die Schweiz greift an?!',W/2,300,70,'Schweiz',e.a,e.s);
    c.save();c.globalAlpha=e.a;c.fillStyle='#d8202c';c.fillRect(0,1560,W,58);c.font="900 30px Roboto";c.fillStyle='#fff';c.textAlign='left';c.textBaseline='middle';const msg='+++ EILMELDUNG +++ SCHWEIZER TRUPPEN ÜBERQUEREN DIE GRENZE +++ LAGE UNKLAR ';const mw=c.measureText(msg).width;let x=-((t*240)%mw);while(x<W){c.fillText(msg,x,1590);x+=mw;}c.restore();}}
  captions(t);
  // vignette (explainer look)
  const vg=c.createRadialGradient(W/2,H*0.45,H*0.3,W/2,H*0.5,H*0.78);vg.addColorStop(0,'rgba(0,0,0,0)');vg.addColorStop(1,'rgba(0,10,25,.55)');c.fillStyle=vg;c.globalCompositeOperation='destination-over';c.globalCompositeOperation='source-over';
  c.font="500 16px Roboto";c.textAlign='left';c.textBaseline='alphabetic';c.fillStyle='rgba(255,255,255,.55)';c.fillText('Karte: EOX Sentinel-2 cloudless 2016, Mapzen, OSM · Fotos: Wikimedia Commons (gemeinfrei; Uniform: Pakeha, CC BY-SA 4.0)',22,H-24);
}
window.render=function(t){if(!CHUNKS){buildCam();buildChunks();SHAKES=[[0.05,10],[Wt('l1','armee'),6]];}frame(t);applyShake(t);};
