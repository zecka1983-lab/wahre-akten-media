// ---------------- LIECHTENSTEIN TEST ----------------
const BORDER_PATH=[[47.047,9.474],[47.056,9.486],[47.064,9.497],[47.072,9.512]];
const CAPT=[47.0705,9.5095];
const PHOTO={};['johann2','uniform'].forEach(n=>{const im=new Image();im.src='photos/'+n+'.jpg';PHOTO[n]=im;});
ALIAS.ch_soldier=['us_neutral','sepia(1) hue-rotate(38deg) saturate(1.5) brightness(1.25)'];
ALIAS.ch_captain=['us_angry','sepia(1) hue-rotate(38deg) saturate(1.5) brightness(1.2)'];
function buildCam(){CAM=[
 [0,47.0595,9.489,14.5],[S('h2')+0.6,47.0645,9.4985,14.75],
 [S('s1')+0.2,47.0662,9.5005,15.5],[S('s2')+0.15,47.0697,9.5085,15.45],[E('s2'),47.0697,9.5085,15.5],
 [Wt('l1','liechtenstein')+0.35,47.14,9.53,10.7],[TL.duration,47.14,9.53,10.55]];}
function photoCard(img,x,y,w,label,team,t,t0,t1,rot=-0.05){const e=env(t,t0,t1,.3,.3);if(!e||!img.naturalWidth)return;const h=w*img.naturalHeight/img.naturalWidth;const zoom=1+0.06*prog(t,t0,t1-t0+0.3);
  withT(x,y,e.s,e.a,rot+(1-e.p)*0.15,()=>{c.save();c.shadowColor='rgba(0,10,30,.55)';c.shadowBlur=30;c.shadowOffsetY=12;c.fillStyle='#fbf8f1';c.fillRect(-w/2-16,-h/2-16,w+32,h+32+44);c.restore();
    c.save();c.beginPath();c.rect(-w/2,-h/2,w,h);c.clip();c.drawImage(img,-w/2*zoom,-h/2*zoom,w*zoom,h*zoom);c.restore();
    c.fillStyle='rgba(255,236,170,.75)';c.save();c.rotate(0.08);c.fillRect(-60,-h/2-34,120,34);c.restore();
    nameplate(0,h/2+52,label,team,26);});}
function shortSay(x,y,text,speaker,team,t,t0,t1){const e=env(t,t0,t1,.2,.2);if(!e)return;font(44,900);const tw=c.measureText(text).width;const w=tw+48,h=74;
  withT(x,y,e.s,e.a,0,()=>{c.save();c.shadowColor='rgba(0,10,30,.5)';c.shadowBlur=16;c.shadowOffsetY=5;const g=c.createLinearGradient(0,-h,0,0);g.addColorStop(0,'rgba(30,44,78,.97)');g.addColorStop(1,'rgba(12,20,42,.97)');c.fillStyle=g;c.beginPath();c.roundRect(-w/2,-h,w,h,16);c.fill();c.restore();
    c.fillStyle='rgba(12,20,42,.97)';c.beginPath();c.moveTo(-12,-1);c.lineTo(0,16);c.lineTo(12,-1);c.fill();c.strokeStyle='rgba(255,255,255,.25)';c.lineWidth=1.2;c.beginPath();c.roundRect(-w/2,-h,w,h,16);c.stroke();
    const words=text.split(' ');let x0=-tw/2;c.textAlign='left';c.textBaseline='middle';words.forEach((wd,i)=>{const ww=c.measureText(wd+' ').width;c.fillStyle=i===words.length-1?'#ffd23f':'#fff';c.fillText(wd,x0,-h/2+2);x0+=ww;});
    nameplate(-w/2+70,-h-4,speaker,team,20);});}
function rain(t,a){if(a<=0)return;c.save();c.globalAlpha=a*0.55;c.strokeStyle='rgba(200,220,255,.8)';c.lineWidth=2;for(let i=0;i<140;i++){const x=(rnd(i)*W+t*120*rnd(i+3))%W;const y=((rnd(i*7)*H)+t*1600*(0.7+rnd(i+9)*0.6))%H;c.beginPath();c.moveTo(x,y);c.lineTo(x-8,y+34);c.stroke();}c.restore();}
function frame(t){
  setCam(t);drawMap();c.clearRect(0,0,W,H);
  const night=1-prog(t,Wt('l1','liechtenstein')-0.2,0.9);
  // border line CH|LI glowing
  // night tint over map
  if(night>0){c.save();c.globalAlpha=0.62*night;c.fillStyle='#0a1430';c.fillRect(0,0,W,H);c.restore();}
  // column of Swiss soldiers with flashlights
  const ce=env(t,0,Wt('l1','liechtenstein')+0.8,.01,.6);
  if(ce){const k=clamp(Math.pow(2,C.z-14.7),0.35,1.8);const p0=prog(t,0,E('s2')+0.5);const units=[];
    for(let i=0;i<9;i++){const pp=clamp(0.25+p0*0.75-i*0.055);const[la,lo,ang]=along(BORDER_PATH,pp);const[x,y]=G(la,lo);const off=(i%2?1:-1)*26*k;
      units.push([y,()=>{const fx=x+off,fy=y;
        // flashlight cone
        c.save();c.globalAlpha=0.45*night*ce.a;const g=c.createRadialGradient(fx+30*k,fy-40*k,4,fx+90*k,fy-60*k,170*k);g.addColorStop(0,'rgba(255,245,190,.9)');g.addColorStop(1,'rgba(255,245,190,0)');c.fillStyle=g;c.beginPath();c.moveTo(fx+20*k,fy-50*k);c.lineTo(fx+220*k,fy-160*k);c.lineTo(fx+240*k,fy+20*k);c.closePath();c.fill();c.restore();
        actor(i===8?'ch_captain':'ch_soldier',fx,fy,110*k,ce,t,{mode:'march',ph:i,bright:true});}]);}
    units.sort((a,b)=>a[0]-b[0]).forEach(u=>u[1]());
    // short speech plates
    {const[la,lo]=along(BORDER_PATH,clamp(0.25+p0*0.75-7*0.055));const[x,y]=G(la,lo);shortSay(x-26*k,y-125*k,'WO SIND WIR?','SOLDAT','n',t,S('s1'),E('s1')+0.15);}
    {const[la,lo]=along(BORDER_PATH,clamp(0.25+p0*0.75-8*0.055));const[x,y]=G(la,lo);shortSay(x+26*k,y-125*k,'KEINE AHNUNG!','HAUPTMANN','n',t,S('s2'),E('s2')+0.15);}
  }
  rain(t,night);
  // reveal: Liechtenstein label + photo cards
  {const e=env(t,Wt('l1','liechtenstein')-0.1,TL.duration,.35,.3);if(e){const[x,y]=G(47.15,9.555);withT(x,y,e.s,e.a,0,()=>placeText(0,0,'LIECHTENSTEIN','n',40));
    const[sx,sy]=G(46.9,9.25);withT(sx,sy,1,e.a,0,()=>placeText(0,0,'SCHWEIZ','n',36));const[ax,ay]=G(47.25,9.85);withT(ax,ay,1,e.a,0,()=>placeText(0,0,'ÖSTERREICH','n',34));}}
  photoCard(PHOTO.johann2,250,470,300,'FÜRST JOHANN II.','n',t,Wt('l1','liechtenstein')+0.1,Wt('l1','ein',1)-0.1,-0.06);
  photoCard(PHOTO.uniform,800,520,300,'LETZTE ARMEE · BIS 1868','n',t,Wt('l1','armee')-0.15,TL.duration,0.05);
  // breaking news overlay
  {const e=env(t,0,E('h2')+0.2,.01,.3);if(e){const pulse=0.5+0.5*Math.sin(t*12);c.save();c.globalAlpha=e.a*(0.25+0.2*pulse);const g=c.createRadialGradient(W/2,H/2,H*0.25,W/2,H/2,H*0.7);g.addColorStop(0,'rgba(255,0,0,0)');g.addColorStop(1,'rgba(255,20,30,.9)');c.fillStyle=g;c.fillRect(0,0,W,H);c.restore();
    withT(W/2,300,e.s,e.a,0,()=>{c.save();c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=20;c.fillStyle='#d8202c';c.beginPath();c.roundRect(-470,-120,250,64,10);c.fill();c.restore();font(36,900);c.fillStyle='#fff';c.textAlign='center';c.textBaseline='middle';c.fillText('EILMELDUNG',-345,-87);
      const g2=c.createLinearGradient(0,-50,0,60);g2.addColorStop(0,'#ffffff');g2.addColorStop(1,'#e6ecf7');c.save();c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=24;c.fillStyle=g2;c.beginPath();c.roundRect(-470,-50,940,120,14);c.fill();c.restore();
      halo('SCHWEIZ MARSCHIERT EIN!',0,12,66,'#14203a',900,'center','#fff',2);});
    c.save();c.globalAlpha=e.a;c.fillStyle='#d8202c';c.fillRect(0,1590,W,64);font(32,900);c.fillStyle='#fff';c.textAlign='left';c.textBaseline='middle';const msg='+++ EILMELDUNG +++ SCHWEIZER TRUPPEN ÜBERQUEREN DIE GRENZE +++ LAGE UNKLAR ';const mw=c.measureText(msg).width;let x=-((t*260)%mw);while(x<W){c.fillText(msg,x,1623);x+=mw;}c.restore();}}
  captions(t);
  c.font="800 17px Montserrat";c.textAlign='left';c.textBaseline='alphabetic';c.fillStyle='rgba(255,255,255,.6)';c.fillText('Karte: © OpenStreetMap, Natural Earth, Mapzen · Fotos: Wikimedia Commons (gemeinfrei; Uniform: Pakeha, CC BY-SA 4.0)',24,H-26);
}
window.render=function(t){if(!CHUNKS){buildCam();buildChunks();SHAKES=[[0.05,10],[Wt('l1','armee'),6]];}frame(t);applyShake(t);};
