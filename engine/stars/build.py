D='/tmp/claude-0/-home-user/fd2863d1-bb78-5515-94a8-70cfc3a8b525/scratchpad/'
pv8=open(D+'pv8/scene.html').read()
def block(s,a,b): i=s.index(a); return s[i:s.index(b,i)]
css=pv8[:pv8.index('<script')]
head=css+'<script src="data.js"></script><script src="assets.js"></script>\n<script>\nconst W=1080,H=1920;const mc=document.getElementById("map").getContext("2d");const c=document.getElementById("fx").getContext("2d");\n'
helpers=block(pv8,'// ---------------- time helpers','// ---------------- map / camera')
helpers+='\n'+block(pv8,'function withT(','\n')+'\n'+block(pv8,'let SHAKES=[];function applyShake','\n')+'\n'
helpers+=block(pv8,'let CHUNKS=null;','function captions(')+'\n'
helpers+=block(pv8,'function serifTitle(','function scribbleEllipse')+'\n'+block(pv8,'function mapLabel','\n')+'\n'
helpers+=block(pv8,'function captionsPro','// ---------------- SCENE')
open(D+'stars/scene.html','w').write(head+helpers+open(D+'stars_scene.js').read());h=open(D+'stars/scene.html').read();h=h.replace('const fs=84;','const fs=73;').replace('const y0=1410-(rows.length-1)*48;','const y0=1760-(rows.length-1)*84;').replace('const y=ri*96;','const y=ri*84;');open(D+'stars/scene.html','w').write(h)  # POST
print('built')
