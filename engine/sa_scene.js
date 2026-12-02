// ================= SA1: Sarajevo 1914 =================
const PHOTO={};['ff_station_c_hd','princip_hd','car_c_hd'].forEach(n=>{const im=new Image();im.src='photos/'+n+'.jpg';PHOTO[n]=im;});
// Appel Quay (north bank of the Miljacka), west -> east
const QUAY=[[43.8556,18.4060],[43.8561,18.4120],[43.8566,18.4175],[43.8571,18.4233],[43.8576,18.4268],[43.8579,18.4290],[43.8583,18.4312],[43.8590,18.4336]];
const CUMURIJA=[43.8571,18.4233],LATIN=[43.8579,18.4290],CITYHALL=[43.8590,18.4336];
const WRONG=[[43.8579,18.4290],[43.8584,18.4289],[43.8590,18.4287]];
const BACK=[...QUAY].reverse();
const EU={AH:[47.6,17.0],RS:[44.1,20.8],RU:[53.5,33.0],DE:[51.0,10.2],FR:[46.8,2.6],GB:[52.6,-1.6],SJ:[43.856,18.413]};
function dimAll(a,col='#000'){if(a<=0)return;c.save();c.globalAlpha=a;c.fillStyle=col;c.fillRect(0,0,W,H);c.restore();}
function routeLine(pts,p,col,a,wd=10,dash){geoLine(pts,col,p,a,wd,dash);}
function carAt(path,p,s,a,flip=false,wob=0,t=0,pax=false,shock=false){if(a<=0)return null;const[la,lo]=along(path,clamp(p));const[x,y]=G(la,lo);c.save();c.globalAlpha=a;c.translate(x,y-30*s+Math.sin(t*25)*wob);if(flip)c.scale(-1,1);
  if(pax){spr(shock?'sa_ff_shock':'sa_ff',-66*s,-98*s,118*s,1,{shadow:false});spr('sa_sophie',4*s,-92*s,104*s,1,{shadow:false});}spr('sa_car',0,0,150*s,1,{shadow:true});c.restore();return[x,y];}
function domino(x,y,w,h,ang,img,a){if(a<=0)return;c.save();c.globalAlpha=a;c.translate(x+w/2,y);c.rotate(ang);c.translate(-w/2,0);
  c.shadowColor='rgba(0,0,0,.55)';c.shadowBlur=20;c.fillStyle='#f6f1e6';c.beginPath();c.roundRect(0,-h,w,h,16);c.fill();c.shadowBlur=0;c.strokeStyle='#1a1a1a';c.lineWidth=5;c.stroke();
  c.beginPath();c.moveTo(14,-h/2);c.lineTo(w-14,-h/2);c.stroke();c.fillStyle='#1a1a1a';[[0.3,0.82],[0.7,0.68],[0.5,0.75]].forEach(([u,v])=>{c.beginPath();c.arc(w*u,-h*(1-v),9,0,7);c.fill();});
  spr(img,w/2,-h*0.62,w*0.86,1,{shadow:false});c.restore();}
function plate(x,y,txt,s,a,hl=0){if(a<=0)return;withT(x,y,s,a,0,()=>{c.save();c.shadowColor='rgba(0,0,0,.6)';c.shadowBlur=24;c.fillStyle='#14161b';c.beginPath();c.roundRect(-330,-95,660,190,18);c.fill();c.restore();
  c.strokeStyle='#e8e2d0';c.lineWidth=8;c.beginPath();c.roundRect(-312,-77,624,154,12);c.stroke();c.font="400 122px Anton";c.letterSpacing='10px';c.textAlign='center';c.textBaseline='middle';c.fillStyle=hl>0?`rgb(255,${Math.round(255-40*hl)},${Math.round(255-180*hl)})`:'#f2ecd8';c.fillText(txt,0,6);c.letterSpacing='0px';});}

function buildCam(){const w=Wt;CAM=[
 // HOOK: street close-up -> Europe
 [0,43.8581,18.4290,16.0],[w('h1','und')-0.15,43.8582,18.4290,16.15],[w('h1','und')+0.25,48.5,15.5,4.6],[E('h1')+0.2,48.5,15.5,4.5],
 [S('h2')+0.6,48.0,16.5,4.7],[w('h2','sarajevo')-0.3,45.5,18.0,6.2],[E('h2')+0.3,43.857,18.42,13.6],
 // morning motorcade
 [S('m1')+0.5,43.857,18.417,15.2],[E('m1'),43.8574,18.423,15.4],
 [S('m2')+0.3,43.8574,18.420,14.4],[E('m2'),43.8574,18.421,14.45],
 [S('bomb')+0.3,CUMURIJA[0]+0.0001,CUMURIJA[1]+0.0004,15.9],[E('bomb'),CUMURIJA[0]+0.0001,CUMURIJA[1]+0.0008,16.0],
 [S('ff')+0.1,CITYHALL[0],CITYHALL[1],16.0],[E('ff')+0.1,CITYHALL[0],CITYHALL[1],16.05],
 // route change
 [S('r1')+0.4,43.8575,18.425,15.0],[E('r1'),43.8575,18.425,15.05],[S('r2')+0.2,CITYHALL[0]-0.0003,CITYHALL[1]-0.0008,15.8],[E('r2'),CITYHALL[0]-0.0003,CITYHALL[1]-0.0010,15.85],
 // wrong turn + princip
 [S('turn')+0.3,LATIN[0]+0.0002,LATIN[1]+0.0006,16.1],[E('turn'),LATIN[0]+0.0003,LATIN[1]+0.0001,16.2],
 [S('pr')+0.2,LATIN[0]+0.0002,LATIN[1]-0.0004,16.25],[E('pr'),LATIN[0]+0.0002,LATIN[1]-0.0004,16.3],[E('shot')+0.3,LATIN[0]+0.0002,LATIN[1]-0.0004,16.45],
 // Europe dominoes
 [S('war1')+0.3,47.5,15.0,4.75],[E('war1'),47.5,15.0,4.8],[E('war3')+0.2,48.5,12.0,4.55],
 // car in Vienna
 [S('car')+0.3,48.185,16.39,11.5],[TL.duration,48.2,16.38,10.8]];}

function frame(t){
  setCam(t);drawMap();cinemaMap(t);c.clearRect(0,0,W,H);
  const kz=z=>Math.pow(2,C.z-z);const T=TL.duration;
  // ===== HOOK =====
  {const tu=Wt('h1','und');
    if(t<tu+0.05){const k=kz(16.6);const p=prog(t,0.1,tu-0.4);const path=[[43.8579,18.4305],[43.8579,18.4292],[43.8584,18.4289],[43.8590,18.4287]];
      routeLine(path,1,'#ff3b3b',0.0,8);const xy=carAt(path,0.15+0.5*eo(p),1.45,1,true,1.5,t,true);
      const[ax,ay]=G(43.8580,18.4290);const e=env(t,Wt('h1','falsch')-0.15,tu,.2,.1);if(e){scribbleArrow(ax+190,ay+60,ax-30,ay-190,prog(t,Wt('h1','falsch')-0.1,0.4),'#ff4040',9);mapLabel('FALSCH!',ax+250,ay+170,96,e.a);}
      if(t>tu-0.25){const q=prog(t,tu-0.25,0.3);dimAll(q*0.9,'#fff');}}
    {const e=env(t,tu+0.05,E('h1')+0.25,.15,.25);if(e){dimAll(0.35*e.a,'#300');for(let i=0;i<7;i++){const[x,y]=G(46+rnd(i*3)*6,2+rnd(i*7)*30);bigBoom(x,y,t,tu+0.1+i*0.18,0.7,i+40);}
      mapLabel('MILLIONEN TOTE',W/2,420,112,e.a);}}
    {const e=env(t,Wt('h2','sarajevo')-0.25,E('h2')+0.4,.3,.3);if(e){serifTitle('Sarajevo, 1914',W/2,330,104,'1914',e.a,e.s);const[x,y]=G(EU.SJ[0],EU.SJ[1]);if(C.z<12){c.save();c.globalAlpha=e.a;c.strokeStyle='#ffd84a';c.lineWidth=6;c.beginPath();c.arc(x,y,40+10*Math.sin(t*6),0,7);c.stroke();c.restore();}}}
    {const e=env(t,S('h2'),Wt('h2','sarajevo')-0.3,.25,.2);if(e)mapLabel('KEINE ÜBERTREIBUNG',W/2,420,96,e.a);}}
  // ===== morning motorcade =====
  const k15=kz(15.2);
  if(t>S('m1')-0.2&&t<E('ff')+0.3){
    const aR=env(t,S('m1'),E('m2')+0.3,.4,.3);if(aR)routeLine(QUAY,eo(prog(t,S('m1'),2.2)),'#ffd84a',aR.a*0.9,7,[16,10]);
    // car position along quay
    const pc=t<S('bomb')?0.05+0.36*prog(t,S('m1'),S('bomb')-S('m1')):(t<S('ff')?0.41+0.59*prog(t,S('bomb'),S('ff')-S('bomb')):1);
    const ks=clamp(kz(15.2),0.7,1.25);
    if(t<S('ff')-0.1){for(let i=2;i>=1;i--)carAt(QUAY,pc-i*0.07*Math.max(1,ks),ks*0.9,0.95,false,1,t+i);carAt(QUAY,pc,ks*1.05,1,false,1,t,true);}
    {const e=env(t,S('m1')+0.2,E('m1')-0.1,.3,.3);if(e){mapLabel('28. JUNI 1914',W/2,330,96,e.a);photoCard(PHOTO.ff_station_c_hd,W/2,640,560,'Franz Ferdinand & Sophie, Sarajevo',t,Wt('m1','franz')-0.2,E('m1')-0.1,-0.03);}}
    {const e=env(t,S('m2')-0.1,E('m2')+0.2,.25,.25);if(e){const spots=[0.18,0.27,0.36,0.47,0.58,0.66,0.74];spots.forEach((sp,i)=>{const[la,lo]=along(QUAY,sp);const[x,y]=G(la,lo);const ee=env(t,S('m2')+i*0.12,E('m2')+0.2,.2,.25);if(ee){actor(i===5?'sa_princip':'sa_bomber',x,y+80,95,ee,t,{mode:'idle',ph:i});}});
      counterPlate(W/2,360,'ATTENTÄTER:',String(Math.min(7,1+Math.floor(prog(t,S('m2'),1.2)*7))),'#ff5a5a',e.a,e.s);}}
    // bomb
    {const tb=Wt('bomb','bombe')-0.1,tx=Wt('bomb','explodiert');const e=env(t,S('bomb')-0.1,E('bomb')+0.2,.2,.25);
      if(e){const[bx,by]=G(CUMURIJA[0]-0.0004,CUMURIJA[1]+0.0004);actor('sa_bomber',bx,by+40,170,e,t,{mode:'angry'});mapLabel('ATTENTÄTER #1',bx,by+170,60,e.a);
        const[la,lo]=along(QUAY,pc);const[cx,cy]=G(la,lo);const p1=prog(t,tb,Wt('bomb','prallt')-tb+0.1);
        if(p1>0&&t<tx){const bounce=t>Wt('bomb','prallt');const xx=bounce?lerp(cx,cx-260,prog(t,Wt('bomb','prallt'),tx-Wt('bomb','prallt'))):lerp(bx,cx,p1),yy=bounce?cy-80-Math.sin(Math.PI*prog(t,Wt('bomb','prallt'),tx-Wt('bomb','prallt')))*160:lerp(by,cy-80,p1)-Math.sin(Math.PI*p1)*260;
          c.save();c.translate(xx,yy);c.rotate(t*12);spr('sa_bomb',0,0,90,1,{shadow:false});c.restore();if(bounce&&t<Wt('bomb','prallt')+0.25)sparkle(cx,cy-80,t,Wt('bomb','prallt'),'#fff',1.4);}
        bigBoom(cx-260,cy-40,t,tx,1.5,51);if(t>tx&&t<tx+1.4){fire(cx-260,cy,260,t,1-prog(t,tx+0.6,0.8),1.0);}}}
    {const e=env(t,S('ff')-0.05,E('ff')+0.25,.2,.25);if(e){dimAll(0.35*e.a,'#000');actor('sa_ff_shock',W/2-120,1050,380,e,t,{mode:'angry',from:-300,tr:S('ff')-0.05,dr:0.35});actor('sa_sophie',W/2+230,1110,250,e,t,{mode:'shock',ph:2});
      shortSay(W/2-120,720,'BOMBEN?!','FRANZ FERDINAND',t,S('ff'),E('ff')+0.2);}}}
  // ===== route change =====
  {const e=env(t,S('r1')-0.1,E('r2')+0.2,.3,.3);if(e){const old=[CITYHALL,LATIN,...WRONG.slice(1)];const nw=BACK;
    routeLine(nw,eo(prog(t,Wt('r1','route')-0.3,1.2)),'#3dd68c',e.a,9,[18,10]);
    const[hx,hy]=G(43.8556,18.4060);if(t<S('r2'))pin(43.8560,18.4135,'KRANKENHAUS',e.a*clamp(prog(t,Wt('r1','krankenhaus')-0.2,0.3)),0.9);
    if(t<S('r2')){mapLabel('NEUE ROUTE',W/2,1220,80,e.a*clamp(prog(t,Wt('r1','route'),0.3)));}
    {const e2=env(t,S('r2')-0.1,E('r2')+0.2,.25,.25);if(e2){const xy=carAt(BACK,0.05,1.25,e2.a,true,0.5,t,true);if(xy){serifTitle('?',xy[0]+40,xy[1]-290,150,null,e2.a,e2.s);}
      mapLabel('FAHRER WEISS NICHTS',W/2,1180,84,e2.a);}}}}
  // ===== wrong turn =====
  {const t0=S('turn'),t1=E('shot')+0.6;if(t>t0-0.2&&t<t1){const ks=clamp(kz(15.2),0.5,4);
    const path=[CITYHALL,[43.8583,18.4312],LATIN,...WRONG.slice(1)];const tF=Wt('turn','falsch',1);const tS=Wt('turn','der');
    let p=t<tF?0.55+0.33*prog(t,t0,tF-t0):0.88+0.03*prog(t,tF,0.4);const xy=carAt(path,p,1.5,1,true,t<tS?1:0,t,true,t>S('shot')-0.5);
    {const e=env(t,Wt('turn','falsch')-0.15,E('turn')+0.2,.2,.2);if(e){const[ax,ay]=G(LATIN[0],LATIN[1]);scribbleArrow(ax+260,ay+40,ax+20,ay-240,prog(t,Wt('turn','falsch')-0.1,0.4),'#ff4040',10);}}
    shortSay(W/2,420,'FALSCH! ZURÜCK!','GENERAL POTIOREK',t,tF-0.1,tS-0.05);
    {const e=env(t,tS-0.05,E('turn')+0.2,.2,.25);if(e)mapLabel('STOPP.',W/2,380,120,e.a);}
    // Princip
    {const tp=Wt('pr','gavrilo')-0.25;const e=env(t,tp,t1,.3,.2);if(e&&xy){actor('sa_princip',xy[0]-300,xy[1]+150,260,e,t,{mode:t>S('shot')?'angry':'idle',from:xy[0]-700,tr:tp,dr:0.5});
      photoCard(PHOTO.princip_hd,800,1060,300,'Gavrilo Princip, 19',t,Wt('pr','gavrilo')-0.1,E('pr')+0.2,0.04);
      {const e2=env(t,Wt('pr','neunzehn')-0.1,E('pr')+0.2,.25,.2);if(e2)counterPlate(W/2,380,'ALTER:','19','#ffd84a',e2.a,e2.s);}
      // shots
      const s1=Wt('shot','zwei')+0.05,s2=Wt('shot','schüsse')+0.15;if(t>S('shot')-0.3){const pe=env(t,S('shot')-0.3,t1,.2,.2);if(pe){c.save();c.globalAlpha=pe.a;c.translate(xy[0]-200,xy[1]+40);spr('sa_pistol',0,0,120,1,{shadow:false});c.restore();}
        [s1,s2].forEach((s,i)=>{muzzle(xy[0]-130,xy[1]+30,t,s,1,2.2);const f=prog(t,s,0.18);if(f>0&&f<1)dimAll((1-f)*0.75,'#fff');});
        const fade=prog(t,s2+0.6,0.8);dimAll(fade*0.85,'#000');if(t>Wt('shot','aus')-0.1){const e3=env(t,Wt('shot','aus')-0.1,t1,.2,.3);if(e3)serifTitle('10:50 Uhr',W/2,330,90,'10:50',e3.a,e3.s);}}}}}}
  // ===== Europe: dominoes =====
  {const e=env(t,S('war1')-0.1,E('war3')+0.3,.3,.35);if(e){
    const order=[['cb_ah',EU.AH,Wt('war1','österreich')],['cb_serbia',EU.RS,Wt('war1','serbien')],['cb_russia',EU.RU,Wt('war2','russland')],['cb_germany_gray',EU.DE,Wt('war2','deutschland')],['cb_france',EU.FR,Wt('war2','frankreich')],['cb_uk',EU.GB,Wt('war2','großbritannien')]];
    // map glow + balls
    order.forEach(([n,p,tt],i)=>{const ee=env(t,tt-0.15,E('war3')+0.3,.25,.3);if(!ee)return;const[x,y]=G(p[0],p[1]);c.save();c.globalAlpha=ee.a*0.5;const g=c.createRadialGradient(x,y,0,x,y,170);g.addColorStop(0,'rgba(255,40,30,.8)');g.addColorStop(1,'rgba(255,40,30,0)');c.fillStyle=g;c.beginPath();c.arc(x,y,170,0,7);c.fill();c.restore();
      actor(n,x,y+40,150,ee,t,{mode:'angry',ph:i});});
    // declaration arrow AH -> Serbia
    {const[x0,y0]=G(EU.AH[0],EU.AH[1]),[x1,y1]=G(EU.RS[0],EU.RS[1]);scribbleArrow(x0+40,y0+40,x1-30,y1-60,prog(t,Wt('war1','erklärt')-0.1,0.5),'#ff4040',8);
      const e2=env(t,Wt('war1','erklärt')-0.1,E('war1')+0.2,.2,.25);if(e2)mapLabel('KRIEG!',(x0+x1)/2+150,(y0+y1)/2,90,e2.a);}
    // domino row
    const dp=env(t,Wt('war2','wie')-0.6,E('war3')+0.3,.3,.3);if(dp){const n=6,w=118,h=230,gap=36,x0=W/2-(n*w+(n-1)*gap)/2,y0=1310;const tf=Wt('war2','dominosteine')-0.1;
      order.forEach(([nm],i)=>{const st=tf+i*0.16;const ang=eio(prog(t,st,0.32))*1.15;domino(x0+i*(w+gap),y0,w,h,ang,nm,dp.a);});}
    // war3: years + front line
    {const e3=env(t,S('war3')-0.1,E('war3')+0.3,.25,.3);if(e3){dimAll(0.3*e3.a,'#200');const yr=1914+Math.min(4,Math.floor(prog(t,S('war3'),1.2)*5));serifTitle(String(yr),W/2,300,150,String(yr),e3.a,1);
      const front=[[51.1,2.6],[50.6,3.2],[50.3,3.0],[49.9,2.9],[49.4,3.5],[49.2,4.6],[49.0,5.4],[48.6,6.8],[48.0,7.1],[47.6,7.2]];geoLine(front,'#ff3b3b',1,e3.a,7);
      front.forEach((p,i)=>{if(i%2)return;const[x,y]=G(p[0],p[1]);bigBoom(x,y,t,S('war3')+0.1+i*0.12,0.5,60+i);});
      {const e4=env(t,Wt('war3','millionen')-0.1,E('war3')+0.3,.2,.3);if(e4)mapLabel('MILLIONEN TOTE',W/2,470,112,e4.a);}}}}}
  // ===== the car in Vienna =====
  {const e=env(t,S('car')-0.1,T,.35,.3);if(e){dimAll(0.45*e.a,'#050a14');
    {const e1=env(t,S('car')+0.1,Wt('car','kennzeichen')+0.2,.35,.3);if(e1){photoCard(PHOTO.car_c_hd,W/2,760,820,'Heeresgeschichtliches Museum, Wien',t,S('car')+0.1,Wt('car','kennzeichen')+0.2,-0.02);mapLabel('WIEN',W/2,320,110,e1.a);}}
    const tp=Wt('car','aiii')-0.2;const ep=env(t,tp,T,.35,.3);
    if(ep){const morph=prog(t,Wt('date','1111')-0.25,0.6);const txt=morph<0.5?'A III 118':'11.11.18';const sc=1+0.1*Math.sin(Math.PI*morph);plate(W/2,820,txt,ep.s*sc,ep.a,morph>0.5?1:0);
      if(morph>0&&morph<1)dimAll(Math.sin(Math.PI*morph)*0.5,'#fff');
      {const e2=env(t,Wt('date','1111')+0.2,T,.3,.3);if(e2){mapLabel('11. NOVEMBER 1918',W/2,1040,84,e2.a);mapLabel('WAFFENSTILLSTAND',W/2,1140,64,e2.a*clamp(prog(t,Wt('date','tag')-0.1,0.4)));}}
      {const e3=env(t,S('cta')-0.05,T,.3,.3);if(e3){serifTitle('Zufall?',W/2,330,130,'Zufall',e3.a,e3.s);mapLabel("SCHREIB'S IN DIE KOMMENTARE!",W/2,470,60,e3.a*clamp(prog(t,Wt('cta','schreib')-0.1,0.4)));}}}}}
  cinemaFx(t);captionsPro(t);
  c.font="500 16px Roboto";c.letterSpacing='0px';c.textAlign='left';c.textBaseline='alphabetic';c.fillStyle='rgba(255,255,255,.55)';c.fillText('Karte: EOX Sentinel-2 cloudless 2016, Mapzen, OSM · Fotos: Wikimedia Commons (gemeinfrei / CC0)',22,H-24);
}
window.render=function(t){if(!CHUNKS){buildCam();buildChunks();
  FLASHES=[Wt('h1','und'),S('h2')+0.05,E('h2')+0.1,S('m2'),Wt('bomb','explodiert'),S('ff'),S('r1'),S('turn'),S('war1'),S('car')];
  SHAKES=[[Wt('h1','und')+0.05,18],[Wt('bomb','explodiert'),22],[Wt('shot','zwei')+0.05,16],[Wt('shot','schüsse')+0.15,16],[Wt('war2','dominosteine'),8],[S('war3')+0.1,14],[Wt('date','1111')-0.1,8]];}
  frame(t);applyShake(t);};
window.ready=Promise.all([sprReady,...Object.values(PHOTO).map(im=>im.decode().catch(()=>0))]).then(()=>document.fonts.ready).then(()=>Promise.all([document.fonts.load("900 40px Montserrat"),document.fonts.load("700 40px 'Libre Baskerville'"),document.fonts.load("700 40px Caveat"),document.fonts.load("500 40px Roboto"),document.fonts.load("900 40px Roboto"),document.fonts.load("400 40px Anton")]));
</script></body></html>
