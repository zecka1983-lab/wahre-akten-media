// ================= LI3: "Die Schweiz marschiert ein" =================
const PHOTO={};['johann2','uniform'].forEach(n=>{const im=new Image();im.src='photos/'+n+'.jpg';PHOTO[n]=im;});
const MARCH=[[47.026,9.546],[47.034,9.550],[47.041,9.553],[47.048,9.556],[47.054,9.555],[47.060,9.552],[47.066,9.548]];
const XB=[47.048,9.556];                       // border crossing (2007)
const VADUZ=[47.141,9.521],MALBUN=[47.102,9.609],BALZ=[47.066,9.503],TRB=[47.118,9.543],MAGL=[47.090,9.455],WALD=[47.082,9.523];
const IRADUG=[[47.044,9.482],[47.049,9.486],[47.054,9.490]];
const WALDSRC=[47.070,9.445];
const DIST2=(a,b)=>Math.hypot((a[0]-b[0])*111,(a[1]-b[1])*111*Math.cos(47.1*Math.PI/180));
// ---------- realistic-ish procedural FX ----------
function bigBoom(x,y,t,t0,s=1,seed=1){const p=(t-t0)/1.6;if(p<0||p>1)return;c.save();
  // flash
  if(p<0.12){c.globalAlpha=(1-p/0.12)*0.85;const g=c.createRadialGradient(x,y,0,x,y,420*s);g.addColorStop(0,'rgba(255,250,220,1)');g.addColorStop(1,'rgba(255,200,120,0)');c.fillStyle=g;c.fillRect(x-420*s,y-420*s,840*s,840*s);}
  // shockwave
  c.globalAlpha=Math.max(0,1-p*2.2)*0.8;c.strokeStyle='rgba(255,240,210,.9)';c.lineWidth=6*s;c.beginPath();c.arc(x,y,40*s+p*520*s,0,7);c.stroke();
  // smoke (dark, rising, behind fire)
  for(let i=0;i<14;i++){const r0=rnd(seed*31+i),r1=rnd(seed*17+i*3);const pp=clamp(p*1.15-0.05);const ang=r0*Math.PI*2;const d=(60+120*r1)*s*eo(pp);
    const sx=x+Math.cos(ang)*d,sy=y+Math.sin(ang)*d*0.55-pp*170*s*(0.6+r1);const rad=(55+60*r0)*s*(0.5+pp);
    c.globalAlpha=(1-pp)*0.75*clamp(p*6);const g=c.createRadialGradient(sx,sy,0,sx,sy,rad);g.addColorStop(0,'rgba(60,55,52,.95)');g.addColorStop(1,'rgba(40,38,36,0)');c.fillStyle=g;c.beginPath();c.arc(sx,sy,rad,0,7);c.fill();}
  // fireball
  const fp=clamp(p/0.55);if(fp<1){for(let i=0;i<10;i++){const r0=rnd(seed*7+i),r1=rnd(seed*13+i*5);const ang=r0*Math.PI*2;const d=70*s*eo(fp)*r1;
    const fx=x+Math.cos(ang)*d,fy=y+Math.sin(ang)*d*0.6-fp*60*s;const rad=(70+50*r1)*s*(0.4+eo(fp));
    c.globalAlpha=(1-fp)*0.95;const g=c.createRadialGradient(fx,fy,0,fx,fy,rad);g.addColorStop(0,'rgba(255,248,200,1)');g.addColorStop(0.35,'rgba(255,170,40,.95)');g.addColorStop(0.75,'rgba(220,60,10,.55)');g.addColorStop(1,'rgba(120,20,0,0)');c.fillStyle=g;c.beginPath();c.arc(fx,fy,rad,0,7);c.fill();}}
  // debris
  c.globalAlpha=Math.max(0,1-p*1.4);c.fillStyle='#2a221c';for(let i=0;i<22;i++){const ang=rnd(seed*3+i)*Math.PI*2,v=(200+300*rnd(seed*5+i))*s;const tt=p*1.6;c.beginPath();c.arc(x+Math.cos(ang)*v*tt,y+Math.sin(ang)*v*tt*0.7-260*s*tt+420*s*tt*tt,4*s,0,7);c.fill();}
  // sparks
  c.fillStyle='rgba(255,210,120,1)';for(let i=0;i<18;i++){const ang=rnd(seed*11+i)*Math.PI*2,v=(250+380*rnd(seed*9+i))*s;const tt=p*1.3;c.globalAlpha=Math.max(0,1-p*2);c.fillRect(x+Math.cos(ang)*v*tt,y+Math.sin(ang)*v*tt*0.7-200*s*tt+300*s*tt*tt,4*s,4*s);}
  c.restore();}
function fire(x,y,w,t,a,s=1){if(a<=0)return;c.save();
  for(let i=0;i<16;i++){const r0=rnd(i*7.1),ph=(t*0.55+r0)%1;const sx=x+(rnd(i*3.3)-0.5)*w+Math.sin(t*2+i)*10*s;const sy=y-ph*320*s;const rad=(60+50*rnd(i))*s*(0.6+ph);
    c.globalAlpha=a*(1-ph)*0.55;const g=c.createRadialGradient(sx,sy,0,sx,sy,rad);g.addColorStop(0,'rgba(70,64,60,.9)');g.addColorStop(1,'rgba(50,46,44,0)');c.fillStyle=g;c.beginPath();c.arc(sx,sy,rad,0,7);c.fill();}
  c.globalCompositeOperation='lighter';
  for(let i=0;i<34;i++){const r0=rnd(i*1.7),ph=(t*1.6+r0)%1;const sx=x+(rnd(i*5.3)-0.5)*w+Math.sin(t*9+i)*8*s;const sy=y-ph*150*s*(0.6+rnd(i*2.1));const rad=(26+30*rnd(i*4.4))*s*(1-ph*0.6);
    c.globalAlpha=a*(1-ph)*0.8;const g=c.createRadialGradient(sx,sy,0,sx,sy,rad);g.addColorStop(0,'rgba(255,240,170,1)');g.addColorStop(0.4,'rgba(255,140,30,.9)');g.addColorStop(1,'rgba(200,40,0,0)');c.fillStyle=g;c.beginPath();c.arc(sx,sy,rad,0,7);c.fill();}
  c.globalCompositeOperation='source-over';c.restore();}
function tracer(x0,y0,x1,y1,p,a=1,h=0.35){if(p<=0||p>=1.15||a<=0)return;const pt=u=>{const L=Math.hypot(x1-x0,y1-y0);return[lerp(x0,x1,u),lerp(y0,y1,u)-Math.sin(Math.PI*u)*L*h];};
  c.save();c.globalAlpha=a;c.lineCap='round';const u1=clamp(p),u0=clamp(p-0.25);c.strokeStyle='rgba(255,200,120,.35)';c.lineWidth=10;c.beginPath();for(let i=0;i<=16;i++){const q=pt(lerp(u0,u1,i/16));i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]);}c.stroke();
  c.strokeStyle='rgba(255,245,210,.95)';c.lineWidth=4;c.stroke();if(p<1){const q=pt(u1);const g=c.createRadialGradient(q[0],q[1],0,q[0],q[1],26);g.addColorStop(0,'rgba(255,255,230,1)');g.addColorStop(1,'rgba(255,180,60,0)');c.fillStyle=g;c.beginPath();c.arc(q[0],q[1],26,0,7);c.fill();}c.restore();return pt;}
function fog(t,a){if(a<=0)return;c.save();for(let i=0;i<9;i++){const x=((rnd(i)*W*1.6+t*(25+20*rnd(i+3)))%(W*1.6))-W*0.3,y=H*(0.15+0.7*rnd(i*5));const r=380+240*rnd(i*9);
  c.globalAlpha=a*0.22;const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,'rgba(205,215,230,1)');g.addColorStop(1,'rgba(205,215,230,0)');c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r);}c.restore();}
function snow(t,a){if(a<=0)return;c.save();c.globalAlpha=a*0.85;c.fillStyle='#fff';for(let i=0;i<170;i++){const x=(rnd(i)*W+t*(-260+80*rnd(i+2))+Math.sin(t*2+i)*14+W*4)%W;const y=(rnd(i*7)*H+t*(380+240*rnd(i+9)))%H;c.beginPath();c.arc(x,y,1.5+2.5*rnd(i*3),0,7);c.fill();}c.restore();}
function lightning(t,times){for(const t0 of times){const p=(t-t0)/0.5;if(p<0||p>1)continue;const fl=p<0.1?1:(p<0.2?0.25:(p<0.3?0.8:Math.max(0,1-(p-0.3)/0.7)*0.6));
  c.save();c.globalAlpha=fl*0.55;c.fillStyle='#dfe8ff';c.fillRect(0,0,W,H);c.globalAlpha=fl;c.strokeStyle='#f4f7ff';c.lineWidth=5;c.shadowColor='#9fb8ff';c.shadowBlur=30;
  let x=W*(0.25+0.5*rnd(t0*10)),y=0;c.beginPath();c.moveTo(x,y);while(y<H*0.45){x+=(rnd(x+y)-0.5)*120;y+=40+50*rnd(y);c.lineTo(x,y);}c.stroke();c.restore();}}
function beam(x,y,dir,len,a){if(a<=0)return;c.save();c.globalAlpha=a;const g=c.createLinearGradient(x,y,x+dir[0]*len,y+dir[1]*len);g.addColorStop(0,'rgba(255,250,215,.75)');g.addColorStop(1,'rgba(255,250,215,0)');c.fillStyle=g;
  const nx=-dir[1],ny=dir[0];c.beginPath();c.moveTo(x+nx*6,y+ny*6);c.lineTo(x+dir[0]*len+nx*len*0.32,y+dir[1]*len+ny*len*0.32);c.lineTo(x+dir[0]*len-nx*len*0.32,y+dir[1]*len-ny*len*0.32);c.lineTo(x-nx*6,y-ny*6);c.closePath();c.fill();c.restore();}
function yearTitle(txt,t,t0,t1,y=270){const e=env(t,t0,t1,.25,.25);if(e)serifTitle(txt,W/2,y,150,txt,e.a,e.s);}
function measure(x0,y0,x1,y1,p,txt,a=1){if(p<=0||a<=0)return;const xe=lerp(x0,x1,eo(p)),ye=lerp(y0,y1,eo(p));c.save();c.globalAlpha=a;c.strokeStyle='#ffd84a';c.lineWidth=6;c.setLineDash([16,10]);c.shadowColor='rgba(0,0,0,.6)';c.shadowBlur=8;
  c.beginPath();c.moveTo(x0,y0);c.lineTo(xe,ye);c.stroke();c.setLineDash([]);c.fillStyle='#ffd84a';c.beginPath();c.arc(x0,y0,9,0,7);c.fill();c.beginPath();c.arc(xe,ye,9,0,7);c.fill();c.restore();
  if(p>0.6)mapLabel(txt,Math.max(x0,xe)+190,(y0+ye)/2,78,a*clamp((p-0.6)/0.3));}
function counterPlate(x,y,label,val,col,a,s=1){if(a<=0)return;withT(x,y,s,a,0,()=>{c.font="400 54px Anton";const t1=label+' ';const w1=c.measureText(t1).width;c.font="400 92px Anton";const w2=c.measureText(val).width;const w=w1+w2+60;
  c.save();c.shadowColor='rgba(0,10,30,.55)';c.shadowBlur=18;c.fillStyle='rgba(14,22,40,.92)';c.beginPath();c.roundRect(-w/2,-62,w,124,18);c.fill();c.restore();
  c.textBaseline='middle';c.textAlign='left';c.font="400 54px Anton";c.fillStyle='#fff';c.fillText(t1,-w/2+30,4);c.font="400 92px Anton";c.fillStyle=col;c.fillText(val,-w/2+30+w1,0);});}
function pin(lat,lon,txt,a,s=1){if(a<=0)return;const[x,y]=G(lat,lon);withT(x,y,s,a,0,()=>{c.save();c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=10;c.fillStyle='#e2343f';c.beginPath();c.arc(0,-46,26,0,7);c.fill();c.beginPath();c.moveTo(-18,-34);c.lineTo(0,0);c.lineTo(18,-34);c.fill();c.restore();
  c.fillStyle='#fff';c.beginPath();c.arc(0,-46,10,0,7);c.fill();});mapLabel(txt,x,y-110*s,52,a);}
function tree3(x,y,s){c.save();c.translate(x,y);c.scale(s,s);c.fillStyle='#1d4d2a';c.beginPath();c.moveTo(0,-60);c.lineTo(22,-10);c.lineTo(-22,-10);c.fill();c.beginPath();c.moveTo(0,-40);c.lineTo(28,6);c.lineTo(-28,6);c.fill();c.fillStyle='#4a3020';c.fillRect(-4,6,8,10);c.restore();}

function buildCam(){const w=Wt;CAM=[
 // HOOK: night column, close & moving
 [0,47.032,9.551,14.3],[S('h2')-0.2,47.042,9.555,14.55],[S('h2')+0.25,47.07,9.53,12.6],[E('h2')+0.2,47.07,9.53,12.5],
 // 2007 establishing -> column
 [S('y07')+0.4,47.13,9.53,10.55],[w('y07','sturm')-0.1,47.13,9.53,10.65],[w('y07','eine')-0.2,47.045,9.553,13.4],[E('y07'),47.04,9.553,13.6],
 // dialogue close-up
 [S('s1')+0.15,47.045,9.555,14.2],[E('s2')+0.05,47.046,9.555,14.25],
 // deep: follow column across border, 2 km
 [S('deep')+0.5,47.053,9.554,14.0],[E('deep'),47.056,9.553,13.95],
 // notice: Vaduz sleeping police, phone call
 [S('notice')+0.35,VADUZ[0],VADUZ[1],15.2],[w('notice','die')-0.2,VADUZ[0],VADUZ[1],15.3],[w('notice','die')+0.2,VADUZ[0],VADUZ[1],15.0],[E('notice'),VADUZ[0],VADUZ[1],15.05],
 [S('sp')+0.2,VADUZ[0],VADUZ[1],15.3],[E('sp'),VADUZ[0],VADUZ[1],15.4],
 // army: whole country
 [S('army')+0.4,47.14,9.55,11.15],[E('army'),47.14,9.55,11.1],
 // 1968 Magletsch -> Malbun
 [S('e68')+0.3,47.095,9.535,12.2],[w('e68','opfer')-0.3,47.098,9.56,12.3],[w('e68','opfer')+0.1,MALBUN[0],MALBUN[1],14.6],[E('e68'),MALBUN[0],MALBUN[1],14.7],
 // 1976 Balzers / Iradug
 [S('e76')+0.35,47.05,9.488,15.0],[E('e76'),47.052,9.49,15.1],
 // 1985 rockets -> forest fire
 [S('e85')+0.35,47.078,9.49,13.2],[w('e85','die')-0.25,47.08,9.505,13.3],[w('e85','die')+0.15,WALD[0],WALD[1],14.2],[E('e85'),WALD[0],WALD[1],14.3],
 // 1992 Triesenberg
 [S('e92')+0.35,TRB[0],TRB[1],15.4],[w('e92','mitten')-0.2,TRB[0],TRB[1],15.5],[w('e92','mitten')+0.2,47.11,9.53,12.6],[E('e92'),47.11,9.53,12.55],
 // punch: all pins
 [S('punch')+0.4,47.083,9.555,12.95],[E('punch'),47.083,9.555,12.9],
 // legend: dark map behind infographic
 [S('legend')+0.4,47.14,9.55,10.9],[E('legend'),47.14,9.55,10.8],
 [S('cta')+0.4,47.14,9.55,10.6],[TL.duration,47.14,9.55,10.5]];}

function frame(t){
  setCam(t);drawMap();cinemaMap(t);c.clearRect(0,0,W,H);
  const kz=z=>Math.pow(2,C.z-z);
  // ---------- night grade ----------

  const NG=t<E('deep')+0.4?1-prog(t,E('deep'),0.4):0;
  if(NG>0){c.save();c.globalAlpha=0.58*NG;c.fillStyle='#07122a';c.fillRect(0,0,W,H);c.restore();}
  // ---------- regions ----------
  {const zA=clamp((13.2-C.z)/1.6);const showR=zA*(t>S('y07')&&t<S('legend')+0.3?1:0)+(t<S('y07')?0:0);
    if(showR>0){region(POLY.CH,'#e2343f',showR,1,0.18);region(POLY.LI,'#ffcc33',showR,1.2,0.55);}}
  // ---------- border line close-up ----------
  {const a=clamp((C.z-12.4)/0.8)*(t<E('deep')+0.3||(t>S('e76')&&t<E('e76')+0.3)||(t>S('e92')&&t<E('e92')+0.3)?1:0);
    if(a>0){const r=POLY.LI[0].map(q=>G(q[0],q[1]));c.save();c.globalAlpha=a;c.lineJoin='round';c.strokeStyle='rgba(0,0,0,.35)';c.lineWidth=14;c.beginPath();r.forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.closePath();c.stroke();
      const flash=t>Wt('deep','liechtenstein')-0.3&&t<Wt('deep','liechtenstein')+0.9?0.5+0.5*Math.sin(t*20):0;c.strokeStyle=flash>0?`rgba(255,${80+120*(1-flash)},80,1)`:'#ffd84a';c.lineWidth=6;c.setLineDash([22,12]);c.stroke();c.restore();}}
  // ---------- HOOK + 2007 column ----------
  const colEnd=E('deep')+0.4;
  if(t<colEnd){const k=kz(13.3);const p0=t<S('y07')?0.05+0.42*prog(t,0,S('h2')):(t<S('deep')?0.05+0.42*prog(t,S('y07'),S('deep')-S('y07')):0.47+0.53*prog(t,S('deep'),E('deep')-S('deep')));
    const fa=(1-prog(t,colEnd-0.4,0.4))*(t>S('h2')+0.3&&t<S('y07')+1.2?clamp(1-prog(t,S('h2')+0.3,0.2))+clamp(prog(t,S('y07')+0.6,0.5)):1);
    const units=[];for(let i=0;i<10;i++){const pp=clamp(p0-i*0.03);const[la,lo]=along(MARCH,pp);const[x,y]=G(la,lo);units.push([y,x+(i%2?1:-1)*34*k,i]);}
    units.sort((a,b)=>a[0]-b[0]);const big=t>S('s1')-0.2&&t<E('s2')+0.2;
    for(const[y,x,i] of units)if(i%3===0)beam(x,y-34*k,[0.25,-1],240*k,0.35*NG*fa*(big?0.3:1));
    for(const[y,x,i] of units){const n=i===9?'ch_captain':'ch_lamp';actor(n,x,y,60*k,{a:fa*(big?0:1),s:1,p:1},t,{mode:'march',ph:i,bright:true});}
    {const e=env(t,S('s1')-0.2,E('s2')+0.2,.3,.25);if(e){c.save();c.globalAlpha=e.a*0.45;c.fillStyle='#050b1a';c.fillRect(0,0,W,H);c.restore();beam(300,760,[0.3,-1],520,0.4*e.a);beam(780,760,[-0.2,-1],520,0.4*e.a);
      actor('ch_confused',300,1050,320,e,t,{mode:t<E('s1')?'talk':'idle',from:-300,tr:S('s1')-0.2,dr:0.45});actor('ch_captain_shrug',780,1050,340,e,t,{mode:t>S('s2')?'talk':'idle',from:W+300,tr:S('s1')-0.1,dr:0.45});
      shortSay(300,700,'WO SIND WIR?','SOLDAT',t,S('s1'),E('s1')+0.1);shortSay(780,700,t<Wt('s2','weiter')?'KEINE AHNUNG!':'WEITER!','HAUPTMANN',t,S('s2'),E('s2')+0.15);}}
    // 2 km + ammo
    {const e=env(t,Wt('deep','zwei')-0.2,E('deep')+0.1,.3,.3);if(e){const[x0,y0]=G(XB[0],XB[1]);const head=units.find(u=>u[2]===0);measure(x0,y0,head[1],head[0]+40,prog(t,Wt('deep','zwei')-0.1,0.9),'2 KM',e.a);}}
    {const e=env(t,Wt('deep','sturmgewehren')-0.1,E('deep')+0.1,.3,.3);if(e)counterPlate(W/2,330,'MUNITION:',t<Wt('deep','ohne')?'?':'0','#ff5a5a',e.a,e.s);}}
  // ---------- weather ----------
  if(t<colEnd){fog(t,0.9*NG);rain(t,NG*1.25);lightning(t,[0.35,Wt('h1','nachbarland')-0.1,Wt('y07','sturm'),Wt('y07','dunkelheit')+0.1,Wt('s2','weiter')+0.1]);}
  // ---------- HOOK: EILMELDUNG ----------
  {const e=env(t,0,E('h1')+0.05,.01,.2);if(e){const pulse=0.5+0.5*Math.sin(t*12);c.save();c.globalAlpha=e.a*(0.22+0.18*pulse);const g=c.createRadialGradient(W/2,H/2,H*0.25,W/2,H/2,H*0.7);g.addColorStop(0,'rgba(255,0,0,0)');g.addColorStop(1,'rgba(255,20,30,.9)');c.fillStyle=g;c.fillRect(0,0,W,H);c.restore();
    withT(W/2,300,e.s,e.a,0,()=>{c.save();c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=14;c.fillStyle='#d8202c';c.beginPath();c.roundRect(-170,-160,340,70,10);c.fill();c.restore();c.font="400 46px Anton";c.letterSpacing='3px';c.fillStyle='#fff';c.textAlign='center';c.textBaseline='middle';c.fillText('EILMELDUNG',0,-124);});
    serifTitle('Die Schweiz greift an?!',W/2,300,74,'Schweiz',e.a,e.s);
    c.save();c.globalAlpha=e.a;c.fillStyle='#d8202c';c.fillRect(0,1580,W,62);c.font="400 36px Anton";c.letterSpacing='1px';c.fillStyle='#fff';c.textAlign='left';c.textBaseline='middle';const msg='+++ EILMELDUNG +++ 171 SCHWEIZER SOLDATEN ÜBERQUEREN DIE GRENZE +++ LAGE UNKLAR ';const mw=c.measureText(msg).width;let x=-((t*260)%mw);while(x<W){c.fillText(msg,x,1612);x+=mw;}c.restore();
    {const e2=env(t,Wt('h1','171')-0.1,E('h1'),.25,.2);if(e2)mapLabel('171 SOLDATEN',W/2,470,96,e2.a);}}}
  // ---------- HOOK montage: "nicht das erste Mal" ----------
  if(t>S('h2')-0.05&&t<E('h2')+0.5){const T0=S('h2');const seq=[['1968',T0+0.05],['1976',T0+0.45],['1985',T0+0.85],['1992',T0+1.25]];
    seq.forEach(([yr,t0],i)=>{const[x,y]=[W*(0.3+0.4*rnd(i*3+1)),H*(0.35+0.25*rnd(i*7+2))];bigBoom(x,y,t,t0,1.1,i+3);});
    if(t>T0+0.85)fire(W*0.5,H*0.62,600,t,clamp(prog(t,T0+0.85,0.3))*(1-prog(t,E('h2')+0.1,0.4)),1.2);
    const cur=seq.filter(s=>t>=s[1]).pop();if(cur){const e=env(t,cur[1],cur[1]+0.32,.08,.06);if(e)serifTitle(cur[0],W/2,300,170,cur[0],e.a,1+0.25*(1-e.s));}
    {const e=env(t,Wt('h2','erste')-0.15,E('h2')+0.35,.2,.3);if(e)mapLabel('NICHT DAS ERSTE MAL',W/2,560,92,e.a);}}
  // ---------- 2007 establishing ----------
  {const e=env(t,S('y07')+0.2,Wt('y07','eine')-0.1,.3,.3);if(e){yearTitle('März 2007',t,S('y07')+0.2,Wt('y07','eine')-0.2,280);
    const[sx,sy]=G(47.0,9.38);mapLabel('SCHWEIZ',sx,sy,108,e.a);const[lx,ly]=G(47.13,9.555);mapLabel('LIECHTENSTEIN',lx+60,ly+80,84,e.a);const[ax,ay]=G(47.30,9.75);mapLabel('ÖSTERREICH',ax,ay,88,e.a);}}
  // ---------- notice: sleeping police + phone ----------
  {const e=env(t,S('notice')+0.1,S('sp')+0.1,.35,.3);if(e){const k=kz(15.2);const[x,y]=G(VADUZ[0],VADUZ[1]);house(x+230*k,y+40*k,2.2*k,'#2d6cdf','#f4ead8',e.a);
    actor('li_police',x-120*k,y+40*k,300*k,e,t,{mode:'idle',ph:1});
    const zz=prog(t,S('notice')+0.4,3);if(t<Wt('notice','die')){for(let i=0;i<3;i++){const ph=(t*0.8+i/3)%1;hand('z',x-10*k+ph*120*k,y-220*k-ph*200*k,(50+40*ph)*k,-0.2,'#ffffff',e.a*(1-ph),1);}}
    {const e2=env(t,Wt('notice','nichts')-0.05,Wt('notice','die')-0.1,.15,.2);if(e2)mapLabel('...NICHTS',W/2,380,110,e2.a);}
    {const e3=env(t,Wt('notice','anrufen')-0.4,S('sp')+0.1,.3,.25);if(e3){actor('ch_ball',220,1180,250,e3,t,{mode:'shock',from:-200,tr:Wt('notice','anrufen')-0.4,dr:0.5});spr('phone',400,1250,120,e3.a,{shadow:false});
      for(let i=0;i<3;i++){const ph=(t*1.8+i/3)%1;c.save();c.globalAlpha=e3.a*(1-ph);c.strokeStyle='#ffd84a';c.lineWidth=6;c.beginPath();c.arc(400,1190,60+ph*120,-1.1,-0.2);c.stroke();c.restore();}
      shortSay(220,1030,'SORRY!','SCHWEIZ',t,Wt('notice','entschuldigen')-0.2,S('sp')+0.1);}}}}
  // ---------- spokesman ----------
  {const e=env(t,S('sp')-0.1,E('sp')+0.25,.3,.3);if(e){const k=kz(15.3);const[x,y]=G(VADUZ[0],VADUZ[1]);house(x+260*k,y+40*k,2.2*k,'#2d6cdf','#f4ead8',e.a);
    actor('li_spokes',x-60*k,y+40*k,360*k,e,t,{mode:t<E('sp')?'talk':'idle'});
    shortSay(x-60*k,y-330*k,t<Wt('sp','ihr')?'KEIN PROBLEM!':'KEINE HUBSCHRAUBER!','PRESSESPRECHER',t,S('sp'),E('sp')+0.2);
    hand('Echtes Zitat · 2007',W/2,1270,46,-0.03,'#ffffff',e.a,1);}}
  // ---------- army: no army ----------
  {const e=env(t,S('army')+0.2,E('army')+0.2,.35,.3);if(e){const[lx,ly]=G(47.15,9.555);mapLabel('LIECHTENSTEIN',W/2,ly-330,96,e.a);
    actor('li_ball_happy',lx,ly+40,280,e,t,{mode:'hop'});counterPlate(W/2,330,'ARMEE:',t<Wt('army','keine')?'?':'0','#ffd84a',e.a,e.s);
    {const e2=env(t,Wt('army','1868')-0.2,E('army')+0.2,.3,.3);if(e2)mapLabel('SEIT 1868',W/2,ly+240,72,e2.a);}}}
  // ---------- 1968: shells -> Malbun ----------
  {const t0=S('e68'),t1=E('e68');yearTitle('1968',t,t0,t1);
    if(t>t0&&t<t1+0.5){const[mx,my]=G(MAGL[0],MAGL[1]);const[bx,by]=G(MALBUN[0],MALBUN[1]);const e=env(t,t0,t1,.3,.3);
      if(e){pin(MAGL[0],MAGL[1],'FESTUNG MAGLETSCH',e.a*clamp(1-prog(t,Wt('e68','opfer')-0.3,0.3)),0.9);mapLabel('MALBUN',bx,by+170*kz(14.6),76,e.a);}
      const shots=[Wt('e68','granaten')-0.2,Wt('e68','granaten')+0.25,Wt('e68','schlagen')+0.1];
      shots.forEach((s,i)=>{const p=prog(t,s,1.1);const tx=bx+(i-1)*90*kz(12.3),ty=by+(i%2)*40*kz(12.3);tracer(mx,my,tx,ty,p*1.15,1,0.35);bigBoom(tx,ty,t,s+1.1,0.9*Math.max(0.5,Math.min(1.6,kz(12.3))),i+11);if(t>s+1.1&&t<s+1.5)SHAKE_NOW=Math.max(SHAKE_NOW,10);});
      {const e2=env(t,Wt('e68','opfer')-0.2,t1+0.2,.3,.3);if(e2){const k=kz(14.6);for(let i=0;i<4;i++){const tt=t-(Wt('e68','opfer')-0.2)-i*0.12;const fly=Math.max(0,tt);const x=bx+(i-1.5)*170+fly*(i%2?90:-90),y=by-80-Math.min(fly,0.6)*300;
        c.save();c.globalAlpha=e2.a;c.translate(x,y);c.rotate((i%2?1:-1)*Math.min(fly,1.2)*2.4);spr('chair',0,0,190,1,{shadow:false});c.restore();}
        counterPlate(W/2,1200,'OPFER:',(n=>n+(n>1?' STÜHLE':' STUHL'))(Math.min(4,Math.floor(prog(t,Wt('e68','restaurantst')-0.1,0.8)*4)+1)),'#ffd84a',e2.a,e2.s);}}}}
  // ---------- 1976: soldiers + pack horses at Balzers ----------
  {const t0=S('e76'),t1=E('e76');yearTitle('1976',t,t0,t1);const e=env(t,t0+0.1,t1,.3,.3);
    if(e){const k=kz(14.2);const[bx,by]=G(BALZ[0],BALZ[1]);mapLabel('BALZERS',clamp(bx,300,W-300),clamp(by-120*k,700,1250),76,e.a);
      const p0=prog(t,t0+0.2,t1-t0-0.4);const units=[];for(let i=0;i<8;i++){const pp=clamp(p0*1.1-i*0.09);const[la,lo]=along(IRADUG,pp);const[x,y]=G(la,lo);units.push([y,x+(i%2?1:-1)*40*k,i]);}
      units.sort((a,b)=>a[0]-b[0]);for(const[y,x,i] of units){if(i%3===2){c.save();c.globalAlpha=e.a;c.translate(x,y);spr('horse',0,-40*k,95*k,1,{shadow:false});c.restore();}else actor(i===0?'ch_confused':'ch_soldier',x,y,62*k,e,t,{mode:'march',ph:i});}
      {const e2=env(t,Wt('e76','75')-0.1,t1,.3,.3);if(e2)counterPlate(W/2,560,'75 SOLDATEN +','PFERDE','#ffd84a',e2.a,e2.s);}
      {const e3=env(t,Wt('e76','verlaufen')-0.1,t1,.3,.3);if(e3){const[x0,y0]=G(IRADUG[0][0],IRADUG[0][1]);const[x1,y1]=G(IRADUG[2][0],IRADUG[2][1]);measure(x0+120,y0+60,x1+120,y1+60,prog(t,Wt('e76','verlaufen'),0.8),'500 M',e3.a);}}}}
  // ---------- 1985: rockets -> forest fire, snow storm ----------
  {const t0=S('e85'),t1=E('e85');yearTitle('1985',t,t0,t1);const e=env(t,t0,t1,.3,.3);
    if(t>t0-0.2&&t<t1+0.5){snow(t,(e?e.a:0)*1.2);fog(t,(e?e.a:0)*0.6);
      const[wx2,wy2]=G(WALD[0],WALD[1]);const[sx,sy]=G(WALDSRC[0],WALDSRC[1]);const k=kz(13.3);
      if(e){mapLabel('WALD',clamp(wx2,200,W-200),clamp(wy2-300*k,430,1150),72,e.a);mapLabel('SCHWEIZ',clamp(sx,200,W-200),clamp(sy-200,420,1100),80,e.a*clamp(1-prog(t,Wt('e85','wald')-0.3,0.3)));}
      const shots=[Wt('e85','raketen')-0.3,Wt('e85','raketen')+0.15,Wt('e85','liechtensteiner')];
      shots.forEach((s,i)=>{const p=prog(t,s,0.9);if(p>0&&p<1){const tx=wx2+(i-1)*140*k,ty=wy2+((i%2)*60-20)*k;const pt=tracer(sx,sy,tx,ty,p,1,0.18);if(pt){const q=pt(p),q2=pt(Math.min(1,p+0.02));c.save();c.translate(q[0],q[1]);c.rotate(Math.atan2(q2[1]-q[1],q2[0]-q[0]));spr('rocket',0,0,120,1,{shadow:false});c.restore();}}
        bigBoom(wx2+(i-1)*140*k,wy2+((i%2)*60-20)*k,t,s+0.9,1.1,i+21);});
      const fa=prog(t,shots[0]+1.0,0.8)*(1-prog(t,t1+0.1,0.4));fire(wx2,wy2+40*k,700*k,t,fa,1.5*Math.max(0.6,k));fire(wx2-200*k,wy2+90*k,400*k,t,fa*clamp(prog(t,shots[0]+1.6,0.8)),1.2*Math.max(0.6,k));
      {const e2=env(t,Wt('e85','zahlt')-0.2,t1+0.1,.3,.3);if(e2)counterPlate(W/2,1200,'SCHADEN:','MILLIONEN CHF','#ffd84a',e2.a,e2.s);}}}
  // ---------- 1992: observation post at Triesenberg ----------
  {const t0=S('e92'),t1=E('e92');yearTitle('1992',t,t0,t1);const e=env(t,t0+0.1,t1,.3,.3);
    if(e){const k=kz(14.6);const[x,y]=G(TRB[0],TRB[1]);const kk=clamp(k,0.6,1.8);tent(x+190*kk,y+20*kk,2.2*kk,'#5d7a3a',e.a);actor('ch_binoc',x-80*kk,y+30*kk,250*kk,e,t,{mode:'idle',from:x-600*k,tr:t0+0.1,dr:0.6});
      mapLabel('TRIESENBERG',x,y+230*kk,76,e.a*clamp(1-prog(t,Wt('e92','mitten')-0.2,0.3)));
      {const e2=env(t,Wt('e92','mitten')+0.15,t1+0.2,.3,.3);if(e2){const[lx,ly]=G(TRB[0],TRB[1]);scribbleEllipse(lx,ly,110,90,prog(t,Wt('e92','mitten')+0.2,0.6),'#ffd84a',6);mapLabel('LIECHTENSTEIN',W/2,ly+260,84,e2.a);}}}}
  // ---------- punch: all pins ----------
  {const e=env(t,S('punch')+0.1,E('punch')+0.2,.35,.3);if(e){const P5=[[MALBUN,'1968'],[BALZ,'1976'],[WALD,'1985'],[TRB,'1992'],[XB,'2007']];
    P5.forEach(([p,y],i)=>pin(p[0],p[1],y,e.a*clamp(prog(t,S('punch')+0.1+i*0.18,0.3)),0.75));
    actor('ch_ball',170,1230,220,e,t,{mode:'shock'});actor('li_ball',W-170,1230,220,e,t,{mode:'idle'});
    {const e2=env(t,Wt('punch','versehen')-0.3,E('punch')+0.2,.3,.3);if(e2)serifTitle('Aus Versehen.',W/2,330,96,'Versehen',e2.a,e2.s);}
    {const e3=env(t,S('punch')+0.2,Wt('punch','versehen')-0.35,.3,.2);if(e3)serifTitle('Neutral?',W/2,330,110,'Neutral',e3.a,e3.s);}}}
  // ---------- legend: 80 -> 81 ----------
  {const e=env(t,S('legend')+0.1,E('legend')+0.2,.35,.3);if(e){c.save();c.globalAlpha=e.a*0.55;c.fillStyle='#071225';c.fillRect(0,0,W,H);c.restore();
    yearTitle('1866',t,S('legend')+0.1,Wt('legend','zurück')-0.3,250);
    photoCard(PHOTO.uniform,250,600,250,'Liechtensteiner Soldaten',t,S('legend')+0.2,E('legend')+0.1,-0.05);photoCard(PHOTO.johann2,830,600,250,'Fürst Johann II.',t,Wt('legend','armee')-0.1,E('legend')+0.1,0.05);
    const shown=Math.floor(80*prog(t,Wt('legend','80')-0.3,0.9));const extra=t>Wt('legend','81')-0.05;
    for(let i=0;i<81;i++){if(i>=shown&&!(i===80&&extra))continue;const col=i%10,row=Math.floor(i/10);const x=150+col*86,y=880+row*58;if(i===80){const e2=env(t,Wt('legend','81')-0.05,E('legend')+0.2,.3,.3);if(e2){picto(W/2,y+20,90,t,i,e2.a);scribbleEllipse(W/2,y-10,70,70,prog(t,Wt('legend','81'),0.5),'#ffd84a',6);}}else picto(x,y,54,t,i,e.a);}
    counterPlate(W/2,1590,t<Wt('legend','zurück')?'HIN:':'ZURÜCK:',t<Wt('legend','zurück')?String(Math.max(shown,0)):(extra?'81?!':'80'),'#ffd84a',e.a*clamp(prog(t,Wt('legend','80')-0.3,0.3)),1);
    {const e3=env(t,Wt('legend','angeblich')-0.1,E('legend')+0.2,.3,.3);if(e3)hand('angeblich…',W/2+270,1700,58,-0.06,'#ffd84a',e3.a,prog(t,Wt('legend','angeblich'),0.5));}}}
  // ---------- CTA ----------
  {const e=env(t,S('cta')+0.1,TL.duration,.35,.3);if(e){serifTitle('Peinlichste Invasion?',W/2,330,80,'Invasion',e.a,e.s);mapLabel('SCHREIB\'S IN DIE KOMMENTARE!',W/2,460,62,e.a*clamp(prog(t,S('cta')+0.6,0.4)));
    actor('ch_ball',W/2-170,1050,280,e,t,{mode:'idle'});actor('li_ball_happy',W/2+170,1050,280,e,t,{mode:'hop'});}}
  cinemaFx(t);captionsPro(t);
  c.font="500 16px Roboto";c.letterSpacing='0px';c.textAlign='left';c.textBaseline='alphabetic';c.fillStyle='rgba(255,255,255,.55)';c.fillText('Karte: EOX Sentinel-2 cloudless 2016, Mapzen, OSM · Fotos: Wikimedia Commons (gemeinfrei; Uniform: Pakeha, CC BY-SA 4.0)',22,H-24);
}
let SHAKE_NOW=0;
window.render=function(t){if(!CHUNKS){buildCam();buildChunks();
  const T0=S('h2');FLASHES=[T0+0.05,T0+0.45,T0+0.85,T0+1.25,S('y07')+0.1,S('notice')+0.1,S('army')+0.1,S('e68')+0.05,S('e76')+0.05,S('e85')+0.05,S('e92')+0.05,S('punch')+0.1,S('legend')+0.1,S('cta')+0.1];
  SHAKES=[[0.35,8],[T0+0.05,18],[T0+0.45,16],[T0+0.85,18],[T0+1.25,16],[Wt('e68','schlagen')+1.2,14],[Wt('e68','granaten')+0.9,12],[Wt('e85','raketen')+0.6,16],[Wt('e85','liechtensteiner')+0.9,14],[Wt('legend','81'),6]];}
  frame(t);applyShake(t);};
window.ready=Promise.all([sprReady,...Object.values(PHOTO).map(im=>im.decode().catch(()=>0))]).then(()=>document.fonts.ready).then(()=>Promise.all([document.fonts.load("900 40px Montserrat"),document.fonts.load("700 40px 'Libre Baskerville'"),document.fonts.load("700 40px Caveat"),document.fonts.load("500 40px Roboto"),document.fonts.load("900 40px Roboto"),document.fonts.load("400 40px Anton")]));
</script></body></html>
