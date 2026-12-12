import sys,numpy as np,cv2
sys.path.insert(0,"/tmp/claude-0/s/159616377518/scratchpad/det")
import dump,track
from PIL import Image
idx=int(sys.argv[1]); fr=dump.shot(idx); tr=track.track(idx)
np.save(f"{track.SP}/det/t{idx}.npy",tr)
ks=list(range(10,64,4)); tw,th=270,480; cols=6; rows=(len(ks)+cols-1)//cols
S=np.zeros((rows*th,cols*tw,3),np.uint8)
for i,k in enumerate(ks):
    im=Image.fromarray(cv2.cvtColor(fr[k],cv2.COLOR_BGR2RGB)); im=track.oval(im,tr[k],min(1,(k-10)/8+0.01))
    f=cv2.resize(cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR),(tw,th),interpolation=cv2.INTER_AREA)
    cv2.putText(f,f"k{k}",(4,th-6),0,0.6,(0,0,255),2); r,c=divmod(i,cols); S[r*th:(r+1)*th,c*tw:(c+1)*tw]=f
cv2.imwrite(f"{track.SP}/det/prev{idx}.png",S)
