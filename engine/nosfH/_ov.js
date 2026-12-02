function overlays(t){
  // signature hook
  {const e=env(t,0.12,Wt('h1','dracula')-0.08,.15,.12);if(e)serif('Wusstest du …?',W/2,280,92,e.a,e.s);}
  {const e=env(t,Wt('h1','dracula')-0.05,Wt('h1','gericht')-0.08,.12,.12);if(e){label('DAS IST',W/2,215,76,e.a);label('DRACULA',W/2,330,150,e.a,GOLD,e.s);}}
  stamp('VERBOTEN!',t,Wt('h1','gericht')-0.05,E('h1')+0.25,290,120);
  L1('UND TROTZDEM …',t,S('h2')-0.05,Wt('h2','wie')-0.1,290,96);
  {const e=env(t,Wt('h2','wie')-0.05,S('s1')-0.05,.1,.15);if(e)label('WIE?',W/2,290,170,e.a,GOLD,e.s);}
  L1('BERLIN · 1922',t,S('s1')-0.05,Wt('s1','ein')-0.08);
  L1('EIN KLEINES STUDIO',t,Wt('s1','ein')-0.05,Wt('s1','dracula')-0.12);
  L1('DREHT „DRACULA“',t,Wt('s1','dracula')-0.05,Wt('s1','nur')-0.1,290,104,GOLD);
  stamp('RECHTE? NIE GEKAUFT',t,Wt('s1','die')-0.05,E('s1')+0.2,290,84);
  L1('NAMEN ÄNDERN',t,S('s2')-0.05,Wt('s2','aus')-0.1);
  {const t0=Wt('s2','aus')-0.05,t1=Wt('s2','die',1)-0.08;const e=env(t,t0,t1,.15,.15);if(e){label('DRACULA',W/2,230,82,e.a);const sp=eo(clamp((t-Wt('s2','dracula')-0.3)/0.25));
      if(sp>0){c.save();c.globalAlpha=e.a;c.strokeStyle='#ff4040';c.lineWidth=12;c.lineCap='round';c.beginPath();c.moveTo(W/2-150,232);c.lineTo(W/2-150+300*sp,226);c.stroke();c.restore();}
      const e2=env(t,Wt('s2','graf',1)-0.08,t1,.15,.15);if(e2)label('GRAF ORLOK',W/2,335,104,e2.a,GOLD,e2.s);}}
  L1('FAST DIE GLEICHE STORY',t,Wt('s2','die',1)-0.05,E('s2')+0.25,290,84);
  {const t0=Wt('s3','max')-0.1,t1=Wt('s3','ja')-0.1;const e=env(t,t0,t1,.2,.15);if(e){label('MAX SCHRECK',W/2,250,110,e.a,'#fff',e.s);c.save();c.globalAlpha=e.a;c.font="900 34px Roboto";c.letterSpacing='5px';c.textAlign='center';c.fillStyle=GOLD;c.shadowColor='rgba(0,0,0,.8)';c.shadowBlur=10;c.fillText('ALS GRAF ORLOK',W/2,345);c.restore();}}
  L1('„SCHRECK“ – SEIN ECHTER NAME!',t,Wt('s3','ja')-0.05,Wt('s3','später')-0.1,290,80,GOLD);
  L1('EIN ECHTER VAMPIR?',t,Wt('s3','legende')-0.1,E('s3')+0.3,290,100);
  {const t0=Wt('s4','witwe')-0.1,t1=Wt('s4','gewinnt')-0.1;const e=env(t,t0,t1,.2,.15);if(e){label('FLORENCE STOKER',W/2,250,96,e.a,'#fff',e.s);c.save();c.globalAlpha=e.a;c.font="900 34px Roboto";c.letterSpacing='5px';c.textAlign='center';c.fillStyle=GOLD;c.shadowColor='rgba(0,0,0,.8)';c.shadowBlur=10;c.fillText('WITWE VON BRAM STOKER · KLAGT',W/2,340);c.restore();}}
  L1('UND GEWINNT',t,Wt('s4','gewinnt')-0.05,Wt('s4','1925')-0.1,290,110,GOLD);
  {const t0=Wt('s4','1925')-0.05,t1=Wt('s4','alle')-0.1;const e=env(t,t0,t1,.12,.15);if(e){label('1925',W/2,250,150,e.a,GOLD,e.s);const e2=env(t,Wt('s4','urteil')-0.1,t1,.15,.15);if(e2)label('DAS URTEIL:',W/2,360,64,e2.a);}}
  stamp('ALLE KOPIEN VERNICHTEN!',t,Wt('s4','alle')-0.05,E('s4')+0.35,290,78);
  stamp('PLEITE',t,Wt('s5','pleite')-0.08,Wt('s5','es')-0.1,290,120,GOLD);
  L1('NUR EIN EINZIGER FILM',t,Wt('s5','es')-0.05,E('s5')+0.3,290,88);
  L1('KOPIEN IM AUSLAND',t,Wt('s6','ausland')-0.25,Wt('s6','und')-0.1);
  L1('DER GEKLAUTE DRACULA …',t,Wt('s6','und')-0.05,Wt('s6','als')-0.1,290,88);
  {const e=env(t,Wt('s6','als')-0.08,E('s6')+0.5,.2,.2);if(e){label('ÜBERLEBT ALS',W/2,215,64,e.a,GOLD);serif('Nosferatu',W/2,320,120,e.a,e.s);}}
  L1('ETWAS GANZ NEUES',t,S('s7')-0.05,Wt('s7','hier')-0.1);
  {const t0=Wt('s7','hier')-0.05,t1=Wt('s7','bei')-0.1;const e=env(t,t0,t1,.18,.15);if(e){label('TOD DURCH',W/2,230,78,e.a);label('SONNENLICHT',W/2,330,116,e.a*clamp((t-Wt('s7','sonnen')+0.1)/0.15),GOLD,e.s);}}
  {const t0=Wt('s7','bei')-0.05,t1=E('s7')+0.3;const e=env(t,t0,t1,.18,.15);if(e){label('BEI BRAM STOKER:',W/2,230,72,e.a);label('AUCH AM TAG UNTERWEGS',W/2,330,88,e.a*clamp((t-Wt('s7','dracula')+0.1)/0.15),GOLD);}}
  {const e=env(t,S('cta')-0.05,TL.duration,.3,.3);if(e){serif('Gruseligster Film?',W/2,250,78,e.a,e.s);label('SCHREIB IHN IN DIE KOMMENTARE!',W/2,350,58,e.a*clamp((t-Wt('cta','schreib')+0.1)/0.3),GOLD);}}
  c.font="500 18px Roboto";c.letterSpacing='0px';c.textAlign='left';c.textBaseline='alphabetic';c.fillStyle='rgba(255,255,255,.55)';c.fillText('Filmszenen: Nosferatu – Eine Symphonie des Grauens (1922), Regie F. W. Murnau · gemeinfrei',22,H-24);}
