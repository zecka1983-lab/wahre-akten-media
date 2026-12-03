import numpy as np, wave
w=wave.open('mono.wav'); sr=w.getframerate()
x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
FPS=30; hop=sr//FPS; n=len(x)//hop; N=2048
win=np.hanning(N); NB=64
edges=np.geomspace(30,sr/2*0.9,NB+1); freqs=np.fft.rfftfreq(N,1/sr)
spec=np.zeros((n,NB),np.float32)
for i in range(n):
    s=x[i*hop:i*hop+N]
    if len(s)<N: s=np.pad(s,(0,N-len(s)))
    m=np.abs(np.fft.rfft(s*win))
    for b in range(NB):
        sel=(freqs>=edges[b])&(freqs<edges[b+1])
        spec[i,b]=m[sel].mean() if sel.any() else 0
spec=np.log1p(spec*8); spec/=np.percentile(spec,99.5); spec=np.clip(spec,0,1.2)
rms=np.array([np.sqrt((x[i*hop:(i+1)*hop]**2).mean()) for i in range(n)]); rms/=rms.max()
np.savez('feat.npz',spec=spec,rms=rms,fps=FPS)
bass=spec[:,:10].mean(1); 
print(n/FPS,'s'); 
# loudest 45s window
k=45*FPS; c=np.convolve(rms,np.ones(k)/k,'valid'); print('best short start',c.argmax()/FPS)
for t in range(0,n//FPS,15): print(t, round(float(rms[t*FPS:(t+15)*FPS].mean()),2))
