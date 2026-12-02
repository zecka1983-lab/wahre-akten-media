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

