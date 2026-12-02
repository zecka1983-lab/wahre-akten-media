// ===== overlap audit instrumentation =====
window.BOXES=null;function box(kind,name,x,y,w,h){if(BOXES)BOXES.push({kind,name,x,y,w,h});}
(function(){
 const _spr=spr;spr=function(n,x,y,h,a=1,o={}){if(BOXES&&a>0.3&&h>=110){let im=SPR[n];if(!im&&ALIAS[n])im=SPR[ALIAS[n][0]];if(im){const w=h*im.width/im.height*(o.sx||1);box('char',n,x-w/2,y-h*(o.sy||1),w,h*(o.sy||1));}}return _spr(n,x,y,h,a,o);};
 const _ss=shortSay;shortSay=function(x,y,text,speaker,t,t0,t1){const e=env(t,t0,t1,.2,.2);if(BOXES&&e&&e.a>0.3){c.font="900 42px Roboto";const w=c.measureText(text).width+44,h=70;const xx=clamp(x,w/2+60,W-w/2-60),yy=Math.max(y,300);box('say',text,xx-w/2,yy-h-30,w,h+30);}return _ss(x,y,text,speaker,t,t0,t1);};
 const _pc=photoCard;photoCard=function(img,x,y,w,label,t,t0,t1,rot){const e=env(t,t0,t1,.3,.3);if(BOXES&&e&&e.a>0.3&&img.naturalWidth){const h=w*img.naturalHeight/img.naturalWidth;box('photo',label,x-w/2-14,y-h/2-14,w+28,h+28+70);}return _pc(img,x,y,w,label,t,t0,t1,rot);};
 const _ml=mapLabel;mapLabel=function(text,x,y,sz,a=1){if(BOXES&&a>0.3){c.font=`900 ${sz}px Roboto`;const w=c.measureText(text).width;box('label',text,x-w/2,y-sz/2,w,sz);}return _ml(text,x,y,sz,a);};
 const _st=serifTitle;serifTitle=function(text,x,y,sz,acc,a=1,s=1){if(BOXES&&a>0.3){c.font=`700 ${sz}px 'Libre Baskerville'`;const w=c.measureText(text).width*s;box('title',text,x-w/2,y-sz*0.6*s,w,sz*1.2*s);}return _st(text,x,y,sz,acc,a,s);};
 const _hd=hand;hand=function(text,x,y,sz,rot,col,a=1,p=1){if(BOXES&&a>0.3&&p>0.5){c.font=`700 ${sz}px Caveat`;const w=c.measureText(text).width;box('hand',text,x-w/2,y-sz/2,w,sz);}return _hd(text,x,y,sz,rot,col,a,p);};
})();
window.audit=function(fps){const res=[];buildCam();buildChunks();for(let f=0;f<=TL.duration*fps;f++){const t=f/fps;BOXES=[];try{frame(t);}catch(e){}
  const B=BOXES;BOXES=null;
  for(const b of B){if(b.kind==='char'||b.kind==='say'||b.kind==='photo'||b.kind==='title'){if(b.x<8||b.x+b.w>W-8||b.y<90||b.y+b.h>H-120)res.push([t,'OUT',b.kind+':'+b.name]);}}
  for(let i=0;i<B.length;i++)for(let j=i+1;j<B.length;j++){const a=B[i],b=B[j];if(a.kind==='char'&&b.kind==='char')continue;
    const ix=Math.max(0,Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x)),iy=Math.max(0,Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y));const ar=ix*iy,mn=Math.min(a.w*a.h,b.w*b.h);
    if(mn>0&&ar/mn>0.12)res.push([t,'OVER',a.kind+':'+a.name+' × '+b.kind+':'+b.name]);}}
  return res;};
